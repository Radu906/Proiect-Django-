from django import forms

class ContactForm(forms.Form):
    nume = forms.CharField(max_length=100, label='Nume', required=True)
    email = forms.EmailField(label='Email', required=True)
    mesaj = forms.CharField(widget=forms.Textarea, label='Mesaj', required=True)

import re
from datetime import date

from django import forms
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db.models import Q
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from . import validatori
from .models import Brand, Categorie, Departament, Produs, TipMesaj, Utilizator,Profil

NR_COLOANE = [(1, "1 coloana"), (2, "2 coloane"), (3, "3 coloane")]
# multiplii lui 6 sunt divizibili cu 1, 2 si 3 => grila nu are randuri incomplete
PE_PAGINA = [(n, f"{n} produse") for n in (6, 12, 18, 24)]
DA_NU = [("", "Toate"), ("da", "Da"), ("nu", "Nu")]


def _lista(text):
    return [x.strip().lower() for x in text.split(",") if x.strip()]

def separa_pe_virgula(text):
    """'Bumbac, In' => ['bumbac', 'in']. Folosit la filtrele pentru materiale si taguri."""
    rezultat = []
    for bucata in text.split(","):
        bucata = bucata.strip().lower()
        if bucata != "":
            rezultat.append(bucata)
    return rezultat


def verifica_lista_de_cuvinte(text, nume_camp):
    """Textul trebuie sa fie o lista de cuvinte formate doar din litere, separate prin virgula."""
    if text == "":
        return
    for bucata in text.split(","):
        bucata = bucata.strip()
        if bucata == "" or not bucata.isalpha():
            raise ValidationError(nume_camp + " pot contine doar litere, separate prin virgula.")

