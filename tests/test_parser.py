import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from train_tracker.parser import (
    filter_todays_arrivals,
    get_upcoming_arrivals,
    parse_station_arrivals,
)

HELSINKI_TZ = ZoneInfo("Europe/Helsinki")
FIXTURE_PATH = Path(__file__).parent / "fixtures" / "sample_kuo.json"


@pytest.fixture
def raw_sample_data() -> list[dict]:
    """Lataa tallennetun testidatan JSON-tiedostosta."""
    with open(FIXTURE_PATH, encoding="utf-8") as f:
        return json.load(f)


def test_parse_station_arrivals_filters_cargo_and_parses_delays(raw_sample_data):
    arrivals = parse_station_arrivals(raw_sample_data, station_code="KUO")

    # Tavarajuna (T 5001) on suodatettu pois -> vain 2 matkustajajunaa jäljellä
    assert len(arrivals) == 2

    # Ensimmäinen juna: IC 65 (saapunut 15 min myöhässä)
    ic65 = arrivals[0]
    assert ic65.train_number == "IC 65"
    assert ic65.origin == "HKI"
    assert ic65.destination == "KUO"
    assert ic65.has_arrived is True
    assert ic65.is_late is True
    assert ic65.delay_minutes == 15
    # Tarkistetaan aikavyöhykemuunnos (12:00 UTC -> 14:00 Suomen talviaikaa)
    assert ic65.scheduled_time.hour == 14
    assert ic65.estimated_time.hour == 14
    assert ic65.estimated_time.minute == 15

    # Toinen juna: S 70 (tulossa ajoissa)
    s70 = arrivals[1]
    assert s70.train_number == "S 70"
    assert s70.has_arrived is False
    assert s70.is_late is False
    assert s70.delay_minutes == 0


def test_get_upcoming_arrivals_returns_only_not_arrived(raw_sample_data):
    arrivals = parse_station_arrivals(raw_sample_data, station_code="KUO")
    upcoming = get_upcoming_arrivals(arrivals)

    # Vain S 70 ei ole vielä saapunut
    assert len(upcoming) == 1
    assert upcoming[0].train_number == "S 70"


def test_filter_todays_arrivals(raw_sample_data):
    arrivals = parse_station_arrivals(raw_sample_data, station_code="KUO")

    # Testataan oikealla päivämäärällä (7.12.2026)
    same_day = datetime(2026, 12, 7, 15, 0, tzinfo=HELSINKI_TZ)
    assert len(filter_todays_arrivals(arrivals, now=same_day)) == 2

    # Testataan seuraavalla päivällä (8.12.2026) -> ei pitäisi löytyä junia
    next_day = datetime(2026, 12, 8, 10, 0, tzinfo=HELSINKI_TZ)
    assert len(filter_todays_arrivals(arrivals, now=next_day)) == 0
