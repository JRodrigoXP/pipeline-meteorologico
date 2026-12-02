import sqlite3

CAMINHO_BANCO = "weather.db"


def obter_conexao(caminho_banco: str = CAMINHO_BANCO) -> sqlite3.Connection:
    """Abre conexão com o banco SQLite configurando row_factory."""
    conexao = sqlite3.connect(caminho_banco)
    conexao.row_factory = sqlite3.Row
    return conexao


def inicializar_banco(caminho_banco: str = CAMINHO_BANCO) -> None:
    """Cria a tabela weather_data caso ainda não exista."""
    with obter_conexao(caminho_banco) as conexao:
        conexao.execute(
            """
            CREATE TABLE IF NOT EXISTS weather_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                temperature_c REAL,
                humidity_pct REAL,
                precipitation_mm REAL,
                temp_moving_avg_3h REAL,
                thermal_status TEXT,
                UNIQUE(city, timestamp)
            )
            """
        )
        conexao.commit()


if __name__ == "__main__":
    inicializar_banco()
