"""EXPERIMENTO 3D (branch experimento/3d): a capa com a cena isométrica."""

import pytest
from django.urls import reverse


@pytest.fixture
def capa(client):
    return client.get(reverse("core:home")).content.decode()


@pytest.mark.django_db
def test_escuro_por_padrao(capa):
    assert '<html lang="pt-BR" data-tema="escuro">' in capa


@pytest.mark.django_db
def test_estrela_oficial_no_centro_da_cena(capa):
    centro = capa.split('class="x3d-centro"')[1].split("</div>")[0]
    assert 'src="/static/img/logos/semel-branco.png"' in centro


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("rotulo", "nome"),
    [
        ("Snifim", "snifim:lista"),
        ("Processo educativo", "movimento:processo_educativo"),
        ("Atividades", "movimento:atividades"),
        ("Kehilá HD", "movimento:kehila"),
        ("Participe", "movimento:participe"),
        ("Glossário", "glossario:lista"),
    ],
)
def test_pecas_da_cena_levam_as_paginas(capa, rotulo, nome):
    cena = capa.split('class="x3d-cena"')[1].split("</section>")[0]
    assert f'href="{reverse(nome)}"' in cena
    assert f'<span class="x3d-rotulo">{rotulo}</span>' in cena


@pytest.mark.django_db
def test_pilulas_com_os_numeros_do_banco(capa):
    assert capa.count('class="x3d-numero"') == 3
    assert "{anos}" not in capa


@pytest.mark.django_db
def test_faixa_do_topo_com_o_slogan(capa):
    assert 'class="x3d-faixa"' in capa and "formando líderes" in capa


@pytest.mark.django_db
def test_sem_bibliotecas_de_fora(capa):
    # LGPD: nada carregado de servidor de terceiros (vale também para o experimento).
    assert "cdn" not in capa.lower() and "googleapis" not in capa
