# Functii de validare. Le folosesc la formularul de contact (Lab 5).
# O functie de validare primeste valoarea campului si ridica ValidationError daca ceva nu e bine.
import random
from datetime import date

from django.core.exceptions import ValidationError

VARSTA_MINIMA = 18
DOMENII_TEMPORARE = ["guerillamail.com", "yopmail.com"]


# ------------------------------------------------------------------ varsta
def calculeaza_varsta(data_nasterii, azi=None):
    """Intoarce (ani, luni) impliniti. Zilele nu se numara.
    Exemplu: nascut pe 15.03.1990, azi 20.11.2024 => (34, 8)."""
    if azi is None:
        azi = date.today()

    ani = azi.year - data_nasterii.year
    luni = azi.month - data_nasterii.month

    # daca ziua din luna nu a venit inca, luna curenta nu e implinita
    if azi.day < data_nasterii.day:
        luni = luni - 1

    # daca lunile au iesit negative, inseamna ca ziua de nastere din acest an nu a venit inca
    if luni < 0:
        ani = ani - 1
        luni = luni + 12

    return ani, luni


def valideaza_major(data_nasterii):
    """Persoana trebuie sa aiba cel putin 18 ani."""
    if data_nasterii > date.today():
        raise ValidationError("Data nasterii nu poate fi in viitor.")

    ani, luni = calculeaza_varsta(data_nasterii)
    if ani < VARSTA_MINIMA:
        raise ValidationError("Trebuie sa fii major (sa ai cel putin 18 ani).")


def formateaza_varsta(data_nasterii):
    """Textul salvat in fisier in loc de data nasterii, de exemplu '34 de ani si 8 luni'."""
    ani, luni = calculeaza_varsta(data_nasterii)

    # in romana se spune "1 an", "5 ani", dar "20 de ani"
    if ani == 1:
        text_ani = "1 an"
    elif ani >= 20:
        text_ani = str(ani) + " de ani"
    else:
        text_ani = str(ani) + " ani"

    if luni == 1:
        text_luni = "1 luna"
    else:
        text_luni = str(luni) + " luni"

    return text_ani + " si " + text_luni


# ------------------------------------------------------------------ Lab 6: telefon, cod postal, nume de loc
def valideaza_telefon(telefon):
    """Telefon romanesc: 0712345678 sau +40712345678. Spatiile, punctele si cratimele se ignora.
    Intoarce numarul curarat (fara spatii)."""
    curat = ""
    for caracter in telefon:
        if caracter != " " and caracter != "." and caracter != "-":
            curat = curat + caracter

    corect = False
    if curat.startswith("+40") and len(curat) == 12 and curat[1:].isdigit():
        corect = True
    if curat.startswith("0") and len(curat) == 10 and curat.isdigit():
        corect = True

    if not corect:
        raise ValidationError("Telefon invalid. Exemple: 0712345678 sau +40712345678.")
    return curat


def valideaza_cod_postal(cod):
    """Codul postal are exact 6 cifre. Poate ramane gol."""
    if cod == "":
        return
    if len(cod) != 6 or not cod.isdigit():
        raise ValidationError("Codul postal trebuie sa aiba exact 6 cifre.")


def valideaza_doar_litere(text):
    """Pentru tara, judet, oras: doar litere, spatii și cratime (ex: Cluj-Napoca). Poate ramane gol."""
    if text == "":
        return
    if not text[0].isalpha():
        raise ValidationError("Trebuie sa inceapa cu o litera.")
    for caracter in text:
        if not caracter.isalpha() and caracter != " " and caracter != "-":
            raise ValidationError("Poate contine doar litere, spatii si cratime.")





# ------------------------------------------------------------------ nume si texte
def incepe_cu_majuscula_si_litere(text):
    """Textul incepe cu litera mare si are doar litere, spatii si cratime."""
    if text == "":
        return  # prenumele poate ramane gol

    if not text[0].isupper():
        raise ValidationError("Textul trebuie sa inceapa cu litera mare.")

    for caracter in text:
        if not caracter.isalpha() and caracter != " " and caracter != "-":
            raise ValidationError("Textul poate contine doar litere, spatii si cratime.")


def majuscula_dupa_separator(text):
    """Dupa un spatiu sau o cratima trebuie sa urmeze litera mare (ex: Ana-Maria)."""
    for i in range(len(text) - 1):
        caracter = text[i]
        urmatorul = text[i + 1]
        if caracter == " " or caracter == "-":
            if urmatorul.isalpha() and not urmatorul.isupper():
                raise ValidationError("Dupa spatiu sau cratima trebuie sa urmeze o litera mare (ex: Ana-Maria).")


