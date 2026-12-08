// Lab 5, Task 3: JavaScript pentru pagina de contact.
// Aici fac: contorul pentru CNP, lista de departamente care depinde de tipul mesajului,
// imaginile care apar pe rand, butonul de trimitere blocat de GDPR si resetarea formularului.

var formular = document.getElementById("formular-contact");

var camp_cnp = document.getElementById("id_cnp");
var contor_cnp = document.getElementById("contor-cnp");
var camp_tip = document.getElementById("id_tip_mesaj");
var camp_departament = document.getElementById("id_departament");
var camp_gdpr = document.getElementById("id_gdpr");
var buton_trimite = document.getElementById("buton-trimite");
var mesaj_max_imagini = document.getElementById("mesaj-max-imagini");

var imagine1 = document.getElementById("id_imagine1");
var imagine2 = document.getElementById("id_imagine2");
var imagine3 = document.getElementById("id_imagine3");
// fiecare camp de imagine este intr-un div cu clasa "camp" (eticheta + campul + erorile)
var rand_imagine2 = imagine2.closest(".camp");
var rand_imagine3 = imagine3.closest(".camp");


// ---------- 1. contorul pentru CNP ----------
function actualizeaza_contor() {
    var lungime = camp_cnp.value.length;
    contor_cnp.textContent = lungime + "/13 cifre";

    if (lungime === 13) {
        contor_cnp.classList.add("complet");      // devine verde cand are 13 cifre
    } else {
        contor_cnp.classList.remove("complet");
    }
}
camp_cnp.addEventListener("input", actualizeaza_contor);


// ---------- 2. departamentele depind de tipul mesajului ----------
// Cand se schimba tipul, cer de la server (cu fetch) departamentele care primesc acel tip
// si refac lista de optiuni.
function adauga_optiune(valoare, text) {
    var optiune = new Option(text, valoare);
    camp_departament.appendChild(optiune);
}

function actualizeaza_departamente() {
    camp_departament.innerHTML = "";               // sterg optiunile vechi
    adauga_optiune("neselectat", "neselectat");    // prima optiune ramane mereu

    if (camp_tip.value === "neselectat") {
        return;
    }

    // in data-url-departamente am adresa cu 0 la sfarsit; pun in loc numarul tipului ales
    var adresa = formular.dataset.urlDepartamente;
    adresa = adresa.substring(0, adresa.length - 1) + camp_tip.value;

    fetch(adresa)
        .then(function (raspuns) {
            return raspuns.json();
        })
        .then(function (date) {
            for (var i = 0; i < date.departamente.length; i++) {
                adauga_optiune(date.departamente[i].id, date.departamente[i].nume);
            }
        });
}
camp_tip.addEventListener("change", actualizeaza_departamente);


// ---------- 3. imaginile apar pe rand ----------
function actualizeaza_imagini() {
    var are1 = imagine1.files.length > 0;
    var are2 = imagine2.files.length > 0;
    var are3 = imagine3.files.length > 0;

    // a doua imagine apare dupa ce am incarcat prima, a treia dupa ce am incarcat-o pe a doua
    rand_imagine2.hidden = !are1;
    rand_imagine3.hidden = !(are1 && are2);

    // cand sunt toate trei incarcate, afisez mesajul de maxim
    mesaj_max_imagini.hidden = !(are1 && are2 && are3);
}
imagine1.addEventListener("change", actualizeaza_imagini);
imagine2.addEventListener("change", actualizeaza_imagini);
imagine3.addEventListener("change", actualizeaza_imagini);


// ---------- 4. butonul de trimitere e blocat pana bifez GDPR ----------
function actualizeaza_buton() {
    buton_trimite.disabled = !camp_gdpr.checked;
}
camp_gdpr.addEventListener("change", actualizeaza_buton);


// ---------- 5. resetarea formularului ----------
// Butonul de tip reset goleste campurile, dar nu si ce am facut eu cu JavaScript
// (contorul, lista de departamente, imaginile ascunse, butonul blocat).
// Le refac eu, dupa ce browserul termina resetarea (de aceea setTimeout).
formular.addEventListener("reset", function () {
    setTimeout(function () {
        actualizeaza_contor();
        actualizeaza_departamente();
        actualizeaza_imagini();
        actualizeaza_buton();
    }, 0);
});


// starea de la incarcarea paginii
actualizeaza_contor();
actualizeaza_imagini();
actualizeaza_buton();