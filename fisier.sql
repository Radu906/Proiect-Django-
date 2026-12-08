--
-- PostgreSQL database dump
--

\restrict KIoWJEHqaHz8fF0wFubfuvXq1LDubgIubKszAsyb57C2dSmNyPGkE8xZzzvsmxV

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: aplicatie_MagazinHaine_ambalaj; Type: TABLE DATA; Schema: django; Owner: radu
--



--
-- Name: aplicatie_MagazinHaine_ambalaj_id_seq; Type: SEQUENCE SET; Schema: django; Owner: radu
--

SELECT pg_catalog.setval('django."aplicatie_MagazinHaine_ambalaj_id_seq"', 1, false);


--
-- PostgreSQL database dump complete
--

\unrestrict KIoWJEHqaHz8fF0wFubfuvXq1LDubgIubKszAsyb57C2dSmNyPGkE8xZzzvsmxV

--
-- PostgreSQL database dump
--

\restrict lcRB6Nx0M4eczmZTWARopDfAZYvAwMw85k7THcsWEsoYRIH8sPpOZ2TQ2tJR8jf

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: aplicatie_MagazinHaine_categorie; Type: TABLE DATA; Schema: django; Owner: radu
--

INSERT INTO django."aplicatie_MagazinHaine_categorie" (id, nume, descriere, culoare, sigla, ordine_afisare, icon) VALUES (1, 'Tricouri', 'Tricouri casual pentru orice ocazie', '#2563eb', '', 1, '');
INSERT INTO django."aplicatie_MagazinHaine_categorie" (id, nume, descriere, culoare, sigla, ordine_afisare, icon) VALUES (2, 'Pantaloni', 'Blugi, chino și pantaloni eleganți', '#16a34a', '', 2, '');
INSERT INTO django."aplicatie_MagazinHaine_categorie" (id, nume, descriere, culoare, sigla, ordine_afisare, icon) VALUES (3, 'Rochii', 'Rochii de zi și de seară', '#db2777', '', 3, '');
INSERT INTO django."aplicatie_MagazinHaine_categorie" (id, nume, descriere, culoare, sigla, ordine_afisare, icon) VALUES (4, 'Geci', 'Geci și paltoane pentru sezonul rece', '#92400e', '', 4, '');
INSERT INTO django."aplicatie_MagazinHaine_categorie" (id, nume, descriere, culoare, sigla, ordine_afisare, icon) VALUES (5, 'Pulovere', 'Pulovere și cardigane', '#7c3aed', '', 5, '');


--
-- Name: aplicatie_MagazinHaine_categorie_id_seq; Type: SEQUENCE SET; Schema: django; Owner: radu
--

SELECT pg_catalog.setval('django."aplicatie_MagazinHaine_categorie_id_seq"', 5, true);


--
-- PostgreSQL database dump complete
--

\unrestrict lcRB6Nx0M4eczmZTWARopDfAZYvAwMw85k7THcsWEsoYRIH8sPpOZ2TQ2tJR8jf

--
-- PostgreSQL database dump
--

\restrict FW4ltngX7SnTu2ECecGOjafStHGoksuvWZRGJ64xFk0mJlgwWIfzTavfVoKB4Pb

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: aplicatie_MagazinHaine_brand; Type: TABLE DATA; Schema: django; Owner: radu
--

INSERT INTO django."aplicatie_MagazinHaine_brand" (id, nume, tara_origine, an_infiintare, site_web) VALUES (1, 'Nordic Wear', 'Suedia', 1998, 'https://www.nordicwear.example');


--
-- Name: aplicatie_MagazinHaine_brand_id_seq; Type: SEQUENCE SET; Schema: django; Owner: radu
--

SELECT pg_catalog.setval('django."aplicatie_MagazinHaine_brand_id_seq"', 1, true);


--
-- PostgreSQL database dump complete
--

\unrestrict FW4ltngX7SnTu2ECecGOjafStHGoksuvWZRGJ64xFk0mJlgwWIfzTavfVoKB4Pb

--
-- PostgreSQL database dump
--

\restrict Rfo456ysE6IwS6P5fMzmI5XeZ0mntM4qoUUI2FkX3Hee5fda2fiReBPwUoxKfAO

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: aplicatie_MagazinHaine_eveniment; Type: TABLE DATA; Schema: django; Owner: radu
--



--
-- Name: aplicatie_MagazinHaine_eveniment_id_seq; Type: SEQUENCE SET; Schema: django; Owner: radu
--

SELECT pg_catalog.setval('django."aplicatie_MagazinHaine_eveniment_id_seq"', 1, false);


