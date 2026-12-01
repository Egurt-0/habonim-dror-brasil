"""Revisão do cliente (dez/2026), página Participe (antes "Contribua").

Texto "Como apoiar", as 4 formas de participar (cartões com botão) e a frase de fechamento.
Cada botão é um bloco "<chave>_link" (título = texto do botão; texto = endereço https:// ou
e-mail). Os e-mails da Casa de Cultura Nacional e do guizbar artzit ainda não chegaram: os
blocos nascem vazios e os botões ficam escondidos até alguém preencher no painel.
Os blocos antigos kh_contribua e kh_vinho continuam no banco, só não aparecem mais.
"""

from django.db import migrations

NOVOS = {
    "participe_intro": {
        "titulo": "Como apoiar o Habonim Dror Brasil",
        "texto": (
            "Sustentar uma rede de dez snifim, viabilizar um Shnat por ano, realizar machanot "
            "centrais e manter processos contínuos de formação de madrichim exige investimento e "
            "compromisso coletivo.\n\n"
            "Apoiar o Dror é investir na educação judaica, na formação de jovens lideranças e no "
            "fortalecimento das comunidades judaicas em todo o Brasil. As contribuições ajudam a "
            "manter as atividades dos snifim, ampliar o acesso às experiências educativas e "
            "oferecer bolsas para que nenhum jovem deixe de participar de uma machané ou do Shnat "
            "por razões financeiras."
        ),
    },
    "participe_formas": {
        "titulo": "",
        "texto": "Existem várias maneiras de fazer parte dessa construção:",
    },
    "participe_conhecer": {
        "titulo": "Quero conhecer mais e participar",
        "texto": (
            "Encontre o snif mais próximo, conheça nossa proposta educativa e descubra como você "
            "ou sua família podem fazer parte dessa história."
        ),
    },
    "participe_conhecer_link": {
        "titulo": "Mande uma mensagem no Instagram",
        "texto": "https://ig.me/m/habonim_dror_brasil",
    },
    "participe_casas_cultura": {
        "titulo": "Quero participar das Casas de Cultura",
        "texto": (
            "As Casas de Cultura são espaços de encontro, convivência e construção comunitária. "
            "Participe das iniciativas locais ou nacionais, proponha atividades e ajude a "
            "fortalecer essa rede de relações."
        ),
    },
    "participe_casas_cultura_link": {
        "titulo": "Escreva para a Casa de Cultura Nacional",
        "texto": "",
    },
    "participe_vinho": {
        "titulo": "Quero comprar vinho do Dror",
        "texto": (
            "Ao comprar nossos vinhos, você também contribui para a sustentabilidade financeira "
            "do movimento e apoia a continuidade dos nossos projetos."
        ),
    },
    "participe_vinho_link": {"titulo": "Peça o vinho por e-mail", "texto": ""},
    "participe_contribuir": {
        "titulo": "Quero contribuir financeiramente",
        "texto": (
            "Faça uma doação para apoiar o snif da sua cidade ou contribuir com os projetos "
            "nacionais do movimento. Cada contribuição ajuda a manter e ampliar nosso trabalho."
        ),
    },
    "participe_contribuir_link": {"titulo": "Fale sobre sua doação por e-mail", "texto": ""},
    "participe_fecho": {
        "titulo": "O Dror é construído coletivamente.",
        "texto": (
            "Cada doação, encontro, iniciativa e vínculo ajuda a manter viva uma rede que conecta "
            "gerações e comunidades de norte a sul do Brasil."
        ),
    },
}


def aplicar(apps, schema_editor):
    BlocoTexto = apps.get_model("core", "BlocoTexto")
    for chave, campos in NOVOS.items():
        BlocoTexto.objects.get_or_create(chave=chave, defaults=campos)


def desfazer(apps, schema_editor):
    BlocoTexto = apps.get_model("core", "BlocoTexto")
    for chave, campos in NOVOS.items():
        BlocoTexto.objects.filter(chave=chave, **campos).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0016_revisao_kehila_hd")]

    operations = [migrations.RunPython(aplicar, desfazer)]
