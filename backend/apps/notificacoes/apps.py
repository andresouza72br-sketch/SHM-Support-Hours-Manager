from django.apps import AppConfig


class NotificacoesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.notificacoes"

    def ready(self):
        # Rotinas periódicas (verificar_expiracao_contratos, lembretes, extratos e sync Drive)
        # executam exclusivamente no serviço dedicado `scheduler` (docker-compose.prod.yml),
        # evitando threads daemon duplicadas entre workers Gunicorn (GAP-M04).
        return
