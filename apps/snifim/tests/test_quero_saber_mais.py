"""Revisão do cliente (dez/2026), item 8: página Quero saber mais."""

import pytest
from django.urls import reverse

from apps.core.models import BlocoTexto


@pytest.fixture
def pagina(client):
    def abrir():
        return client.get(reverse("snifim:saber_mais")).content.decode()

    return abrir


@pytest.mark.django_db
def test_instagram_nacional_vem_primeiro(pagina):
    lista = pagina().split('class="snifim-contato"')[1]
    nacional = lista.index('href="https://www.instagram.com/habonim_dror_brasil/"')
    assert nacional < lista.index("Snif Curitiba")


@pytest.mark.django_db
def test_sem_instagram_nacional_a_linha_some(pagina):
    BlocoTexto.objects.filter(chave="instagram_nacional").update(titulo="")
    assert "snif-contato--nacional" not in pagina()


@pytest.mark.django_db
def test_cada_cidade_com_snif_antes(pagina):
    html = pagina()
    for nome in ["Curitiba", "Bahia", "Porto Alegre", "Fortaleza"]:
        assert f">Snif {nome}</a>" in html


@pytest.mark.django_db
def test_sem_numero_no_sobretitulo(pagina):
    assert "6 · Contato" not in pagina()
