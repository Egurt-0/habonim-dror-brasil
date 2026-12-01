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


@pytest.mark.django_db
def test_inicio_e_so_a_interface(capa):
    assert '<body class="x3d-so-capa">' in capa
    sairam = ['class="argumentos"', 'class="topicos"', 'class="chamada"', '<footer class="rodape">']
    for secao in sairam:
        assert secao not in capa


@pytest.mark.django_db
def test_links_do_rodape_continuam_na_inicio(capa):
    rodape = capa.split('class="x3d-capa__rodape"')[1].split("</nav>")[0]
    assert 'href="/privacidade/"' in rodape
    assert 'href="https://www.instagram.com/habonim_dror_brasil/"' in rodape
    assert 'href="/contas/entrar/?next=/"' in rodape
    assert "Dudu e Roby" in rodape


@pytest.mark.django_db
def test_estrela_central_leva_a_quem_somos(capa):
    assert '<a class="x3d-centro" href="/quem-somos/" aria-label="Quem somos">' in capa


@pytest.mark.django_db
def test_outras_paginas_continuam_com_rodape_completo(client):
    html = client.get(reverse("movimento:participe")).content.decode()
    assert '<footer class="rodape">' in html and "x3d-so-capa" not in html


@pytest.mark.django_db
def test_logo_3d_e_o_arquivo_oficial_em_camadas(capa):
    # Sem redesenhar a logo: o volume vem do próprio semel-branco.png empilhado.
    logo = capa.split('class="x3d-marca3d__logo"')[1].split("</span></span>")[0]
    assert logo.count('src="/static/img/logos/semel-branco.png"') == 10
    assert "<svg" not in logo


@pytest.mark.django_db
def test_capa_tem_um_botao_so(capa):
    acoes = capa.split('class="x3d-capa__acoes"')[1].split("</div>")[0]
    assert acoes.count('class="x3d-pilula') == 1 and "Encontre seu snif" in acoes


@pytest.mark.django_db
def test_nenhum_comentario_de_template_vaza_na_pagina(capa):
    # {# ... #} de várias linhas não é comentário no Django: aparece escrito na página.
    assert "{#" not in capa and "#}" not in capa
