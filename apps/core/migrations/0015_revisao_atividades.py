"""Revisão do cliente (dez/2026), página Atividades: Sábados, Machanot locais e centrais.

A Shnat ficou como estava ("ok" no documento do cliente). Cria os blocos "Como participar?"
das machanot. Só troca o texto que continua igual ao original (não mexe no admin).
"""

from django.db import migrations

SABADOS_ANTIGO = (
    "Todos os sábados, os snifim do Habonim Dror abrem suas portas para as peulot, criando um "
    "espaço contínuo de convivência, educação e pertencimento.\n\n"
    "Para muitas crianças e adolescentes em diferentes regiões do país, esse é o principal ou "
    "único espaço de educação judaica não formal ao qual têm acesso. É uma experiência que "
    "acontece fora do currículo de uma escola judaica e sem depender de mensalidade ou "
    "matrícula formal.\n\n"
    "Em média, 400 chaverim participam semanalmente dessas atividades em todo o Brasil."
)

SABADOS_NOVO = (
    "Aos sábados, os snifim do Habonim Dror abrem suas portas para as peulot, criando um espaço "
    "contínuo de convivência, educação e pertencimento.\n\n"
    "Para muitas crianças e adolescentes em diferentes regiões do país, esse é o principal ou "
    "único espaço de educação judaica não formal ao qual têm acesso. É uma experiência que "
    "acontece fora do currículo de uma escola judaica e sem depender de mensalidade ou "
    "matrícula formal.\n\n"
    "Em média, 400 chaverim participam das atividades do Dror em todo o Brasil."
)

LOCAIS_ANTIGO = (
    "Os acampamentos organizados por cada snif aprofundam, de maneira vivencial e intensiva, os "
    "processos trabalhados ao longo do ano.\n\n"
    "Além de ampliar as experiências educativas, as machanot fortalecem o vínculo entre o "
    "chanich, sua kvutzá e sua comunidade local. Para muitos jovens, também representam a "
    "primeira experiência de convivência coletiva prolongada fora de casa."
)

LOCAIS_NOVO = (
    "Experiências de alguns dias em que cada grupo sai da rotina dos sábados para viver "
    "intensamente o Dror. Com jogos, atividades educativas, natureza e convivência, as machanot "
    "fortalecem os vínculos do grupo e criam memórias que fazem parte da trajetória de cada "
    "chanich."
)

CENTRAIS_ANTIGO = (
    "Diferentemente das machanot locais, as machanot centrais reúnem chaverim de diferentes "
    "snifim em uma mesma experiência nacional.\n\n"
    "É nesses encontros que a dimensão nacional da tnuá se torna concreta. Um chanich do Recife "
    "acampa ao lado de um chanich de Porto Alegre, compartilha tzevet, participa das mesmas "
    "peulot e constrói vínculos com jovens de outras partes do país.\n\n"
    "As machanot centrais são, portanto, um dos principais espaços de encontro e construção de "
    "uma identidade nacional comum dentro do movimento."
)

CENTRAIS_NOVO = (
    "Diferentemente das machanot locais, as machanot centrais reúnem chaverim de diferentes "
    "snifim em uma experiência nacional de convivência, aprendizado e construção coletiva.\n\n"
    "É nesses encontros que a dimensão nacional da tnuá ganha vida. Um chaver de Recife está "
    "junto de um de Porto Alegre, compartilha tzevet, participa das mesmas peulot e constrói "
    "amizades que atravessam cidades. São vínculos que não terminam quando a machané acaba: "
    "acompanham os jovens por toda a vida.\n\n"
    "As machanot acontecem em janeiro e julho e fazem parte do Projeto Hagshem, nossa proposta "
    "de formação educativa, judaica e ideológica, com tochniot desenvolvidas de acordo com cada "
    "faixa etária e etapa da trajetória no movimento."
)

# (chave, campo, texto antigo, texto novo)
TROCAS = [
    ("st_sabados", "texto", SABADOS_ANTIGO, SABADOS_NOVO),
    ("st_sabados", "titulo", "Sábados de atividade", "Sábados de atividades"),
    ("st_machanot_locais", "texto", LOCAIS_ANTIGO, LOCAIS_NOVO),
    ("sb_machanot_centrais", "texto", CENTRAIS_ANTIGO, CENTRAIS_NOVO),
]

NOVOS = {
    "st_machanot_locais_participar": {
        "titulo": "Como participar?",
        "texto": (
            "Entre em contato com o snif da sua cidade para conhecer as próximas datas e "
            "inscrições."
        ),
    },
    "sb_machanot_centrais_participar": {
        "titulo": "Como participar?",
        "texto": (
            "Acompanhe o Instagram do Habonim Dror Brasil para conhecer as próximas machanot, "
            "datas e inscrições. É lá que divulgamos as oportunidades de participar dessa "
            "experiência!"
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
    dependencies = [("core", "0014_revisao_processo_educativo")]

    operations = [migrations.RunPython(aplicar, desfazer)]
