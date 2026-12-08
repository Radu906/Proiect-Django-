from django.conf import settings
from .models import Categorie


def date_firma(request):
    """Trimite dictionarul DATE_FIRMA din settings catre toate template-urile, sub numele 'firma'."""
    return {"firma": settings.DATE_FIRMA}


def categorii_meniu(request):
    """Doar categoriile care au cel putin un produs; se actualizeaza automat."""
    return {"categorii_meniu": Categorie.objects.filter(produse__isnull=False).distinct()}