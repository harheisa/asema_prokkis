# Aseman saapuvat junat (Train Arrival Tracker)

Reaaliaikainen Python-sovellus, joka seuraa valitun rautatieaseman (oletuksena Kuopio, `KUO`) saapuvia matkustajajunia hyödyntäen Fintrafficin avointa **Digitraffic-rajapintaa**.

Sovellus on suunniteltu **KISS (Keep It Simple, Stupid)** -periaatteella: se ratkaisee rajatun ongelman selkeällä arkkitehtuurilla, tyyppiturvallisella datamallinnuksella ja automatisoidulla laadunvalvonnalla ilman raskasta infrastruktuuria.

---

## Keskeiset ominaisuudet

* **Seuraavaksi saapuvat junat:** Näyttää kolme seuraavaksi asemalle saapuvaa junaa visuaalisina mittarikortteina, joista näkee suoraan arvioidun saapumisajan ja mahdollisen myöhästymisen minuutteina.
* **Koko päivän tilannekuva:** Listaa kaikki kuluvan vuorokauden matkustajajunat (sekä jo saapuneet että tulossa olevat) ja esittää yhteenvedon päivän täsmällisyydestä.
* **Usean aseman tuki:** Sivupalkista voi vaihtaa tarkasteltavaa asemaa (esim. Kuopio, Helsinki, Tampere, Oulu, Turku, Jyväskylä).
* **Älykäs välimuisti:** Rajapintakutsut on välimuistitettu (TTL 60 s), mikä pitää sovelluksen nopeana ja kunnioittaa avoimen rajapinnan käyttörajoja.

---

## Teknologiat ja arkkitehtuuri

Projekti on rakennettu moderneilla Python-työkaluilla painottaen **vastuiden eriyttämistä (Separation of Concerns)** ja testattavuutta:

* **Kieli:** Python 3.11+ (tyyppivihjeet, `zoneinfo` aikavyöhykkeiden hallintaan)
* **Rajapintakutsut:** `httpx` (aikakatkaisut, uudelleenohjaukset ja mukautettu virheenkäsittely)
* **Datamallinnus & Validointi:** `Pydantic v2` (`@computed_field` myöhästymisten laskentaan)
* **Käyttöliittymä:** `Streamlit` & `Pandas`
* **Laadunvalvonta & CI:** `pytest` (yksikkötestit ilman verkkoyhteyttä), `Ruff` (linter & formatter) sekä `GitHub Actions`

### Projektin rakenne

```text
├── .github/workflows/tests.yml   # Automaattinen CI-putki (Ruff + Pytest)
├── src/train_tracker/
│   ├── models.py                 # Pydantic-datamallit ja myöhästymislaskenta
│   ├── client.py                 # Digitraffic API -yhteys ja virheenkäsittely
│   ├── parser.py                 # JSON-datan suodatus ja UTC -> Europe/Helsinki -muunnos
│   └── app.py                    # Streamlit-käyttöliittymä
├── tests/
│   ├── fixtures/sample_kuo.json  # Tallennettu testidata yksikkötesteille
│   └── test_parser.py            # Yksikkötestit jäsentimelle ja aikavyöhykelogiikalle
└── pyproject.toml                # Projektin riippuvuudet ja työkalujen asetukset
```

---

## Asennus ja käynnistys paikallisesti

Sovellus ei vaadi erillisiä API-avaimia tai tietokantapalvelimia.

1. **Kloonaa repositorio ja siirry kansioon:**
   ```bash
   git clone https://github.com/harheisa/asema_prokkis.git
   cd asema_prokkis
   ```

2. **Luo virtuaaliympäristö ja asenna riippuvuudet:**
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS / Linux:
   source .venv/bin/activate

   pip install -e ".[dev]"
   ```

3. **Käynnistä sovellus:**
   ```bash
   python -m streamlit run src/train_tracker/app.py
   ```

---

## Testaus ja koodin laatu

Projektin liiketoimintalogiikka (`parser.py` ja `models.py`) on eriytetty käyttöliittymästä ja testattu tallennetulla esimerkkidatalla (`tests/fixtures/`), jotta testit ovat nopeita eivätkä riipu verkkoyhteydestä.

```bash
# Aja yksikkötestit
pytest

# Tarkista koodin tyyli ja muotoilu
ruff check .
```

---

## Datan lähde ja lisenssi

Liikennetiedot haetaan [Fintrafficin Digitraffic-palvelusta](https://digitraffic.fi) (CC 4.0 BY -lisenssi).

---

## Live Demo

Klikkaa linkkiä: [asemaprokkis](https://asemaprokkis-dduzt3kb3ey7clx5qiufya.streamlit.app/)
