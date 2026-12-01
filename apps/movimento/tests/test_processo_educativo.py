"""Revisão do cliente (dez/2026), item 4: página Processo educativo."""

import pytest
from django.core.exceptions import ValidationError
from django.urls import reverse

from apps.core.models import BlocoTexto
from apps.core.templatetags.layout import itens
from apps.movimento.models import EtapaJornada


@pytest.fixture
def pagina(client):
    def abrir():
        return client.get(reverse("movimento:processo_educativo")).content.decode()

    return abrir


def _secao(html, inicio, fim):
    return html[html.index(f'id="{inicio}"') : html.index(f'id="{fim}"')]


@pytest.mark.django_db
class TestJornadaPedagogica:
    def test_vem_primeiro_na_pagina_e_no_menu_lateral(self, pagina):
        html = pagina()
        sumario = html.split('class="sumario"')[1].split("</nav>")[0]
        assert sumario.index("#jornada-pedagogica") < sumario.index("#shichavot-tzeirot")
        assert html.index('id="jornada-pedagogica"') < html.index('id="shichavot-tzeirot"')

    def test_frase_do_cliente_e_as_5_etapas_em_ordem(self, pagina):
        html = _secao(pagina(), "jornada-pedagogica", "shichavot-tzeirot")
        assert "O diferencial do Dror é oferecer uma jornada educativa contínua" in html
        lemas = [
            "Pertencer e descobrir.",
            "Aprender e protagonizar.",
            "Viver e transformar.",
            "Educar e construir.",
            "Pertencer e continuar.",
        ]
        posicoes = [html.index(lema) for lema in lemas]
        assert posicoes == sorted(posicoes)
        assert html.count('class="trajetoria__etapa"') == 5
        assert "Uma jornada que forma, conecta e transforma." in html

    def test_etapas_levam_para_as_paginas_certas(self, pagina):
        html = _secao(pagina(), "jornada-pedagogica", "shichavot-tzeirot")
        assert 'href="/atividades/#shnat"' in html
        assert 'href="/kehila-hd/"' in html

    def test_etapa_editada_no_painel_aparece(self, pagina):
        EtapaJornada.objects.filter(nome="Bagrut").update(lema="Lema novo.")
        assert "Lema novo." in pagina()

    def test_sem_etapas_a_secao_some(self, pagina):
        EtapaJornada.objects.all().delete()
        html = pagina()
        assert 'id="jornada-pedagogica"' not in html
        assert 'href="#jornada-pedagogica"' not in html

    def test_link_da_etapa_so_aceita_caminho_interno(self):
        etapa = EtapaJornada(nome="X", lema="Y", texto="Z", link="https://fora.com/")
        with pytest.raises(ValidationError):
            etapa.full_clean()


@pytest.mark.django_db
class TestShichavotTzeirot:
    def test_texto_novo(self, pagina):
        html = _secao(pagina(), "shichavot-tzeirot", "shichavot-bogrot")
        assert "Não oferecemos atividades recreativas aos sábados" in html
        assert "de Chalutzim até Solelim Beit" not in html

    def test_grupos_em_ordem(self, pagina):
        html = _secao(pagina(), "shichavot-tzeirot", "shichavot-bogrot")
        nomes = ["Chalutzim", "Guiborim", "Tzofim", "Solelim"]
        posicoes = [html.index(f'class="grupo__nome">{nome}') for nome in nomes]
        assert posicoes == sorted(posicoes)

    def test_seis_temas(self, pagina):
        html = _secao(pagina(), "shichavot-tzeirot", "shichavot-bogrot")
        assert html.count('class="tema"') == 6
        assert "Valores de cidadania" in html


@pytest.mark.django_db
class TestShichavotBogrot:
    def test_titulo_e_texto_novos(self, pagina):
        html = pagina()
        assert "os jovens assumem o papel de educador mantendo-se em constante formação" in html
        assert "ser inacabado" in html
        assert "A liderança em formação" not in html

    def test_tochniot_ficam_dentro_do_projeto_hagshem(self, pagina):
        html = pagina()
        hagshem = html[html.index('id="projeto-hagshem"') :]
        assert hagshem.index("Projeto Hagshem") < hagshem.index("Magshimim")


@pytest.mark.django_db
def test_bloco_vazio_some_inclusive_os_cartoes(pagina):
    BlocoTexto.objects.filter(chave__in=["st_temas", "st_grupos"]).update(texto="")
    html = pagina()
    assert 'class="tema"' not in html and 'class="grupos"' not in html


def test_filtro_itens():
    assert itens("Tnuá: Valores e símbolos.\n\nSó texto\n  \nHora: 10:30") == [
        {"titulo": "Tnuá", "texto": "Valores e símbolos."},
        {"titulo": "", "texto": "Só texto"},
        {"titulo": "Hora", "texto": "10:30"},
    ]
    assert itens("") == [] and itens(None) == []
