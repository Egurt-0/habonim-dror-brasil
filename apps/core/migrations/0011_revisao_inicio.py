"""Revisão do cliente (dez/2026), página Início: novo texto do hero e argumento "Inclusão judaica".

Só troca o texto que continua igual ao original (não mexe em edição feita no admin).
Também cria o bloco "instagram_nacional" (usuário do Instagram, sem @, editável no admin;
vazio, o link some do rodapé).
"""

from django.db import migrations

# (chave, campo, texto antigo, texto novo)
TROCAS = [
    (
        "home_hero",
        "texto",
        "Uma rede nacional de educação judaica não formal, com {anos} anos de história no Brasil.",
        "Movimento juvenil judaico que, desde 1945, forma crianças e jovens por meio da educação "
        "não formal, da vivência coletiva, do vínculo com Israel e da construção de uma "
        "comunidade judaica ativa de Norte a Sul do Brasil.",
    ),
    ("arg_alcance", "titulo", "Alcance", "Inclusão judaica"),
    (
        "arg_alcance",
        "texto",
        "Chega a crianças que não têm escola judaica ou outras oportunidades de educação judaica.",
        "Leva a educação judaica a crianças e jovens que não têm escola judaica por perto, nem "
        "outras oportunidades de vivência judaica.",
    ),
]


def _aplicar(apps, de, para):
    BlocoTexto = apps.get_model("core", "BlocoTexto")
    for chave, campo, antigo, novo in TROCAS:
        textos = {"antigo": antigo, "novo": novo}
        BlocoTexto.objects.filter(chave=chave, **{campo: textos[de]}).update(
            **{campo: textos[para]}
        )


def aplicar(apps, schema_editor):
    _aplicar(apps, "antigo", "novo")
    apps.get_model("core", "BlocoTexto").objects.get_or_create(
        chave="instagram_nacional", defaults={"titulo": "habonim_dror_brasil"}
    )


def desfazer(apps, schema_editor):
    _aplicar(apps, "novo", "antigo")


class Migration(migrations.Migration):
    dependencies = [("core", "0010_topico_link_interno")]

    operations = [migrations.RunPython(aplicar, desfazer)]
