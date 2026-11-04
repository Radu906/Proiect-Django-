from django.contrib import admin

# Register your models here.

from django.contrib import admin

from .models import Brand, Categorie, Eveniment, Furnizor, Produs, Varianta


class VariantaInline(admin.TabularInline):
    model = Varianta
    extra = 1


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ("nume", "culoare", "ordine_afisare", "sigla")
    search_fields = ("nume",)
    ordering = ("ordine_afisare", "nume")


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("nume", "tara_origine", "an_infiintare", "site_web")
    list_filter = ("tara_origine",)
    search_fields = ("nume",)


@admin.register(Eveniment)
class EvenimentAdmin(admin.ModelAdmin):
    list_display = ("nume", "data_inceput", "data_sfarsit", "reducere_procent")
    list_filter = ("data_inceput",)
    search_fields = ("nume",)
    date_hierarchy = "data_inceput"


@admin.register(Furnizor)
class FurnizorAdmin(admin.ModelAdmin):
    list_display = ("nume", "tara", "email_contact", "termen_livrare_zile")
    list_filter = ("tara",)
    search_fields = ("nume", "email_contact")


@admin.register(Produs)
class ProdusAdmin(admin.ModelAdmin):
    list_display = ("nume", "categorie", "brand", "pret", "gen", "croiala", "editie_limitata", "data_adaugare")
    list_filter = ("categorie", "brand", "gen", "croiala", "editie_limitata")
    search_fields = ("nume", "descriere")
    list_editable = ("pret",)
    filter_horizontal = ("evenimente", "furnizori")
    date_hierarchy = "data_adaugare"
    inlines = [VariantaInline]


@admin.register(Varianta)
class VariantaAdmin(admin.ModelAdmin):
    list_display = ("produs", "marime", "culoare", "stoc", "data_aprovizionare")
    list_filter = ("marime", "culoare")
    search_fields = ("produs__nume", "culoare")