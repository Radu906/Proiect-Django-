from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.db.models import F, Q
from django.utils import timezone
from django.conf import settings
from django.urls import reverse
from django.contrib.auth.models import AbstractUser


class Ambalaj(models.Model):
    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(nivel_rezistenta__lte=10) & models.Q(nivel_rezistenta__gte=1),
                name='limite_rezista_ambalaj',
                violation_error_message="Nivelul de rezistenta trebuie sa fie intre 1 si 10 inclusiv!"
            )
        ]
    nume=models.CharField(max_length=200, unique=True)
    culoare=models.CharField(max_length=100, null=True)
    nivel_rezistenta=models.PositiveIntegerField(
        help_text="Valori intre 1 si 10. Un numar mai mare indica rezistenta mai mare",
        null=True
    )
    descriere = models.TextField(null=True)

    def __str__(self):
        return f"{self.nume}: {self.culoare}"


class Categorie(models.Model):
    nume = models.CharField(
        max_length=50,
        unique=True,
        help_text="Numele categoriei, de exemplu „Tricouri”.",
        error_messages={
            "unique": "Exista deja o categorie cu acest nume.",
            "max_length": "Numele categoriei poate avea cel mult 50 de caractere.",
        },
    )
    descriere = models.TextField(null=True, blank=True)
    culoare = models.CharField(
        max_length=7,
        default="#888888",
        help_text="Culoare reprezentativa, in format hex (ex: #1e3a8a), folosita la stilizare.",
    )
    sigla = models.ImageField(
        upload_to="sigle/",
        null=True,
        blank=True,
        help_text="Imaginea (sigla) categoriei. In baza de date se pastreaza doar calea catre fisier.",
    )
    
    icon = models.CharField(
        max_length=50, blank=True, default="",
        help_text="Clasele FontAwesome ale iconului, de exemplu „fa-solid fa-shirt”. Folosit daca nu exista sigla.",
    )

    def get_absolute_url(self):
        return reverse("categorie", args=[self.nume])
    
    ordine_afisare = models.PositiveIntegerField(
        default=0,
        blank=True,
        help_text="Categoriile cu valoare mai mica apar mai sus in meniu.",
    )

    class Meta:
        verbose_name = "categorie"
        verbose_name_plural = "categorii"
        ordering = ["ordine_afisare", "nume"]
        constraints = [
            models.CheckConstraint(
                condition=Q(ordine_afisare__gte=0),
                name="categorie_ordine_nenegativa",
            ),
        ]

    def __str__(self):
        return self.nume


class Brand(models.Model):
    nume = models.CharField(
        max_length=60,
        unique=True,
        error_messages={"unique": "Acest brand exista deja."},
    )
    tara_origine = models.CharField(max_length=50, default="Romania")
    an_infiintare = models.IntegerField(null=True, blank=True)
    site_web = models.URLField(
        null=True,
        blank=True,
        help_text="Adresa completa, cu http:// sau https://.",
    )

    class Meta:
        verbose_name = "brand"
        verbose_name_plural = "branduri"
        ordering = ["nume"]
        constraints = [
            # anul e optional; daca exista, trebuie sa fie >= 1800
            models.CheckConstraint(
                condition=Q(an_infiintare__isnull=True) | Q(an_infiintare__gte=1800),
                name="brand_an_valid",
            ),
        ]

    def __str__(self):
        return self.nume


