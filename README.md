# Backend Sistem Manajemen Rantai Pasok Apotek Terdistribusi

Backend REST API (tanpa frontend) yang mendemonstrasikan implementasi **Distributed System**
dan **Distributed Database** pada studi kasus rantai pasok apotek sederhana, menggunakan
**Django + Django REST Framework**, **Docker Compose**, **Nginx (reverse proxy & load
balancer)**, **PostgreSQL Primary–Replica (Streaming Replication)**, dan **Redis (cache-aside)**.

---

## 1. Arsitektur Sistem

```
                                   ┌───────────────────────┐
                     Client ──────▶│   Nginx (Reverse Proxy │
                    (Postman)      │    + Load Balancer)    │
                                   └──────────┬─────────────┘
                                 least_conn   │
                          ┌────────────────────┴───────────────────┐
                          ▼                                        ▼
                 ┌────────────────┐                       ┌────────────────┐
                 │   Backend 1    │                       │   Backend 2    │
                 │ Django + DRF   │                       │ Django + DRF   │
                 └───────┬────────┘                       └───────┬────────┘
                         │                                        │
             ┌───────────┼──────────────────┬─────────────────────┘
             ▼           ▼                  ▼
      ┌────────────┐  ┌───────────────┐  ┌───────────────────┐
      │   Redis     │  │  PostgreSQL   │  │   PostgreSQL       │
      │   Cache     │  │  PRIMARY      │◀─│   REPLICA           │
      │ (read cache)│  │ (all WRITES)  │  │ (all READS)         │
      └────────────┘  └───────────────┘  │ Streaming            │
                                          │ Replication from     │
                                          │ Primary               │
                                          └───────────────────────┘
                                                     ▲
                                          ┌───────────────────────┐
                                          │        pgAdmin         │
                                          │  (DB management UI)    │
                                          └───────────────────────┘
```

### Alur Request

1. Client mengirim request ke **Nginx** (port `80`).
2. Nginx meneruskan request ke salah satu dari 2 instance backend Django (`least_conn`
   load balancing). Header response `X-Served-By` menunjukkan backend mana yang menangani
   request — berguna untuk membuktikan load balancing bekerja.
3. Untuk endpoint **GET (list)** seperti daftar obat, supplier, kategori, stok, dan riwayat
   transaksi: backend cek **Redis** terlebih dahulu (cache-aside pattern).
   - **Cache HIT** → data langsung dikembalikan dari Redis (header `X-Cache: HIT`).
   - **Cache MISS** → backend query ke **PostgreSQL Replica**, simpan hasilnya ke Redis
     (TTL default 300 detik), lalu kembalikan ke client (header `X-Cache: MISS`).
4. Semua operasi **create / update / delete** hanya menyentuh **PostgreSQL Primary**, lalu
   men-invalidate cache Redis terkait agar read berikutnya selalu fresh.
5. **PostgreSQL Primary** mereplikasi datanya secara otomatis dan kontinu ke **PostgreSQL
   Replica** menggunakan **Streaming Replication** bawaan PostgreSQL (WAL streaming).

### Pembagian Baca/Tulis di Level Django

Pembagian ini diimplementasikan dengan **Database Router** kustom
(`backend/apps/db_router.py`):

```python
class PrimaryReplicaRouter:
    def db_for_read(self, model, **hints):
        return "replica"      # semua SELECT -> replica

    def db_for_write(self, model, **hints):
        return "default"      # semua INSERT/UPDATE/DELETE -> primary

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        return db == "default"  # migration hanya jalan di primary
```

---

## 2. Struktur Proyek

