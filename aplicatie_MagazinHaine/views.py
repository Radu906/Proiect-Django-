
# Create your views here.
from django.http import HttpResponse, HttpResponseNotFound
from urllib.parse import urlparse,urlencode
from collections import Counter
from django.conf import settings
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.shortcuts import render
from django.urls import reverse
from .models import Categorie, Produs


from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST


import os
from datetime import date

from urllib.parse import urlencode
import datetime

from django.conf import settings
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils.safestring import mark_safe
from django.utils.text import slugify

from . import servicii
from .forms import CAMPURI_PROFIL, FormContact, FormFiltrare, FormInregistrare, FormLogin, FormModificare
from .models import Categorie, Departament, Produs, Profil, Utilizator


def index(request):
    # trimite_email()
    accesare = creeaza_accesare(request)
    return render(request, "aplicatie_MagazinHaine/index.html")


def info(request):
    accesare = creeaza_accesare(request)
    parametru = request.GET.get("data", "")
    sectiune = accesare.calculeaza_data(parametru)
    return render(request, "aplicatie_MagazinHaine/info.html", {"sectiune_data": sectiune})                    


def despre(request):
    creeaza_accesare(request)
    return render(request,"aplicatie_MagazinHaine/despre.html")

def istoric(request):
    creeaza_accesare(request)
    return render(request, "aplicatie_MagazinHaine/istoric.html")


def get_ip(request):
    req_headers = request.META
    str_lista_ip = request.META.get('HTTP_X_FORWARDED_FOR')
    if str_lista_ip:
        return str_lista_ip.split(',')[-1].strip()
    else:
        return request.META.get('REMOTE_ADDR')


from datetime import datetime

zile = ["Luni", "Marti", "Miercuri","Joi","Vineri"]
luni = ["Ianuarie", "Februarie", "Martie", "Aprilie", "Mai", "Iunie",
        "Iulie", "August", "Septembrie", "Octombrie", "Noiembrie", "Decembrie"]


FORMAT_IMPLICIT = "%A, %-d %B %Y"

def formateaza_data(moment, format=FORMAT_IMPLICIT):
    text = format
    text = text.replace("%-d", str(moment.day))
    text = text.replace("%A", zile[moment.weekday()])
    text = text.replace("%B", luni[moment.month - 1])
    return moment.strftime(text)


class Accesare:
    contor = 0

    def __init__(self, ip_client, url, parametri=None):
        Accesare.contor = Accesare.contor + 1
        self.id = Accesare.contor
        self.ip_client = ip_client
        self._url = url
        self.parametri = parametri if parametri is not None else {}
        self._data = datetime.now()

    def lista_parametri(self):
        return [
            (nume, valoare if valoare != "" else None)
            for nume, valoare in self.parametri.items()
        ]

    def url(self):
        return self._url

    def pagina(self):
        return urlparse(self._url).path

    def data(self, format=FORMAT_IMPLICIT):
        return formateaza_data(self._data, format)
    
    def calculeaza_data(self, parametru=""): #10
        if parametru == "zi":
            continut = self.data("%-d %B %Y")
        elif parametru == "timp":
            continut = self.data("%H:%M:%S")
        else:
            continut = self.data()
        return f"{continut}"

    def __str__(self):
        return (
            f"id: {self.id}\n"
            f"ip_client: {self.ip_client}\n"
            f"url: {self.url()}\n"
            f"pagina: {self.pagina()}\n"
            f"data: {self.data()}\n"
            f"lista_parametri: {self.lista_parametri()}"
        )


lista_accesari = []
format_complet = "%A, %-d %B %Y, %H:%M:%S"


def creeaza_accesare(request):
    accesare = Accesare(
        ip_client=request.ip,
        url=request.build_absolute_uri(),
        parametri=request.GET.dict(),
    )
    lista_accesari.append(accesare)
    print(accesare)
    return accesare
    

def exemplu_template(request):
    return render(request,"aplicatie_MagazinHaine/exemplu_template.html",
        {
            "titlu_tab":"Titlu fereastra",
            "titlu_articol":"Titlu afisat",
            "continut_articol":"Continut text"
        }
    )
    