class Eveniment(models.Model):
    nume = models.CharField(
        max_length=100,
        error_messages={"max_length": "Numele evenimentului este prea lung (maxim 100 de caractere)."},
    )
    descriere = models.TextField(null=True, blank=True)
    data_inceput = models.DateField()
    data_sfarsit = models.DateField()
    reducere_procent = models.FloatField(
        default=0,
        help_text="Reducerea oferita, intre 0 si 100 (%).",
        error_messages={"invalid": "Introdu un numar, de exemplu 15 sau 12.5."},
    )

    class Meta:
        verbose_name = "eveniment"
        verbose_name_plural = "evenimente"
        ordering = ["-data_inceput"]
        indexes = [
            models.Index(fields=["data_inceput"], name="eveniment_inceput_idx"),
            models.Index(fields=["data_sfarsit"], name="eveniment_sfarsit_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(reducere_procent__gte=0) & Q(reducere_procent__lte=100),
                name="eveniment_reducere_0_100",
            ),
            models.CheckConstraint(
                condition=Q(data_sfarsit__gte=F("data_inceput")),
                name="eveniment_sfarsit_dupa_inceput",
            ),
        ]

    def __str__(self):
        return self.nume


class Furnizor(models.Model):
    nume = models.CharField(max_length=80)
    tara = models.CharField(max_length=50)
    email_contact = models.EmailField(
        unique=True,
        null=True,
        blank=True,
        error_messages={
            "invalid": "Introdu o adresa de e-mail valida (ex: nume@firma.ro).",
            "unique": "Exista deja un furnizor cu acest e-mail.",
        },
    )
    termen_livrare_zile = models.PositiveIntegerField(
        default=14,
        help_text="Numarul de zile in care furnizorul livreaza comanda (0–365).",
    )

    class Meta:
        verbose_name = "furnizor"
        verbose_name_plural = "furnizori"
        ordering = ["nume"]
        indexes = [models.Index(fields=["tara"], name="furnizor_tara_idx")]
        constraints = [
            models.CheckConstraint(
                condition=Q(termen_livrare_zile__gte=0) & Q(termen_livrare_zile__lte=365),
                name="furnizor_termen_0_365",
            ),
        ]

    def __str__(self):
        return f"{self.nume} ({self.tara})"


class Produs(models.Model):
    class Gen(models.TextChoices):
        FEMEI = "femei", "Femei"
        BARBATI = "barbati", "Barbati"
        COPII = "copii", "Copii"
        UNISEX = "unisex", "Unisex"

    class Croiala(models.TextChoices):
        SLIM = "slim", "Slim"
        REGULAR = "regular", "Regular"
        OVERSIZE = "oversize", "Oversize"

    nume = models.CharField(
        max_length=100,
        error_messages={
            "blank": "Produsul trebuie sa aiba un nume.",
            "max_length": "Numele produsului poate avea cel mult 100 de caractere.",
        },
    )
    descriere = models.TextField(null=True, blank=True)
    pret = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        error_messages={"invalid": "Pretul trebuie sa fie un numar (ex: 129.90)."},
    )
    data_adaugare = models.DateTimeField(default=timezone.now)
    gen = models.CharField(
        max_length=10,
        choices=Gen.choices,
        default=Gen.UNISEX,
        blank=True,
    )
    croiala = models.CharField(
        max_length=10,
        choices=Croiala.choices,
        default=Croiala.REGULAR,
        help_text="Forma de croi a articolului; util la filtrarea produselor.",
    )
    editie_limitata = models.BooleanField(default=False)
    materiale = ArrayField(
        models.CharField(max_length=30),
        default=list,
        blank=True,
        help_text="Materialele din care e facut produsul, separate prin virgula (ex: bumbac, poliester).",
    )
    
    stoc = models.PositiveIntegerField(
        default=0,
        help_text="Numarul de bucati disponibile. Sub STOC_MIN din setari produsul e marcat ca fiind in stoc limitat.",
    )
    taguri = ArrayField(
        models.CharField(max_length=30),
        default=list,
        blank=True,
        help_text="Cuvinte cheie, separate prin virgula (ex: vara, sport, bumbac).",
    )
    imagine = models.ImageField(
        upload_to="produse/", null=True, blank=True,
        help_text="Imaginea produsului. Daca lipseste, se afiseaza „imagine indisponibila”.",
    )

    categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT, related_name="produse")
    brand = models.ForeignKey(Brand, on_delete=models.PROTECT, related_name="produse")
    evenimente = models.ManyToManyField(Eveniment, blank=True, related_name="produse")
    furnizori = models.ManyToManyField(Furnizor, blank=True, related_name="produse")

    class Meta:
        verbose_name = "produs"
        verbose_name_plural = "produse"
        ordering = ["nume"]
        indexes = [
            models.Index(fields=["nume"], name="produs_nume_idx"),
            models.Index(fields=["pret"], name="produs_pret_idx"),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(pret__gt=0), name="produs_pret_pozitiv"),
        ]

    def __str__(self):
        return self.nume
    
    def get_absolute_url(self):
        return reverse("produs", args=[self.pk])

    @property
    def stoc_limitat(self):
        return self.stoc < settings.STOC_MIN


