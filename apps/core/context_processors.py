from django.urls import reverse

from apps.contas.services import ja_escolheu_entrada

from . import imagens
from .movimento import anos_de_movimento, com_anos
from .selectors import blocos

SLOGAN_PADRAO = "{anos} anos formando líderes, construindo comunidade e conectando gerações."


def logos():
    """Arquivos oficiais em static/img/logos/ (None quando o arquivo não existe).

    - semel: estrela vermelha, usada no topo (sobre branco)
    - semel_branco: estrela branca, usada sobre foto ou vermelho
    - completo: estrela + "Habonim Dror Brasil"
    - icone: semel no círculo vermelho, ícone da aba
    """
    return {
        "semel": imagens.achar("img/logos/semel"),
        "semel_branco": imagens.achar("img/logos/semel-branco"),
        "completo": imagens.achar("img/logos/logo-completo"),
        "icone": imagens.achar("img/logos/semel-circulo"),
    }


def _item(rotulo, url, request):
    return {"rotulo": rotulo, "url": url, "atual": request.path == url}


def menu(request):
    """Menu do topo (e do rodapé), no esqueleto da revisão do cliente (dez/2026).

    Item com "filhos" vira submenu (o rótulo abre a lista); hoje nenhum usa.
    """
    return [
        _item("Início", reverse("core:home"), request),
        _item("Quem somos", reverse("movimento:quem_somos"), request),
        _item("Processo educativo", reverse("movimento:processo_educativo"), request),
        _item("Atividades", reverse("movimento:atividades"), request),
        _item("Snifim", reverse("snifim:lista"), request),
        _item("Kehilá HD", reverse("movimento:kehila"), request),
        _item("Participe", reverse("movimento:participe"), request),
        _item("Glossário", reverse("glossario:lista"), request),
    ]


def site(request):
    textos = blocos("slogan", "instagram_nacional")
    return {
        "menu": menu(request),
        "ja_escolheu_entrada": ja_escolheu_entrada(request),
        "slogan": textos["slogan"].titulo or com_anos(SLOGAN_PADRAO),
        # Bloco "instagram_nacional": só o usuário, sem @. Vazio, o link some do rodapé.
        "instagram_nacional": textos["instagram_nacional"].titulo.strip().lstrip("@"),
        "anos_de_movimento": anos_de_movimento(),
        "logos": logos(),
        # Imagem dos links compartilhados (WhatsApp, Instagram…): static/img/compartilhar.jpg,
        # de preferência 1200×630; sem ela, a logo completa.
        "imagem_compartilhar": imagens.achar("img/compartilhar") or logos()["completo"],
    }
