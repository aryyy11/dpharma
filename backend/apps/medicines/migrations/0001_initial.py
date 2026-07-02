import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("categories", "0001_initial"),
        ("suppliers", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Obat",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("kode_obat", models.CharField(max_length=30, unique=True)),
                ("nama_obat", models.CharField(max_length=150)),
                (
                    "satuan",
                    models.CharField(
                        choices=[
                            ("tablet", "Tablet"),
                            ("kapsul", "Kapsul"),
                            ("botol", "Botol"),
                            ("strip", "Strip"),
                            ("box", "Box"),
                            ("ampul", "Ampul"),
                            ("tube", "Tube"),
                        ],
                        default="tablet",
                        max_length=20,
                    ),
                ),
                ("harga_beli", models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ("harga_jual", models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ("deskripsi", models.TextField(blank=True, null=True)),
                ("tanggal_kadaluarsa", models.DateField(blank=True, null=True)),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "kategori",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="obat_list",
                        to="categories.kategoriobat",
                    ),
                ),
                (
                    "supplier_utama",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="obat_list",
                        to="suppliers.supplier",
                    ),
                ),
            ],
            options={
                "verbose_name": "Obat",
                "verbose_name_plural": "Obat",
                "db_table": "obat",
                "ordering": ["nama_obat"],
            },
        ),
    ]
