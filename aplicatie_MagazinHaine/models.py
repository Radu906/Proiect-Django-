from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.db.models import F, Q
from django.utils import timezone



class Ambalaj(models.Model):
    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(nivel_rezistenta__lte=10) & models.Q(nivel_rezistenta__gte=1),
                name='limite_rezista_ambalaj',
                violation_error_message="Nivelul de rezistență trebuie să fie între 1 și 10 inclusiv!"
            )
        ]
    nume=models.CharField(max_length=200, unique=True)
    culoare=models.CharField(max_length=100, null=True)
    nivel_rezistenta=models.PositiveIntegerField(
        help_text="Valori între 1 și 10. Un număr mai mare indică rezistență mai mare",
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
            "unique": "Există deja o categorie cu acest nume.",
            "max_length": "Numele categoriei poate avea cel mult 50 de caractere.",
        },
    )
    descriere = models.TextField(null=True, blank=True)
    culoare = models.CharField(
        max_length=7,
        default="#888888",
        help_text="Culoare reprezentativă, în format hex (ex: #1e3a8a), folosită la stilizare.",
    )
    sigla = models.ImageField(
        upload_to="sigle/",
        null=True,
        blank=True,
        help_text="Imaginea (sigla) categoriei. În baza de date se păstrează doar calea către fișier.",
    )
    ordine_afisare = models.PositiveIntegerField(
        default=0,
        blank=True,
        help_text="Categoriile cu valoare mai mică apar mai sus în meniu.",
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
        error_messages={"unique": "Acest brand există deja."},
    )
    tara_origine = models.CharField(max_length=50, default="România")
    an_infiintare = models.IntegerField(null=True, blank=True)
    site_web = models.URLField(
        null=True,
        blank=True,
        help_text="Adresa completă, cu http:// sau https://.",
    )

    class Meta:
        verbose_name = "brand"
        verbose_name_plural = "branduri"
        ordering = ["nume"]
        constraints = [
            # anul e opțional; dacă există, trebuie să fie >= 1800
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
        help_text="Reducerea oferită, între 0 și 100 (%).",
        error_messages={"invalid": "Introdu un număr, de exemplu 15 sau 12.5."},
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
            "invalid": "Introdu o adresă de e-mail validă (ex: nume@firma.ro).",
            "unique": "Există deja un furnizor cu acest e-mail.",
        },
    )
    termen_livrare_zile = models.PositiveIntegerField(
        default=14,
        help_text="Numărul de zile în care furnizorul livrează comanda (0–365).",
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
        BARBATI = "barbati", "Bărbați"
        COPII = "copii", "Copii"
        UNISEX = "unisex", "Unisex"

    class Croiala(models.TextChoices):
        SLIM = "slim", "Slim"
        REGULAR = "regular", "Regular"
        OVERSIZE = "oversize", "Oversize"

    nume = models.CharField(
        max_length=100,
        error_messages={
            "blank": "Produsul trebuie să aibă un nume.",
            "max_length": "Numele produsului poate avea cel mult 100 de caractere.",
        },
    )
    descriere = models.TextField(null=True, blank=True)
    pret = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        error_messages={"invalid": "Prețul trebuie să fie un număr (ex: 129.90)."},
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
        help_text="Materialele din care e făcut produsul, separate prin virgulă (ex: bumbac, poliester).",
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
        help_text="Numărul de bucăți disponibile pentru această mărime și culoare.",
    )
    data_aprovizionare = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = "variantă"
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