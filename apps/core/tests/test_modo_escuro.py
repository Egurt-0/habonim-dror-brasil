"""Modo escuro: segue o sistema e tem um botão no topo (escolha guardada só no navegador)."""

import re
from pathlib import Path

import pytest
from django.conf import settings
from django.urls import reverse

CSS = (Path(settings.BASE_DIR) / "static" / "css" / "site.css").read_text(encoding="utf-8")


def _bloco(seletor):
    inicio = CSS.index(seletor + " {")
    return CSS[inicio : CSS.index("}", inicio)]


def _luminancia(hexa):
    canais = [int(hexa[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    canais = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in canais]
    return 0.2126 * canais[0] + 0.7152 * canais[1] + 0.0722 * canais[2]


def _contraste(a, b):
    claro, escuro = sorted([_luminancia(a), _luminancia(b)], reverse=True)
    return (claro + 0.05) / (escuro + 0.05)


def _variaveis(bloco):
    return dict(re.findall(r"--([a-z-]+):\s*(#[0-9a-f]{6})", bloco))


@pytest.mark.django_db
def test_botao_de_tema_no_topo_e_script_antes_do_css(client):
    html = client.get(reverse("core:home")).content.decode()
    topo = html.split('<header class="topo">')[1].split("</header>")[0]
    assert 'class="tema-botao"' in topo and "hidden" in topo  # o JS mostra
    assert 'aria-label="Ativar modo escuro"' in topo
    cabeca = html.split("</head>")[0]
    assert cabeca.index('localStorage.getItem("tema")') < cabeca.index("css/site.css")


@pytest.mark.django_db
def test_as_duas_estrelas_oficiais_no_topo(client):
    topo = client.get(reverse("core:home")).content.decode().split("</header>")[0]
    assert 'marca__semel--claro" src="/static/img/logos/semel.png"' in topo
    assert 'marca__semel--escuro" src="/static/img/logos/semel-branco.png"' in topo


def test_paleta_escura_igual_no_botao_e_no_sistema():
    manual = _variaveis(_bloco(':root[data-tema="escuro"]'))
    sistema = _variaveis(_bloco(':root:not([data-tema="claro"])'))
    assert manual == sistema and len(manual) >= 10


@pytest.mark.parametrize(
    ("texto", "fundo"),
    [
        ("texto", "fundo"),
        ("texto", "superficie"),
        ("texto-suave", "fundo"),
        ("texto-suave", "superficie"),
        ("vermelho-texto", "fundo"),
        ("vermelho-texto", "superficie"),
        ("vermelho-texto", "vermelho-claro"),
        ("vermelho-texto-forte", "vermelho-claro"),
        ("texto", "vermelho-claro"),
        ("erro-texto", "erro-fundo"),
    ],
)
def test_contraste_minimo_no_modo_escuro(texto, fundo):
    cores = _variaveis(_bloco(':root[data-tema="escuro"]'))
    assert _contraste(cores[texto], cores[fundo]) >= 4.5


def test_vermelho_da_marca_nao_muda_no_escuro():
    assert "--vermelho:" not in _bloco(':root[data-tema="escuro"]')


@pytest.mark.django_db
def test_politica_avisa_que_o_tema_fica_so_no_navegador(client):
    html = client.get(reverse("core:privacidade")).content.decode()
    assert "modo claro ou escuro" in html and "só no seu navegador" in html
