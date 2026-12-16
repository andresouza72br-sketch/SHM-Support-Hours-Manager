from django.db import migrations, models


def sanitizar_documentos_vazios(apps, schema_editor):
    Cliente = apps.get_model("clientes", "Cliente")
    for cliente in Cliente.objects.all().only("id", "cnpj", "cpf"):
        update_fields = []
        if cliente.cnpj is not None and not str(cliente.cnpj).strip():
            cliente.cnpj = None
            update_fields.append("cnpj")
        if cliente.cpf is not None and not str(cliente.cpf).strip():
            cliente.cpf = None
            update_fields.append("cpf")
        if update_fields:
            cliente.save(update_fields=update_fields)


class Migration(migrations.Migration):
    dependencies = [
        ("clientes", "0006_cliente_email_google_drive_cliente_gdrive_folder_id_and_more"),
    ]

    operations = [
        migrations.RunPython(sanitizar_documentos_vazios, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name="cliente",
            constraint=models.UniqueConstraint(
                condition=models.Q(("cnpj__isnull", False), models.Q(("cnpj", ""), _negated=True)),
                fields=("cnpj",),
                name="uniq_shm_cliente_cnpj_nao_vazio",
            ),
        ),
        migrations.AddConstraint(
            model_name="cliente",
            constraint=models.UniqueConstraint(
                condition=models.Q(("cpf__isnull", False), models.Q(("cpf", ""), _negated=True)),
                fields=("cpf",),
                name="uniq_shm_cliente_cpf_nao_vazio",
            ),
        ),
    ]