def exemplu_template2(request):
    
    messages.debug(request, "Acesta este un mesaj de depanare. :( ")
    messages.info(request, "Acesta este un mesaj informativ. :) ")
    messages.success(request, "Actiunea a avut succes! :D ")
    messages.warning(request, "Acesta este un avertisment. :| ")
    messages.error(request, "A aparut o eroare! >:((  ")

    return render(request,"aplicatie_MagazinHaine/template2.html")


coloane_tabel = {
    "id": lambda a: a.id,
    "ip_client": lambda a: a.ip_client,
    "url": lambda a: a.url(),
    "pagina": lambda a: a.pagina(),
    "data": lambda a: a.data(format_complet),
    "parametri": lambda a: ", ".join(
        f"{nume}={'' if val is None else val}" for nume, val in a.lista_parametri()
    ),
}

def valori_separate_prin_virgula(lista_brute):
    """['2,3', '5', '4,2,1'] -> ['2', '3', '5', '4', '2', '1']"""
    return [b.strip() for grup in lista_brute for b in grup.split(",") if b.strip()]

def log(request):
    creeaza_accesare(request) 
    erori = []
    eroare_final = None
    afiseaza_lista = True
    lista = list(lista_accesari)

    # ?iduri=2,3&iduri=5&dubluri=true
    iduri_brute = request.GET.getlist("iduri")
    if iduri_brute:
        dubluri = request.GET.get("dubluri", "false").lower() == "true"
        ids = []
        for text in valori_separate_prin_virgula(iduri_brute):
            try:
                ids.append(int(text))
            except ValueError:
                erori.append(f"Id invalid: {text}")
        if not dubluri:
            ids = list(dict.fromkeys(ids))
        dupa_id = {a.id: a for a in lista_accesari}
        for i in dict.fromkeys(ids):
            if i not in dupa_id:
                erori.append(f"Nu exista accesarea cu id-ul {i}")
        lista = [dupa_id[i] for i in ids if i in dupa_id]

    # ?ultimele=n
    ultimele = request.GET.get("ultimele")
    if ultimele is not None:
        try:
            n = int(ultimele)
            if n < 0:
                raise ValueError
        except ValueError:
            erori.append("Parametrul ultimele trebuie sa fie un numar intreg (>= 0).")
            afiseaza_lista = False
        else:
            if n > len(lista):
                eroare_final = f"Exista doar {len(lista)} accesari fata de {n} accesari cerute"
            else:
                lista = lista[len(lista) - n:]

    # ?tabel=tot  sau  ?tabel=id,url
    coloane = []
    randuri = []
    cerute = valori_separate_prin_virgula(request.GET.getlist("tabel"))
    if cerute:
        cerute = list(dict.fromkeys(cerute))
        if "tot" in cerute:
            coloane = list(coloane_tabel)
        else:
            for c in cerute:
                if c in coloane_tabel:
                    coloane.append(c)
                else:
                    erori.append(f"Coloana necunoscuta: {c}")
        randuri = [[coloane_tabel[c](a) for c in coloane] for a in lista]

    # ?accesari=nr  si/sau  ?accesari=detalii
    moduri = request.GET.getlist("accesari")
    for m in moduri:
        if m not in ("nr", "detalii"):
            erori.append(f"Valoare necunoscuta pentru accesari: {m}")
    nr_total = len(lista_accesari) if "nr" in moduri else None
    detalii = None
    if "detalii" in moduri:
        detalii = [(a.id, a.data(format_complet)) for a in lista]


    contor = Counter(a.pagina() for a in lista_accesari)
    cea_mai_putin = min(contor.items(), key=lambda x: x[1])
    cea_mai_mult = max(contor.items(), key=lambda x: x[1])

    return render(request, "aplicatie_MagazinHaine/log.html", {
        "erori": erori,
        "afiseaza_lista": afiseaza_lista,
        "lista": lista,
        "coloane": coloane,
        "randuri": randuri,
        "eroare_final": eroare_final,
        "nr_total": nr_total,
        "detalii": detalii,
        "nume_parametri": list(request.GET.keys()),
        "cea_mai_putin": cea_mai_putin,
        "cea_mai_mult": cea_mai_mult,
    })
    
