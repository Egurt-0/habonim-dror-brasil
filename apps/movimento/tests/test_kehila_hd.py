"""Revisão do cliente (dez/2026), item 6: página Kehilá HD."""

import pytest
from django.urls import reverse

from apps.core.models import BlocoTexto


@pytest.fixture
def pagina(client):
    def abrir():
        return client.get(reverse("movimento:kehila")).content.decode()

    return abrir


def _secao(html, ancora):
    inicio = html.index(f'id="{ancora}"')
    return html[inicio : html.index("</section>", inicio)]


@pytest.mark.django_db
def test_subtitulo_novo(pagina):
    assert "Mais de oito décadas formando pessoas" in pagina()


@pytest.mark.django_db
def test_menu_lateral_na_ordem_do_cliente(pagina):
    sumario = pagina().split('class="sumario"')[1].split("</nav>")[0]
    ancoras = ["formacao-de-lideranca", "kehilot", "casa-de-cultura", "dror-ontem-e-hoje", "censo"]
    posicoes = [sumario.index(f'href="#{a}"') for a in ancoras]
    assert posicoes == sorted(posicoes)


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("ancora", "trecho", "endereco"),
    [
        (
            "casa-de-cultura",
            "Aberta em março de 2026",
            "https://www.dror-br-il.org/casa-de-cultura-nacional/",
        ),
        ("dror-ontem-e-hoje", "Bror Chail", "https://dror-br-il.org/"),
        ("censo", "Tem sempre um lugar para você no Dror!", "https://forms.gle/VFDsDvQ1jTph57vK9"),
    ],
)
def test_secoes_novas_com_botao_para_fora(pagina, ancora, trecho, endereco):
    secao = _secao(pagina(), ancora)
    assert trecho in secao
    assert f'href="{endereco}" rel="noopener" target="_blank"' in secao


@pytest.mark.django_db
def test_nenhum_link_com_rastreio_do_chatgpt(pagina):
    assert "utm_source" not in pagina()


@pytest.mark.django_db
def test_cchds_locais_continuam_em_nossas_kehilot(pagina):
    assert "Casas de Cultura Habonim Dror" in _secao(pagina(), "kehilot")


@pytest.mark.django_db
@pytest.mark.parametrize("endereco", ["", "javascript:alert(1)", "http://inseguro.com/"])
def test_botao_so_aparece_com_endereco_https(pagina, endereco):
    BlocoTexto.objects.filter(chave="kh_censo_link").update(texto=endereco)
    assert "forms.gle" not in pagina()
    assert "javascript:" not in _secao(pagina(), "censo")


@pytest.mark.django_db
def test_politica_de_privacidade_cita_o_censo(client):
    html = client.get(reverse("core:privacidade")).content.decode()
    assert "formulário do Censo (Google Forms)" in html


@pytest.mark.django_db
def test_botao_do_censo_nao_herda_a_classe_da_secao(pagina):
    assert 'class="botao secao--destaque"' not in pagina()