--
-- PostgreSQL database dump complete
--

\unrestrict Rfo456ysE6IwS6P5fMzmI5XeZ0mntM4qoUUI2FkX3Hee5fda2fiReBPwUoxKfAO

--
-- PostgreSQL database dump
--

\restrict YqGNDL7x5HnBOsBj28ezBTD4v1igCCFfHVWQuLJZgVhHpMDv3FuycEWDU62eoFh

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: aplicatie_MagazinHaine_furnizor; Type: TABLE DATA; Schema: django; Owner: radu
--



--
-- Name: aplicatie_MagazinHaine_furnizor_id_seq; Type: SEQUENCE SET; Schema: django; Owner: radu
--

SELECT pg_catalog.setval('django."aplicatie_MagazinHaine_furnizor_id_seq"', 1, false);


--
-- PostgreSQL database dump complete
--

\unrestrict YqGNDL7x5HnBOsBj28ezBTD4v1igCCFfHVWQuLJZgVhHpMDv3FuycEWDU62eoFh

--
-- PostgreSQL database dump
--

\restrict CXCxgxwCmm0HrgsbYYkckdEz28HDO8UgCt0LTELytfAfdzRgd5R3aXSMWJR6leP

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: aplicatie_MagazinHaine_produs; Type: TABLE DATA; Schema: django; Owner: radu
--

INSERT INTO django."aplicatie_MagazinHaine_produs" (id, nume, descriere, pret, data_adaugare, gen, croiala, editie_limitata, materiale, brand_id, categorie_id, imagine, stoc, taguri) VALUES (1, 'Tricou alb basic', '', 49.99, '2026-10-22 11:59:35+03', 'unisex', 'oversize', false, '{bumbac}', 1, 1, NULL, 0, '{}');
INSERT INTO django."aplicatie_MagazinHaine_produs" (id, nume, descriere, pret, data_adaugare, gen, croiala, editie_limitata, materiale, brand_id, categorie_id, imagine, stoc, taguri) VALUES (2, 'Tricou negru basic', '', 49.99, '2026-10-22 12:00:02+03', 'unisex', 'regular', false, '{bumbac,elastan}', 1, 1, NULL, 0, '{}');
INSERT INTO django."aplicatie_MagazinHaine_produs" (id, nume, descriere, pret, data_adaugare, gen, croiala, editie_limitata, materiale, brand_id, categorie_id, imagine, stoc, taguri) VALUES (3, 'Blugi slim albastri', '', 99.99, '2026-10-22 12:00:49+03', 'barbati', 'slim', false, '{denim}', 1, 2, NULL, 0, '{}');
INSERT INTO django."aplicatie_MagazinHaine_produs" (id, nume, descriere, pret, data_adaugare, gen, croiala, editie_limitata, materiale, brand_id, categorie_id, imagine, stoc, taguri) VALUES (4, 'Pantaloni chino', '', 79.99, '2026-10-22 12:01:52+03', 'barbati', 'slim', false, '{bumbac}', 1, 2, NULL, 0, '{}');
INSERT INTO django."aplicatie_MagazinHaine_produs" (id, nume, descriere, pret, data_adaugare, gen, croiala, editie_limitata, materiale, brand_id, categorie_id, imagine, stoc, taguri) VALUES (6, 'Geaca de piele', '', 199.99, '2026-10-22 12:11:29+03', 'unisex', 'regular', false, '{"piele naturala"}', 1, 4, NULL, 0, '{}');
INSERT INTO django."aplicatie_MagazinHaine_produs" (id, nume, descriere, pret, data_adaugare, gen, croiala, editie_limitata, materiale, brand_id, categorie_id, imagine, stoc, taguri) VALUES (7, 'Cardigan de bumbac', '', 79.99, '2026-10-22 12:12:10+03', 'unisex', 'oversize', false, '{bumbac,acril}', 1, 5, NULL, 0, '{}');
INSERT INTO django."aplicatie_MagazinHaine_produs" (id, nume, descriere, pret, data_adaugare, gen, croiala, editie_limitata, materiale, brand_id, categorie_id, imagine, stoc, taguri) VALUES (5, 'Rochie florala', '', 119.99, '2026-10-22 12:03:55+03', 'femei', 'regular', true, '{viscoza}', 1, 3, NULL, 0, '{}');


--
-- Name: aplicatie_MagazinHaine_produs_id_seq; Type: SEQUENCE SET; Schema: django; Owner: radu
--

SELECT pg_catalog.setval('django."aplicatie_MagazinHaine_produs_id_seq"', 7, true);