def detalii_accesare(request, id_accesare):
    creeaza_accesare(request)
    id_cerut = int(id_accesare)
    gasita = next((a for a in lista_accesari if a.id == id_cerut), None)
    if gasita is None:
        return HttpResponseNotFound(f"Nu exista accesarea cu id-ul {id_cerut}")
    return render(request, "aplicatie_MagazinHaine/accesare.html", {"a": gasita})

def pagina_in_lucru(request, nume_pagina):
    creeaza_accesare(request)
    return render(request, "aplicatie_MagazinHaine/in_lucru.html", {"pagina": nume_pagina})


# paginile care nu sunt inca implementate: toate afiseaza in_lucru.html



def cos_virtual(request):
    return pagina_in_lucru(request, "Cos virtual")


COLOANE_SORTARE = {"nume": "nume", "pret": "pret", "stoc": "stoc", "data": "data_adaugare", "categorie": "categorie__nume"}
ETICHETE_COLOANE = {"nume": "Nume", "pret": "Pret", "stoc": "Stoc", "data": "Data adaugarii", "categorie": "Categorie"}

def construieste_url(cale, parametri):
    """Pune la loc parametrii in URL. 'parametri' este un QueryDict (copia lui request.GET).
    Daca nu mai ramane niciun parametru, intoarce doar calea."""
    text = parametri.urlencode()
    if text == "":
        return cale
    return cale + "?" + text

def url_cu_pagina(cale, get, numar_pagina):
    """Linkul catre o alta pagina a listei, cu aceleasi filtre si aceeasi sortare."""
    parametri = get.copy()
    parametri["pagina"] = str(numar_pagina)
    return construieste_url(cale, parametri)


def url_cu_sortare(cale, get, coloana, directie):
    parametri = get.copy()
    parametri["col"] = coloana
    parametri["sort"] = directie
    if "pagina" in parametri:
        del parametri["pagina"]   # cand se schimba sortarea, ne intoarcem la prima pagina
    return construieste_url(cale, parametri)


def url_cu_taguri(cale, get, lista_taguri):
    """Linkul cu o alta lista de taguri active (lista poate fi si goala)."""
    parametri = get.copy()
    if "tag" in parametri:
        del parametri["tag"]
    if len(lista_taguri) > 0:
        parametri.setlist("tag", lista_taguri)
    if "pagina" in parametri:
        del parametri["pagina"]
    return construieste_url(cale, parametri)



def pagina_eroare(request, titlu, mesaj):
    return render(request, "aplicatie_MagazinHaine/eroare.html", {"titlu": titlu, "mesaj": mesaj}, status=404)


