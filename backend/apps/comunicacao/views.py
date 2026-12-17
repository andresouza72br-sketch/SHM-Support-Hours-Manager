from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from apps.comunicacao.models import Comentario
from apps.comunicacao.serializers import ComentarioSerializer
from apps.comunicacao.services import ComentarioService
from apps.core.permissions import IsEmpresaUser, is_empresa_admin


class IsAuthorOrReadOnly(permissions.BasePermission):
    """
    Permissão que permite a qualquer usuário autenticado visualizar comentários,
    mas apenas o autor original ou um EMPRESA_ADMIN (moderação) pode editar ou excluir.
    """

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if is_empresa_admin(request.user):
            return True
        return obj.autor_id == request.user.id


class ComentarioViewSet(viewsets.ModelViewSet):
    serializer_class = ComentarioSerializer
    permission_classes = [permissions.IsAuthenticated, IsAuthorOrReadOnly]

    def get_queryset(self):
        user = self.request.user
        qs = Comentario.objects.select_related(
            "autor", "ciclo", "tarefa", "parent"
        ).prefetch_related(
            "anexos",
            "reacoes",
            "respostas__autor",
            "respostas__reacoes",
            "respostas__anexos",
        )
        ciclo_id = self.request.query_params.get("ciclo")
        if ciclo_id:
            qs = qs.filter(ciclo_id=ciclo_id)
        tarefa_id = self.request.query_params.get("tarefa")
        if tarefa_id:
            qs = qs.filter(tarefa_id=tarefa_id)
        # Por padrão, retorna apenas comentários raiz (sem parent) na listagem.
        # Respostas vêm nested dentro do parent.
        if self.action == "list" and not self.request.query_params.get("include_replies"):
            qs = qs.filter(parent__isnull=True)
        if not (user.is_empresa or user.is_staff or user.is_superuser):
            if user.cliente_id:
                qs = qs.filter(ciclo__pedido__cliente_id=user.cliente_id)
            else:
                return qs.none()
        return qs.order_by("criado_em")

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx["request"] = self.request
        return ctx

    def perform_create(self, serializer):
        from django.core.exceptions import ValidationError as DjangoValidationError
        from rest_framework.exceptions import ValidationError as DRFValidationError

        user = self.request.user
        ciclo = serializer.validated_data.get("ciclo")
        if ciclo is not None and not (user.is_empresa or user.is_staff or user.is_superuser):
            if not user.cliente_id or ciclo.pedido.cliente_id != user.cliente_id:
                raise PermissionDenied("Você não tem permissão para comentar em um ciclo de outro cliente.")

        arquivos = self.request.FILES.getlist("arquivos")
        if not arquivos:
            arquivos = self.request.FILES.getlist("anexos")
        try:
            ComentarioService.criar_comentario(serializer, self.request.user, arquivos=arquivos)
        except DjangoValidationError as e:
            msg = e.messages[0] if hasattr(e, "messages") and e.messages else str(e)
            raise DRFValidationError({"detail": msg})

    @action(detail=True, methods=["delete", "post"], permission_classes=[permissions.IsAuthenticated, IsAuthorOrReadOnly])
    def remover_anexo(self, request, pk=None):
        comentario = self.get_object()
        anexo_id = request.data.get("anexo_id") or request.query_params.get("anexo_id")
        if not anexo_id:
            return Response({"detail": "anexo_id é obrigatório."}, status=status.HTTP_400_BAD_REQUEST)
        from apps.comunicacao.models import AnexoComentario
        try:
            anexo = AnexoComentario.objects.get(id=anexo_id, comentario=comentario)
        except AnexoComentario.DoesNotExist:
            return Response({"detail": "Anexo não encontrado neste comentário."}, status=status.HTTP_404_NOT_FOUND)

        anexo.delete()
        return Response({
            "detail": "Anexo removido do comentário e excluído do storage com sucesso.",
            "comentario_id": str(comentario.id),
            "anexo_id": str(anexo_id),
        }, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def reagir(self, request, pk=None):
        """Toggle like em um comentário. Cria se não existe, deleta se já existe (idempotente)."""
        comentario = self.get_object()
        tipo = request.data.get("tipo", "like")
        acao, tipo, total_reacoes, user_reacted = ComentarioService.toggle_reacao(
            comentario=comentario,
            autor=request.user,
            tipo=tipo,
        )
        return Response({
            "acao": acao,
            "tipo": tipo,
            "reacoes_count": total_reacoes,
            "user_reacted": user_reacted,
        })

    @action(detail=True, methods=["post"], permission_classes=[IsEmpresaUser])
    def converter_em_tarefa(self, request, pk=None):
        comentario = self.get_object()
        if not comentario.ciclo:
            return Response({"detail": "Comentário deve estar vinculado a um ciclo."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            tarefa = ComentarioService.converter_em_tarefa(
                comentario=comentario,
                operador=request.user,
                descricao=request.data.get("descricao"),
                horas_estimadas=request.data.get("horas_estimadas", "1.00"),
            )
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response({"detail": "Comentário convertido em tarefa com sucesso.", "tarefa_id": tarefa.id})