```
pharmacy-scm-backend/
├── docker-compose.yml
├── .env.example
├── nginx/
│   └── nginx.conf                  # reverse proxy + load balancer config
├── postgres/
│   ├── primary/                    # image PostgreSQL Primary + init replication
│   └── replica/                    # image PostgreSQL Replica (pg_basebackup + standby)
└── backend/
    ├── Dockerfile
    ├── requirements.txt
    ├── manage.py
    ├── config/
    │   ├── settings.py             # DB routing, Redis cache, JWT, Swagger
    │   ├── urls.py
    │   ├── wsgi.py / asgi.py
    ├── apps/
    │   ├── db_router.py             # Primary/Replica router
    │   ├── cache_utils.py           # Redis cache-aside mixin (reusable)
    │   ├── core_middleware.py       # X-Served-By header (load balancer proof)
    │   ├── accounts/                # Admin login (JWT), profile
    │   ├── categories/              # CRUD Kategori Obat
    │   ├── suppliers/                # CRUD Supplier
    │   ├── medicines/                # CRUD Obat
    │   └── inventory/                # Stok, Obat Masuk, Obat Keluar, Riwayat Transaksi
    └── ...
```

---

## 3. Cara Menjalankan

### Prasyarat
- Docker & Docker Compose terpasang.

### Langkah

```bash
cd pharmacy-scm-backend
cp .env.example .env
# (opsional) sesuaikan kredensial di .env

docker compose up --build
```

Tunggu hingga semua service `healthy`/`running`. Proses migrasi database, `collectstatic`,
dan pembuatan Admin default (dari `DJANGO_SUPERUSER_*` di `.env`) berjalan otomatis saat
`backend1` start pertama kali.

### Service & Port

| Service              | Akses                                | Keterangan                            |
|-----------------------|----------------------------------------|----------------------------------------|
| API (via Nginx)       | http://localhost/api/v1/...           | Endpoint utama, gunakan ini di Postman |
| Swagger UI            | http://localhost/api/docs/            | Dokumentasi & test API interaktif      |
| Redoc                 | http://localhost/api/redoc/           | Dokumentasi API alternatif             |
| Django Admin          | http://localhost/admin/               | Panel admin Django                     |
| pgAdmin                | http://localhost:5050                | Kelola PostgreSQL Primary & Replica    |
| PostgreSQL Primary    | localhost:5432                        | Untuk koneksi langsung (opsional)      |
| PostgreSQL Replica    | localhost:5433                        | Untuk koneksi langsung (opsional)      |

**Login default Admin** (sesuai `.env.example`, silakan ganti untuk produksi):
```
username: admin
password: Admin@12345
```

---

## 4. Autentikasi (JWT)

**POST** `/api/v1/auth/login/`
```json
{
  "username": "admin",
  "password": "Admin@12345"
}
```
Response berisi `access` dan `refresh` token. Sertakan token pada setiap request:
```
Authorization: Bearer <access_token>
```

Endpoint auth lain:
- `POST /api/v1/auth/refresh/` — refresh access token
- `GET  /api/v1/auth/profile/` — profil admin yang sedang login
- `POST /api/v1/auth/change-password/`

---

## 5. Daftar Endpoint Utama

| Modul                 | Method & Path                              | Sumber Data (Read/Write)      |
|------------------------|---------------------------------------------|--------------------------------|
| Kategori Obat          | `GET/POST /api/v1/categories/`             | Read: Redis→Replica, Write: Primary |
|                        | `GET/PUT/PATCH/DELETE /api/v1/categories/{id}/` | idem |
| Supplier                | `GET/POST /api/v1/suppliers/`              | idem |
|                        | `GET/PUT/PATCH/DELETE /api/v1/suppliers/{id}/`  | idem |
| Obat                    | `GET/POST /api/v1/medicines/`              | idem |
|                        | `GET/PUT/PATCH/DELETE /api/v1/medicines/{id}/`  | idem |
| Obat Masuk (dari supplier) | `POST /api/v1/inventory/stock-in/`      | Write: Primary (+ update stok) |
| Obat Keluar (penjualan)    | `POST /api/v1/inventory/stock-out/`     | Write: Primary (+ update stok, validasi stok cukup) |
| Stok Obat               | `GET /api/v1/inventory/stock/`             | Read: Redis→Replica |
| Riwayat Transaksi Stok  | `GET /api/v1/inventory/transactions/`      | Read: Redis→Replica |

