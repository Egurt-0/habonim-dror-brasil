"""Revisão do cliente (dez/2026), item 7: página Participe."""

import pytest
from django.urls import reverse

from apps.core.models import BlocoTexto
from apps.core.templatetags.layout import destino


@pytest.fixture
def pagina(client):
    def abrir():
        return client.get(reverse("movimento:participe")).content.decode()

    return abrir


def _cartao(html, ancora):
    inicio = html.index(f'id="{ancora}"')
    return html[inicio : html.index("</li>", inicio)]


def _preencher(chave, endereco):
    BlocoTexto.objects.filter(chave=f"{chave}_link").update(texto=endereco)


@pytest.mark.django_db
def test_texto_como_apoiar(pagina):
    html = pagina()
    assert "<h2>Como apoiar o Habonim Dror Brasil</h2>" in html
    assert "nenhum jovem deixe de participar" in html
    assert "Existem várias maneiras de fazer parte dessa construção:" in html


@pytest.mark.django_db
def test_quatro_formas_na_ordem_do_cliente(pagina):
    html = pagina()
    titulos = [
        "Quero conhecer mais e participar",
        "Quero participar das Casas de Cultura",
        "Quero comprar vinho do Dror",
        "Quero contribuir financeiramente",
    ]
    posicoes = [html.index(f'class="forma__titulo">{t}') for t in titulos]
    assert posicoes == sorted(posicoes)


@pytest.mark.django_db
def test_conhecer_leva_para_a_dm_do_instagram(pagina):
    cartao = _cartao(pagina(), "conhecer")
    assert 'href="https://ig.me/m/habonim_dror_brasil" rel="noopener" target="_blank"' in cartao


@pytest.mark.django_db
@pytest.mark.parametrize("ancora", ["casas-de-cultura", "vinho", "contribuir"])
def test_sem_email_o_cartao_aparece_sem_botao(pagina, ancora):
    BlocoTexto.objects.filter(
        chave__in=[
            "participe_casas_cultura_link",
            "participe_vinho_link",
            "participe_contribuir_link",
        ]
    ).update(texto="")
    cartao = _cartao(pagina(), ancora)
    assert "Quero" in cartao
    assert 'class="botao' not in cartao


@pytest.mark.django_db
def test_email_preenchido_no_painel_vira_botao(pagina):
    _preencher("participe_vinho", " guizbar@exemplo.org ")
    cartao = _cartao(pagina(), "vinho")
    assert 'href="mailto:guizbar@exemplo.org?subject=Quero%20comprar%20vinho%20do%20Dror"' in cartao
    assert 'target="_blank"' not in cartao
    assert '<span class="botao-link__email">guizbar@exemplo.org</span>' in cartao


@pytest.mark.django_db
def test_fecho(pagina):
    html = pagina()
    assert "<h2>O Dror é construído coletivamente.</h2>" in html
    assert "de norte a sul do Brasil" in html


@pytest.mark.django_db
def test_contribua_e_vinho_guefen_antigos_sairam(pagina):
    html = pagina()
    assert "Vinho Guefen" not in html
    assert 'id="contribua"' not in html


@pytest.mark.parametrize(
    ("endereco", "esperado"),
    [
        ("https://site.org/", {"href": "https://site.org/", "externo": True, "email": ""}),
        ("a@b.org", {"href": "mailto:a@b.org", "externo": False, "email": "a@b.org"}),
        ("", None),
        (None, None),
        ("javascript:alert(1)", None),
        ("http://inseguro.org/", None),
        ("a@b.org?bcc=c@d.org", None),
        ("mailto:a@b.org", {"href": "mailto:a@b.org", "externo": False, "email": "a@b.org"}),
        ("mailto:javascript:x", None),
        ("sem arroba", None),
    ],
)
def test_filtro_destino(endereco, esperado):
    assert destino(endereco) == esperado


def test_filtro_destino_codifica_o_assunto():
    assert destino("a@b.org", "Vinho & cia")["href"] == "mailto:a@b.org?subject=Vinho%20%26%20cia"
