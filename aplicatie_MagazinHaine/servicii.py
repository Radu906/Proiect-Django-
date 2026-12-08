# Functii pentru mesajele de contact: pregatirea textului si salvarea/citirea fisierelor JSON.
import json
import os
import time
from datetime import datetime

from django.utils.html import escape
from django.utils.text import slugify

# folderul Mesaje_nerezolvate este creat langa acest fisier
RADACINA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Mesaje_nerezolvate")
EXTENSII_IMAGINI = [".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"]


# ------------------------------------------------------------------ pregatirea mesajului
def mesaj_in_html(text):
    """Transforma mesajul in HTML:
    - fiecare linie noua devine un paragraf <p>
    - mai multe spatii la rand devin un singur spatiu
    - dupa . ? ! sau ... litera urmatoare devine litera mare
    - textul este "escapat", ca un utilizator sa nu poata baga cod HTML in mesaj"""
    linii = text.splitlines()
    html = ""

    for linie in linii:
        # split() fara parametri sparge dupa orice spatii, iar join le pune inapoi cate unul singur
        linie = " ".join(linie.split())
        if linie == "":
            continue  # liniile goale nu fac paragrafe

        rezultat = ""
        dupa_semn = False   # am vazut . ? ! sau ...
        dupa_spatiu = False  # si dupa el un spatiu
        for caracter in linie:
            if dupa_semn and dupa_spatiu and caracter.isalpha():
                rezultat = rezultat + caracter.upper()
                dupa_semn = False
                dupa_spatiu = False
            elif caracter in ".?!…":
                rezultat = rezultat + caracter
                dupa_semn = True
                dupa_spatiu = False
            elif caracter == " " and dupa_semn:
                rezultat = rezultat + caracter
                dupa_spatiu = True
            else:
                rezultat = rezultat + caracter
                dupa_semn = False
                dupa_spatiu = False

        html = html + "<p>" + escape(rezultat) + "</p>"

    return html


# ------------------------------------------------------------------ foldere
def asigura_folder(cale):
    """Verifica daca folderul exista. Daca nu exista, il creeaza.
    Incerc sa citesc continutul folderului; daca nu exista, apare FileNotFoundError si atunci il creez."""
    try:
        os.listdir(cale)
    except FileNotFoundError:
        os.makedirs(cale)
    return cale


def folder_departament(departament):
    """Folderul unui departament: Mesaje_nerezolvate/<numele departamentului>."""
    nume_folder = slugify(departament.nume)  # "Servicii clienti" => "servicii-clienti"
    return asigura_folder(os.path.join(RADACINA, nume_folder))


# ------------------------------------------------------------------ salvare si citire
def salveaza_mesaj(departament, date_mesaj, imagini, ip):
    """Salveaza mesajul intr-un fisier JSON si imaginile langa el. Intoarce calea fisierului JSON."""
    folder = folder_departament(departament)

    # numele fisierului contine momentul sosirii, in secunde (timestamp)
    timestamp = int(time.time())
    if date_mesaj["urgent"]:
        sufix = "_urgent"
    else:
        sufix = ""

    # daca doua mesaje sosesc in aceeasi secunda, o iau pe urmatoarea
    while os.path.exists(os.path.join(folder, "mesaj_" + str(timestamp) + sufix + ".json")):
        timestamp = timestamp + 1
    baza_nume = "mesaj_" + str(timestamp) + sufix

    # salvez imaginile si tin minte numele lor
    nume_imagini = []
    numar = 1
    for imagine in imagini:
        extensie = os.path.splitext(imagine.name)[1].lower()
        if extensie not in EXTENSII_IMAGINI:
            extensie = ".img"
        nume_imagine = baza_nume + "_img" + str(numar) + extensie
        fisier_imagine = open(os.path.join(folder, nume_imagine), "wb")
        for bucata in imagine.chunks():
            fisier_imagine.write(bucata)
        fisier_imagine.close()
        nume_imagini.append(nume_imagine)
        numar = numar + 1

    # adaug in dictionar ce nu vine din formular: imaginile, IP-ul si data sosirii
    continut = dict(date_mesaj)
    continut["imagini"] = nume_imagini
    continut["ip"] = ip
    continut["data_sosire"] = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    cale = os.path.join(folder, baza_nume + ".json")
    fisier = open(cale, "w", encoding="utf-8")
    json.dump(continut, fisier, ensure_ascii=False, indent=2)
    fisier.close()
    return cale


def citeste_mesaje(departament, an, luna=None, zi=None):
    """Citeste mesajele unui departament dintr-un an (si optional dintr-o luna / zi).
    Intoarce o lista de perechi (nume_fisier, continut), cele mai noi mesaje primele."""
    folder = folder_departament(departament)
    gasite = []

    nume_fisiere = sorted(os.listdir(folder), reverse=True)  # numele contin timestamp-ul, deci asa ies cele noi primele
    for nume_fisier in nume_fisiere:
        if not (nume_fisier.startswith("mesaj_") and nume_fisier.endswith(".json")):
            continue

        try:
            fisier = open(os.path.join(folder, nume_fisier), encoding="utf-8")
            continut = json.load(fisier)
            fisier.close()
            sosire = continut["data_sosire"]  # de forma 2026-12-08T20:52:00
            an_mesaj = int(sosire[0:4])
            luna_mesaj = int(sosire[5:7])
            zi_mesaj = int(sosire[8:10])
        except (OSError, ValueError, KeyError):
            continue  # sar peste fisierele stricate

        if an_mesaj != an:
            continue
        if luna is not None and luna_mesaj != luna:
            continue
        if zi is not None and zi_mesaj != zi:
            continue
        gasite.append((nume_fisier, continut))

    return gasite