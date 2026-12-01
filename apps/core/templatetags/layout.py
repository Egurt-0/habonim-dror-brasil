import re
from urllib.parse import quote

from django import template
from django.conf import settings
from django.utils.safestring import mark_safe

register = template.Library()


class GuardarNode(template.Node):
    def __init__(self, nodelist, variavel):
        self.nodelist = nodelist
        self.variavel = variavel

    def render(self, context):
        # O conteúdo já sai escapado pelo autoescape; guardamos como seguro para não escapar 2x.
        context[self.variavel] = mark_safe(self.nodelist.render(context).strip())
        return ""


@register.tag
def guardar(parser, token):
    """Renderiza o trecho uma vez e guarda numa variável, para usar o mesmo bloco em vários lugares.

    Uso: {% guardar as titulo_pagina %}{% block titulo %}{% endblock %}{% endguardar %}
    """
    partes = token.split_contents()
    if len(partes) != 3 or partes[1] != "as":
        raise template.TemplateSyntaxError("Uso: {% guardar as nome %}...{% endguardar %}")
    nodelist = parser.parse(("endguardar",))
    parser.delete_first_token()
    return GuardarNode(nodelist, partes[2])


@register.filter
def absoluta(url):
    """'/static/x.png' → 'https://site/static/x.png'.

    Usa DJANGO_SITE_URL, nunca o Host da requisição (que pode ser forjado).
    """
    if not url or url.startswith(("http://", "https://")):
        return url
    return f"{settings.SITE_URL}{url}"


@register.filter
def itens(texto):
    """Texto de bloco com um item por linha → lista de {"titulo", "texto"}.

    "Tnuá: Valores e símbolos." vira titulo="Tnuá", texto="Valores e símbolos.".
    Linha sem ":" vira só texto. Linhas vazias são ignoradas. Usado nos infográficos de
    cartões (valores na prática, temas das Shichavot Tzeirot…), editáveis pelo painel.
    """
    resultado = []
    for linha in (texto or "").splitlines():
        linha = linha.strip()
        if not linha:
            continue
        titulo, separador, resto = linha.partition(":")
        if separador and resto.strip():
            resultado.append({"titulo": titulo.strip(), "texto": resto.strip()})
        else:
            resultado.append({"titulo": "", "texto": linha})
    return resultado


_EMAIL = re.compile(r"^[^@\s:/?#]+@[^@\s:/?#]+\.[^@\s:/?#]+$")


@register.filter
def destino(endereco, assunto=""):
    """Endereço de botão digitado no painel → {"href", "externo", "email"} ou None.

    - "https://…" vira link para fora (abre em outra aba);
    - "pessoa@dominio.org" vira link de e-mail (com o assunto, se houver);
    - vazio ou qualquer outra coisa ("javascript:", "http://") → None, e o botão some.
    """
    endereco = (endereco or "").strip()
    if endereco.lower().startswith("mailto:"):  # quem cola "mailto:pessoa@..." também funciona
        endereco = endereco[len("mailto:") :]
    if endereco.startswith("https://"):
        return {"href": endereco, "externo": True, "email": ""}
    if _EMAIL.match(endereco):
        href = f"mailto:{endereco}"
        if assunto:
            href += f"?subject={quote(str(assunto))}"
        return {"href": href, "externo": False, "email": endereco}
    return None


@register.filter
def hifen_sem_quebra(texto):
    """Troca o hífen comum pelo que não quebra linha: "e-mail" não vira "e-" / "mail" num botão."""
    return (texto or "").replace("-", "\u2011")
