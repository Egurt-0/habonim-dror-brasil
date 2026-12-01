"""Revisão do cliente (dez/2026), números da página Início.

- "80 anos de história": a idade passa a ser calculada pelo ano ({anos}), como o slogan.
- "Cerca de 400 chaverim nas atividades de sábado, toda semana" vira "em todo o Brasil".
- "Mais de 15 países" sai da Início (destaque=False), mas continua no banco para Quem somos.

Só troca o que continua igual ao original (não mexe em edição feita no admin).
"""

from django.db import migrations

# (rótulo para achar o número, campo, valor antigo, valor novo)
TROCAS = [
    ("anos de história no Brasil", "valor", "80", "{anos}"),
    (
        "chaverim nas atividades de sábado, toda semana",
        "rotulo",
        "chaverim nas atividades de sábado, toda semana",
        "chaverim em todo o Brasil",
    ),
    ("países na rede internacional", "destaque", True, False),
]


def _aplicar(apps, de, para):
    Numero = apps.get_model("movimento", "Numero")
    for rotulo, campo, antigo, novo in TROCAS:
        valores = {"antigo": antigo, "novo": novo}
        busca = {"rotulo": valores[de] if campo == "rotulo" else rotulo}
        if campo != "rotulo":
            busca[campo] = valores[de]
        Numero.objects.filter(**busca).update(**{campo: valores[para]})


def aplicar(apps, schema_editor):
    _aplicar(apps, "antigo", "novo")


def desfazer(apps, schema_editor):
    _aplicar(apps, "novo", "antigo")


class Migration(migrations.Migration):
    dependencies = [("movimento", "0002_conteudo_inicial")]

    operations = [migrations.RunPython(aplicar, desfazer)]