def lista_produse(request, categorie=None):
    """Folosita si pentru /produse, si pentru /categorii/<nume>:
    formular de filtrare, taguri, sortare si paginare."""
    creeaza_accesare(request)
    cale = request.path
    get = request.GET

    # 1. produsele de la care pornim (toate, sau doar cele din categoria curenta)
    produse_gasite = Produs.objects.select_related("categorie", "brand")
    if categorie is not None:
        produse_gasite = produse_gasite.filter(categorie=categorie)

    # tagurile pe care le pot alege (fara repetari, in ordine alfabetica)
    taguri_disponibile = []
    for lista_taguri in produse_gasite.values_list("taguri", flat=True):
        for tag in lista_taguri:
            if tag not in taguri_disponibile:
                taguri_disponibile.append(tag)
    taguri_disponibile.sort()

    # 2. formularul de filtrare. Foloseste GET, ca filtrele sa ramana in URL
    # si sa se pastreze in linkurile de sortare si de paginare.
    formular_trimis = False
    for camp in FormFiltrare.base_fields:
        if camp in get:
            formular_trimis = True

    if formular_trimis:
        formular = FormFiltrare(get, categorie_fixa=categorie)
    else:
        formular = FormFiltrare(None, categorie_fixa=categorie)

    filtre = {}
    formular_valid = False
    if formular_trimis:
        if formular.is_valid():
            formular_valid = True
            filtre = formular.cleaned_data
            produse_gasite = formular.filtreaza(produse_gasite)
            if settings.DEBUG:
                messages.debug(request, "Filtre primite de server: " + str(get.dict()))
        else:
            messages.error(request, "Formularul de filtrare contine erori, deci filtrele nu au fost aplicate. "
                                    "Corecteaza campurile marcate.")
            if "categorie" in formular.errors:
                messages.error(request, "Valoarea categoriei a fost modificata fata de cea afisata pe aceasta pagina. "
                                        "Filtrarea a fost ignorata.")
    elif categorie is not None:
        messages.info(request, "Vezi doar produsele din categoria „" + categorie.nume + "”. "
                            "Filtrele de mai jos se aplica in cadrul acestei categorii.")

    # cate produse pe pagina si cate coloane (daca formularul nu e trimis sau valid, valorile implicite)
    pe_pagina = filtre.get("pe_pagina")
    if not pe_pagina:
        pe_pagina = settings.PROD_PER_PAG
    coloane = filtre.get("coloane")
    if not coloane:
        coloane = 3

    # 3. avertisment la repaginare: tin minte in sesiune ultima valoare folosita
    anterior = request.session.get("pe_pagina_anterior")
    if formular_valid and anterior is not None and anterior != pe_pagina:
        messages.warning(request, "Ai schimbat numarul de produse de pe pagina: in urma repaginarii e posibil sa fi sarit "
                                "peste unele produse sau sa le vezi din nou pe cele deja vizualizate.")
    request.session["pe_pagina_anterior"] = pe_pagina

    # 4. tagurile active (?tag=vara&tag=sport): produsul trebuie sa le aiba pe toate
    taguri_active = []
    for tag in get.getlist("tag"):
        if tag != "" and tag not in taguri_active:
            taguri_active.append(tag)
    if len(taguri_active) > 0:
        produse_gasite = produse_gasite.filter(taguri__contains=taguri_active)

    # 5. sortarea
    col = get.get("col", "nume")
    if col not in COLOANE_SORTARE:
        col = "nume"
    sort = get.get("sort", "a")
    if sort != "d":
        sort = "a"
    camp_sortare = COLOANE_SORTARE[col]
    if sort == "d":
        camp_sortare = "-" + camp_sortare
    produse_gasite = produse_gasite.order_by(camp_sortare, "pk")

    # 6. paginarea
    paginator = Paginator(produse_gasite, pe_pagina)
    pagina = paginator.get_page(get.get("pagina"))

    # mesaj de succes doar cand se trimite formularul, nu la fiecare pagina rasfoita
    if formular_valid and "pagina" not in get and paginator.count > 0:
        messages.success(request, "Filtrele au fost aplicate: au fost gasite " + str(paginator.count) + " produse.")
    if paginator.count == 0 and (formular_valid or len(taguri_active) > 0):
        messages.warning(request, "Niciun produs nu corespunde filtrelor alese. Incearca sa modifici sau sa resetezi filtrele.")

    # 7. linkurile din pagina
    for produs in pagina:
        produs.taguri_linkuri = []
        for tag in produs.taguri:
            if tag in taguri_active:
                taguri_noi = taguri_active   # tagul e deja activ: linkul lasa lista neschimbata
            else:
                taguri_noi = taguri_active + [tag]
            produs.taguri_linkuri.append((tag, url_cu_taguri(cale, get, taguri_noi)))

    butoane_taguri = []   # butoanele cu care elimin un tag activ
    for tag in taguri_active:
        taguri_ramase = []
        for alt_tag in taguri_active:
            if alt_tag != tag:
                taguri_ramase.append(alt_tag)
        butoane_taguri.append((tag, url_cu_taguri(cale, get, taguri_ramase)))

    taguri_de_adaugat = []   # tagurile pe care le pot adauga la cele active
    for tag in taguri_disponibile:
        if tag not in taguri_active:
            taguri_de_adaugat.append((tag, url_cu_taguri(cale, get, taguri_active + [tag])))

    linkuri_sortare = []
    for cheie in ETICHETE_COLOANE:
        linkuri_sortare.append((cheie, ETICHETE_COLOANE[cheie],
                                url_cu_sortare(cale, get, cheie, "a"),
                                url_cu_sortare(cale, get, cheie, "d")))

    url_anterioara = None
    if pagina.has_previous():
        url_anterioara = url_cu_pagina(cale, get, pagina.previous_page_number())
    url_urmatoare = None
    if pagina.has_next():
        url_urmatoare = url_cu_pagina(cale, get, pagina.next_page_number())

    # Sortarea si tagurile nu sunt campuri ale formularului. Le trimit inapoi ca inputuri ascunse,
    # ca sa nu se piarda cand se apasa "Filtreaza".
    parametri_pastrati = []
    for valoare in get.getlist("col"):
        parametri_pastrati.append(("col", valoare))
    for valoare in get.getlist("sort"):
        parametri_pastrati.append(("sort", valoare))
    for tag in taguri_active:
        parametri_pastrati.append(("tag", tag))

    # Linkul de resetare: scot din URL toate campurile formularului, tagurile si pagina.
    # Sortarea ramane.
    parametri_reset = get.copy()
    for camp in FormFiltrare.base_fields:
        if camp in parametri_reset:
            del parametri_reset[camp]
    if "tag" in parametri_reset:
        del parametri_reset["tag"]
    if "pagina" in parametri_reset:
        del parametri_reset["pagina"]
    url_reset = construieste_url(cale, parametri_reset)

    return render(request, "aplicatie_MagazinHaine/produse.html", {
        "categorie": categorie, "pagina": pagina, "paginator": paginator,
        "url_anterioara": url_anterioara, "url_urmatoare": url_urmatoare,
        "butoane_taguri": butoane_taguri,
        "url_fara_taguri": url_cu_taguri(cale, get, []),
        "taguri_disponibile": taguri_de_adaugat,
        "linkuri_sortare": linkuri_sortare, "col": col, "sort": sort,
        "formular": formular, "coloane": coloane,
        "parametri_pastrati": parametri_pastrati, "url_reset": url_reset,
    })


