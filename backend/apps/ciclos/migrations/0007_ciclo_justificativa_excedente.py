from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("ciclos", "0006_ciclo_anexos_pedido"),
    ]

    operations = [
        migrations.AddField(
            model_name="ciclo",
            name="justificativa_excedente",
            field=models.TextField(blank=True, default="", verbose_name="justificativa de horas excedentes"),
        ),
    ]
