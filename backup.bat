@ECHO OFF

IF EXIST fisier.sql DEL fisier.sql
SET PGPASSWORD=radu

ECHO Realizam procesarea tabelelor

(FOR %%t IN ("aplicatie_MagazinHaine_ambalaj"
    "aplicatie_MagazinHaine_categorie"
    "aplicatie_MagazinHaine_brand"
    "aplicatie_MagazinHaine_eveniment"
    "aplicatie_MagazinHaine_furnizor"
    "aplicatie_MagazinHaine_produs"
    "aplicatie_MagazinHaine_produs_evenimente"
    "aplicatie_MagazinHaine_produs_furnizori"
    "aplicatie_MagazinHaine_varianta"
    "aplicatie_MagazinHaine_tipmesaj"
    "aplicatie_MagazinHaine_departament"
    "aplicatie_MagazinHaine_departament_tipuri_mesaj") DO (
    ECHO Tabelul %%t

    "C:\Program Files\PostgreSQL\18\bin\pg_dump.exe" --column-inserts --data-only --inserts -h localhost -U radu -p 5432 -d magazinhaine -t "django.\"%%~t\"" >> fisier.sql
))

SET PGPASSWORD=