--
-- PostgreSQL database dump complete
--

\unrestrict CXCxgxwCmm0HrgsbYYkckdEz28HDO8UgCt0LTELytfAfdzRgd5R3aXSMWJR6leP

--
-- PostgreSQL database dump
--

\restrict MvU9qe9MDHHmXCPf0oscKQGgiDemUvzUU3cPNoTD0e72NTc6QXpGMMtb4beSpKn

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: aplicatie_MagazinHaine_produs_evenimente; Type: TABLE DATA; Schema: django; Owner: radu
--



--
-- Name: aplicatie_MagazinHaine_produs_evenimente_id_seq; Type: SEQUENCE SET; Schema: django; Owner: radu
--

SELECT pg_catalog.setval('django."aplicatie_MagazinHaine_produs_evenimente_id_seq"', 1, false);


--
-- PostgreSQL database dump complete
--

\unrestrict MvU9qe9MDHHmXCPf0oscKQGgiDemUvzUU3cPNoTD0e72NTc6QXpGMMtb4beSpKn

--
-- PostgreSQL database dump
--

\restrict jiWcdOCoDAnUxzJp6RZq8Fzd59sB1KQO06EhxoqveHQCw7FcAbkcGsLYYcc47Ew

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: aplicatie_MagazinHaine_produs_furnizori; Type: TABLE DATA; Schema: django; Owner: radu
--



--
-- Name: aplicatie_MagazinHaine_produs_furnizori_id_seq; Type: SEQUENCE SET; Schema: django; Owner: radu
--

SELECT pg_catalog.setval('django."aplicatie_MagazinHaine_produs_furnizori_id_seq"', 1, false);


--
-- PostgreSQL database dump complete
--

\unrestrict jiWcdOCoDAnUxzJp6RZq8Fzd59sB1KQO06EhxoqveHQCw7FcAbkcGsLYYcc47Ew

--
-- PostgreSQL database dump
--

\restrict k4RMNcEnAUsKesX1wi0EP1mK0U2XqbhNJE0CjPHDmtw7y9a0aFXBBZnuxAfRDA8

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: aplicatie_MagazinHaine_varianta; Type: TABLE DATA; Schema: django; Owner: radu
--



--
-- Name: aplicatie_MagazinHaine_varianta_id_seq; Type: SEQUENCE SET; Schema: django; Owner: radu
--

SELECT pg_catalog.setval('django."aplicatie_MagazinHaine_varianta_id_seq"', 1, false);


--
-- PostgreSQL database dump complete
--

\unrestrict k4RMNcEnAUsKesX1wi0EP1mK0U2XqbhNJE0CjPHDmtw7y9a0aFXBBZnuxAfRDA8

--
-- PostgreSQL database dump
--

\restrict 1yHCipTYYfF05SIyrrOzCOyToYXY37A5wBoBMp8ckGlga7uqYtevYWcfbwwyo2P

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: aplicatie_MagazinHaine_tipmesaj; Type: TABLE DATA; Schema: django; Owner: radu
--

INSERT INTO django."aplicatie_MagazinHaine_tipmesaj" (id, nume, zile_minime_asteptare) VALUES (1, 'reclamație', 2);
INSERT INTO django."aplicatie_MagazinHaine_tipmesaj" (id, nume, zile_minime_asteptare) VALUES (2, 'întrebare', 2);
INSERT INTO django."aplicatie_MagazinHaine_tipmesaj" (id, nume, zile_minime_asteptare) VALUES (3, 'review', 4);
INSERT INTO django."aplicatie_MagazinHaine_tipmesaj" (id, nume, zile_minime_asteptare) VALUES (4, 'cerere', 4);
INSERT INTO django."aplicatie_MagazinHaine_tipmesaj" (id, nume, zile_minime_asteptare) VALUES (5, 'programare', 1);


--
-- Name: aplicatie_MagazinHaine_tipmesaj_id_seq; Type: SEQUENCE SET; Schema: django; Owner: radu
--

SELECT pg_catalog.setval('django."aplicatie_MagazinHaine_tipmesaj_id_seq"', 5, true);


--
-- PostgreSQL database dump complete
--

\unrestrict 1yHCipTYYfF05SIyrrOzCOyToYXY37A5wBoBMp8ckGlga7uqYtevYWcfbwwyo2P

--
-- PostgreSQL database dump
--

\restrict a6OQrxt4EkOITPLVtN4FZ13JFCkqgBB7ZCAeH3QUAKAovlx0clGz0niZ3mjeJAX

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: aplicatie_MagazinHaine_departament; Type: TABLE DATA; Schema: django; Owner: radu
--