def cuvinte(text):
    """Imparte textul in cuvinte. Un cuvant e un sir de litere sau cifre,
    iar orice alt caracter (spatiu, virgula, punct) separa cuvintele."""
    lista = []
    cuvant = ""
    for caracter in text:
        if caracter.isalnum():
            cuvant = cuvant + caracter
        else:
            if cuvant != "":
                lista.append(cuvant)
            cuvant = ""
    if cuvant != "":
        lista.append(cuvant)
    return lista


def fara_linkuri(text):
    """Nu sunt permise linkuri: texte care incep cu http:// sau https://
    si nici mai mult de 2 cuvinte lipite prin puncte (ex: cuv1.cuv2.cuv3)."""
    for bucata in text.split():
        mic = bucata.lower()
        if mic.startswith("http://") or mic.startswith("https://"):
            raise ValidationError("Nu sunt permise linkuri (texte care incep cu http:// sau https://).")

        # tai semnele de punctuatie de la capete, ca sa nu incurce numararea
        bucata = bucata.strip(",;:!?()\"'")

        # numar cate cuvinte consecutive sunt lipite prin puncte
        lipite = 0
        cele_mai_multe = 0
        for parte in bucata.split("."):
            if parte != "" and parte.isalnum():
                lipite = lipite + 1
                if lipite > cele_mai_multe:
                    cele_mai_multe = lipite
            else:
                lipite = 0

        if cele_mai_multe >= 3:
            raise ValidationError("Nu sunt permise siruri cu mai mult de 2 cuvinte lipite prin puncte (ex: cuv1.cuv2.cuv3).")


# ------------------------------------------------------------------ CNP si e-mail
def data_din_cnp(cnp):
    """Scoate data nasterii din CNP. Prima cifra: 1 sau 2 => anii 1900, 5 sau 6 => anii 2000.
    Cifrele de la 2 la 7 sunt AA LL ZZ. Daca data nu exista, date(...) ridica ValueError."""
    if cnp[0] == "1" or cnp[0] == "2":
        secol = 1900
    else:
        secol = 2000

    an = secol + int(cnp[1:3])
    luna = int(cnp[3:5])
    zi = int(cnp[5:7])
    return date(an, luna, zi)


def valideaza_cnp(cnp):
    if not cnp.isdigit():
        raise ValidationError("CNP-ul trebuie sa contina doar cifre.")

    if cnp[0] not in "1256":
        raise ValidationError("CNP-ul trebuie sa inceapa cu 1 sau 2 (nascuti inainte de 2000), respectiv 5 sau 6 (dupa 2000).")

    try:
        data_din_cnp(cnp)
    except ValueError:
        raise ValidationError("Cifrele 2-7 din CNP nu formeaza o data valida (AALLZZ).")


def fara_email_temporar(email):
    domeniu = email.split("@")[-1].lower()
    if domeniu in DOMENII_TEMPORARE:
        raise ValidationError("Nu sunt acceptate adrese de e-mail temporare (guerillamail.com, yopmail.com).")


# ------------------------------------------------------------------ codul cererii
# Algoritmul meu: codul are forma AAA-dddddd-XX
#   AAA    = 3 litere mari alese la intamplare
#   dddddd = 6 cifre alese la intamplare
#   XX     = 2 litere de control, calculate din primele doua parti
# La trimiterea formularului calculez din nou literele de control si le compar cu cele primite.
# Daca cineva modifica codul din browser, literele de control nu mai se potrivesc.
def litere_de_control(baza):
    suma_cifrelor = 0
    suma_literelor = 0
    for caracter in baza:
        if caracter.isdigit():
            suma_cifrelor = suma_cifrelor + int(caracter)
        elif caracter.isalpha():
            suma_literelor = suma_literelor + (ord(caracter) - 64)  # A=1, B=2, ...

    prima = (suma_cifrelor * 3 + suma_literelor) % 26
    a_doua = (suma_cifrelor + suma_literelor * 5 + 7) % 26
    return chr(65 + prima) + chr(65 + a_doua)


def genereaza_cod():
    litere = ""
    for i in range(3):
        litere = litere + chr(65 + random.randint(0, 25))

    cifre = ""
    for i in range(6):
        cifre = cifre + str(random.randint(0, 9))

    baza = litere + "-" + cifre
    return baza + "-" + litere_de_control(baza)


def valideaza_cod(cod):
    mesaj_eroare = "Codul cererii nu este valid. Reincarca pagina de contact si incearca din nou."

    # trebuie sa aiba exact 13 caractere: AAA-dddddd-XX
    if len(cod) != 13 or cod[3] != "-" or cod[10] != "-":
        raise ValidationError(mesaj_eroare)

    litere = cod[0:3]
    cifre = cod[4:10]
    control = cod[11:13]
    if not (litere.isalpha() and litere.isupper() and cifre.isdigit() and control.isalpha() and control.isupper()):
        raise ValidationError(mesaj_eroare)

    if control != litere_de_control(cod[0:10]):
        raise ValidationError(mesaj_eroare)
    
    
