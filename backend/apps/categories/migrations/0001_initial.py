from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="KategoriObat",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nama_kategori", models.CharField(max_length=100, unique=True)),
                ("deskripsi", models.TextField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "verbose_name": "Kategori Obat",
                "verbose_name_plural": "Kategori Obat",
                "db_table": "kategori_obat",
                "ordering": ["nama_kategori"],
            },
        ),
    ]
