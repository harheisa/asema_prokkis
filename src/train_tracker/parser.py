from datetime import datetime
from zoneinfo import ZoneInfo

from train_tracker.models import TrainArrival

HELSINKI_TZ = ZoneInfo("Europe/Helsinki")


def _parse_finnish_time(iso_str: str | None) -> datetime | None:
    """Muuntaa UTC-aikaleiman (ISO 8601) Suomen aikavyöhykkeelle."""
    if not iso_str:
        return None
    # Korvataan 'Z' muodolla '+00:00', jotta fromisoformat toimii kaikissa Python-versioissa
    dt_utc = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    return dt_utc.astimezone(HELSINKI_TZ)


def parse_station_arrivals(
    raw_trains: list[dict], station_code: str = "KUO"
) -> list[TrainArrival]:
    """
    Suodattaa ja muuntaa Digitrafficin raakadatan TrainArrival-olioiksi
    tietylle asemalle.
    """
    target_station = station_code.upper()
    arrivals: list[TrainArrival] = []

    for train in raw_trains:
        # Ohitetaan tavarajunat ja muut kuin kauko-/lähijunat halutessa
        if train.get("trainCategory") not in ("Long-distance", "Commuter"):
            continue

        rows = train.get("timeTableRows", [])
        if not rows:
            continue

        # Junan lähtö- ja pääteasema saadaan aikataulun ensimmäisestä ja viimeisestä rivistä
        origin = rows[0].get("stationShortCode", "???")
        destination = rows[-1].get("stationShortCode", "???")

        # Etsitään juuri halutun aseman saapumisrivi (ARRIVAL)
        arrival_row = next(
            (
                row
                for row in rows
                if row.get("stationShortCode") == target_station
                and row.get("type") == "ARRIVAL"
            ),
            None,
        )

        if not arrival_row:
            continue

        scheduled = _parse_finnish_time(arrival_row.get("scheduledTime"))
        if not scheduled:
            continue

        actual = _parse_finnish_time(arrival_row.get("actualTime"))
        live_estimate = _parse_finnish_time(arrival_row.get("liveEstimateTime"))

        # Jos juna on jo saapunut, käytetään toteutunutta aikaa;
        # muuten ennustetta, tai oletuksena aikataulun mukaista aikaa.
        estimated = actual or live_estimate or scheduled

        train_type = train.get("trainType", "")
        train_num = train.get("trainNumber", "")
        full_train_name = f"{train_type} {train_num}".strip()

        arrivals.append(
            TrainArrival(
                train_number=full_train_name,
                origin=origin,
                destination=destination,
                scheduled_time=scheduled,
                estimated_time=estimated,
                actual_time=actual,
                cancelled=train.get("cancelled", False),
            )
        )

    # Järjestetään junat arvioidun saapumisajan mukaan vanhimmasta uusimpaan
    return sorted(arrivals, key=lambda t: t.estimated_time)


def filter_todays_arrivals(
    arrivals: list[TrainArrival], now: datetime | None = None
) -> list[TrainArrival]:
    """Palauttaa kaikki kuluvan vuorokauden aikana saapuvat (ja saapuneet) junat."""
    current_time = now or datetime.now(HELSINKI_TZ)
    today = current_time.date()

    return [
        train
        for train in arrivals
        if train.scheduled_time.date() == today or train.estimated_time.date() == today
    ]


def get_upcoming_arrivals(
    arrivals: list[TrainArrival], limit: int = 5
) -> list[TrainArrival]:
    """Palauttaa seuraavaksi saapuvat junat, jotka eivät ole vielä perillä."""
    upcoming = [
        train for train in arrivals if not train.has_arrived and not train.cancelled
    ]
    return upcoming[:limit]
