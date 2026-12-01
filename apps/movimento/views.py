"""Páginas institucionais, no esqueleto da revisão do cliente (dez/2026).

Cada página tem um menu lateral ("Nesta página"). Item de seção que depende de um bloco só
entra no menu se o bloco tiver texto (bloco vazio não aparece no site).
"""

from django.shortcuts import render

from apps.core.selectors import blocos
from apps.snifim.selectors import kehilot_parceiras, linha_do_tempo, snifim_ativos

from . import selectors


def _sumario(textos, itens):
    """itens: (âncora, rótulo, chave do bloco ou None). Sem bloco, o item sempre aparece."""
    return [(ancora, rotulo) for ancora, rotulo, chave in itens if not chave or textos[chave].texto]


def quem_somos(request):
    textos = blocos(
        "quem_somos",
        "dror_hoje",
        "rede_internacional",
        "historia",
        "ideologia_em_movimento",
        "pilares_intro",
        "valores_na_pratica",
        "tora_educativa",
        "tora_educativa_objetivo",
    )
    contexto = {
        "blocos": textos,
        "sumario": [
            ("o-habonim-dror", "O Habonim Dror"),
            ("historia", "História"),
            ("ideologia", "Ideologia"),
            ("base-pedagogica", "Base pedagógica"),
        ],
        "numeros": selectors.numeros_de_quem_somos(),
        "snifim": snifim_ativos(),
        "linha_do_tempo": linha_do_tempo(),
        "pilares": selectors.pilares(),
        "referencias": selectors.referencias_pedagogicas(),
    }
    return render(request, "movimento/quem_somos.html", contexto)


def processo_educativo(request):
    textos = blocos(
        "jornada_pedagogica",
        "jornada_fecho",
        "st_intro",
        "st_temas_intro",
        "st_temas",
        "st_grupos",
        "sb_intro",
        "sb_hagshem",
        "sb_tochniot",
        "sb_tochniot_fecho",
    )
    etapas = selectors.etapas_da_jornada()
    contexto = {
        "blocos": textos,
        "sumario": [
            *([("jornada-pedagogica", "Jornada pedagógica")] if etapas else []),
            ("shichavot-tzeirot", "Shichavot Tzeirot"),
            ("shichavot-bogrot", "Shichavot Bogrot"),
        ],
        "etapas": etapas,
        "tochniot": selectors.tochniot(),
    }
    return render(request, "movimento/processo_educativo.html", contexto)


def atividades(request):
    textos = blocos(
        "st_sabados",
        "st_machanot_locais",
        "st_machanot_locais_participar",
        "sb_machanot_centrais",
        "sb_machanot_centrais_participar",
        "sb_shnat",
    )
    contexto = {
        "blocos": textos,
        "sumario": _sumario(
            textos,
            [
                ("sabados", "Sábados", "st_sabados"),
                ("machanot-locais", "Machanot locais", "st_machanot_locais"),
                ("machanot-centrais", "Machanot centrais", "sb_machanot_centrais"),
                ("shnat", "Shnat", "sb_shnat"),
            ],
        ),
    }
    return render(request, "movimento/atividades.html", contexto)


def kehila_hd(request):
    textos = blocos(
        "kh_lideranca",
        "parceiros",
        "cchds_parceiros",
        "kh_casa_cultura",
        "kh_casa_cultura_link",
        "kh_dror_ontem_e_hoje",
        "kh_dror_ontem_e_hoje_link",
        "kh_censo",
        "kh_censo_link",
    )
    contexto = {
        "blocos": textos,
        "sumario": _sumario(
            textos,
            [
                ("formacao-de-lideranca", "Formação de liderança", "kh_lideranca"),
                ("kehilot", "Nossas Kehilot", None),
                ("casa-de-cultura", "Casa de Cultura Nacional", "kh_casa_cultura"),
                ("dror-ontem-e-hoje", "Dror Ontem e Hoje", "kh_dror_ontem_e_hoje"),
                ("censo", "Censo", "kh_censo"),
            ],
        ),
        "kehilot": kehilot_parceiras(),
    }
    return render(request, "movimento/kehila_hd.html", contexto)


# Formas de participar (página Participe): (âncora, bloco do cartão). O botão de cada cartão é
# o bloco "<chave>_link"; sem endereço, o cartão aparece sem botão.
FORMAS_DE_PARTICIPAR = [
    ("conhecer", "participe_conhecer"),
    ("casas-de-cultura", "participe_casas_cultura"),
    ("vinho", "participe_vinho"),
    ("contribuir", "participe_contribuir"),
]


def participe(request):
    chaves = [chave for _, chave in FORMAS_DE_PARTICIPAR]
    textos = blocos(
        "participe_intro",
        "participe_formas",
        "participe_fecho",
        *chaves,
        *[f"{chave}_link" for chave in chaves],
    )
    formas = [
        {"ancora": ancora, "bloco": textos[chave], "link": textos[f"{chave}_link"]}
        for ancora, chave in FORMAS_DE_PARTICIPAR
        if textos[chave].texto
    ]
    contexto = {
        "blocos": textos,
        "formas": formas,
        "sumario": _sumario(textos, [("como-apoiar", "Como apoiar", "participe_intro")])
        + [(forma["ancora"], forma["bloco"].titulo) for forma in formas],
    }
    return render(request, "movimento/participe.html", contexto)
