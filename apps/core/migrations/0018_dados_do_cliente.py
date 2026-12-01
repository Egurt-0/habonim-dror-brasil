"""Dados enviados pelo cliente (dez/2026) para fechar as pendências da revisão.

- Participe: e-mail do guizbar artzit (vinho e doações) e link da Casa de Cultura Nacional
  (é um site, não um e-mail: o texto do botão muda junto).
- Shichavot Tzeirot: o nome do programa dos temas é "Emshechiut" (grafia confirmada).
- Política de privacidade: CNPJ do controlador e e-mail do encarregado (DPO).

Só preenche o que continua vazio ou igual ao original (não mexe em edição feita no admin).
"""

from django.db import migrations
from django.utils import timezone

GUIZBAR = "guizbarhdbr@gmail.com"
CASA_DE_CULTURA = "https://www.dror-br-il.org/casa-de-cultura-nacional/"
CNPJ = "67.084.654/0001-11"
EMAIL_DPO = "presidencia@cchd.org.br"

PRIV_INTRO_TRECHO = (
    "O responsável pelo tratamento (controlador) é o Habonim Dror Brasil. Para navegar"
)
PRIV_INTRO_TRECHO_NOVO = (
    f"O responsável pelo tratamento (controlador) é o Habonim Dror Brasil, CNPJ {CNPJ}. "
    "Para navegar"
)

PRIV_ENCARREGADO = (
    "Para exercer seus direitos ou tirar dúvidas sobre o tratamento dos seus dados pessoais, "
    f"escreva para {EMAIL_DPO}."
)

TEMAS_ANTIGO = (
    "Os temas dialogam com as diferentes faixas etárias e realidades dos snifim, e cada madrich "
    "tem autonomia para escolher os módulos mais adequados para seu grupo."
)
TEMAS_NOVO = (
    "O Emshechiut oferece temas que dialogam com as diferentes faixas etárias e realidades dos "
    "snifim, com a autonomia do madrich para escolher os módulos mais adequados para seu grupo."
)

# (chave, campo, valor antigo, valor novo)
TROCAS = [
    ("participe_vinho_link", "texto", "", GUIZBAR),
    ("participe_contribuir_link", "texto", "", GUIZBAR),
    ("participe_casas_cultura_link", "texto", "", CASA_DE_CULTURA),
    (
        "participe_casas_cultura_link",
        "titulo",
        "Escreva para a Casa de Cultura Nacional",
        "Conheça a Casa de Cultura Nacional",
    ),
    ("st_temas_intro", "texto", TEMAS_ANTIGO, TEMAS_NOVO),
    ("priv_encarregado", "texto", "", PRIV_ENCARREGADO),
]


def _aplicar(apps, de, para):
    BlocoTexto = apps.get_model("core", "BlocoTexto")
    for chave, campo, antigo, novo in TROCAS:
        valores = {"antigo": antigo, "novo": novo}
        campos = {campo: valores[para]}
        if chave.startswith("priv_"):
            campos["updated_at"] = timezone.now()  # muda a "última atualização" da política
        BlocoTexto.objects.filter(chave=chave, **{campo: valores[de]}).update(**campos)

    # CNPJ no meio do parágrafo do controlador (o resto do texto fica como está).
    trecho_de, trecho_para = (
        (PRIV_INTRO_TRECHO, PRIV_INTRO_TRECHO_NOVO)
        if de == "antigo"
        else (PRIV_INTRO_TRECHO_NOVO, PRIV_INTRO_TRECHO)
    )
    for bloco in BlocoTexto.objects.filter(chave="priv_intro", texto__contains=trecho_de):
        bloco.texto = bloco.texto.replace(trecho_de, trecho_para)
        bloco.save(update_fields=["texto", "updated_at"])


def aplicar(apps, schema_editor):
    _aplicar(apps, "antigo", "novo")


def desfazer(apps, schema_editor):
    _aplicar(apps, "novo", "antigo")


class Migration(migrations.Migration):
    dependencies = [("core", "0017_revisao_participe")]

    operations = [migrations.RunPython(aplicar, desfazer)]
