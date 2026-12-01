"""Revisão do cliente (dez/2026), "Dror no Brasil" na página Quem somos.

Novo campo "aparece em Quem somos". A lista do cliente tem 5 números: saem dali a idade do
movimento e os países (que já estão no texto da Rede internacional). Rótulos e prefixos
seguem o texto do cliente. Só troca o que continua igual ao original.
"""

from django.db import migrations, models

# (rótulo original, para achar o número; campo; valor antigo; valor novo)
TROCAS = [
    ("anos de história no Brasil", "em_quem_somos", True, False),
    ("países na rede internacional", "em_quem_somos", True, False),
    (
        "snifim ativos, de Manaus a Porto Alegre",
        "rotulo",
        "snifim ativos, de Manaus a Porto Alegre",
        "snifim ativos",
    ),
    ("chaverim, em média, em cada machané central", "prefixo", "Cerca de", "Média de"),
    (
        "chaverim, em média, em cada machané central",
        "rotulo",
        "chaverim, em média, em cada machané central",
        "chaverim em machanot centrais",
    ),
    ("jovens por ano na Shnat, em média, nos últimos 10 anos", "prefixo", "", "Média de"),
    (
        "jovens por ano na Shnat, em média, nos últimos 10 anos",
        "rotulo",
        "jovens por ano na Shnat, em média, nos últimos 10 anos",
        "jovens por ano na Shnat nos últimos 10 anos",
    ),
]


def _aplicar(apps, de, para):
    Numero = apps.get_model("movimento", "Numero")
    # Os rótulos mudam no meio do caminho: acha cada número antes de trocar qualquer coisa.
    novos = {rotulo: novo for rotulo, campo, _, novo in TROCAS if campo == "rotulo"}
    for rotulo, campo, antigo, novo in TROCAS:
        valores = {"antigo": antigo, "novo": novo}
        rotulo_atual = rotulo if de == "antigo" else novos.get(rotulo, rotulo)
        busca = {"rotulo": rotulo_atual, campo: valores[de]}  # campo "rotulo": mesmo valor
        Numero.objects.filter(**busca).update(**{campo: valores[para]})


def aplicar(apps, schema_editor):
    _aplicar(apps, "antigo", "novo")


def desfazer(apps, schema_editor):
    _aplicar(apps, "novo", "antigo")


class Migration(migrations.Migration):
    dependencies = [("movimento", "0003_revisao_numeros")]

    operations = [
        migrations.AddField(
            model_name="numero",
            name="em_quem_somos",
            field=models.BooleanField(default=True, verbose_name="aparece em Quem somos"),
        ),
        migrations.AlterField(
            model_name="numero",
            name="valor",
            field=models.CharField(
                help_text="Ex.: 400, +15. {anos} vira a idade do movimento.",
                max_length=20,
                verbose_name="valor",
            ),
        ),
        migrations.RunPython(aplicar, desfazer),
    ]
