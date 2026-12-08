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
    telefon = models.CharField(max_length=15, blank=True, db_default="")
    data_infiintare = models.DateField(null=True, blank=True)
    # tabelul de legatura (M:N) dintre tipurile de mesaje si departamente
    tipuri_mesaj = models.ManyToManyField(TipMesaj, related_name="departamente", blank=True)
    

    def __str__(self):
        return self.nume