class Varianta(models.Model):
    class Marime(models.TextChoices):
        XS = "XS", "XS"
        S = "S", "S"
        M = "M", "M"
        L = "L", "L"
        XL = "XL", "XL"
        XXL = "XXL", "XXL"

    produs = models.ForeignKey(Produs, on_delete=models.CASCADE, related_name="variante")
    marime = models.CharField(max_length=3, choices=Marime.choices)
    culoare = models.CharField(max_length=30)
    stoc = models.IntegerField(
        default=0,
        help_text="Numarul de bucati disponibile pentru aceasta marime si culoare.",
    )
    data_aprovizionare = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = "varianta"
        verbose_name_plural = "variante"
        ordering = ["produs", "marime", "culoare"]
        constraints = [
            models.UniqueConstraint(
                fields=["produs", "marime", "culoare"], name="varianta_unica"
            ),
            models.CheckConstraint(condition=Q(stoc__gte=0), name="varianta_stoc_nenegativ"),
        ]

    def __str__(self):
        return f"{self.produs} - {self.marime} - {self.culoare}"
    
    
class TipMesaj(models.Model):
    nume = models.CharField(max_length=30, unique=True)
    zile_minime_asteptare = models.PositiveIntegerField(
        help_text="Numarul minim de zile de asteptare pe care il poate alege utilizatorul pentru acest tip de mesaj.")

    class Meta:
        verbose_name = "tip de mesaj"
        verbose_name_plural = "tipuri de mesaje"

    def __str__(self):
        return self.nume


class Departament(models.Model):
    nume = models.CharField(max_length=60, unique=True)
    locatie = models.CharField(max_length=100, blank=True, db_default="")
    telefon = models.CharField(max_length=15, blank=True, db_default="")
    data_infiintare = models.DateField(null=True, blank=True)
    # seful departamentului: un angajat (poate lipsi)
    sef = models.ForeignKey("Angajat", on_delete=models.SET_NULL, null=True, blank=True,
                            related_name="departamente_conduse")
    # tabelul de legatura (M:N) dintre tipurile de mesaje si departamente
    tipuri_mesaj = models.ManyToManyField(TipMesaj, related_name="departamente", blank=True)
    

    def __str__(self):
        return self.nume
    
    
#Laborator 6
class Utilizator(AbstractUser):
    # AbstractUser are deja: username, first_name (prenume), last_name (nume), email,
    # password (salvat criptat), is_staff, is_active, date_joined.
    telefon = models.CharField(max_length=15, blank=True)
    data_nasterii = models.DateField(null=True, blank=True)
    class Meta:
        verbose_name = "utilizator"
        verbose_name_plural = "utilizatori"

    def __str__(self):
        return self.username


class Profil(models.Model):
    # Datele opționale ale utilizatorului. Daca nu le completeaza, nu se creează niciun rand aici.
    # OneToOne = un utilizator are cel mult un profil
    utilizator = models.OneToOneField(Utilizator, on_delete=models.CASCADE, related_name="profil")
    tara = models.CharField(max_length=50, blank=True)
    judet = models.CharField(max_length=50, blank=True)
    oras = models.CharField(max_length=50, blank=True)
    strada = models.CharField(max_length=100, blank=True)
    cod_postal = models.CharField(max_length=6, blank=True)

    class Meta:
        verbose_name_plural = "profiluri"

    def __str__(self):
        return "Profil " + self.utilizator.username