def produse(request):
    return lista_produse(request)


def categorie(request, nume_categorie):
    try:
        cat = Categorie.objects.get(nume=nume_categorie)
    except Categorie.DoesNotExist:
        return pagina_eroare(request, "Categorie inexistenta", f"Nu exista nicio categorie numita „{nume_categorie}”.")
    return lista_produse(request, cat)




# ---------------- contact ----------------

def contact(request):
    creeaza_accesare(request)

    if request.method == "POST":
        formular = FormContact(request.POST, request.FILES)
        if formular.is_valid():
            d = formular.cleaned_data
            date_mesaj = formular.pregateste_date()

            # imaginile incarcate (cele necompletate nu intra in lista)
            imagini = []
            for camp in ["imagine1", "imagine2", "imagine3"]:
                if d.get(camp):
                    imagini.append(d[camp])

            ip = request.META.get("REMOTE_ADDR", "")
            cale = servicii.salveaza_mesaj(d["departament"], date_mesaj, imagini, ip)

            messages.success(request, "Mesajul tau a fost trimis catre departamentul „" + d["departament"].nume + "”. "
                                    "Codul cererii tale este " + d["cod_cerere"] + ".")
            if date_mesaj["urgent"]:
                messages.info(request, "Cererea ta a fost marcata ca urgenta, pentru ca ai ales numarul minim de zile de asteptare.")
            if settings.DEBUG:
                nume_folder = os.path.basename(os.path.dirname(cale))
                messages.debug(request, "Mesaj salvat in fisierul " + nume_folder + "/" + os.path.basename(cale) + ".")

            # Post/Redirect/Get: dupa salvare redirectionez, ca la Refresh sa nu se retrimita mesajul
            return redirect("contact")

        messages.error(request, "Formularul contine erori. Verifica mesajele afisate sub campuri.")
    else:
        # Lab 6: dacă utilizatorul e logat, completez eu ce știm deja despre el
        valori_initiale = {}
        if request.user.is_authenticated:
            utilizator = request.user
            valori_initiale["nume"] = utilizator.last_name
            valori_initiale["prenume"] = utilizator.first_name
            valori_initiale["email"] = utilizator.email
            valori_initiale["confirmare_email"] = utilizator.email
            valori_initiale["telefon"] = utilizator.telefon
            valori_initiale["data_nasterii"] = utilizator.data_nasterii
        formular = FormContact(initial=valori_initiale)

    return render(request, "aplicatie_MagazinHaine/contact.html", {"formular": formular})

