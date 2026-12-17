"""
Throttling dedicado para endpoints públicos sensíveis (Magic Links — GAP-X01).
"""
from rest_framework.throttling import AnonRateThrottle
from apps.core.utils import get_client_ip


class MagicLinkRateThrottle(AnonRateThrottle):
    """
    Limita requisições por IP nos endpoints públicos de Magic Link (login,
    aprovação/aceite de ciclo, aceite de contrato, confirmação/recusa de e-mail
    e aprovação de pré-cadastro de cliente), respeitando a política confiável
    de proxy definida em get_client_ip().
    """

    scope = "magic_link"

    def get_ident(self, request):
        ip = get_client_ip(request)
        if ip:
            return ip
        return super().get_ident(request)
