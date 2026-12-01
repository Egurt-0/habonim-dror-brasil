"""Revisão do cliente (dez/2026) da página Início e do rodapé."""

import pytest
from django.urls import reverse

from apps.core.models import BlocoTexto
from apps.core.movimento import anos_de_movimento
from apps.glossario.models import Termo


@pytest.fixture
def home(client):
    def abrir():
        return client.get(reverse("core:home")).content.decode()

    return abrir


@pytest.mark.django_db
class TestInicio:
    def test_textos_novos(self, home):
        html = home()
        assert "Movimento juvenil judaico que, desde 1945, forma crianças e jovens" in html
        assert "Nosso diferencial" in html
        assert "Por que o Habonim Dror importa" not in html
        assert "Inclusão judaica" in html

    def test_idade_do_movimento_nos_numeros_e_calculada(self, home):
        assert f'<span class="numero__valor">{anos_de_movimento()}</span>' in home()

    def test_numeros(self, home):
        html = home()
        assert "em todo o Brasil</span>" in html  # "chaverim" vira link do glossário
        assert "atividades de sábado, toda semana" not in html
        assert "países na rede internacional" not in html


@pytest.mark.django_db
class TestRodape:
    def test_credito(self, home):
        assert "Site desenvolvido e doado por Dudu e Roby." in home()

    def test_instagram_nacional_ja_vem_preenchido(self, home):
        assert 'href="https://www.instagram.com/habonim_dror_brasil/"' in home()

    def test_instagram_nacional_some_se_apagado(self, home):
        BlocoTexto.objects.filter(chave="instagram_nacional").update(titulo="")
        assert "Instagram @" not in home()

    def test_instagram_nacional_aparece_quando_preenchido(self, home):
        BlocoTexto.objects.filter(chave="instagram_nacional").update(titulo="@exemplo_hd")
        html = home()
        assert 'href="https://www.instagram.com/exemplo_hd/"' in html
        assert "Instagram @exemplo_hd" in html

    def test_entrar_fica_no_rodape_e_nao_no_topo(self, home):
        html = home()
        topo, rodape = html.split('<footer class="rodape">')
        assert reverse("contas:entrar") not in topo
        assert reverse("contas:entrar") in rodape


@pytest.mark.django_db
def test_takanon_no_glossario():
    assert Termo.objects.filter(slug="takanon").exists()