def departamente_tip(request, id_tip):
    """Raspuns JSON cu departamentele care pot primi un tip de mesaj. Il cheama JavaScript cand se schimba tipul."""
    lista = []
    for departament in Departament.objects.filter(tipuri_mesaj__pk=id_tip).order_by("nume"):
        lista.append({"id": departament.pk, "nume": departament.nume})
    return JsonResponse({"departamente": lista})


# ---------------- /mesaje?departament=<slug>&an=2026[&luna=11[&zi=17]] ----------------
PICTOGRAME_TIPURI = {"reclamatie": "⚠", "intrebare": "?", "review": "★", "cerere": "✉", "programare": "📅"}

def citeste_numar(request, nume_parametru, minim, maxim):
    """Valoarea numerica a unui parametru din URL. Daca parametrul lipseste intoarce None.
    Daca nu e numar sau e in afara limitelor, ridica ValueError."""
    text = request.GET.get(nume_parametru, "").strip()
    if text == "":
        return None
    numar = int(text)   # daca textul nu e numar, int() ridica ValueError
    if numar < minim or numar > maxim:
        raise ValueError("in afara limitelor")
    return numar

def campuri_pentru_afisare(continut):
    """Din dictionarul citit din JSON fac o lista de perechi (eticheta, valoare), pentru orice campuri ar avea."""
    lista = []
    for cheie in continut:
        valoare = continut[cheie]

        if valoare is True:
            valoare = "Da"
        elif valoare is False:
            valoare = "Nu"
        elif isinstance(valoare, list):
            valoare = ", ".join(valoare)   # lista de imagini
        if valoare == "" or valoare is None:
            valoare = "—"

        eticheta = cheie.replace("_", " ").capitalize()   # "cod_cerere" => "Cod cerere"
        if cheie == "mesaj":
            valoare = mark_safe(valoare)   # mesajul e deja HTML, iar textul din el a fost escapat la salvare
        lista.append((eticheta, valoare))
    return lista


def mesaje(request):
    creeaza_accesare(request)

    departamente = list(Departament.objects.order_by("nume"))
    lista_departamente = []
    for departament in departamente:
        lista_departamente.append((slugify(departament.nume), departament.nume))
    context = {"departamente": lista_departamente, "mesaje": None}

    slug = request.GET.get("departament", "")
    if slug != "":
        # caut departamentul cerut in URL
        departament = None
        for d in departamente:
            if slugify(d.nume) == slug:
                departament = d

        try:
            an = citeste_numar(request, "an", 1970, 2200)
            luna = citeste_numar(request, "luna", 1, 12)
            zi = citeste_numar(request, "zi", 1, 31)
            if departament is None:
                raise ValueError("departament inexistent")
            if an is None:
                raise ValueError("anul lipseste")
            if luna is None and zi is not None:
                raise ValueError("ziua se da doar impreuna cu luna")
            if zi is not None:
                date(an, luna, zi)   # ridica ValueError daca data nu exista (de ex. 31 februarie)
        except ValueError:
            messages.error(request, "Parametri invalizi. Foloseste: departament (existent), an (obligatoriu), "
                                    "luna (1-12) si zi (doar impreuna cu luna).")
        else:
            gasite = []
            for nume_fisier, continut in servicii.citeste_mesaje(departament, an, luna, zi):
                slug_tip = slugify(continut.get("tip_mesaj", ""))
                gasite.append({
                    "fisier": nume_fisier,
                    "continut": continut,
                    "campuri": campuri_pentru_afisare(continut),
                    "urgent": bool(continut.get("urgent")),
                    "slug_tip": slug_tip,
                    "pictograma": PICTOGRAME_TIPURI.get(slug_tip, "•"),
                })
            context["mesaje"] = gasite
            context["departament"] = departament
            context["an"] = an
            context["luna"] = luna
            context["zi"] = zi

    # valorile din URL, ca sa ramana completate in formular
    context["slug"] = slug
    context["an_param"] = request.GET.get("an", "")
    context["luna_param"] = request.GET.get("luna", "")
    context["zi_param"] = request.GET.get("zi", "")
    return render(request, "aplicatie_MagazinHaine/mesaje.html", context)


