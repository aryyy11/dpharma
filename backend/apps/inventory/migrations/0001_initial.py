import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("medicines", "0001_initial"),
        ("suppliers", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="StokObat",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("jumlah_stok", models.PositiveIntegerField(default=0)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "obat",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="stok",
                        to="medicines.obat",
                    ),
                ),
            ],
            options={
                "verbose_name": "Stok Obat",
                "verbose_name_plural": "Stok Obat",
                "db_table": "stok_obat",
            },
        ),
        migrations.CreateModel(
            name="TransaksiStok",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                (
                    "jenis_transaksi",
                    models.CharField(
                        choices=[
                            ("masuk", "Obat Masuk (dari Supplier)"),
                            ("keluar", "Obat Keluar (Penjualan)"),
                        ],
                        max_length=10,
                    ),
                ),
                ("jumlah", models.PositiveIntegerField()),
                ("harga_satuan", models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True)),
                ("nomor_referensi", models.CharField(blank=True, max_length=50, null=True)),
                ("keterangan", models.TextField(blank=True, null=True)),
                ("stok_sebelum", models.PositiveIntegerField()),
                ("stok_sesudah", models.PositiveIntegerField()),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "obat",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="transaksi",
                        to="medicines.obat",
                    ),
                ),
                (
                    "supplier",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="transaksi",
                        to="suppliers.supplier",
                    ),
                ),
                (
                    "dicatat_oleh",
                    models.ForeignKey(
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="transaksi_stok",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "verbose_name": "Transaksi Stok",
                "verbose_name_plural": "Riwayat Transaksi Stok",
                "db_table": "transaksi_stok",
                "ordering": ["-created_at"],
            },
        ),
    ]
