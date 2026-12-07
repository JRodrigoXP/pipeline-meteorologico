from pydantic import BaseModel


class StatusSaude(BaseModel):
    status: str


class ResultadoPipeline(BaseModel):
    status: str
    registros_inseridos: int


class RegistroClima(BaseModel):
    id: int
    city: str
    timestamp: str
    temperature_c: float | None = None
    humidity_pct: float | None = None
    precipitation_mm: float | None = None
    temp_moving_avg_3h: float | None = None
    thermal_status: str | None = None
