import httpx
import pandas as pd

from src.database import CAMINHO_BANCO, inicializar_banco, obter_conexao

URL_OPEN_METEO = "https://api.open-meteo.com/v1/forecast"

CIDADES: dict[str, tuple[float, float]] = {
    "Itabaiana-SE": (-10.685, -37.425),
    "Aracaju-SE": (-10.911, -37.071),
}


def classificar_conforto_termico(temperatura_c: float) -> str:
    """Classifica o conforto térmico com base na temperatura em °C."""
    if temperatura_c < 24.0:
        return "Ameno"
    if temperatura_c <= 29.0:
        return "Agradável"
    return "Quente"


def buscar_clima_cidade(
    cliente: httpx.Client, latitude: float, longitude: float
) -> dict:
    """Consulta dados horários dos últimos 3 dias na API Open-Meteo."""
    parametros = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation",
        "past_days": 3,
        "forecast_days": 1,
        "timezone": "America/Sao_Paulo",
    }
    resposta = cliente.get(URL_OPEN_METEO, params=parametros)
    resposta.raise_for_status()
    return resposta.json()


def transformar_dados_clima(cidade: str, dados_brutos: dict) -> pd.DataFrame:
    """Limpa, padroniza e enriquece os dados meteorológicos com Pandas."""
    dados_horarios = dados_brutos.get("hourly", {})
    df = pd.DataFrame(
        {
            "timestamp": dados_horarios.get("time", []),
            "temperature_c": dados_horarios.get("temperature_2m", []),
            "humidity_pct": dados_horarios.get("relative_humidity_2m", []),
            "precipitation_mm": dados_horarios.get("precipitation", []),
        }
    )

    df = df.dropna().copy()
    if df.empty:
        return df

    df["timestamp"] = pd.to_datetime(df["timestamp"]).dt.strftime("%Y-%m-%dT%H:%M:%S")
    df = df.sort_values("timestamp").reset_index(drop=True)
    df["temp_moving_avg_3h"] = (
        df["temperature_c"].rolling(window=3, min_periods=1).mean().round(2)
    )
    df["thermal_status"] = df["temperature_c"].apply(classificar_conforto_termico)
    df["city"] = cidade

    return df[
        [
            "city",
            "timestamp",
            "temperature_c",
            "humidity_pct",
            "precipitation_mm",
            "temp_moving_avg_3h",
            "thermal_status",
        ]
    ]


def carregar_dados_clima(df: pd.DataFrame, caminho_banco: str = CAMINHO_BANCO) -> int:
    """Insere os registros tratados no SQLite ignorando duplicatas."""
    if df.empty:
        return 0

    linhas = list(df.itertuples(index=False, name=None))
    with obter_conexao(caminho_banco) as conexao:
        cursor = conexao.executemany(
            """
            INSERT OR IGNORE INTO weather_data (
                city,
                timestamp,
                temperature_c,
                humidity_pct,
                precipitation_mm,
                temp_moving_avg_3h,
                thermal_status
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            linhas,
        )
        conexao.commit()
        return cursor.rowcount


def executar_etl(caminho_banco: str = CAMINHO_BANCO) -> int:
    """Executa o pipeline completo de extração, transformação e carga."""
    inicializar_banco(caminho_banco)
    total_inseridos = 0

    with httpx.Client(timeout=15.0) as cliente:
        for cidade, (latitude, longitude) in CIDADES.items():
            dados_brutos = buscar_clima_cidade(cliente, latitude, longitude)
            df = transformar_dados_clima(cidade, dados_brutos)
            total_inseridos += carregar_dados_clima(df, caminho_banco)

    return total_inseridos


if __name__ == "__main__":
    inseridos = executar_etl()
    print(f"ETL concluído. Registros inseridos: {inseridos}")
