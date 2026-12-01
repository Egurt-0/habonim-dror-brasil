from .models import EtapaJornada, Numero, Pilar, ReferenciaPedagogica, Tochnit


def pilares():
    return Pilar.objects.all()


def referencias_pedagogicas():
    return ReferenciaPedagogica.objects.all()


def tochniot():
    return Tochnit.objects.all()


def numeros():
    return Numero.objects.all()


def numeros_de_quem_somos():
    return Numero.objects.filter(em_quem_somos=True)


def numeros_em_destaque():
    return Numero.objects.filter(destaque=True)


def etapas_da_jornada():
    return EtapaJornada.objects.all()
