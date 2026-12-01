"""Revisão do cliente (dez/2026), item 3: página Quem somos."""

import pytest
from django.urls import reverse

from apps.core.models import BlocoTexto
from apps.movimento.models import Numero


@pytest.fixture
def pagina(client):
    def abrir():
        return client.get(reverse("movimento:quem_somos")).content.decode()

    return abrir


def _rotulos(html):
    return [trecho.split("</span>")[0] for trecho in html.split('class="numero__valor">')[1:]]


@pytest.mark.django_db
class TestOHabonimDror:
    def test_texto_novo(self, pagina):
        html = pagina()
        assert "<h2>O Habonim Dror</h2>" in html
        assert "sustenta o movimento há mais de oito décadas em nosso país" in html
        assert "simples de enunciar" not in html

    def test_dror_no_brasil_tem_os_5_numeros_do_cliente(self, pagina):
        assert _rotulos(pagina()) == ["10", "400", "200", "60", "25"]

    def test_numeros_com_o_texto_do_cliente(self, pagina):
        html = pagina()
        # Termos do glossário viram link, então o rótulo é conferido pelo fim do trecho.
        assert "</a> ativos</span>" in html
        assert "de Manaus a Porto Alegre" not in html
        assert html.count('<span class="numero__prefixo">Média de</span>') == 2
        assert "em média, em cada" not in html

    def test_numero_pode_voltar_para_quem_somos_pelo_painel(self, pagina):
        Numero.objects.filter(rotulo="países na rede internacional").update(em_quem_somos=True)
        assert "15" in _rotulos(pagina())

    def test_rede_internacional_antes_do_paragrafo_da_rede_nacional(self, pagina):
        html = pagina()
        assert html.index("Rede internacional") < html.index("não é uma iniciativa local")


@pytest.mark.django_db
class TestHistoria:
    def test_texto_novo(self, pagina):
        html = pagina()
        assert "<h2>Nossa história</h2>" in html
        assert "Revolta do Gueto de Varsóvia" in html
        assert "5 de outubro de 1945" in html
        assert html.count("<p>", html.index('id="historia"'), html.index('id="ideologia"')) >= 5

    def test_vem_logo_depois_de_o_habonim_dror(self, pagina):
        html = pagina()
        assert html.index('id="o-habonim-dror"') < html.index('id="historia"')
        assert html.index('id="historia"') < html.index('id="ideologia"')


@pytest.mark.django_db
class TestIdeologia:
    def test_ideologia_em_movimento_abre_a_secao(self, pagina):
        html = pagina()
        secao = html[html.index('id="ideologia"') :]
        assert secao.index("Uma ideologia em movimento") < secao.index('class="pilares"')

    def test_takanon_tem_definicao(self, pagina):
        assert 'href="/glossario/#takanon"' in pagina()

    def test_valores_na_pratica_no_fim_da_secao(self, pagina):
        html = pagina()
        secao = html[html.index('id="ideologia"') : html.index('id="base-pedagogica"')]
        assert "Como nossos valores aparecem na prática?" in secao
        assert secao.count('class="valor"') == 5
        assert secao.index('class="pilares"') < secao.index('class="valores"')

    def test_valores_editaveis_pelo_painel(self, pagina):
        BlocoTexto.objects.filter(chave="valores_na_pratica").update(texto="Um\n\nDois\n")
        assert pagina().count('class="valor"') == 2
        BlocoTexto.objects.filter(chave="valores_na_pratica").update(texto="")
        assert 'class="valores"' not in pagina()


@pytest.mark.django_db
def test_base_pedagogica(pagina):
    html = pagina()
    assert "<h2>Base pedagógica</h2>" in html
    assert "<h2>Torá Educativa</h2>" not in html
