"""Revisão do cliente (dez/2026), página Processo educativo.

- Jornada pedagógica: frase do cliente + frase de fechamento (as etapas são o model
  movimento.EtapaJornada).
- Shichavot Tzeirot: texto novo; temas das peulot e grupos (um item por linha, "Nome: texto").
- Shichavot Bogrot: título e texto novos.

Só troca o texto que continua igual ao original (não mexe em edição feita no admin).
"""

from django.db import migrations

ST_INTRO_ANTIGO = (
    "As Shichavot Tzeirot reúnem os chanichim mais novos da tnuá, de Chalutzim até Solelim "
    "Beit, em um processo educacional organizado por faixa etária. Cada snif possui autonomia "
    "para adaptar temas e atividades às características e necessidades de sua comunidade local."
)

ST_INTRO_NOVO = (
    "Nas Shichavot Tzeirot, crianças e adolescentes vivem uma jornada educativa no Habonim "
    "Dror, que começa nos primeiros anos da infância e segue até o 9º ano do Ensino "
    "Fundamental. A série de entrada varia de acordo com cada snif, e os participantes são "
    "organizados em grupos por faixa etária.\n\n"
    "Cada grupo conta com uma tzevet de madrichim responsável por acompanhar seu "
    "desenvolvimento e construir, ao longo do semestre, uma tochniá educativa própria. Por meio "
    "de peulot, jogos, projetos e vivências, trabalhamos conteúdos judaicos, culturais e "
    "sociais, estimulamos o pensamento crítico, a autonomia, a criatividade e a convivência "
    "coletiva.\n\n"
    "Não oferecemos atividades recreativas aos sábados, mas um processo educativo que busca "
    "formar vínculos, fortalecer o pertencimento e oferecer experiências para que cada chanich "
    "cresça, aprenda e construa sua relação com o judaísmo e com o mundo, junto com seu grupo."
)

SB_INTRO_ANTIGO = (
    "A partir do 9º ano, o chaver começa a assumir responsabilidades diretas pela educação da "
    "geração seguinte. É nesse momento que uma das características mais importantes do Habonim "
    "Dror se torna especialmente evidente: formamos nossos próprios educadores.\n\n"
    "O jovem que foi educado pela tnuá passa progressivamente a participar de sua construção, "
    "assumindo tafkidim, planejando atividades, acompanhando chanichim e desenvolvendo sua "
    "própria capacidade de liderança."
)

SB_INTRO_NOVO = (
    "A partir do 9º ano, o chaver começa a assumir responsabilidades diretas pela educação da "
    "geração seguinte. O jovem que foi educado pela tnuá passa progressivamente a participar de "
    "sua construção, assumindo tafkidim, planejando atividades, acompanhando chanichim e "
    "desenvolvendo sua própria capacidade de liderança.\n\n"
    "Para nós, tornar-se educador não significa deixar de ser educando. Inspirados por Paulo "
    "Freire e sua compreensão do ser humano como um ser inacabado, acreditamos na educação como "
    "um processo permanente de formação e transformação. Por isso, nossos jovens seguem "
    "participando de peulot e de espaços de formação por meio do Projeto Hagshem, aprofundando "
    "seus conhecimentos e reflexões sobre os fundamentos educativos, judaicos e ideológicos do "
    "movimento. No Dror, quem educa também continua aprendendo, questionando e se transformando."
)

# (chave, campo, texto antigo, texto novo)
TROCAS = [
    ("st_intro", "texto", ST_INTRO_ANTIGO, ST_INTRO_NOVO),
    ("sb_intro", "texto", SB_INTRO_ANTIGO, SB_INTRO_NOVO),
    (
        "sb_intro",
        "titulo",
        "A liderança em formação",
        "A partir do 9º ano, os jovens assumem o papel de educador mantendo-se em constante "
        "formação",
    ),
]

NOVOS = {
    "jornada_pedagogica": {
        "titulo": "",
        "texto": (
            "O diferencial do Dror é oferecer uma jornada educativa contínua: o jovem começa como "
            "chanich, torna-se protagonista de sua formação, passa a educar outras gerações e "
            "segue construindo sua comunidade."
        ),
    },
    "jornada_fecho": {"titulo": "", "texto": "Uma jornada que forma, conecta e transforma."},
    "st_temas_intro": {
        "titulo": "Temas das peulot",
        "texto": (
            "Os temas dialogam com as diferentes faixas etárias e realidades dos snifim, e cada "
            "madrich tem autonomia para escolher os módulos mais adequados para seu grupo."
        ),
    },
    "st_temas": {
        "titulo": "",
        "texto": (
            "Tnuá: Valores, símbolos, vida em grupo e tradição do Dror.\n"
            "Identidade judaica: Tradições, história, Shoá, chaguim e pensamento judaico.\n"
            "Coletivismo: Grupo, sociedade, respeito e força do coletivo.\n"
            "Israel: História, cultura, sociedade e o Estado de Israel.\n"
            "Criatividade: Arte, invenções, soluções e novas formas de pensar.\n"
            "Valores de cidadania: Direitos, meio ambiente, igualdade e ação social."
        ),
    },
    "st_grupos": {
        "titulo": "Os grupos, do mais novo ao mais velho",
        "texto": (
            "Chalutzim: Pioneiros\nGuiborim: Heróis\nTzofim: Exploradores\nSolelim: Construtores"
        ),
    },
}


def _aplicar(apps, de, para):
    BlocoTexto = apps.get_model("core", "BlocoTexto")
    for chave, campo, antigo, novo in TROCAS:
        textos = {"antigo": antigo, "novo": novo}
        BlocoTexto.objects.filter(chave=chave, **{campo: textos[de]}).update(
            **{campo: textos[para]}
        )


def aplicar(apps, schema_editor):
    _aplicar(apps, "antigo", "novo")
    BlocoTexto = apps.get_model("core", "BlocoTexto")
    for chave, campos in NOVOS.items():
        BlocoTexto.objects.get_or_create(chave=chave, defaults=campos)


def desfazer(apps, schema_editor):
    _aplicar(apps, "novo", "antigo")
    BlocoTexto = apps.get_model("core", "BlocoTexto")
    for chave, campos in NOVOS.items():
        BlocoTexto.objects.filter(chave=chave, **campos).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0013_revisao_quem_somos")]

    operations = [migrations.RunPython(aplicar, desfazer)]
