"""Revisão do cliente (dez/2026), página Kehilá HD.

- Casa de Cultura Nacional, Dror Ontem e Hoje e Censo: textos novos, cada um com um botão
  para fora do site. O botão é um bloco "<chave>_link": título = texto do botão,
  texto = endereço (https://). Editável no painel; vazio, o botão some.
- Política de privacidade: os links para fora (Censo no Google Forms, sites parceiros) entram
  no parágrafo sobre serviços de terceiros. O site continua sem coletar nada disso.

Só troca o texto que continua igual ao original (não mexe em edição feita no admin).
"""

from django.db import migrations
from django.utils import timezone

PRIV_ANTIGO = (
    "Não vendemos nem alugamos dados pessoais. Os dados ficam em servidores contratados para "
    "hospedar o site. Quando as doações online estiverem disponíveis, o pagamento será feito "
    "diretamente no site do processador de pagamento: os dados do cartão não passam pelo nosso "
    "servidor.\n\n"
    "Os links para o Instagram dos snifim levam a um serviço de terceiros, que tem sua própria "
    "política de privacidade."
)

PRIV_NOVO = (
    "Não vendemos nem alugamos dados pessoais. Os dados ficam em servidores contratados para "
    "hospedar o site. Quando as doações online estiverem disponíveis, o pagamento será feito "
    "diretamente no site do processador de pagamento: os dados do cartão não passam pelo nosso "
    "servidor.\n\n"
    "Os links para o Instagram, para o formulário do Censo (Google Forms) e para os sites de "
    "instituições parceiras levam a serviços de terceiros, que têm suas próprias políticas de "
    "privacidade. O que você preencher ou fizer nesses serviços fica com eles: o nosso site não "
    "recebe nem guarda esses dados."
)

NOVOS = {
    "kh_casa_cultura": {
        "titulo": "Casa de Cultura Nacional",
        "texto": (
            "A Casa de Cultura Nacional Yitzhak Rabin é um espaço de articulação, fortalecimento "
            "e desenvolvimento de iniciativas culturais, educativas e comunitárias ligadas ao "
            "Habonim Dror Brasil.\n\n"
            "Aberta em março de 2026, nasceu para conectar e fortalecer as Casas de Cultura "
            "existentes em diferentes cidades, apoiar institucional e estrategicamente o "
            "movimento e ampliar sua atuação em âmbito nacional.\n\n"
            "Sua missão é fortalecer os vínculos entre as comunidades judaicas, apoiar os "
            "snifim, promover encontros e projetos conjuntos e construir pontes com instituições "
            "parceiras e com o Habonim Dror mundial.\n\n"
            "A Casa também atua na promoção do diálogo, no enfrentamento ao antissemitismo e a "
            "todas as formas de racismo, na defesa da justiça social e na construção de uma "
            "comunidade judaica plural, participativa e comprometida com a sociedade brasileira."
        ),
    },
    "kh_casa_cultura_link": {
        "titulo": "Conheça a Casa de Cultura Nacional Yitzhak Rabin e suas iniciativas",
        "texto": "https://www.dror-br-il.org/casa-de-cultura-nacional/",
    },
    "kh_dror_ontem_e_hoje": {
        "titulo": "Dror Ontem e Hoje",
        "texto": (
            "A ONG Dror Ontem e Hoje foi criada originalmente para organizar as comemorações dos "
            "60 anos da Aliah do Brasil e da fundação do Kibutz Bror Chail. Desde então, "
            "dedica-se à preservação da memória e da história do movimento, por meio do "
            "restauro, da digitalização e da organização de documentos históricos, da coleta de "
            "depoimentos, da publicação de livros e da promoção de encontros e seminários.\n\n"
            "Atualmente, a ONG vive uma nova fase, fortalecendo sua colaboração com o Habonim "
            "Dror Brasil, apoiando a absorção de novos olim e renovando sua liderança com "
            "integrantes de diferentes gerações do movimento. Entre suas iniciativas está o "
            "desenvolvimento do portal institucional e do acervo digital, que reúnem documentos, "
            "registros e memórias para preservar e compartilhar a trajetória do Dror, "
            "aproximando gerações e mantendo viva a história do movimento."
        ),
    },
    "kh_dror_ontem_e_hoje_link": {
        "titulo": "Conheça o site da Dror Ontem e Hoje",
        "texto": "https://dror-br-il.org/",
    },
    "kh_censo_link": {
        "titulo": "Preencha o censo",
        "texto": "https://forms.gle/VFDsDvQ1jTph57vK9",
    },
}

CENSO = {
    "titulo": "Faça parte da rede Habonim Dror!",
    "texto": (
        "Você já fez parte do Habonim Dror? Queremos manter essa história viva e construir novos "
        "capítulos juntos!\n\n"
        "Preencha nosso censo para se reconectar ao movimento, atualizar seus contatos e fazer "
        "parte da rede de bogrim e ex-chaverim.\n\n"
        "O Dror não termina quando acaba sua trajetória como chanich ou madrich. Os vínculos que "
        "construímos são para a vida toda!\n\n"
        "Preencha o censo e siga conectado à nossa rede. Tem sempre um lugar para você no Dror!"
    ),
}


def aplicar(apps, schema_editor):
    BlocoTexto = apps.get_model("core", "BlocoTexto")
    for chave, campos in NOVOS.items():
        BlocoTexto.objects.get_or_create(chave=chave, defaults=campos)
    # O Censo já existia, vazio (escondido): só preenche se ninguém escreveu nada.
    BlocoTexto.objects.filter(chave="kh_censo", texto="").update(**CENSO)
    BlocoTexto.objects.filter(chave="priv_compartilhamento", texto=PRIV_ANTIGO).update(
        texto=PRIV_NOVO, updated_at=timezone.now()
    )


def desfazer(apps, schema_editor):
    BlocoTexto = apps.get_model("core", "BlocoTexto")
    for chave, campos in NOVOS.items():
        BlocoTexto.objects.filter(chave=chave, **campos).delete()
    BlocoTexto.objects.filter(chave="kh_censo", **CENSO).update(titulo="Censo", texto="")
    BlocoTexto.objects.filter(chave="priv_compartilhamento", texto=PRIV_NOVO).update(
        texto=PRIV_ANTIGO
    )


class Migration(migrations.Migration):
    dependencies = [("core", "0015_revisao_atividades")]

    operations = [migrations.RunPython(aplicar, desfazer)]
