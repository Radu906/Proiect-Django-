from django.shortcuts import render

# Create your views here.
from django.http import HttpResponse, HttpResponseNotFound
from urllib.parse import urlparse
from collections import Counter

from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .models import Produs
from django.shortcuts import render


def index(request):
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

    # ?accesari=nr  și/sau  ?accesari=detalii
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

def contact(request):
    return pagina_in_lucru(request, "Contact")


def cos_virtual(request):
    return pagina_in_lucru(request, "Cos virtual")


def produse(request):
    nrPagina=request.GET.get("pagina", 1 )
    # veti trata situatia in care nu e dat un numar intreg
    produse=Produs.objects.all()
    paginator = Paginator(produse, 3)
    mesajEroare=None
    try:
        obPagina = paginator.page(nrPagina)
    except EmptyPage:
        obPagina=None
        mesajEroare = "Nu mai sunt produse"
    return render(request, 'aplicatie_MagazinHaine/produse.html',
                    {
                        'pagina': obPagina,
                        'eroare': mesajEroare
                    }
    )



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


