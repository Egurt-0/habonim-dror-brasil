"""Revisão do cliente (dez/2026): "takanon" entra no glossário (aparece na página de ideologia)."""

from django.db import migrations

TAKANON = {
    "termo": "Takanon",
    "definicao": (
        "Estatuto do movimento: documento que reúne os princípios ideológicos, a estrutura e as "
        "regras de funcionamento da tnuá."
    ),
    "variantes": "takanon",
}


def criar(apps, schema_editor):
    Termo = apps.get_model("glossario", "Termo")
    Termo.objects.get_or_create(slug="takanon", defaults=TAKANON)


def remover(apps, schema_editor):
    apps.get_model("glossario", "Termo").objects.filter(slug="takanon", **TAKANON).delete()


class Migration(migrations.Migration):
    dependencies = [("glossario", "0002_conteudo_inicial")]

    operations = [migrations.RunPython(criar, remover)]