def produs(request, id_produs):
    creeaza_accesare(request)
    try:
        p = Produs.objects.select_related("categorie", "brand").get(pk=id_produs)
    except Produs.DoesNotExist:
        return pagina_eroare(request, "Produs inexistent", f"Nu exista niciun produs cu numarul {id_produs}.")
    similare = (   # K produse aleatoare din aceeasi categorie, fara produsul curent
        Produs.objects.filter(categorie=p.categorie)
        .exclude(pk=p.pk)
        .order_by("?")[:settings.NR_PRODUSE_SIMILARE]
    )
    cale_produse = reverse("produse")
    p.taguri_linkuri = [(t, f"{cale_produse}?{urlencode({'tag': t})}") for t in p.taguri]
    return render(request, "aplicatie_MagazinHaine/produs.html", {
        "p": p, "similare": similare, "materiale": ", ".join(p.materiale),
    })



from django.contrib import messages

def afisare(request):
    # Exemplu de mesaje
    messages.debug(request, "Acesta este un mesaj de depanare. :( ")
    messages.info(request, "Acesta este un mesaj informativ. :) ")
    messages.success(request, "Actiunea a avut succes! :D ")
    messages.warning(request, "Acesta este un avertisment. :| ")
    messages.error(request, "A aparut o eroare! >:((  ")

    return render(request, 'aplicatie_MagazinHaine/template2.html')


from django.shortcuts import render, redirect
from .forms import ContactForm

