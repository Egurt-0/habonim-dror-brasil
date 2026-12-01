"""Novo esqueleto do site (revisão do cliente, dez/2026).

Os cards da home passam a apontar para as páginas novas (os endereços antigos redirecionam,
mas o link certo evita um salto). "Os quatro pilares" vira "Ideologia" e "Contribua" vira
"Participe". Só troca o que continua igual ao original (não mexe em edição feita no admin).
"""

import django.core.validators
from django.db import migrations, models

# (slug do tópico, campo, valor antigo, valor novo)
TOPICOS = [
    ("quem-somos", "link", "/bases/#quem-somos", "/quem-somos/"),
    ("pilares", "link", "/bases/#pilares", "/quem-somos/#ideologia"),
    ("pilares", "titulo", "Os quatro pilares", "Ideologia"),
    ("historia", "link", "/bases/#historia", "/quem-somos/#historia"),
    (
        "shichavot-tzeirot",
        "link",
        "/shichavot-tzeirot/",
        "/processo-educativo/#shichavot-tzeirot",
    ),
    ("shichavot-bogrot", "link", "/shichavot-bogrot/", "/processo-educativo/#shichavot-bogrot"),
    ("shnat", "link", "/shichavot-bogrot/#shnat", "/atividades/#shnat"),
    ("contribua", "link", "/kehila-hd/#contribua", "/participe/"),
    ("contribua", "titulo", "Contribua", "Participe"),
]

# (chave do bloco, campo, valor antigo, valor novo)
BLOCOS = [
    # Agora fica dentro da seção "Ideologia", que já diz o resto.
    ("pilares_intro", "titulo", "Ideologias: os quatro pilares", "Os quatro pilares"),
]


def _aplicar(apps, de, para):
    for model, busca, trocas in [("Topico", "slug", TOPICOS), ("BlocoTexto", "chave", BLOCOS)]:
        Model = apps.get_model("core", model)
        for chave, campo, antigo, novo in trocas:
            valores = {"antigo": antigo, "novo": novo}
            Model.objects.filter(**{busca: chave, campo: valores[de]}).update(
                **{campo: valores[para]}
            )


def aplicar(apps, schema_editor):
    _aplicar(apps, "antigo", "novo")


def desfazer(apps, schema_editor):
    _aplicar(apps, "novo", "antigo")


class Migration(migrations.Migration):
    dependencies = [("core", "0011_revisao_inicio")]

    operations = [
        migrations.AlterField(
            model_name="topico",
            name="link",
            field=models.CharField(
                help_text="Caminho interno, ex.: /quem-somos/#pilares",
                max_length=200,
                validators=[
                    django.core.validators.RegexValidator(
                        "^/(?![/\\\\])", "Use um caminho interno, começando com /."
                    )
                ],
                verbose_name="link do Saiba mais",
            ),
        ),
        migrations.RunPython(aplicar, desfazer),
    ]