# =================== Task 2: filtrare ===================
class FormFiltrare(forms.Form):
    nume = forms.CharField(label="Nume contine", required=False,
                        widget=forms.TextInput(attrs={"placeholder": "ex: tricou"}))
    descriere = forms.CharField(label="Descriere contine", required=False)

    # pretul minim si maxim: camp numeric, deci widget de tip numar
    pret_min = forms.DecimalField(
        label="Pret minim (lei)", required=False, min_value=0, max_digits=8, decimal_places=2,
        widget=forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
        error_messages={"min_value": "Pretul minim nu poate fi negativ.",
                        "invalid": "Introdu un pret minim valid (ex: 99.90).",
                        "max_digits": "Pretul minim are prea multe cifre.",
                        "max_decimal_places": "Pretul minim are cel mult 2 zecimale."})
    pret_max = forms.DecimalField(
        label="Pret maxim (lei)", required=False, min_value=0, max_digits=8, decimal_places=2,
        widget=forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
        error_messages={"min_value": "Pretul maxim nu poate fi negativ.",
                        "invalid": "Introdu un pret maxim valid (ex: 299.90).",
                        "max_digits": "Pretul maxim are prea multe cifre.",
                        "max_decimal_places": "Pretul maxim are cel mult 2 zecimale."})

    # data: widget de tip calendar
    data_min = forms.DateField(label="Adaugat dupa data", required=False,
                            widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
                            error_messages={"invalid": "Data de inceput nu este valida."})
    data_max = forms.DateField(label="Adaugat pana la data", required=False,
                            widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
                            error_messages={"invalid": "Data de sfarsit nu este valida."})

    # campuri cu alegere dintr-o lista: widget de tip select
    gen = forms.ChoiceField(label="Gen", required=False, choices=[("", "Toate")] + Produs.Gen.choices,
                            error_messages={"invalid_choice": "Alege un gen din lista."})
    croiala = forms.ChoiceField(label="Croiala", required=False, choices=[("", "Toate")] + Produs.Croiala.choices,
                                error_messages={"invalid_choice": "Alege o croiala din lista."})
    editie_limitata = forms.ChoiceField(label="Editie limitata", required=False, choices=DA_NU,
                                        error_messages={"invalid_choice": "Alege Da, Nu sau Toate."})
    imagine = forms.ChoiceField(label="Imagine", required=False,
                                choices=[("", "Toate"), ("da", "Doar cu imagine"), ("nu", "Doar fara imagine")],
                                error_messages={"invalid_choice": "Alege o varianta din lista."})

    materiale = forms.CharField(label="Materiale", required=False,
                                widget=forms.TextInput(attrs={"placeholder": "bumbac, in"}))
    stoc_min = forms.IntegerField(label="Stoc minim", required=False, min_value=0,
                                widget=forms.NumberInput(attrs={"min": "0"}),
                                error_messages={"min_value": "Stocul minim nu poate fi negativ.",
                                                "invalid": "Stocul minim trebuie sa fie un numar intreg."})
    taguri = forms.CharField(label="Taguri", required=False,
                            widget=forms.TextInput(attrs={"placeholder": "vara, sport"}))

    # campuri legate de alte tabele (chei straine): lista se ia din baza de date
    categorie = forms.ModelChoiceField(label="Categorie", required=False, queryset=Categorie.objects.all(),
                                    empty_label="Toate categoriile",
                                    error_messages={"invalid_choice": "Categoria aleasa nu exista."})
    brand = forms.ModelChoiceField(label="Brand", required=False, queryset=Brand.objects.all(),
                                empty_label="Toate brandurile",
                                error_messages={"invalid_choice": "Brandul ales nu exista."})

    # cate produse pe pagina si cate coloane
    pe_pagina = forms.TypedChoiceField(label="Produse pe pagina", required=False, choices=PE_PAGINA,
                                    coerce=int, empty_value=None,
                                    error_messages={"invalid_choice": "Alege 6, 12, 18 sau 24 de produse pe pagina."})
    coloane = forms.TypedChoiceField(label="Coloane", required=False, choices=NR_COLOANE,
                                    coerce=int, empty_value=None, initial=3,
                                    error_messages={"invalid_choice": "Alege 1, 2 sau 3 coloane."})

    def __init__(self, *args, categorie_fixa=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.categorie_fixa = categorie_fixa
        self.fields["pe_pagina"].initial = settings.PROD_PER_PAG

        # pe pagina unei categorii, campul "categorie" este ascuns si doar pentru citire
        if categorie_fixa is not None:
            self.fields["categorie"].widget = forms.HiddenInput(attrs={"readonly": "readonly"})
            self.fields["categorie"].initial = categorie_fixa.pk

    # ---------- validari pe cate un camp (clean_<numele campului>) ----------
    def clean_nume(self):
        nume = self.cleaned_data["nume"].strip()
        if nume != "" and len(nume) < 2:
            raise ValidationError("Textul cautat in nume trebuie sa aiba cel putin 2 caractere.")
        return nume

    def clean_materiale(self):
        materiale = self.cleaned_data["materiale"].strip()
        verifica_lista_de_cuvinte(materiale, "Materialele")
        return materiale

    def clean_taguri(self):
        taguri = self.cleaned_data["taguri"].strip()
        verifica_lista_de_cuvinte(taguri, "Tagurile")
        return taguri

    def clean_data_max(self):
        data_max = self.cleaned_data["data_max"]
        if data_max is not None and data_max > date.today():
            raise ValidationError("Data de sfarsit nu poate fi in viitor.")
        return data_max

    def clean_categorie(self):
        categorie = self.cleaned_data["categorie"]
        # Verificarea se face pe server, pentru ca cineva poate modifica valoarea
        # campului ascuns din "Inspect element" inainte sa trimita formularul.
        if self.categorie_fixa is not None:
            if categorie is not None and categorie != self.categorie_fixa:
                raise ValidationError("Categoria nu poate fi modificata pe aceasta pagina: se filtreaza doar in „"
                                    + self.categorie_fixa.nume + "”.")
            return self.categorie_fixa
        return categorie

    # ---------- validare care compara mai multe campuri ----------
    def clean(self):
        date_curate = super().clean()
        pret_min = date_curate.get("pret_min")
        pret_max = date_curate.get("pret_max")
        if pret_min is not None and pret_max is not None and pret_min > pret_max:
            self.add_error("pret_max", "Pretul maxim trebuie sa fie mai mare sau egal cu pretul minim.")

        data_min = date_curate.get("data_min")
        data_max = date_curate.get("data_max")
        if data_min is not None and data_max is not None and data_min > data_max:
            self.add_error("data_max", "Data de sfarsit nu poate fi inaintea celei de inceput.")
        return date_curate

    # ---------- aplicarea filtrelor: cate un if pentru fiecare camp ----------
    def filtreaza(self, produse):
        d = self.cleaned_data

        if d.get("nume"):
            produse = produse.filter(nume__icontains=d["nume"])
        if d.get("descriere"):
            produse = produse.filter(descriere__icontains=d["descriere"].strip())
        if d.get("pret_min") is not None:
            produse = produse.filter(pret__gte=d["pret_min"])
        if d.get("pret_max") is not None:
            produse = produse.filter(pret__lte=d["pret_max"])
        if d.get("data_min"):
            produse = produse.filter(data_adaugare__date__gte=d["data_min"])
        if d.get("data_max"):
            produse = produse.filter(data_adaugare__date__lte=d["data_max"])
        if d.get("gen"):
            produse = produse.filter(gen=d["gen"])
        if d.get("croiala"):
            produse = produse.filter(croiala=d["croiala"])
        if d.get("editie_limitata") == "da":
            produse = produse.filter(editie_limitata=True)
        if d.get("editie_limitata") == "nu":
            produse = produse.filter(editie_limitata=False)
        if d.get("imagine") == "da":
            produse = produse.exclude(imagine__isnull=True).exclude(imagine="")
        if d.get("imagine") == "nu":
            produse = produse.filter(Q(imagine__isnull=True) | Q(imagine=""))
        if d.get("materiale"):
            # produsul trebuie sa aiba TOATE materialele cerute
            produse = produse.filter(materiale__contains=separa_pe_virgula(d["materiale"]))
        if d.get("stoc_min") is not None:
            produse = produse.filter(stoc__gte=d["stoc_min"])
        if d.get("taguri"):
            produse = produse.filter(taguri__contains=separa_pe_virgula(d["taguri"]))
        if d.get("categorie"):
            produse = produse.filter(categorie=d["categorie"])
        if d.get("brand"):
            produse = produse.filter(brand=d["brand"])
        return produse


# =================== Task 3: contact ===================
class FormContact(forms.Form):
    NESELECTAT = "neselectat"

    nume = forms.CharField(
        label="Nume", max_length=10,
        validators=[validatori.incepe_cu_majuscula_si_litere, validatori.majuscula_dupa_separator],
        error_messages={"required": "Numele este obligatoriu.", "max_length": "Numele poate avea cel mult 10 caractere."})
    prenume = forms.CharField(
        label="Prenume", max_length=30, required=False,
        help_text="Prenumele pot fi separate prin spatiu sau liniuta (ex: Ana-Maria sau Ion Mihai).",
        validators=[validatori.incepe_cu_majuscula_si_litere, validatori.majuscula_dupa_separator],
        error_messages={"max_length": "Prenumele poate avea cel mult 30 de caractere."})
    cnp = forms.CharField(
        label="CNP", required=False, min_length=13, max_length=13,
        widget=forms.TextInput(attrs={"inputmode": "numeric", "maxlength": "13", "autocomplete": "off"}),
        error_messages={"min_length": "CNP-ul trebuie sa aiba exact 13 caractere.",
                        "max_length": "CNP-ul trebuie sa aiba exact 13 caractere."})
    data_nasterii = forms.DateField(
        label="Data nasterii", widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        error_messages={"required": "Data nasterii este obligatorie.", "invalid": "Data nasterii nu este valida."})
    email = forms.EmailField(
        label="E-mail",
        error_messages={"required": "E-mailul este obligatoriu.", "invalid": "Introdu o adresa de e-mail valida."})
    confirmare_email = forms.EmailField(
        label="Confirma e-mailul",
        error_messages={"required": "Confirmarea e-mailului este obligatorie.", "invalid": "Introdu o adresa de e-mail valida."})
    telefon = forms.CharField(
        label="Telefon", required=False,
        help_text="Format: 0712345678 (fara prefix) sau +40712345678 (cu prefixul tarii).",
        validators=[RegexValidator(r"^(\+40|0)\d{9}$", "Telefon invalid. Exemple: 0712345678 sau +40712345678.")])
    tip_mesaj = forms.ChoiceField(
        label="Tip mesaj", initial=NESELECTAT,
        error_messages={"required": "Alege tipul mesajului.", "invalid_choice": "Tipul de mesaj ales nu exista."})
    departament = forms.ChoiceField(
        label="Departament destinatie", initial=NESELECTAT,
        error_messages={"required": "Alege departamentul.", "invalid_choice": "Departamentul ales nu exista."})
    subiect = forms.CharField(
        label="Subiect", max_length=100,
        validators=[validatori.incepe_cu_majuscula_si_litere, validatori.fara_linkuri],
        error_messages={"required": "Subiectul este obligatoriu.", "max_length": "Subiectul poate avea cel mult 100 de caractere."})
    zile_asteptare = forms.IntegerField(
        label="Minim zile asteptare", min_value=0, max_value=30,
        widget=forms.NumberInput(attrs={"min": "0", "max": "30"}),
        help_text=("Pentru review-uri/cereri minimul de zile de asteptare trebuie setat de la 4 incolo, iar pentru "
                "reclamatii/intrebari de la 2 incolo. Maximul e 30. (Cate zile esti dispus sa astepti un raspuns.)"),
        error_messages={"required": "Numarul de zile este obligatoriu.", "invalid": "Introdu un numar natural.",
                        "min_value": "Numarul de zile nu poate fi negativ.",
                        "max_value": "Maximul de zile de asteptare este 30."})
    mesaj = forms.CharField(
        label="Mesaj (semneaza-te la final cu numele tau)", widget=forms.Textarea(attrs={"rows": 6}),
        validators=[validatori.fara_linkuri],
        error_messages={"required": "Mesajul este obligatoriu."})
    imagine1 = forms.ImageField(label="Imagine 1 (optional)", required=False,
                                error_messages={"invalid_image": "Fisierul 1 nu este o imagine valida."})
    imagine2 = forms.ImageField(label="Imagine 2 (optional)", required=False,
                                error_messages={"invalid_image": "Fisierul 2 nu este o imagine valida."})
    imagine3 = forms.ImageField(label="Imagine 3 (optional)", required=False,
                                error_messages={"invalid_image": "Fisierul 3 nu este o imagine valida."})
    gdpr = forms.BooleanField(
        label="Sunt de acord cu prelucrarea datelor personale (GDPR)",
        error_messages={"required": "Trebuie sa iti dai acordul pentru prelucrarea datelor."})
    # camp ascuns, cu un cod generat de mine (vezi validatori.py)
    cod_cerere = forms.CharField(widget=forms.HiddenInput, initial=validatori.genereaza_cod)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # optiunile pentru tip si departament vin din baza de date
        optiuni_tip = [(self.NESELECTAT, "neselectat")]
        for tip in TipMesaj.objects.order_by("pk"):
            optiuni_tip.append((str(tip.pk), tip.nume))
        self.fields["tip_mesaj"].choices = optiuni_tip

        optiuni_departament = [(self.NESELECTAT, "neselectat")]
        for departament in Departament.objects.order_by("nume"):
            optiuni_departament.append((str(departament.pk), departament.nume))
        self.fields["departament"].choices = optiuni_departament   # pentru validare: accepta orice departament existent

        # Ce vede utilizatorul in lista de departamente depinde de tipul ales.
        # JavaScript o schimba cand alegi alt tip, iar aici o setez cand pagina se reincarca dupa o eroare.
        afisate = [(self.NESELECTAT, "neselectat")]
        if self.is_bound and self.data.get("tip_mesaj", "").isdigit():
            for departament in Departament.objects.filter(tipuri_mesaj__pk=self.data["tip_mesaj"]).order_by("nume"):
                afisate.append((str(departament.pk), departament.nume))
        self.fields["departament"].widget.choices = afisate

    # ---------- validari pe cate un camp ----------
    def clean_data_nasterii(self):
        data = self.cleaned_data["data_nasterii"]
        validatori.valideaza_major(data)
        return data

    def clean_cnp(self):
        cnp = self.cleaned_data["cnp"]
        if cnp != "":
            validatori.valideaza_cnp(cnp)
        return cnp

    def clean_email(self):
        email = self.cleaned_data["email"]
        validatori.fara_email_temporar(email)
        return email

    def clean_tip_mesaj(self):
        valoare = self.cleaned_data["tip_mesaj"]
        if valoare == self.NESELECTAT:
            raise ValidationError("Alege un tip de mesaj (nu poate ramane „neselectat”).")
        try:
            return TipMesaj.objects.get(pk=int(valoare))
        except (ValueError, TipMesaj.DoesNotExist):
            raise ValidationError("Tipul de mesaj ales nu exista.")

    def clean_departament(self):
        valoare = self.cleaned_data["departament"]
        if valoare == self.NESELECTAT:
            raise ValidationError("Alege un departament (nu poate ramane „neselectat”).")
        try:
            return Departament.objects.get(pk=int(valoare))
        except (ValueError, Departament.DoesNotExist):
            raise ValidationError("Departamentul ales nu exista.")

    def clean_mesaj(self):
        mesaj = self.cleaned_data["mesaj"]
        lista_cuvinte = validatori.cuvinte(mesaj)

        if len(lista_cuvinte) < 5 or len(lista_cuvinte) > 100:
            raise ValidationError("Mesajul trebuie sa contina intre 5 si 100 de cuvinte (acum are "
                                + str(len(lista_cuvinte)) + ").")

        for cuvant in lista_cuvinte:
            if len(cuvant) > 15:
                raise ValidationError("Un cuvant nu poate avea mai mult de 15 caractere (de exemplu „" + cuvant + "”).")
        return mesaj

    def clean_gdpr(self):
        # Butonul de trimitere este blocat din JavaScript, dar cineva il poate debloca din browser,
        # asa ca verific si pe server.
        if not self.cleaned_data["gdpr"]:
            raise ValidationError("Trebuie sa iti dai acordul pentru prelucrarea datelor.")
        return True

    def clean_cod_cerere(self):
        cod = self.cleaned_data["cod_cerere"]
        validatori.valideaza_cod(cod)
        return cod

    # ---------- validari care compara mai multe campuri ----------
    def clean(self):
        d = super().clean()

        # 1. cele doua e-mailuri trebuie sa fie la fel
        email = d.get("email")
        confirmare = d.get("confirmare_email")
        if email and confirmare and email.lower() != confirmare.lower():
            self.add_error("confirmare_email", "E-mailul si confirmarea e-mailului nu coincid.")

        # 2. mesajul se termina cu numele de familie (semnatura)
        nume = d.get("nume")
        mesaj = d.get("mesaj")
        if nume and mesaj:
            cuvinte_nume = validatori.cuvinte(nume)
            cuvinte_mesaj = validatori.cuvinte(mesaj)
            ultimele = cuvinte_mesaj[-len(cuvinte_nume):]   # ultimele cuvinte din mesaj, cat are numele
            if " ".join(ultimele).lower() != " ".join(cuvinte_nume).lower():
                self.add_error("mesaj", "Mesajul trebuie sa se incheie cu semnatura ta: ultimul cuvant trebuie sa fie „"
                            + nume + "”.")

        # 3. zilele de asteptare nu pot fi sub minimul tipului de mesaj
        tip = d.get("tip_mesaj")
        zile = d.get("zile_asteptare")
        if tip and zile is not None and zile < tip.zile_minime_asteptare:
            self.add_error("zile_asteptare", "Pentru mesajele de tip „" + tip.nume + "” minimul de zile de asteptare este "
                        + str(tip.zile_minime_asteptare) + ".")

        # 4. CNP-ul trebuie sa corespunda cu data nasterii
        cnp = d.get("cnp")
        data = d.get("data_nasterii")
        if cnp and data and validatori.data_din_cnp(cnp) != data:
            self.add_error("cnp", "CNP-ul nu corespunde cu data nasterii introduse.")

        # 5. departamentul ales trebuie sa primeasca tipul ales (cineva poate modifica lista din browser)
        departament = d.get("departament")
        if tip and departament and not departament.tipuri_mesaj.filter(pk=tip.pk).exists():
            self.add_error("departament", "Departamentul „" + departament.nume + "” nu poate primi mesaje de tip „"
                        + tip.nume + "”.")

        # 6. imaginile se adauga in ordine
        if d.get("imagine2") and not d.get("imagine1"):
            self.add_error("imagine2", "Imaginile se adauga in ordine: incarca intai prima imagine.")
        if d.get("imagine3") and not d.get("imagine2"):
            self.add_error("imagine3", "Imaginile se adauga in ordine: incarca intai a doua imagine.")
        return d

    # ---------- pregatirea datelor pentru salvare ----------
    def pregateste_date(self):
        """Intoarce dictionarul care se salveaza in fisierul JSON."""
        from .servicii import mesaj_in_html   # import aici, ca sa nu se incurce importurile intre fisiere

        d = self.cleaned_data
        tip = d["tip_mesaj"]

        # mesajul e urgent daca utilizatorul a ales exact numarul minim de zile de asteptare
        urgent = d["zile_asteptare"] == tip.zile_minime_asteptare

        date_mesaj = {
            "nume": d["nume"],
            "prenume": d["prenume"],
            "cnp": d["cnp"],
            "varsta": validatori.formateaza_varsta(d["data_nasterii"]),   # varsta, in loc de data nasterii
            "email": d["email"],                                          # confirmarea e-mailului nu se salveaza
            "telefon": d["telefon"],
            "tip_mesaj": tip.nume,
            "departament": d["departament"].nume,
            "subiect": d["subiect"],
            "zile_asteptare": d["zile_asteptare"],
            "mesaj": mesaj_in_html(d["mesaj"]),
            "acord_gdpr": d["gdpr"],
            "cod_cerere": d["cod_cerere"],
            "urgent": urgent,
        }
        return date_mesaj
    
# ======================================================================
# Laborator 6: formulare pentru utilizatori
# ======================================================================
# campurile din modelul Profil (sunt optionale)
CAMPURI_PROFIL = ["tara", "judet", "oras", "strada", "cod_postal"]


class FormCuProfil(forms.Form):
    """Clasa de baza pentru formularul de inregistrare si cel de modificare a datelor.
    Contine campurile din Profil si validarile care sunt la fel in ambele formulare."""
    tara = forms.CharField(label="tara", max_length=50, required=False)
    judet = forms.CharField(label="Judet", max_length=50, required=False)
    oras = forms.CharField(label="Oras", max_length=50, required=False)
    strada = forms.CharField(label="Strada si numarul", max_length=100, required=False)
    cod_postal = forms.CharField(label="Cod postal", max_length=6, required=False, help_text="6 cifre.")

    # ---------- validari pe cate un camp ----------
    def clean_telefon(self):
        return validatori.valideaza_telefon(self.cleaned_data["telefon"])

    def clean_data_nasterii(self):
        data = self.cleaned_data["data_nasterii"]
        validatori.valideaza_major(data)   # aceeasi functie ca la formularul de contact (Lab 5)
        return data

    def clean_cod_postal(self):
        cod = self.cleaned_data["cod_postal"].strip()
        validatori.valideaza_cod_postal(cod)
        return cod

    def clean_tara(self):
        tara = self.cleaned_data["tara"].strip()
        validatori.valideaza_doar_litere(tara)
        return tara

    def clean_judet(self):
        judet = self.cleaned_data["judet"].strip()
        validatori.valideaza_doar_litere(judet)
        return judet

    def clean_oras(self):
        oras = self.cleaned_data["oras"].strip()
        validatori.valideaza_doar_litere(oras)
        return oras

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
        # caut alt cont cu acelasi e-mail (mare sau mic nu conteaza)
        alte_conturi = Utilizator.objects.filter(email__iexact=email)
        if self.instance.pk is not None:
            # la modificarea datelor, contul meu are voie sa pastreze e-mailul lui
            alte_conturi = alte_conturi.exclude(pk=self.instance.pk)
        if alte_conturi.exists():
            raise ValidationError("Exista deja un cont cu acest e-mail.")
        return email

    # ---------- ajutoare pentru template ----------
    def campuri_principale(self):
        """Campurile care nu sunt din Profil."""
        lista = []
        for nume in self.fields:
            if nume not in CAMPURI_PROFIL:
                lista.append(self[nume])
        return lista

    def campuri_profil(self):
        lista = []
        for nume in CAMPURI_PROFIL:
            lista.append(self[nume])
        return lista

    # ---------- salvarea profilului ----------
    def salveaza_profil(self, utilizator):
        """Creeaza sau actualizeaza randul din Profil.
        Daca utilizatorul nu a completat nimic si nu are deja profil, nu creez nimic."""
        date_profil = {}
        a_completat = False
        for nume in CAMPURI_PROFIL:
            valoare = self.cleaned_data.get(nume, "")
            date_profil[nume] = valoare
            if valoare != "":
                a_completat = True

        profil = Profil.objects.filter(utilizator=utilizator).first()
        if profil is None and not a_completat:
            return
        if profil is None:
            profil = Profil(utilizator=utilizator)
        for nume in CAMPURI_PROFIL:
            setattr(profil, nume, date_profil[nume])
        profil.save()


class FormInregistrare(FormCuProfil, UserCreationForm):
    # ordinea campurilor in pagina
    field_order = ["username", "first_name", "last_name", "email", "password1", "password2",
                "tara", "judet", "oras", "strada", "cod_postal"]

    class Meta(UserCreationForm.Meta):
        model = Utilizator
        fields = ["username", "first_name", "last_name", "email", "telefon", "data_nasterii"]
        labels = {"username": "Nume utilizator", "first_name": "Prenume", "last_name": "Nume",
                "email": "E-mail", "telefon": "Telefon", "data_nasterii": "Data nasterii"}
        widgets = {"data_nasterii": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # in model aceste campuri sunt optionale (ca sa mearga createsuperuser), dar la inregistrare sunt obligatorii
        for nume in ["first_name", "last_name", "email", "telefon", "data_nasterii"]:
            self.fields[nume].required = True
        self.fields["password1"].label = "Parola"
        self.fields["password2"].label = "Confirma parola"

    def save(self, commit=True):
        utilizator = super().save(commit=commit)   # creeaza utilizatorul (parola se salveaza criptat)
        if commit:
            self.salveaza_profil(utilizator)
        return utilizator


class FormModificare(FormCuProfil, forms.ModelForm):
    class Meta:
        model = Utilizator
        fields = ["first_name", "last_name", "email", "telefon", "data_nasterii"]
        labels = {"first_name": "Prenume", "last_name": "Nume", "email": "E-mail", "telefon": "Telefon",
                "data_nasterii": "Data nasterii"}
        widgets = {"data_nasterii": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for nume in ["first_name", "last_name", "email", "telefon", "data_nasterii"]:
            self.fields[nume].required = True

        # daca utilizatorul are deja profil, valorile lui apar completate in formular
        profil = Profil.objects.filter(utilizator=self.instance).first()
        if profil is not None:
            for nume in CAMPURI_PROFIL:
                self.fields[nume].initial = getattr(profil, nume)

    def save(self, commit=True):
        utilizator = super().save(commit=commit)
        if commit:
            self.salveaza_profil(utilizator)
        return utilizator


class FormLogin(AuthenticationForm):
    # campul in plus fata de formularul de login obisnuit
    ramane_logat = forms.BooleanField(label="tine-ma conectat o zi", required=False)
    error_messages = {
        "invalid_login": "Nume de utilizator sau parola incorecte.",
        "inactive": "Contul este dezactivat.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Nume utilizator"
        self.fields["password"].label = "Parola"