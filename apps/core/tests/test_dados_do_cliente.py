"""Dados enviados pelo cliente (dez/2026): e-mails, CNPJ, encarregado (DPO) e Emshechiut."""

import pytest
from django.urls import reverse


def _cartao(html, ancora):
    inicio = html.index(f'id="{ancora}"')
    return html[inicio : html.index("</li>", inicio)]


@pytest.mark.django_db
class TestParticipe:
    @pytest.fixture
    def html(self, client):
        return client.get(reverse("movimento:participe")).content.decode()

    @pytest.mark.parametrize("ancora", ["vinho", "contribuir"])
    def test_botoes_do_guizbar(self, html, ancora):
        cartao = _cartao(html, ancora)
        assert 'href="mailto:guizbarhdbr@gmail.com?subject=' in cartao
        assert "guizbarhdbr@gmail.com</span>" in cartao

    def test_casa_de_cultura_e_link_para_o_site(self, html):
        cartao = _cartao(html, "casas-de-cultura")
        assert 'href="https://www.dror-br-il.org/casa-de-cultura-nacional/"' in cartao
        assert "Conheça a Casa de Cultura Nacional" in cartao
        assert "mailto:" not in cartao


@pytest.mark.django_db
class TestPrivacidade:
    @pytest.fixture
    def html(self, client):
        return client.get(reverse("core:privacidade")).content.decode()

    def test_cnpj_do_controlador(self, html):
        assert "controlador) é o Habonim Dror Brasil, CNPJ 67.084.654/0001-11." in html

    def test_contato_do_encarregado(self, html):
        assert 'href="mailto:presidencia@cchd.org.br"' in html
        assert "será publicado em breve" not in html


@pytest.mark.django_db
def test_emshechiut_nos_temas_das_tzeirot(client):
    html = client.get(reverse("movimento:processo_educativo")).content.decode()
    assert "O Emshechiut oferece temas" in html


def test_botao_nao_quebra_linha_no_hifen():
    from apps.core.templatetags.layout import hifen_sem_quebra

    assert hifen_sem_quebra("por e-mail") == "por e‑mail"
    assert hifen_sem_quebra(None) == ""
