# Pipeline de Dados Meteorológicos — Sergipe

Pipeline de dados climáticos que coleta medições horárias públicas da API **Open-Meteo** para **Itabaiana-SE** e **Aracaju-SE**, processa os dados com **Pandas**, persiste em **SQLite** e os disponibiliza por meio de uma API REST com **FastAPI**.

## Arquitetura

```text
Open-Meteo API
      │  (dados horários: temperatura, umidade e precipitação)
      ▼
src/etl.py (Pandas)
      │  (limpeza, ISO-8601, média móvel 3h, classificação térmica)
      ▼
weather.db (SQLite — src/database.py)
      │  (tabela weather_data com UNIQUE(city, timestamp))
      ▼
src/api.py (FastAPI + Pydantic)
      └─ GET /health | POST /pipeline/run | GET /weather
```

## Estrutura do Projeto

```text
weather-pipeline/
├── pyproject.toml
├── .gitignore
├── README.md
└── src/
    ├── __init__.py
    ├── database.py   # Conexão e criação da tabela weather_data no SQLite
    ├── etl.py        # Coleta na Open-Meteo, transformação com Pandas e carga
    └── api.py        # Endpoints FastAPI com validação Pydantic
```

## Instalação

Pré-requisitos: **Python 3.12+** e **Poetry**.

```bash
poetry install
```

## Como Usar

### 1. Executar o pipeline ETL manualmente
Cria o banco `weather.db` (se não existir), busca os dados dos últimos 3 dias e insere sem duplicar registros:

```bash
poetry run python -m src.etl
```

### 2. Iniciar a API REST
```bash
poetry run task api
```

A documentação interativa ficará disponível em `http://127.0.0.1:8000/docs`.

#### Endpoints disponíveis
- `GET /health` — verifica se a API está ativa.
- `POST /pipeline/run` — executa o pipeline ETL e retorna a quantidade de novos registros inseridos.
- `GET /weather` — lista os registros armazenados, com filtros opcionais:
  - `city`: nome da cidade (ex.: `Aracaju-SE` ou `Itabaiana-SE`)
  - `limit`: quantidade máxima de registros (padrão `100`, entre `1` e `1000`)

### 3. Qualidade de Código
```bash
poetry run task lint
poetry run task format
```
