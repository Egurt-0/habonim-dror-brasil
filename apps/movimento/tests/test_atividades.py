"""Revisão do cliente (dez/2026), item 5: página Atividades."""

import pytest
from django.urls import reverse

from apps.core.models import BlocoTexto


@pytest.fixture
def pagina(client):
    def abrir():
        return client.get(reverse("movimento:atividades")).content.decode()

    return abrir


def _secao(html, inicio, fim):
    return html[html.index(f'id="{inicio}"') : html.index(fim)]


@pytest.mark.django_db
def test_sabados_texto_novo(pagina):
    html = pagina()
    assert "<h2>Sábados de atividades</h2>" in html
    assert "Aos sábados, os" in html
    assert "participam das atividades do Dror em todo o Brasil." in html
    assert "semanalmente" not in html


@pytest.mark.django_db
def test_machanot_locais_texto_novo_e_como_participar(pagina):
    html = _secao(pagina(), "machanot-locais", 'id="machanot-centrais"')
    assert "sai da rotina dos sábados para viver intensamente o Dror" in html
    assert "Como participar?" in html
    assert f'href="{reverse("snifim:saber_mais")}"' in html


@pytest.mark.django_db
def test_machanot_centrais_texto_novo_e_instagram(pagina):
    html = _secao(pagina(), "machanot-centrais", 'id="shnat"')
    assert "acontecem em janeiro e julho" in html
    assert "vínculos que não terminam quando a" in html
    assert 'href="https://www.instagram.com/habonim_dror_brasil/"' in html
    assert 'target="_blank"' in html


@pytest.mark.django_db
def test_sem_instagram_nacional_o_quadro_fica_sem_botao(pagina):
    BlocoTexto.objects.filter(chave="instagram_nacional").update(titulo="")
    html = _secao(pagina(), "machanot-centrais", 'id="shnat"')
    assert "Acompanhe o Instagram" in html
    assert "instagram.com" not in html


@pytest.mark.django_db
def test_como_participar_vazio_some(pagina):
    BlocoTexto.objects.filter(chave__endswith="_participar").update(texto="")
    assert "Como participar?" not in pagina()


@pytest.mark.django_db
def test_shnat_continua_igual(pagina):
    assert "Nos últimos 10 anos, a média anual de participantes" in pagina()
