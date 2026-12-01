from django.urls import path
from django.views.generic import RedirectView

from . import views

app_name = "movimento"


def _mudou_para(destino):
    """Endereço antigo (já compartilhado no Instagram e no Google): redireciona de vez (301)."""
    return RedirectView.as_view(url=destino, permanent=True)


urlpatterns = [
    path("quem-somos/", views.quem_somos, name="quem_somos"),
    path("processo-educativo/", views.processo_educativo, name="processo_educativo"),
    path("atividades/", views.atividades, name="atividades"),
    path("kehila-hd/", views.kehila_hd, name="kehila"),
    path("participe/", views.participe, name="participe"),
    # Esqueleto antigo (até dez/2026).
    path("bases/", _mudou_para("/quem-somos/")),
    path("shichavot-tzeirot/", _mudou_para("/processo-educativo/#shichavot-tzeirot")),
    path("shichavot-bogrot/", _mudou_para("/processo-educativo/#shichavot-bogrot")),
]
