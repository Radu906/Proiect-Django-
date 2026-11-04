from django.conf import settings


def date_firma(request):
    """Trimite dictionarul DATE_FIRMA din settings catre toate template-urile, sub numele 'firma'."""
    return {"firma": settings.DATE_FIRMA}