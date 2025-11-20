# MiniTasker Backend
## Pregled

MiniTasker backend je razvijen koristeći Flask i funkcionalni pristup, sa potpunim CRUD-om za korisnike i zadatke (tasks).

### Tehnologije i arhitektura:

-**Backend:** Flask (funkcionalni pristup)

-**Baza podataka:** lokalni PostgreSQL

-**ORM:** SQLAlchemy

-**Validacija:** uslovima unutar ruta

-**Autentifikacija / autorizacija:** sesije potpisane SECRET_KEY iz `.env_postgres`

-**Konekcija sa bazom:** preko DATABASE_URL iz .env_postgres

## Funkcionalnosti

-CRUD operacije za **UserModel**

-CRUD operacije za **TaskModel**

-Login i logout korisnika sa sesijama

-Taskovi povezani sa korisnikom preko relacije `user.tasks`

-Validacija polja i vlasništva nad zadacima

## Sledeći koraci

-Prelazak na **objektno-orijentisani pristup** za rute koristeći **Flask-Smorest**

-Validacija preko **schema**, umesto manuelnih if provera

-Implementacija **JWT autentifikacije** za sigurniji pristup

-Automatsko generisanje **OpenAPI specifikacije** za lakšu dokumentaciju i integraciju sa front-endom