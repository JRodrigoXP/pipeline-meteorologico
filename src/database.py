import sqlite3

DB_PATH = "weather.db"


def get_connection(db_path: str = DB_PATH) -> sqlite3.Connection:
    """Abre conexão com o banco SQLite configurando row_factory."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str = DB_PATH) -> None:
    """Cria a tabela weather_data caso ainda não exista."""
    with get_connection(db_path) as conn:
        conn.execute(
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
        conn.commit()


if __name__ == "__main__":
    init_db()
