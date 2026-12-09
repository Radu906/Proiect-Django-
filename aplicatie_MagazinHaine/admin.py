import csv

from django.contrib import admin, messages
from django.db.models import F
from django.http import HttpResponse
from django.urls import reverse_lazy
from django.utils.html import format_html
from django.contrib.auth.admin import UserAdmin

from .models import Brand, Categorie, Eveniment, Furnizor, Produs, Varianta, Angajat, Comanda, ComandaProdus, Profil, Review, Utilizator, Voucher

# ---------- 8. Personalizarea site-ului de administrare ----------
admin.site.site_header = "Administrare Magazin de Haine"      # textul din antetul paginilor
admin.site.site_title = "Admin Magazin Haine"                 # titlul tab-ului din browser
admin.site.index_title = "Panou de control al magazinului"    # titlul din pagina principala a admin-ului
admin.site.site_url = reverse_lazy("index")                   # butonul „View site" duce la pagina principala a magazinului


# ---------- 10. Actiuni pentru Produs ----------
@admin.action(description="Exporta produsele selectate in CSV")
def exporta_csv(modeladmin, request, queryset):
    raspuns = HttpResponse(content_type="text/csv; charset=utf-8")
    raspuns["Content-Disposition"] = 'attachment; filename="produse.csv"'
    raspuns.write("\ufeff")  # BOM: Excel citeste corect diacriticele
    scriitor = csv.writer(raspuns)
    scriitor.writerow(["id", "nume", "categorie", "brand", "pret", "gen", "croiala", "materiale"])
    for p in queryset.select_related("categorie", "brand"):
        scriitor.writerow([
            p.id, p.nume, p.categorie.nume, p.brand.nume, p.pret,
            p.get_gen_display(), p.get_croiala_display(), ", ".join(p.materiale),
        ])
    return raspuns


@admin.action(description="Redu pretul cu 10 procente pentru produsele selectate")
def reduce_pret_10(modeladmin, request, queryset):
    nr = queryset.update(pret=F("pret") * 9 / 10)
    modeladmin.message_user(request, f"Pretul a fost redus cu 10 procente pentru {nr} produse.", messages.SUCCESS)


@admin.action(description="Marcheaza ca editie limitata")
def marcheaza_editie_limitata(modeladmin, request, queryset):
    nr = queryset.update(editie_limitata=True)
    modeladmin.message_user(request, f"{nr} produse au fost marcate ca editie limitata.", messages.SUCCESS)


class VariantaInline(admin.TabularInline):
    model = Varianta
    extra = 1


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ("nume", "culoare_afisata", "icon", "ordine_afisare", "sigla")
    search_fields = ("nume", "descriere")                                    # 3. cautare dupa doua campuri
    search_help_text = "Cautati dupa numele sau descrierea categoriei."
    ordering = ("ordine_afisare", "nume")

    # 2. coloana formatata custom, cu @admin.display + format_html
    @admin.display(description="Culoare", ordering="culoare")
    def culoare_afisata(self, obj):
        return format_html(
            '<span style="display:inline-block;width:18px;height:18px;border:1px solid #888;'
            'vertical-align:middle;background:{};"></span> <code>{}</code>',
            obj.culoare, obj.culoare,
        )


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("nume", "tara_origine", "an_infiintare", "site_web")
    list_filter = ("tara_origine",)
    search_fields = ("nume", "tara_origine")
    search_help_text = "Cautati dupa numele brandului sau dupa tara de origine."


@admin.register(Eveniment)
class EvenimentAdmin(admin.ModelAdmin):
    list_display = ("nume", "data_inceput", "data_sfarsit", "reducere_procent")
    list_filter = ("data_inceput",)
    search_fields = ("nume", "descriere")
    search_help_text = "Cautati dupa numele sau descrierea evenimentului."
    date_hierarchy = "data_inceput"


@admin.register(Furnizor)
class FurnizorAdmin(admin.ModelAdmin):
    list_display = ("nume", "tara", "email_contact", "termen_livrare_zile")
    list_filter = ("tara",)
    search_fields = ("nume", "tara")
    search_help_text = "Cautati dupa numele furnizorului sau dupa tara."