def contact_view(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():  
            nume = form.cleaned_data['nume']
            email = form.cleaned_data['email']
            mesaj = form.cleaned_data['mesaj']
            return redirect('mesaj_trimis')
    else:
        form = ContactForm()
    return render(request, 'aplicatie_exemplu/contact.html', {'form': form})


#Send email
from django.core.mail import send_mail

def trimite_email():
    send_mail(
        subject='Salutare!',
        message='Salut. Ce mai faci?',
        html_message='<h1>Salut</h1><p>Ce mai faci?</p>',
        from_email='djangoproiectadmin@gmail.com',
        recipient_list=['djangoproiectadmin@gmail.com'],
        fail_silently=False,
    ) 
    


from django.contrib.auth.models import Group, Permission, User
def permisiuni_utilizator(request):
    utiliz = User.objects.get(username='radu')
    if utiliz.has_perm('aplicatie_MagazinHaine.change_ambalaj'):
        return HttpResponse("<p>Are Permisiune<p>")
    else:
        return HttpResponse("<p>Nu are permisiune<p>")



# ---------------------------------------------------------------------------
# Laborator 6: inregistrare, autentificare, profil
# ---------------------------------------------------------------------------
UNA_ZI = 24 * 60 * 60   # o zi, in secunde


def date_pentru_sesiune(utilizator):
    """Dictionarul cu datele utilizatorului, care se pastreaza in sesiune.
    In sesiune pot intra doar tipuri simple (text, numar, True/False, lista, dicționar),
    de aceea data o transform în text."""
    date_sesiune = {
        "id": utilizator.pk,
        "username": utilizator.username,
        "prenume": utilizator.first_name,
        "nume": utilizator.last_name,
        "email": utilizator.email,
        "telefon": utilizator.telefon,
        "data_inregistrarii": utilizator.date_joined.strftime("%d.%m.%Y"),
    }

    if utilizator.data_nasterii is not None:
        date_sesiune["data_nasterii"] = utilizator.data_nasterii.strftime("%d.%m.%Y")
    else:
        date_sesiune["data_nasterii"] = ""

    # datele din Profil, daca utilizatorul a completat vreunele
    profil = Profil.objects.filter(utilizator=utilizator).first()
    if profil is None:
        date_sesiune["profil"] = None
    else:
        date_sesiune["profil"] = {}
        for camp in CAMPURI_PROFIL:
            date_sesiune["profil"][camp] = getattr(profil, camp)

    return date_sesiune


def inregistrare(request):
    creeaza_accesare(request)
    if request.user.is_authenticated:
        return redirect("profil")   # cine e deja logat nu mai are ce inregistra

    if request.method == "POST":
        formular = FormInregistrare(request.POST)
        if formular.is_valid():
            formular.save()   # creeaza utilizatorul si, doar daca s-a completat ceva, profilul
            messages.success(request, "Cont creat cu succes. Te poți autentifica.")
            return redirect("autentificare")
    else:
        formular = FormInregistrare()

    return render(request, "aplicatie_MagazinHaine/formular.html", {
        "titlu": "Înregistrare", "formular": formular, "text_buton": "Creează cont"})


def autentificare(request):
    creeaza_accesare(request)
    if request.user.is_authenticated:
        return redirect("profil")

    if request.method == "POST":
        formular = FormLogin(request, data=request.POST)
        if formular.is_valid():
            utilizator = formular.get_user()
            login(request, utilizator)   # de acum utilizatorul este logat

            # "Tine-ma conectat": sesiunea dureaza o zi, altfel se inchide odata cu browserul
            if formular.cleaned_data["ramane_logat"]:
                request.session.set_expiry(UNA_ZI)
            else:
                request.session.set_expiry(0)

            # pastrez datele utilizatorului în sesiune, ca sa le afișez în pagina de profil
            request.session["date_utilizator"] = date_pentru_sesiune(utilizator)

            # Daca utilizatorul a fost trimis aici de @login_required, adresa paginii dorite e in ?next=...
            # O folosesc doar daca e o adresa din site-ul meu, altfel cineva ar putea trimite utilizatorul pe alt site.
            urmatoarea = request.GET.get("next", "")
            if urmatoarea != "" and url_has_allowed_host_and_scheme(urmatoarea, allowed_hosts={request.get_host()}):
                return redirect(urmatoarea)
            return redirect("profil")
    else:
        formular = FormLogin(request)

    return render(request, "aplicatie_MagazinHaine/formular.html", {
        "titlu": "Autentificare", "formular": formular, "text_buton": "Autentifică-te",
        "text_link": "Nu ai cont? Înregistrează-te", "url_link": reverse("inregistrare")})


@require_POST   # deconectarea se face doar prin POST (buton într-un formular), nu printr-un simplu link
def deconectare(request):
    logout(request)   # sterge si datele din sesiune
    messages.info(request, "Te-ai deconectat.")
    return redirect("index")


@login_required   # daca utilizatorul nu e logat, este trimis la LOGIN_URL
def profil(request):
    creeaza_accesare(request)
    date = request.session.get("date_utilizator")
    # daca sesiunea nu are datele (sesiune mai veche), le construiesc acum
    if date is None or date["id"] != request.user.pk:
        date = date_pentru_sesiune(request.user)
        request.session["date_utilizator"] = date
    return render(request, "aplicatie_MagazinHaine/profil.html", {"date": date})


@login_required
def schimba_parola(request):
    creeaza_accesare(request)
    if request.method == "POST":
        formular = PasswordChangeForm(request.user, request.POST)
        if formular.is_valid():
            utilizator = formular.save()
            # fara linia asta, schimbarea parolei ar deconecta utilizatorul
            update_session_auth_hash(request, utilizator)
            messages.success(request, "Parola a fost schimbată.")
            return redirect("profil")
    else:
        formular = PasswordChangeForm(request.user)

    return render(request, "aplicatie_MagazinHaine/formular.html", {
        "titlu": "Schimba parola", "formular": formular, "text_buton": "Salveaza parola"})


@login_required
def modifica_date(request):
    creeaza_accesare(request)
    if request.method == "POST":
        formular = FormModificare(request.POST, instance=request.user)
        if formular.is_valid():
            utilizator = formular.save()   # actualizeaza Utilizator si creeaza/actualizează Profil
            # citesc utilizatorul din nou din baza de date, ca profilul nou creat sa fie văzut
            utilizator = Utilizator.objects.get(pk=utilizator.pk)
            request.session["date_utilizator"] = date_pentru_sesiune(utilizator)
            messages.success(request, "Datele au fost actualizate.")
            return redirect("profil")
    else:
        formular = FormModificare(instance=request.user)

    return render(request, "aplicatie_MagazinHaine/formular.html", {
        "titlu": "Modifica datele", "formular": formular, "text_buton": "Salveaza modificarile"})