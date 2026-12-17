import uuid
from decimal import Decimal, InvalidOperation
from datetime import timedelta
from django.core.exceptions import ValidationError
from django.utils import timezone
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.ciclos.models import Ciclo, CicloMagicLink, TipoAcaoMagicLink, StatusCiclo
from apps.ciclos.serializers import CicloSerializer
from apps.ciclos.services import CicloService, CicloMagicLinkService
from apps.core.permissions import IsEmpresaUser, IsClienteGerente
from apps.core.utils import get_client_ip, get_client_user_agent

class CicloViewSet(viewsets.ModelViewSet):
    queryset = Ciclo.objects.select_related("pedido", "operador").prefetch_related("tarefas", "anexos_pedido").all()
    serializer_class = CicloSerializer

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsEmpresaUser()]
        return super().get_permissions()

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.is_empresa or user.is_staff or user.is_superuser:
            return qs
        if user.cliente_id:
            return qs.filter(pedido__cliente_id=user.cliente_id)
        return qs.none()

    def perform_create(self, serializer):
        operador = serializer.validated_data.get("operador") or self.request.user
        ciclo = serializer.save(operador=operador)
        from apps.pedidos.services import PedidoService
        PedidoService.sincronizar_status_pedido(ciclo.pedido)

    def perform_destroy(self, instance):
        if instance.status == StatusCiclo.ACEITO:
            raise DRFValidationError(
                {"detail": "Não é possível excluir um ciclo que já foi aceito e debitado no saldo."}
            )
        pedido = instance.pedido
        ciclo_id = instance.id
        status_anterior = instance.status
        ip = get_client_ip(self.request)
        ua = get_client_user_agent(self.request)
        usuario = self.request.user if getattr(self.request.user, "is_authenticated", False) else None

        instance.delete()

        if pedido and pedido.contrato:
            try:
                from apps.contratos.forensic_service import ForensicAuditService
                from apps.contratos.models import NivelRelevanciaAudit
                ForensicAuditService.registrar_evento(
                    tipo_evento="CICLO_EXCLUIDO",
                    descricao=f"Ciclo #{ciclo_id} (status '{status_anterior}') excluído do Pedido {pedido.protocolo}.",
                    nivel_relevancia=NivelRelevanciaAudit.N2,
                    contrato=pedido.contrato,
                    usuario=usuario,
                    dados_payload={
                        "ciclo_id": ciclo_id,
                        "status_anterior": status_anterior,
                        "pedido_id": pedido.id,
                        "protocolo": pedido.protocolo,
                    },
                    ip_origem=ip,
                    user_agent=ua,
                )
            except Exception:
                pass

        from apps.pedidos.services import PedidoService
        PedidoService.sincronizar_status_pedido(pedido)

    @action(detail=True, methods=["post"], permission_classes=[IsEmpresaUser])
    def referenciar_anexo(self, request, pk=None):
        """Associa um anexo do pedido a este ciclo (suporta multi-referência)."""
        ciclo = self.get_object()
        anexo_id = request.data.get("anexo_id")
        if not anexo_id:
            return Response({"detail": "anexo_id é obrigatório."}, status=status.HTTP_400_BAD_REQUEST)
        from apps.pedidos.models import AnexoPedido
        try:
            anexo = AnexoPedido.objects.get(id=anexo_id)
        except AnexoPedido.DoesNotExist:
            return Response({"detail": "Anexo não encontrado."}, status=status.HTTP_404_NOT_FOUND)

        if anexo.pedido_id != ciclo.pedido_id:
            return Response(
                {"detail": "O anexo informado não pertence ao pedido vinculado a este ciclo."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        ciclo.anexos_pedido.add(anexo)
        return Response({
            "detail": "Anexo referenciado ao ciclo com sucesso.",
            "ciclo_id": ciclo.id,
            "anexo_id": anexo.id,
            "total_referenciados": ciclo.anexos_pedido.count(),
        }, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], permission_classes=[IsEmpresaUser])
    def desvincular_anexo(self, request, pk=None):
        """Remove a referência do anexo para este ciclo específico."""
        ciclo = self.get_object()
        anexo_id = request.data.get("anexo_id")
        if not anexo_id:
            return Response({"detail": "anexo_id é obrigatório."}, status=status.HTTP_400_BAD_REQUEST)
        from apps.pedidos.models import AnexoPedido
        try:
            anexo = AnexoPedido.objects.get(id=anexo_id)
        except AnexoPedido.DoesNotExist:
            return Response({"detail": "Anexo não encontrado."}, status=status.HTTP_404_NOT_FOUND)

        ciclo.anexos_pedido.remove(anexo)
        return Response({
            "detail": "Referência do anexo desvinculada do ciclo com sucesso.",
            "ciclo_id": ciclo.id,
            "anexo_id": anexo.id,
        }, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], permission_classes=[IsEmpresaUser])
    def apresentar_orcamento(self, request, pk=None):
        ciclo = self.get_object()
        try:
            horas = Decimal(str(request.data.get("horas_estimadas", 0)))
        except (InvalidOperation, ValueError, TypeError):
            return Response(
                {"detail": "Valor de horas_estimadas inválido."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            ciclo = CicloService.apresentar_orcamento(ciclo, horas, usuario=request.user)
            return Response(self.get_serializer(ciclo).data)
        except ValidationError as e:
            return Response({"detail": str(e.message if hasattr(e, "message") else e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["post"], permission_classes=[IsClienteGerente])
    def aprovar(self, request, pk=None):
        ciclo = self.get_object()
        ip = get_client_ip(request)
        ua = get_client_user_agent(request)
        try:
            ciclo = CicloService.aprovar_orcamento(ciclo, request.user, ip_origem=ip, user_agent=ua, metodo="APP")
            return Response(self.get_serializer(ciclo).data)
        except ValidationError as e:
            return Response({"detail": str(e.message if hasattr(e, "message") else e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["post"], permission_classes=[IsClienteGerente])
    def rejeitar(self, request, pk=None):
        ciclo = self.get_object()
        justificativa = request.data.get("justificativa", "")
        ip = get_client_ip(request)
        ua = get_client_user_agent(request)
        try:
            ciclo = CicloService.rejeitar_orcamento(ciclo, justificativa, usuario=request.user, ip_origem=ip, user_agent=ua)
            return Response(self.get_serializer(ciclo).data)
        except ValidationError as e:
            return Response({"detail": str(e.message if hasattr(e, "message") else e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["post"], permission_classes=[IsEmpresaUser])
    def iniciar_execucao(self, request, pk=None):
        ciclo = self.get_object()
        try:
            ciclo = CicloService.iniciar_execucao(ciclo, usuario=request.user)
            return Response(self.get_serializer(ciclo).data)
        except ValidationError as e:
            return Response({"detail": str(e.message if hasattr(e, "message") else e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["post"], permission_classes=[IsEmpresaUser])
    def solicitar_aceite(self, request, pk=None):
        ciclo = self.get_object()
        justificativa_excedente = request.data.get("justificativa_excedente", "")
        ip = get_client_ip(request)
        ua = get_client_user_agent(request)
        try:
            ciclo = CicloService.solicitar_aceite(
                ciclo,
                usuario=request.user,
                ip_origem=ip,
                user_agent=ua,
                justificativa_excedente=justificativa_excedente,
            )
            return Response(self.get_serializer(ciclo).data)
        except ValidationError as e:
            return Response({"detail": str(e.message if hasattr(e, "message") else e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["post"], permission_classes=[IsEmpresaUser])
    def cancelar(self, request, pk=None):
        ciclo = self.get_object()
        justificativa = request.data.get("justificativa", "")
        ip = get_client_ip(request)
        ua = get_client_user_agent(request)
        try:
            ciclo = CicloService.cancelar_ciclo(
                ciclo,
                justificativa=justificativa,
                usuario=request.user,
                ip_origem=ip,
                user_agent=ua,
            )
            return Response(self.get_serializer(ciclo).data)
        except ValidationError as e:
            return Response({"detail": str(e.message if hasattr(e, "message") else e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["post"], permission_classes=[IsEmpresaUser])
    def reenviar_magic_link(self, request, pk=None):
        ciclo = self.get_object()
        try:
            ciclo, magic_link = CicloService.reenviar_magic_link(ciclo, usuario=request.user)
            return Response({
                "detail": f"Magic link de {ciclo.get_status_display().lower()} reenviado com sucesso por e-mail.",
                "magic_link_token": str(magic_link.token),
                "expira_em": magic_link.expira_em.isoformat(),
                "ciclo": self.get_serializer(ciclo).data,
            }, status=status.HTTP_200_OK)
        except ValidationError as e:
            return Response({"detail": str(e.message if hasattr(e, "message") else e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["post"], permission_classes=[IsClienteGerente])
    def aceitar(self, request, pk=None):
        ciclo = self.get_object()
        justificativa_excedente = request.data.get("justificativa_excedente", "")
        ip = get_client_ip(request)
        ua = get_client_user_agent(request)
        try:
            ciclo = CicloService.aceitar_ciclo(
                ciclo,
                request.user,
                ip_origem=ip,
                user_agent=ua,
                metodo="APP",
                justificativa_excedente=justificativa_excedente,
            )
            return Response(self.get_serializer(ciclo).data)
        except ValidationError as e:
            return Response({"detail": str(e.message if hasattr(e, "message") else e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["post"], permission_classes=[IsClienteGerente])
    def recusar(self, request, pk=None):
        ciclo = self.get_object()
        justificativa = request.data.get("justificativa", "")
        ip = get_client_ip(request)
        ua = get_client_user_agent(request)
        try:
            ciclo = CicloService.recusar_aceite(ciclo, justificativa, usuario=request.user, ip_origem=ip, user_agent=ua)
            return Response(self.get_serializer(ciclo).data)
        except ValidationError as e:
            return Response({"detail": str(e.message if hasattr(e, "message") else e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["post"], permission_classes=[IsClienteGerente])
    def avaliar(self, request, pk=None):
        """Cria ou atualiza a avaliação de satisfação do ciclo aceito (1–5 ⭐)."""
        from apps.ciclos.serializers import AvaliacaoCicloSerializer
        ciclo = self.get_object()
        ip = get_client_ip(request)
        ua = get_client_user_agent(request)
        res = CicloService.registrar_avaliacao(
            ciclo=ciclo,
            nota=request.data.get("nota"),
            comentario=request.data.get("comentario", ""),
            usuario=request.user,
            ip_origem=ip,
            user_agent=ua,
            via_magic_link=False,
        )
        if not res["sucesso"]:
            return Response({"detail": res["mensagem"]}, status=status.HTTP_400_BAD_REQUEST)
        return Response(AvaliacaoCicloSerializer(res["avaliacao"]).data, status=status.HTTP_200_OK)


from apps.core.throttling import MagicLinkRateThrottle


class MagicLinkCicloView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]
    throttle_classes = [MagicLinkRateThrottle]

    def get(self, request, token):
        magic_link = CicloMagicLinkService.resolver_magic_link(token)
        if not magic_link:
            return Response({"detail": "Token inválido ou não encontrado."}, status=status.HTTP_404_NOT_FOUND)

        dados = CicloMagicLinkService.obter_dados_visualizacao(magic_link)
        serializer = CicloSerializer(dados["ciclo"])
        payload = {**dados, "ciclo": serializer.data}
        return Response(payload)

    def post(self, request, token):
        magic_link = CicloMagicLinkService.resolver_magic_link(token)
        if not magic_link:
            return Response({"detail": "Token inválido."}, status=status.HTTP_404_NOT_FOUND)

        acao = request.data.get("acao")
        user = request.user if (hasattr(request.user, "is_authenticated") and request.user.is_authenticated) else None
        ip_origem = get_client_ip(request)
        user_agent = get_client_user_agent(request)

        res = CicloMagicLinkService.processar_acao(
            magic_link=magic_link,
            acao=acao,
            dados=request.data,
            usuario=user,
            ip_origem=ip_origem,
            user_agent=user_agent,
        )
        if not res["sucesso"]:
            return Response({"detail": res["mensagem"]}, status=res["status_code"])

        return Response(res["payload"], status=res["status_code"])