class Voucher(models.Model):
    utilizator = models.ForeignKey(Utilizator, on_delete=models.CASCADE, null=True, blank=True, related_name="vouchere")
    cod = models.CharField(max_length=20, unique=True)
    reducere_procent = models.PositiveSmallIntegerField(help_text="Valoare între 1 și 100.")
    data_expirare = models.DateField()
    folosit = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(reducere_procent__gte=1, reducere_procent__lte=100),
                                name="voucher_reducere_1_100"),
        ]

    def __str__(self):
        return self.cod


class Comanda(models.Model):
    class Status(models.TextChoices):
        IN_ASTEPTARE = "in_asteptare", "În așteptare"
        IN_PROCESARE = "in_procesare", "În procesare"
        LIVRATA = "livrata", "Livrată"
        ANULATA = "anulata", "Anulată"

    utilizator = models.ForeignKey(Utilizator, on_delete=models.PROTECT, related_name="comenzi")
    voucher = models.OneToOneField(Voucher, on_delete=models.SET_NULL, null=True, blank=True, related_name="comanda")
    data_inregistrare = models.DateTimeField(default=timezone.now)
    prin_curier = models.BooleanField(default=True)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.IN_ASTEPTARE)
    adresa_livrare = models.CharField(max_length=200)
    produse = models.ManyToManyField(Produs, through="ComandaProdus", related_name="comenzi")

    class Meta:
        ordering = ["-data_inregistrare"]

    def __str__(self):
        return "Comanda #" + str(self.pk) + " (" + str(self.utilizator) + ")"


class ComandaProdus(models.Model):
    # Tabelul asociativ comanda - produs: cate bucati si la ce pret (pretul de la momentul comenzii)
    comanda = models.ForeignKey(Comanda, on_delete=models.CASCADE, related_name="linii")
    produs = models.ForeignKey(Produs, on_delete=models.PROTECT, related_name="linii_comanda")
    cantitate = models.PositiveIntegerField(default=1)
    pret_unitar = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        verbose_name_plural = "produse din comenzi"
        constraints = [
            # acelasi produs nu poate aparea de doua ori in aceeasi comanda
            models.UniqueConstraint(fields=["comanda", "produs"], name="comanda_produs_unic"),
            models.CheckConstraint(condition=Q(cantitate__gt=0), name="comanda_cantitate_pozitiva"),
        ]

    def __str__(self):
        return str(self.cantitate) + " x " + str(self.produs)


class Angajat(models.Model):
    utilizator = models.OneToOneField(Utilizator, on_delete=models.CASCADE, related_name="angajat")
    departament = models.ForeignKey(Departament, on_delete=models.PROTECT, related_name="angajati")
    functie = models.CharField(max_length=60)
    salariu = models.DecimalField(max_digits=9, decimal_places=2)
    data_angajare = models.DateField()

    class Meta:
        constraints = [models.CheckConstraint(condition=Q(salariu__gt=0), name="angajat_salariu_pozitiv")]

    def __str__(self):
        return str(self.utilizator) + " - " + self.functie


class Review(models.Model):
    utilizator = models.ForeignKey(Utilizator, on_delete=models.CASCADE, related_name="review_uri")
    produs = models.ForeignKey(Produs, on_delete=models.CASCADE, related_name="review_uri")
    rating = models.PositiveSmallIntegerField(help_text="Nota de la 1 la 5.")
    text = models.TextField(null=True, blank=True)
    data_review = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(rating__gte=1, rating__lte=5), name="review_rating_1_5"),
            # un utilizator poate lasa un singur review pentru acelasi produs
            models.UniqueConstraint(fields=["utilizator", "produs"], name="review_unic_per_produs"),
        ]

    def __str__(self):
        return str(self.produs) + ": " + str(self.rating) + "/5"