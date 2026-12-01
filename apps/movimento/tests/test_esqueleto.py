"""Novo esqueleto do site (revisão do cliente, dez/2026)."""

import pytest
from django.urls import reverse

from apps.core.models import BlocoTexto, Topico

MENU = [
    ("Início", "/"),
    ("Quem somos", "/quem-somos/"),
    ("Processo educativo", "/processo-educativo/"),
    ("Atividades", "/atividades/"),
    ("Snifim", "/snifim/"),
    ("Kehilá HD", "/kehila-hd/"),
    ("Participe", "/participe/"),
    ("Glossário", "/glossario/"),
]


def _topo(html):
    return html.split('id="menu-principal"')[1].split("</nav>")[0]


@pytest.mark.django_db
def test_menu_segue_o_esqueleto_novo(client):
    topo = _topo(client.get("/").content.decode())
    posicoes = [topo.index(f'href="{url}"') for _, url in MENU]
    assert posicoes == sorted(posicoes)
    for rotulo, url in MENU:
        assert f'href="{url}"' in topo and f">{rotulo}</a>" in topo


@pytest.mark.django_db
def test_pagina_atual_marcada_no_menu(client):
    topo = _topo(client.get("/atividades/").content.decode())
    assert '<a href="/atividades/" aria-current="page">Atividades</a>' in topo


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("antigo", "novo"),
    [
        ("/bases/", "/quem-somos/"),
        ("/shichavot-tzeirot/", "/processo-educativo/#shichavot-tzeirot"),
        ("/shichavot-bogrot/", "/processo-educativo/#shichavot-bogrot"),
    ],
)
def test_enderecos_antigos_redirecionam_de_vez(client, antigo, novo):
    resposta = client.get(antigo)
    assert resposta.status_code == 301
    assert resposta.url == novo


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("nome", "ancoras"),
    [
        ("movimento:quem_somos", ["o-habonim-dror", "historia", "ideologia", "base-pedagogica"]),
        ("movimento:processo_educativo", ["shichavot-tzeirot", "shichavot-bogrot"]),
        ("movimento:atividades", ["sabados", "machanot-locais", "machanot-centrais", "shnat"]),
        ("movimento:kehila", ["formacao-de-lideranca", "kehilot", "casa-de-cultura"]),
        ("movimento:participe", ["como-apoiar", "conhecer", "casas-de-cultura", "vinho"]),
    ],
)
def test_menu_lateral_aponta_para_secoes_que_existem(client, nome, ancoras):
    html = client.get(reverse(nome)).content.decode()
    sumario = html.split('class="sumario"')[1].split("</nav>")[0]
    for ancora in ancoras:
        assert f'href="#{ancora}"' in sumario
        assert f'id="{ancora}"' in html


@pytest.mark.django_db
def test_secao_sem_texto_some_tambem_do_menu_lateral(client):
    BlocoTexto.objects.filter(chave="kh_censo").update(texto="")
    html = client.get(reverse("movimento:kehila")).content.decode()
    assert 'href="#censo"' not in html
    BlocoTexto.objects.filter(chave="kh_censo").update(texto="Participe do Censo.")
    html = client.get(reverse("movimento:kehila")).content.decode()
    assert 'href="#censo"' in html


@pytest.mark.django_db
def test_kehila_hd_nao_tem_mais_contribua_vinho_nem_importancia(client):
    html = client.get(reverse("movimento:kehila")).content.decode()
    assert "Vinho Guefen" not in html
    assert "A importância do movimento juvenil" not in html
    assert 'id="contribua"' not in html


@pytest.mark.django_db
def test_parceiros_sairam_de_quem_somos_e_foram_para_kehila_hd(client):
    assert "Sociedade Israelita" not in client.get(reverse("movimento:quem_somos")).content.decode()
    assert "Sociedade Israelita" in client.get(reverse("movimento:kehila")).content.decode()


@pytest.mark.django_db
def test_cards_da_home_apontam_para_as_paginas_novas():
    links = dict(Topico.objects.values_list("slug", "link"))
    assert links["pilares"] == "/quem-somos/#ideologia"
    assert links["shnat"] == "/atividades/#shnat"
    assert links["contribua"] == "/participe/"
    for link in links.values():
        assert not link.startswith(("/bases/", "/shichavot-"))


@pytest.mark.django_db
def test_sitemap_tem_as_paginas_novas_e_nao_as_antigas(client):
    xml = client.get("/sitemap.xml").content.decode()
    for _, url in MENU[1:]:
        assert f"{url}</loc>" in xml
    assert "/bases/" not in xml and "/shichavot-" not in xml
