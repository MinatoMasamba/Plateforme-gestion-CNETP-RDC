from django.apps import AppConfig


class EmailAgentConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.email_agent'
    verbose_name = "Agent e-mail CNE-ITP"

    def ready(self):
        # Enregistre les outils de consultation scopés « email » dans le registre
        # partagé de l'assistant IA (réutilisation, pas duplication).
        from . import tools  # noqa: F401
