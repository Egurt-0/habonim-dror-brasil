"""Revisão do cliente (dez/2026), página Quem somos: textos de "O Habonim Dror" e "História".

Só troca o texto que continua igual ao original (não mexe em edição feita no admin).
Cria o bloco "valores_na_pratica" (fim da seção Ideologia): um valor por linha.
"""

from django.db import migrations

QUEM_SOMOS_ANTIGO = (
    "O Habonim Dror é um movimento juvenil judaico sionista socialista, chalutziano e "
    "kibutziano. Presente no Brasil desde 1945, é hoje a maior tnuá (movimento juvenil judaico) "
    "do país, com presença em 10 cidades e conexão com uma rede global presente em mais de 15 "
    "países.\n\n"
    "Nossa proposta é simples de enunciar e exigente de sustentar: formar líderes por meio da "
    "educação não formal, do exemplo pessoal e da vivência coletiva, de jovens para jovens.\n\n"
    "Isso significa que nossos educadores são os próprios madrichim. São bogrim que passaram "
    "pelo processo de formação da tnuá e escolheram assumir a responsabilidade de transmiti-lo à "
    "geração seguinte. É essa cadeia de formação, em que cada geração educa e prepara a próxima, "
    "que sustenta o movimento há oito décadas."
)

QUEM_SOMOS_NOVO = (
    "O Habonim Dror é um movimento juvenil judaico sionista socialista, chalutziano e "
    "kibutziano. Presente no Brasil desde 1945, é a maior tnuá do país, com presença em 10 "
    "cidades e conexão com uma rede global em mais de 15 países.\n\n"
    "Formamos líderes por meio da educação não formal, do exemplo pessoal e da vivência "
    "coletiva, de jovens para jovens. Nossos madrichim passam pela formação da tnuá e assumem a "
    "responsabilidade de transmiti-la à geração seguinte. Essa cadeia, em que cada geração educa "
    "a próxima, sustenta o movimento há mais de oito décadas em nosso país."
)

HISTORIA_ANTIGA = (
    "O Habonim Dror chegou ao Brasil em 1945 e, desde então, acompanhou diferentes momentos da "
    "formação e consolidação das comunidades judaicas do país. Os snifim, núcleos locais da "
    "tnuá, foram surgindo ao longo das décadas.\n\n"
    "{anos} anos depois, a lógica que sustenta o movimento permanece a mesma: jovens que crescem "
    "na tnuá assumem responsabilidades, tornam-se madrichim e participam da formação da geração "
    "seguinte."
)

HISTORIA_NOVA = (
    "Antes de existir o Habonim Dror como conhecemos hoje, diferentes movimentos juvenis "
    "judaicos construíram trajetórias próprias, com origens, tradições e experiências educativas "
    "distintas. Entre eles, o Habonim e o Dror, cujas histórias se encontraram por meio de "
    "sucessivos processos de aproximação e fusão.\n\n"
    "O Dror, fundado na Europa Oriental em 1915, desenvolveu uma trajetória ligada ao sionismo "
    "socialista, à organização juvenil e à formação de lideranças. Sua história também está "
    "profundamente marcada pela resistência judaica durante a Segunda Guerra Mundial, incluindo "
    "a participação de seus integrantes na Revolta do Gueto de Varsóvia, em 1943. O Habonim, "
    "fundado em Londres em 1929, expandiu-se internacionalmente, levando a diferentes "
    "comunidades judaicas uma proposta de educação juvenil com referências sionistas, "
    "socialistas e kibutzianas.\n\n"
    "No Brasil, essa história começou em 5 de outubro de 1945, com a fundação do primeiro "
    "núcleo do Dror em Porto Alegre, sob forte influência do movimento argentino. Ao longo dos "
    "anos, o movimento se expandiu para outras cidades e passou por transformações decorrentes "
    "de diferentes processos de fusão. Em Porto Alegre, o grupo originalmente fundado como Dror "
    "passou a ser conhecido como Ichud Habonim, enquanto outros núcleos, como o de São Paulo, "
    "mantiveram a identidade Dror. Assim, durante as décadas de 1960 e 1970, as duas "
    "organizações coexistiram no país, construindo suas próprias histórias e comunidades.\n\n"
    "Em 1981, acompanhando a unificação dos movimentos kibutzianos em Israel, Dror e Ichud "
    "Habonim também se uniram no Brasil, dando origem ao Habonim Dror. Esse processo reuniu "
    "diferentes gerações, experiências e tradições em um movimento comum, preservando legados "
    "de suas distintas origens e construindo uma identidade coletiva.\n\n"
    "O movimento que temos hoje é fruto dessa história compartilhada. Uma trajetória que "
    "atravessa gerações, conecta comunidades e mantém vivo o compromisso com a educação "
    "judaica, o sionismo socialista, a vida coletiva e a formação de jovens protagonistas."
)

VALORES_NA_PRATICA = {
    "titulo": "Como nossos valores aparecem na prática?",
    "texto": (
        "Aprendemos a construir coletivamente, respeitando diferentes opiniões.\n"
        "Desenvolvemos autonomia e capacidade de tomar decisões.\n"
        "Assumimos responsabilidades pela nossa comunidade.\n"
        "Construímos uma identidade judaica consciente e plural.\n"
        "Aprendemos a transformar nossas ideias em ações."
    ),
}

# (chave, campo, texto antigo, texto novo)
TROCAS = [
    ("quem_somos", "texto", QUEM_SOMOS_ANTIGO, QUEM_SOMOS_NOVO),
    ("quem_somos", "titulo", "Quem somos", "O Habonim Dror"),
    ("historia", "texto", HISTORIA_ANTIGA, HISTORIA_NOVA),
    ("historia", "titulo", "História", "Nossa história"),
    ("tora_educativa", "titulo", "Torá Educativa", "Base pedagógica"),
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
        chave="valores_na_pratica", defaults=VALORES_NA_PRATICA
    )


def desfazer(apps, schema_editor):
    _aplicar(apps, "novo", "antigo")
    apps.get_model("core", "BlocoTexto").objects.filter(
        chave="valores_na_pratica", **VALORES_NA_PRATICA
    ).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0012_novo_esqueleto")]

    operations = [migrations.RunPython(aplicar, desfazer)]