@admin.register(Produs)
class ProdusAdmin(admin.ModelAdmin):
    # 1. Ordinea coloanelor difera de ordinea campurilor din model (pretul e primul) si
    #    se afiseaza caracteristici ale entitatilor legate one-to-many (categorie, brand)
    list_display = (
        "pret_formatat", "nume", "categorie_colorata", "brand", "tara_brand",
        "gen", "croiala", "editie_limitata", "data_adaugare",
    )
    list_display_links = ("nume",)            # linkul spre editare ramane pe nume, nu pe prima coloana
    list_select_related = ("categorie", "brand")   # un singur JOIN, fara interogari multiple pe rand

    search_fields = ("nume", "descriere")     # 3.
    search_help_text = "Cautati dupa numele sau descrierea produsului."

    ordering = ("-pret",)                     # 4. cele mai scumpe produse primele
    list_filter = ("categorie", "brand", "gen", "croiala", "editie_limitata")   # 5. filtre laterale
    list_per_page = 5                         # 6. 5 produse pe pagina
    filter_horizontal = ("evenimente", "furnizori")
    date_hierarchy = "data_adaugare"
    inlines = [VariantaInline]
    actions = [exporta_csv, reduce_pret_10, marcheaza_editie_limitata]   # 10.

    # 7. Formular impartit in doua sectiuni; a doua e colapsabila si contine doar campuri optionale
    fieldsets = (
        ("Date principale", {
            "fields": ("nume", "categorie", "brand", "pret", "croiala", "data_adaugare"),
        }),
        ("Detalii suplimentare (optional)", {
            "classes": ("collapse",),
            "fields": ("gen", "descriere", "materiale", "editie_limitata", "evenimente", "furnizori"),
        }),
    )

    @admin.display(description="Pret", ordering="pret")
    def pret_formatat(self, obj):
        culoare = "#b91c1c" if obj.pret >= 500 else "#15803d"
        # format_html escapeaza valorile; pre-formatam numarul pentru ca argumentele ajung ca text
        return format_html('<b style="color: {};">{} lei</b>', culoare, f"{obj.pret:.2f}")

    @admin.display(description="Categorie", ordering="categorie__nume")
    def categorie_colorata(self, obj):
        return format_html(
            '<i style="color: {}; font-weight: bold;">{}</i>',
            obj.categorie.culoare, obj.categorie.nume,
        )

    @admin.display(description="Tara brandului", ordering="brand__tara_origine")
    def tara_brand(self, obj):
        return obj.brand.tara_origine


@admin.register(Varianta)
class VariantaAdmin(admin.ModelAdmin):
    list_display = ("produs", "marime", "culoare", "stoc", "data_aprovizionare")
    list_filter = ("marime", "culoare")
    search_fields = ("produs__nume", "culoare")
    search_help_text = "Cautati dupa numele produsului sau dupa culoarea variantei."
    
    
from .models import TipMesaj, Departament   

@admin.register(TipMesaj)
class TipMesajAdmin(admin.ModelAdmin):
    list_display = ("nume", "zile_minime_asteptare")

@admin.register(Departament)
class DepartamentAdmin(admin.ModelAdmin):
    list_display = ("nume", "locatie", "telefon", "data_infiintare", "sef")
    search_fields = ("nume", "locatie")
    filter_horizontal = ("tipuri_mesaj",)


# ---------------- Lab 6 ----------------
class ProfilInline(admin.StackedInline):
    # profilul se editeaza chiar in pagina utilizatorului
    model = Profil
    extra = 0


@admin.register(Utilizator)
class UtilizatorAdmin(UserAdmin):
    # UserAdmin stie deja sa afiseze parola criptat și permisiunile; adaug doar campurile mele
    fieldsets = UserAdmin.fieldsets + (("Date suplimentare", {"fields": ("telefon", "data_nasterii")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Date suplimentare", {"fields": ("email", "telefon", "data_nasterii")}),)
    list_display = ("username", "email", "first_name", "last_name", "telefon", "is_staff")
    inlines = [ProfilInline]


class ComandaProdusInline(admin.TabularInline):
    # produsele comenzii apar in pagina comenzii
    model = ComandaProdus
    extra = 1


@admin.register(Comanda)
class ComandaAdmin(admin.ModelAdmin):
    list_display = ("id", "utilizator", "data_inregistrare", "status", "prin_curier")
    list_filter = ("status", "prin_curier")
    inlines = [ComandaProdusInline]


admin.site.register(Angajat)
admin.site.register(Voucher)
admin.site.register(Review)
