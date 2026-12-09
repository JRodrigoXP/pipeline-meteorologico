from fastapi import FastAPI, Query
from pydantic import BaseModel

from src.schemas import RegistroClima, ResultadoPipeline, StatusSaude
from src.database import inicializar_banco, obter_conexao
from src.etl import executar_etl

app = FastAPI(title="API Meteorológica - Sergipe", version="0.1.0")


@app.get("/health", response_model=StatusSaude)
def verificar_saude() -> StatusSaude:
    """Verifica se a API está em execução."""
    return StatusSaude(status="ok")


@app.post("/pipeline/run", response_model=ResultadoPipeline)
def rodar_pipeline() -> ResultadoPipeline:
    """Executa o pipeline ETL e retorna a quantidade de novos registros."""
    inseridos = executar_etl()
    return ResultadoPipeline(status="concluido", registros_inseridos=inseridos)


@app.get("/weather", response_model=list[RegistroClima])
def listar_clima(
    city: str | None = None,
    limit: int = Query(default=100, ge=1, le=1000),
) -> list[RegistroClima]:
    """Lista os registros meteorológicos com filtros opcionais de cidade e limite."""
    inicializar_banco()
    consulta = """
        SELECT
            id,
            city,
            timestamp,
            temperature_c,
            humidity_pct,
            precipitation_mm,
            temp_moving_avg_3h,
            thermal_status
        FROM weather_data
    """
    parametros: list[str | int] = []

    if city:
        consulta += " WHERE city = ?"
        parametros.append(city)

    consulta += " ORDER BY timestamp DESC LIMIT ?"
    parametros.append(limit)

    with obter_conexao() as conexao:
        linhas = conexao.execute(consulta, parametros).fetchall()

    return [RegistroClima(**dict(linha)) for linha in linhas]
