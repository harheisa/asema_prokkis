import httpx

BASE_URL = "https://digitraffic.fi"


class DigitrafficError(Exception):
    """Mukautettu virheluokka rajapinnan ongelmille."""


def fetch_station_trains(station_code: str = "KUO") -> list[dict]:
    """
    Hakee aseman reaaliaikaiset junatiedot Digitraffic-rajapinnasta.
    Oletuksena Kuopio (KUO).
    """
    url = f"{BASE_URL}/live-trains/station/{station_code.upper()}"
    
    # Digitraffic suosittelee tunnistetietoa otsakkeissa
    headers = {
        "Digitraffic-User": "PortfolioProject/TrainTracker",
        "Accept": "application/json",
    }
    
    # Rajataan haku vain saapuviin juniin (vähentää turhaa dataa)
    params = {
        "arrived_trains": 20,      # Jo saapuneet junat (tämän päivän näkymää varten)
        "arriving_trains": 20,     # Tulossa olevat junat
        "departed_trains": 0,      # Ei tarvita pelkästään lähteviä
        "departing_trains": 0,
        "include_nonstopping": "false",  # Ohittavat tavarajunat pois
    }

    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.get(url, headers=headers, params=params)
            response.raise_for_status()
            return response.json()
            
    except httpx.TimeoutException as exc:
        raise DigitrafficError("Yhteys Digitraffic-rajapintaan aikakatkaistiin.") from exc
    except httpx.HTTPStatusError as exc:
        raise DigitrafficError(
            f"Digitraffic palautti virhekoodin: {exc.response.status_code}"
        ) from exc
    except httpx.RequestError as exc:
        raise DigitrafficError(f"Verkkovirhe haettaessa junatietoja: {exc}") from exc
