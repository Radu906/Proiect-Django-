from django.urls import path,re_path
from . import views
urlpatterns = [
	path("", views.index, name="index"),
    path("info", views.info, name="info"),
    path("exemplu_template", views.exemplu_template, name="exemplu_template"),
    path("exemplu_template2", views.exemplu_template2, name="exemplu_template2"),
    path("log", views.log, name="log"),
    path("istoric", views.istoric, name="istoric"),
    path("despre", views.despre, name="despre"),
    path("produse", views.produse, name="produse"),
    path("contact", views.contact, name="contact"),
    path("cos_virtual", views.cos_virtual, name="cos_virtual"),
    re_path(r"^accesare(?P<id_accesare>\d+)$", views.detalii_accesare, name="accesare"),
]
