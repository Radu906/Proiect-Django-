from django.core.management.base import BaseCommand

from aplicatie_MagazinHaine.models import Departament, TipMesaj

# fiecare tip de mesaj si numarul minim de zile de asteptare
TIPURI = {"reclamatie": 2, "intrebare": 2, "review": 4, "cerere": 4, "programare": 1}

# fiecare departament si tipurile de mesaje pe care le poate primi
# (seturile se intersecteaza, dar nu sunt identice)
DEPARTAMENTE = {
    "Servicii clienti": ["reclamatie", "intrebare", "programare"],
    "Comenzi": ["reclamatie", "intrebare", "cerere"],
    "QA": ["reclamatie", "review"],
    "Administratie": ["review", "cerere"],
    "Angajari": ["cerere"],
    "Vanzari": ["intrebare", "programare"],
}


class Command(BaseCommand):
    help = "Populeaza TipMesaj, Departament si legatura dintre ele. Se poate rula de mai multe ori."

    def handle(self, *args, **optiuni):
        # 1. tipurile de mesaje (daca exista deja, doar le actualizez numarul de zile)
        for nume in TIPURI:
            TipMesaj.objects.update_or_create(nume=nume, defaults={"zile_minime_asteptare": TIPURI[nume]})

        # 2. departamentele si legatura cu tipurile
        for nume_departament in DEPARTAMENTE:
            departament, creat = Departament.objects.get_or_create(nume=nume_departament)
            departament.tipuri_mesaj.clear()
            for nume_tip in DEPARTAMENTE[nume_departament]:
                tip = TipMesaj.objects.get(nume=nume_tip)
                departament.tipuri_mesaj.add(tip)

        self.stdout.write(self.style.SUCCESS(
            str(TipMesaj.objects.count()) + " tipuri de mesaje, " + str(Departament.objects.count()) + " departamente."))