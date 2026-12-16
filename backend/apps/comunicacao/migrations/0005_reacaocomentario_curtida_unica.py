from django.db import migrations, models


def deduplicar_e_normalizar_reacoes(apps, schema_editor):
    ReacaoComentario = apps.get_model("comunicacao", "ReacaoComentario")
    vistos = set()
    ids_para_remover = []
    for reacao in ReacaoComentario.objects.all().order_by("id").only("id", "comentario_id", "autor_id"):
        chave = (reacao.comentario_id, reacao.autor_id)
        if chave in vistos:
            ids_para_remover.append(reacao.id)
        else:
            vistos.add(chave)
    if ids_para_remover:
        ReacaoComentario.objects.filter(id__in=ids_para_remover).delete()
    ReacaoComentario.objects.exclude(tipo="like").update(tipo="like")


class Migration(migrations.Migration):
    dependencies = [
        ("comunicacao", "0004_alter_reacaocomentario_options_and_more"),
    ]

    operations = [
        migrations.RunPython(deduplicar_e_normalizar_reacoes, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="reacaocomentario",
            name="tipo",
            field=models.CharField(
                default="like",
                help_text="Identificador textual canônico da reação (padrão: like).",
                max_length=20,
                verbose_name="tipo de reação",
            ),
        ),
        migrations.AlterUniqueTogether(
            name="reacaocomentario",
            unique_together={("comentario", "autor")},
        ),
    ]
