import logging
from decimal import Decimal, InvalidOperation
from django.db import transaction
from apps.ciclos.models import StatusCiclo
from apps.comunicacao.models import Comentario, ReacaoComentario
from apps.tarefas.models import Tarefa, StatusTarefa

logger = logging.getLogger(__name__)


class ComentarioService:
    """Camada de serviço isolada para operações de comunicação e comentários."""

    @staticmethod
    @transaction.atomic
    def criar_comentario(serializer, autor, arquivos=None):
        """Salva o comentário associando o autor, anexa até 3 arquivos com validação de 25 MB e despacha notificações."""
        if arquivos:
            from django.core.exceptions import ValidationError
            from apps.core.validators import validar_arquivo_anexo
            if len(arquivos) > 3:
                raise ValidationError("Limite máximo de 3 arquivos por comentário/resposta excedido.")
            for arq in arquivos:
                validar_arquivo_anexo(arq)

        comentario = serializer.save(autor=autor)

        if arquivos:
            from apps.comunicacao.models import AnexoComentario
            for arq in arquivos:
                AnexoComentario.objects.create(
                    comentario=comentario,
                    arquivo=arq,
                    nome_original=getattr(arq, "name", "anexo"),
                    tamanho=getattr(arq, "size", 0),
                )

        try:
            from apps.notificacoes.services import NotificacaoService
            NotificacaoService.notificar_novo_comentario(comentario)
        except Exception:
            logger.warning(
                "Falha ao despachar notificação para comentário %s",
                comentario.id,
                exc_info=True,
            )
        return comentario

    @staticmethod
    def toggle_reacao(comentario, autor, tipo="like"):
        """Toggle idempotente de curtida única por (comentario, autor) com tipo canônico 'like'."""
        tipo_canonico = "like"
        reacao, created = ReacaoComentario.objects.get_or_create(
            comentario=comentario,
            autor=autor,
            defaults={"tipo": tipo_canonico},
        )
        if not created:
            reacao.delete()
            acao = "removida"
            user_reacted = False
        else:
            acao = "adicionada"
            user_reacted = True

        total_reacoes = comentario.reacoes.count()
        return acao, tipo_canonico, total_reacoes, user_reacted

    @staticmethod
    def converter_em_tarefa(comentario, operador, descricao=None, horas_estimadas=None):
        """Converte um comentário vinculado a um ciclo em Tarefa técnica de forma atômica."""
        if not comentario.ciclo:
            raise ValueError("Comentário deve estar vinculado a um ciclo.")

        if comentario.tarefa_convertida_id:
            raise ValueError("Este comentário já foi convertido em tarefa.")

        if comentario.ciclo.status in (StatusCiclo.ACEITO, StatusCiclo.CANCELADO):
            raise ValueError("Não é permitido criar, editar ou remover tarefas em um ciclo aceito ou cancelado.")

        if horas_estimadas is None or horas_estimadas == "":
            horas = Decimal("1.00")
        elif isinstance(horas_estimadas, Decimal):
            horas = horas_estimadas
        else:
            try:
                horas = Decimal(str(horas_estimadas))
            except (InvalidOperation, ValueError, TypeError):
                raise ValueError("Valor inválido para horas estimadas.")

        if horas < Decimal("0.00"):
            raise ValueError("Valor inválido para horas estimadas.")

        desc = descricao or comentario.texto

        with transaction.atomic():
            tarefa = Tarefa.objects.create(
                ciclo=comentario.ciclo,
                descricao=desc,
                horas_estimadas=horas,
                status=StatusTarefa.PREVISTA,
                operador=operador,
            )
            comentario.tarefa_convertida = tarefa
            comentario.save(update_fields=["tarefa_convertida", "atualizado_em"])

        return tarefa