INSERT INTO django."aplicatie_MagazinHaine_departament" (id, nume, telefon, data_infiintare) VALUES (1, 'Servicii clienți', '', NULL);
INSERT INTO django."aplicatie_MagazinHaine_departament" (id, nume, telefon, data_infiintare) VALUES (2, 'Comenzi', '', NULL);
INSERT INTO django."aplicatie_MagazinHaine_departament" (id, nume, telefon, data_infiintare) VALUES (3, 'QA', '', NULL);
INSERT INTO django."aplicatie_MagazinHaine_departament" (id, nume, telefon, data_infiintare) VALUES (4, 'Administrație', '', NULL);
INSERT INTO django."aplicatie_MagazinHaine_departament" (id, nume, telefon, data_infiintare) VALUES (5, 'Angajări', '', NULL);
INSERT INTO django."aplicatie_MagazinHaine_departament" (id, nume, telefon, data_infiintare) VALUES (6, 'Vânzări', '', NULL);


--
-- Name: aplicatie_MagazinHaine_departament_id_seq; Type: SEQUENCE SET; Schema: django; Owner: radu
--

SELECT pg_catalog.setval('django."aplicatie_MagazinHaine_departament_id_seq"', 6, true);


--
-- PostgreSQL database dump complete
--

\unrestrict a6OQrxt4EkOITPLVtN4FZ13JFCkqgBB7ZCAeH3QUAKAovlx0clGz0niZ3mjeJAX

--
-- PostgreSQL database dump
--

\restrict 3O7fd76YSG7LDvihLFcbkha4t8fCAnTbDOT0DEM0CLWSg2QEukqooGkfEGOOjNC

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: aplicatie_MagazinHaine_departament_tipuri_mesaj; Type: TABLE DATA; Schema: django; Owner: radu
--

INSERT INTO django."aplicatie_MagazinHaine_departament_tipuri_mesaj" (id, departament_id, tipmesaj_id) VALUES (1, 1, 1);
INSERT INTO django."aplicatie_MagazinHaine_departament_tipuri_mesaj" (id, departament_id, tipmesaj_id) VALUES (2, 1, 2);
INSERT INTO django."aplicatie_MagazinHaine_departament_tipuri_mesaj" (id, departament_id, tipmesaj_id) VALUES (3, 1, 5);
INSERT INTO django."aplicatie_MagazinHaine_departament_tipuri_mesaj" (id, departament_id, tipmesaj_id) VALUES (4, 2, 1);
INSERT INTO django."aplicatie_MagazinHaine_departament_tipuri_mesaj" (id, departament_id, tipmesaj_id) VALUES (5, 2, 2);
INSERT INTO django."aplicatie_MagazinHaine_departament_tipuri_mesaj" (id, departament_id, tipmesaj_id) VALUES (6, 2, 4);
INSERT INTO django."aplicatie_MagazinHaine_departament_tipuri_mesaj" (id, departament_id, tipmesaj_id) VALUES (7, 3, 1);
INSERT INTO django."aplicatie_MagazinHaine_departament_tipuri_mesaj" (id, departament_id, tipmesaj_id) VALUES (8, 3, 3);
INSERT INTO django."aplicatie_MagazinHaine_departament_tipuri_mesaj" (id, departament_id, tipmesaj_id) VALUES (9, 4, 3);
INSERT INTO django."aplicatie_MagazinHaine_departament_tipuri_mesaj" (id, departament_id, tipmesaj_id) VALUES (10, 4, 4);
INSERT INTO django."aplicatie_MagazinHaine_departament_tipuri_mesaj" (id, departament_id, tipmesaj_id) VALUES (11, 5, 4);
INSERT INTO django."aplicatie_MagazinHaine_departament_tipuri_mesaj" (id, departament_id, tipmesaj_id) VALUES (12, 6, 2);
INSERT INTO django."aplicatie_MagazinHaine_departament_tipuri_mesaj" (id, departament_id, tipmesaj_id) VALUES (13, 6, 5);


--
-- Name: aplicatie_MagazinHaine_departament_tipuri_mesaj_id_seq; Type: SEQUENCE SET; Schema: django; Owner: radu
--

SELECT pg_catalog.setval('django."aplicatie_MagazinHaine_departament_tipuri_mesaj_id_seq"', 13, true);


--
-- PostgreSQL database dump complete
--

\unrestrict 3O7fd76YSG7LDvihLFcbkha4t8fCAnTbDOT0DEM0CLWSg2QEukqooGkfEGOOjNC

