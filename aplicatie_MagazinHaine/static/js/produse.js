(function () {
    const MESAJ_RESET = "Esti sigur ca vrei sa resetezi filtrele? Vei pierde filtrele deja puse.";

    async function incarca(url, adaugaInIstoric) {
        const zona = document.getElementById("zona-dinamica");
        if (zona) zona.classList.add("se-incarca");
        try {
            const raspuns = await fetch(url, { headers: { "X-Requested-With": "fetch" } });
            const doc = new DOMParser().parseFromString(await raspuns.text(), "text/html");
            for (const id of ["mesaje", "zona-dinamica"]) {        // inlocuim doar zonele care se schimba
                const nou = doc.getElementById(id), vechi = document.getElementById(id);
                if (nou && vechi) vechi.replaceWith(nou);
            }
            document.title = doc.title;
            if (adaugaInIstoric) history.pushState({}, "", url);
        } catch (eroare) {
            window.location.href = url;      // fallback: incarcare clasica
        }
    }

    document.addEventListener("submit", function (ev) {
        const formular = ev.target.closest("#formular-filtre");
        if (!formular) return;
        ev.preventDefault();
        const parametri = new URLSearchParams();
        for (const [nume, valoare] of new FormData(formular)) {
            if (valoare !== "") parametri.append(nume, valoare);
        }
        incarca(window.location.pathname + "?" + parametri.toString(), true);
    });

    document.addEventListener("click", function (ev) {
        const reset = ev.target.closest("#buton-reset");
        if (reset) {
            if (window.confirm(MESAJ_RESET)) incarca(reset.dataset.url, true);
            return;
        }
        const link = ev.target.closest("#zona-dinamica a.lnk-ajax");
        if (link && !ev.ctrlKey && !ev.metaKey && !ev.shiftKey) {
            ev.preventDefault();
            incarca(link.href, true);
        }
    });

    window.addEventListener("popstate", function () { incarca(window.location.href, false); });
})();