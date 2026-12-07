from datetime import datetime
from pydantic import BaseModel, computed_field


class TrainArrival(BaseModel):
    """Malli yhdelle asemalle saapuvalle junalle."""

    train_number: str          # Esim. "IC 65" tai "S 70"
    origin: str                # Lähtöaseman lyhenne, esim. "HKI"
    destination: str           # Määränpään lyhenne, esim. "KAO"
    scheduled_time: datetime   # Aikataulun mukainen saapumisaika (Suomen ajassa)
    estimated_time: datetime   # Arvioitu tai toteutunut saapumisaika (Suomen ajassa)
    actual_time: datetime | None = None  # Toteutunut saapumisaika (None, jos ei vielä perillä)
    cancelled: bool = False    # Onko juna peruttu

    @computed_field
    @property
    def delay_minutes(self) -> int:
        """Laskee myöhästymisen minuutteina (0, jos ajoissa tai etuajassa)."""
        diff = (self.estimated_time - self.scheduled_time).total_seconds()
        minutes = int(round(diff / 60))
        return max(0, minutes)

    @computed_field
    @property
    def is_late(self) -> bool:
        """Palauttaa True, jos juna on myöhässä vähintään 1 minuutin."""
        return self.delay_minutes > 0

    @computed_field
    @property
    def has_arrived(self) -> bool:
        """Palauttaa True, jos juna on jo saapunut asemalle."""
        return self.actual_time is not None
