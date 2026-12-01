import pytest
from django.core.cache import cache


@pytest.fixture(autouse=True)
def _cache_limpo():
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def painel(client):
    """Loga no painel como `user`, já passando pela verificação em duas etapas."""
    from django_otp import DEVICE_ID_SESSION_KEY
    from django_otp.plugins.otp_static.models import StaticDevice

    def entrar(user):
        device = StaticDevice.objects.create(user=user, name="teste", confirmed=True)
        client.force_login(user)
        sessao = client.session
        sessao[DEVICE_ID_SESSION_KEY] = device.persistent_id
        sessao.save()
        return client

    return entrar


# EXPERIMENTO 3D (branch experimento/3d): a Início virou só a interface em tela cheia, sem o
# "Nosso diferencial", a faixa de números, os tópicos e o rodapé completo. Os testes abaixo
# descrevem a Início do site OFICIAL: ficam pulados aqui (não apagados), com o motivo.
_SO_NO_SITE_OFICIAL = {
    "apps/core/tests/test_inicio.py::TestInicio::test_textos_novos",
    "apps/core/tests/test_inicio.py::TestInicio::test_idade_do_movimento_nos_numeros_e_calculada",
    "apps/core/tests/test_inicio.py::TestInicio::test_numeros",
    "apps/core/tests/test_inicio.py::TestRodape::test_instagram_nacional_aparece_quando_preenchido",
    "apps/core/tests/test_inicio.py::TestRodape::test_entrar_fica_no_rodape_e_nao_no_topo",
    "apps/core/tests/test_paginas.py::test_logos_oficiais_aparecem",
    "apps/core/tests/test_paginas.py::test_topicos_da_home_com_saiba_mais",
    "apps/core/tests/test_paginas.py::test_topico_sem_foto_fica_vermelho_e_com_foto_usa_imagem",
}


def pytest_collection_modifyitems(config, items):
    pular = pytest.mark.skip(reason="EXPERIMENTO 3D: a Início é só a interface em tela cheia")
    for item in items:
        if item.nodeid in _SO_NO_SITE_OFICIAL:
            item.add_marker(pular)
