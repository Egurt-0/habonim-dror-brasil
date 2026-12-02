"""Modo escuro: a política de privacidade avisa que a escolha de tema fica só no navegador.

A preferência (claro/escuro) é gravada no localStorage do visitante, não é dado pessoal e não
vai para o servidor. Mesmo assim, a política dizia que o site "só guarda cookies necessários":
fica registrado, por transparência. Só troca o texto que continua igual ao original.
"""

from django.db import migrations
from django.utils import timezone

TRECHO = (
    "Não usamos cookies de publicidade, ferramentas de análise de audiência nem rastreadores de "
    "terceiros."
)
TRECHO_NOVO = (
    TRECHO + " Se você escolher o modo claro ou escuro no botão do topo, essa preferência fica "
    "guardada só no seu navegador e não é enviada ao site."
)


def _trocar(apps, de, para):
    BlocoTexto = apps.get_model("core", "BlocoTexto")
    for bloco in BlocoTexto.objects.filter(chave="priv_dados", texto__contains=de):
        if para in bloco.texto:
            continue  # já trocado
        bloco.texto = bloco.texto.replace(de, para, 1)
        bloco.updated_at = timezone.now()
        bloco.save(update_fields=["texto", "updated_at"])


def aplicar(apps, schema_editor):
    _trocar(apps, TRECHO, TRECHO_NOVO)


def desfazer(apps, schema_editor):
    BlocoTexto = apps.get_model("core", "BlocoTexto")
    for bloco in BlocoTexto.objects.filter(chave="priv_dados", texto__contains=TRECHO_NOVO):
        bloco.texto = bloco.texto.replace(TRECHO_NOVO, TRECHO, 1)
        bloco.save(update_fields=["texto", "updated_at"])


class Migration(migrations.Migration):
    dependencies = [("core", "0018_dados_do_cliente")]

    operations = [migrations.RunPython(aplicar, desfazer)]
