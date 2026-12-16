import os
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.conf import settings
from django.utils import timezone
from apps.core.models import RegistroSincronizacaoDrive, StatusSincronizacaoDrive
from apps.core.storage import _executar_sincronizacao_em_thread, calcular_hash_sha256
from apps.pedidos.models import AnexoPedido
from apps.comunicacao.models import AnexoComentario
from apps.contratos.models import ExtratoOficialGerado, ContratoDocumento

class Command(BaseCommand):
    help = "Varre anexos locais e sincroniza cópias pendentes com o Google Drive corporativo."

    def add_arguments(self, parser):
        parser.add_argument(
            "--cliente-id",
            type=int,
            help="Filtra sincronização para um cliente específico",
        )
        parser.add_argument(
            "--forcar",
            action="store_true",
            help="Força re-envio mesmo para arquivos já marcados como sincronizados",
        )
        parser.add_argument(
            "--apenas-erros",
            action="store_true",
            help="Reprocessa apenas arquivos com status ERRO ou PENDENTE",
        )
        parser.add_argument(
            "--stale-minutes",
            type=int,
            default=30,
            help="Recupera registros presos em SINCRONIZANDO há mais de N minutos (padrão: 30)",
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("Iniciando varredura e sincronização com Google Drive..."))

        cliente_id = options.get("cliente_id")
        forcar = options.get("forcar")
        apenas_erros = options.get("apenas_erros")
        stale_minutes = max(0, options.get("stale_minutes", 30))

        # 0. Recupera registros presos em SINCRONIZANDO além do timeout configurado (GAP-M05)
        limite_stale = timezone.now() - timedelta(minutes=stale_minutes)
        stale_qs = RegistroSincronizacaoDrive.objects.filter(
            status=StatusSincronizacaoDrive.SINCRONIZANDO,
            atualizado_em__lte=limite_stale,
        )
        if cliente_id:
            stale_qs = stale_qs.filter(cliente_id=cliente_id)
        recuperados = stale_qs.update(
            status=StatusSincronizacaoDrive.PENDENTE,
            atualizado_em=timezone.now(),
        )
        if recuperados:
            self.stdout.write(
                self.style.WARNING(
                    f"Recuperados {recuperados} registro(s) preso(s) em SINCRONIZANDO há mais de {stale_minutes} min."
                )
            )

        # 1. Encontra e registra AnexoPedido que ainda não possuam registro de sincronização
        pedidos_anexos = AnexoPedido.objects.all().select_related("pedido")
        if cliente_id:
            pedidos_anexos = pedidos_anexos.filter(pedido__cliente_id=cliente_id)

        novos_pedidos = 0
        for anexo in pedidos_anexos:
            if not anexo.arquivo:
                continue
            caminho_rel = str(anexo.arquivo)
            caminho_abs = os.path.join(settings.MEDIA_ROOT, caminho_rel)
            if not os.path.exists(caminho_abs):
                continue

            reg, criado = RegistroSincronizacaoDrive.objects.get_or_create(
                origem_modelo="pedidos.AnexoPedido",
                origem_id=str(anexo.id),
                defaults={
                    "cliente": anexo.pedido.cliente if getattr(anexo.pedido, "cliente", None) else None,
                    "caminho_local": caminho_rel,
                    "nome_arquivo": anexo.nome_original or os.path.basename(caminho_rel),
                    "tamanho_bytes": anexo.tamanho or (os.path.getsize(caminho_abs) if os.path.exists(caminho_abs) else 0),
                    "status": StatusSincronizacaoDrive.PENDENTE,
                }
            )
            if criado:
                novos_pedidos += 1

        # 2. Encontra e registra AnexoComentario
        comentarios_anexos = AnexoComentario.objects.all().select_related("comentario__ciclo__pedido")
        if cliente_id:
            comentarios_anexos = comentarios_anexos.filter(comentario__ciclo__pedido__cliente_id=cliente_id)

        novos_comentarios = 0
        for anexo in comentarios_anexos:
            if not anexo.arquivo:
                continue
            caminho_rel = str(anexo.arquivo)
            caminho_abs = os.path.join(settings.MEDIA_ROOT, caminho_rel)
            if not os.path.exists(caminho_abs):
                continue

            cliente = None
            try:
                cliente = anexo.comentario.ciclo.pedido.cliente
            except Exception:
                pass

            reg, criado = RegistroSincronizacaoDrive.objects.get_or_create(
                origem_modelo="comunicacao.AnexoComentario",
                origem_id=str(anexo.id),
                defaults={
                    "cliente": cliente,
                    "caminho_local": caminho_rel,
                    "nome_arquivo": anexo.nome_original or os.path.basename(caminho_rel),
                    "tamanho_bytes": anexo.tamanho or (os.path.getsize(caminho_abs) if os.path.exists(caminho_abs) else 0),
                    "status": StatusSincronizacaoDrive.PENDENTE,
                }
            )
            if criado:
                novos_comentarios += 1

        # 2b. Encontra e registra ExtratoOficialGerado
        extratos_qs = ExtratoOficialGerado.objects.all().select_related("contrato__cliente")
        if cliente_id:
            extratos_qs = extratos_qs.filter(contrato__cliente_id=cliente_id)

        novos_extratos = 0
        for extrato in extratos_qs:
            if not extrato.arquivo:
                continue
            caminho_rel = str(extrato.arquivo)
            caminho_abs = os.path.join(settings.MEDIA_ROOT, caminho_rel)
            if not os.path.exists(caminho_abs):
                continue

            _, criado = RegistroSincronizacaoDrive.objects.get_or_create(
                origem_modelo="contratos.ExtratoOficialGerado",
                origem_id=str(extrato.id),
                defaults={
                    "cliente": extrato.contrato.cliente if extrato.contrato else None,
                    "caminho_local": caminho_rel,
                    "nome_arquivo": os.path.basename(caminho_rel),
                    "tamanho_bytes": os.path.getsize(caminho_abs),
                    "hash_sha256": extrato.hash_sha256 or calcular_hash_sha256(caminho_abs),
                    "status": StatusSincronizacaoDrive.PENDENTE,
                },
            )
            if criado:
                novos_extratos += 1

        # 2c. Encontra e registra ContratoDocumento
        docs_qs = ContratoDocumento.objects.all().select_related("contrato__cliente")
        if cliente_id:
            docs_qs = docs_qs.filter(contrato__cliente_id=cliente_id)

        novos_documentos = 0
        for doc in docs_qs:
            if not doc.arquivo:
                continue
            caminho_rel = str(doc.arquivo)
            caminho_abs = os.path.join(settings.MEDIA_ROOT, caminho_rel)
            if not os.path.exists(caminho_abs):
                continue

            _, criado = RegistroSincronizacaoDrive.objects.get_or_create(
                origem_modelo="contratos.ContratoDocumento",
                origem_id=str(doc.id),
                defaults={
                    "cliente": doc.contrato.cliente if doc.contrato else None,
                    "caminho_local": caminho_rel,
                    "nome_arquivo": doc.nome_original or os.path.basename(caminho_rel),
                    "tamanho_bytes": doc.tamanho_bytes or os.path.getsize(caminho_abs),
                    "hash_sha256": doc.hash_sha256 or calcular_hash_sha256(caminho_abs),
                    "status": StatusSincronizacaoDrive.PENDENTE,
                },
            )
            if criado:
                novos_documentos += 1

        self.stdout.write(
            f"Anexos mapeados no inventário: {novos_pedidos} de pedidos, {novos_comentarios} de comentários, "
            f"{novos_extratos} extratos oficiais, {novos_documentos} documentos de contrato."
        )

        # 3. Executa a sincronização dos registros selecionados
        qs = RegistroSincronizacaoDrive.objects.all()
        if cliente_id:
            qs = qs.filter(cliente_id=cliente_id)

        if apenas_erros:
            qs = qs.filter(status__in=[StatusSincronizacaoDrive.ERRO, StatusSincronizacaoDrive.PENDENTE])
        elif not forcar:
            qs = qs.exclude(status=StatusSincronizacaoDrive.SINCRONIZADO)

        total = qs.count()
        sucesso = 0
        falhas = 0

        self.stdout.write(f"Processando {total} arquivo(s) para espelhamento no Google Drive...")

        for reg in qs:
            _executar_sincronizacao_em_thread(str(reg.id))
            reg.refresh_from_db()
            if reg.status == StatusSincronizacaoDrive.SINCRONIZADO:
                sucesso += 1
                self.stdout.write(self.style.SUCCESS(f"  [OK] {reg.nome_arquivo} -> Drive ID: {reg.gdrive_file_id}"))
            else:
                falhas += 1
                self.stdout.write(self.style.WARNING(f"  [FALHA] {reg.nome_arquivo}: {reg.ultimo_erro}"))

        self.stdout.write(self.style.SUCCESS(
            f"Varredura concluída! Sucesso: {sucesso} | Falhas/Pendências: {falhas} | Total: {total}"
        ))
