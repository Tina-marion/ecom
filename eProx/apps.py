from django.apps import AppConfig


class DrobeConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'drobe'
    # def ready(self):
    #     import drobe.signals