Semua endpoint list mendukung `?search=`, `?ordering=`, dan filter sesuai field (misalnya
`?kategori=1`, `?jenis_transaksi=masuk`), serta pagination (`?page=`).

### Contoh: Mencatat Obat Masuk
```json
POST /api/v1/inventory/stock-in/
{
  "obat": 1,
  "supplier": 1,
  "jumlah": 100,
  "harga_satuan": 5000,
  "nomor_referensi": "PO-2026-001",
  "keterangan": "Pembelian rutin bulanan"
}
```

### Contoh: Mencatat Obat Keluar
```json
POST /api/v1/inventory/stock-out/
{
  "obat": 1,
  "jumlah": 10,
  "nomor_referensi": "INV-2026-045",
  "keterangan": "Penjualan resep dokter"
}
```
Jika stok tidak mencukupi, API akan mengembalikan `400 Bad Request` dengan pesan detail
stok yang tersedia.

---

## 6. Cara Membuktikan Konsep Distributed System Bekerja

### a. Load Balancing (Nginx)
Kirim beberapa request berturut-turut ke `GET http://localhost/api/v1/categories/` dan
perhatikan header response `X-Served-By` — nilainya akan bergantian antara `backend1` dan
`backend2`.

### b. Caching (Redis)
- Request pertama ke endpoint list (misal `GET /api/v1/medicines/`) → header
  `X-Cache: MISS` (data diambil dari Replica lalu disimpan ke Redis).
- Request kedua ke endpoint & query yang sama → header `X-Cache: HIT` (data langsung dari
  Redis, tanpa query database).
- Setelah melakukan `POST/PUT/DELETE` pada resource tersebut, cache otomatis
  di-invalidate — request list berikutnya kembali `MISS`.

### c. Streaming Replication (PostgreSQL)
Cek status replikasi langsung dari container primary:
```bash
docker exec -it postgres_primary psql -U pharmacy_admin -d pharmacy_db \
  -c "SELECT client_addr, state, sync_state FROM pg_stat_replication;"
```
Anda akan melihat replica terhubung dengan `state = streaming`.

Atau via pgAdmin (http://localhost:5050), tambahkan 2 server connection: satu ke
`postgres-primary`, satu ke `postgres-replica`, lalu bandingkan datanya — keduanya akan
identik karena replikasi berjalan otomatis.

---

## 7. Dokumentasi API (Swagger / OpenAPI)

Setelah container berjalan, buka:
- **Swagger UI**: http://localhost/api/docs/
- **Redoc**: http://localhost/api/redoc/
- **Raw OpenAPI schema**: http://localhost/api/schema/

Gunakan tombol **Authorize** di Swagger UI dan masukkan `Bearer <access_token>` untuk
mencoba endpoint yang memerlukan autentikasi langsung dari browser.

---

## 8. Teknologi yang Digunakan

| Layer                     | Teknologi                                      |
|-----------------------------|--------------------------------------------------|
| Backend Framework          | Django 5 + Django REST Framework                 |
| Autentikasi                 | JWT (`djangorestframework-simplejwt`)            |
| Database                    | PostgreSQL 16 (Primary + Streaming Replication Replica) |
| Cache                       | Redis 7 (`django-redis`, cache-aside pattern)    |
| Reverse Proxy / Load Balancer | Nginx (`least_conn` upstream, 2 backend instance) |
| Container Orchestration     | Docker Compose                                    |
| API Docs                    | drf-spectacular (OpenAPI 3 / Swagger / Redoc)     |
| DB Admin UI                 | pgAdmin 4                                          |

---

## 9. Catatan Pengembangan Lanjutan (opsional)

- Tambahkan `nginx` SSL termination untuk HTTPS di production.
- Tambahkan PgBouncer sebagai connection pooler di depan Primary/Replica untuk skala lebih besar.
- Tambahkan Sentinel/Redis Cluster jika Redis perlu high-availability.
- Tambahkan health-check & failover otomatis (mis. Patroni) jika PostgreSQL Primary down.
