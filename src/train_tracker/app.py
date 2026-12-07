from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

from train_tracker.client import DigitrafficError, fetch_station_trains
from train_tracker.models import TrainArrival
from train_tracker.parser import (
    filter_todays_arrivals,
    get_upcoming_arrivals,
    parse_station_arrivals,
)

HELSINKI_TZ = ZoneInfo("Europe/Helsinki")

st.set_page_config(
    page_title="Aseman saapuvat junat",
    page_icon="🚆",
    layout="wide",
)


@st.cache_data(ttl=60)
def load_station_data(station_code: str) -> list[TrainArrival]:
    """Hakee ja jäsentää junatiedot. Välimuisti päivittyy 60 sekunnin välein."""
    raw_data = fetch_station_trains(station_code)
    return parse_station_arrivals(raw_data, station_code)


def format_status(train: TrainArrival) -> str:
    """Luo selkeän ja johdonmukaisen tilatekstin junalle."""
    if train.cancelled:
        return "❌ Peruttu"

    if train.has_arrived:
        if train.is_late:
            return f"⚠️ Saapunut (+{train.delay_minutes} min)"
        return "✅ Saapunut (ajoissa)"

    if train.is_late:
        return f"⚠️ Myöhässä (+{train.delay_minutes} min)"
    return "🟢 Tulossa (ajoissa)"


def build_dataframe(trains: list[TrainArrival]) -> pd.DataFrame:
    """Muuntaa TrainArrival-oliot siistiksi taulukoksi."""
    rows = []
    for t in trains:
        rows.append(
            {
                "Juna": t.train_number,
                "Reitti": f"{t.origin} ➔ {t.destination}",
                "Aikataulun mukainen": t.scheduled_time.strftime("%H:%M"),
                "Arvio / Toteutunut": t.estimated_time.strftime("%H:%M"),
                "Tila": format_status(t),
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    st.title("🚆 Aseman saapuvat junat")

    # Sivupalkki aseman valinnalle ja päivitykselle
    with st.sidebar:
        st.header("Asetukset")
        station_options = {
            "Kuopio (KUO)": "KUO",
            "Helsinki (HKI)": "HKI",
            "Tampere (TPE)": "TPE",
            "Oulu (OL)": "OL",
            "Turku (TKU)": "TKU",
            "Jyväskylä (JY)": "JY",
        }
        selected_label = st.selectbox("Valitse asema", list(station_options.keys()))
        station_code = station_options[selected_label]

        if st.button("🔄 Päivitä tiedot nyt"):
            st.cache_data.clear()

        now_str = datetime.now(HELSINKI_TZ).strftime("%H:%M:%S")
        st.caption(f"Sivu ladattu klo {now_str} (välimuisti 60 s)")

    # Datan lataus ja virheenkäsittely
    try:
        all_arrivals = load_station_data(station_code)
    except DigitrafficError as e:
        st.error(f"Tietojen haku epäonnistui: {e}")
        return

    todays_trains = filter_todays_arrivals(all_arrivals)
    upcoming_trains = get_upcoming_arrivals(todays_trains, limit=5)

    # Seuraavaksi saapuvat junat ---
    st.subheader(f"Seuraavaksi saapuvat junat – {selected_label}")

    if not upcoming_trains:
        st.info("Ei enää saapuvia junia tälle päivälle.")
    else:
        # Näytetään kolme seuraavaa junaa visuaalisina kortteina
        cols = st.columns(min(3, len(upcoming_trains)))
        for idx, train in enumerate(upcoming_trains[:3]):
            with cols[idx]:
                time_display = train.estimated_time.strftime("%H:%M")
                delta_text = (
                    f"+{train.delay_minutes} min myöhässä"
                    if train.is_late
                    else "Ajoissa"
                )
                delta_color = "inverse" if train.is_late else "normal"

                train_label = (
                    f"{train.train_number} ({train.origin} ➔ {train.destination})"
                )
                st.metric(
                    label=train_label,
                    value=time_display,
                    delta=delta_text,
                    delta_color=delta_color,
                )


    st.divider()

    # Koko tämän päivän saapuvat junat ---
    st.subheader("Tämän päivän kaikki saapuvat junat")

    if not todays_trains:
        st.warning("Tälle päivälle ei löytynyt junatietoja.")
    else:
        # Yhteenvetomittarit päivän täsmällisyydestä
        late_count = sum(1 for t in todays_trains if t.is_late and not t.cancelled)
        st.caption(
            f"Yhteensä {len(todays_trains)} junaa tänään | Myöhässä: {late_count} kpl"
        )

        df = build_dataframe(todays_trains)
        st.dataframe(df, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
