# Pipeline de Dados Meteorológicos — Sergipe

Pipeline de dados climáticos que coleta medições horárias públicas da API **Open-Meteo** para **Itabaiana-SE** e **Aracaju-SE**, processa os dados com **Pandas**, persiste em **SQLite**, expõe via API REST com **FastAPI** e exibe em um dashboard interativo com **Streamlit**.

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
      │  GET /health | POST /pipeline/run | GET /weather
      ▼
src/dashboard.py (Streamlit)
      └─ KPIs, gráficos de temperatura/precipitação e tabela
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
    ├── api.py        # Endpoints FastAPI com validação Pydantic
    └── dashboard.py  # Interface Streamlit consumindo a API FastAPI
```

## Instalação

Pré-requisitos: **Python 3.12+** e **Poetry**.

```bash
poetry install
```

## Como Usar

### 1. Iniciar a API REST
Em um terminal, suba o servidor FastAPI:

```bash
poetry run task api
```

A documentação interativa ficará disponível em `http://127.0.0.1:8000/docs`.

#### Endpoints disponíveis
- `GET /health` — verifica se a API está ativa.
- `POST /pipeline/run` — executa o pipeline ETL e retorna a quantidade de novos registros inseridos.
- `GET /weather` — lista os registros armazenados, com filtros opcionais:
  - `city`: nome da cidade (`Aracaju-SE` ou `Itabaiana-SE`)
  - `limit`: quantidade máxima de registros (padrão `100`, entre `1` e `1000`)

### 2. Iniciar o Dashboard Streamlit
Em outro terminal (com a API rodando), inicie a interface web:

```bash
poetry run task dash
```

No dashboard, selecione a cidade na barra lateral e clique em **Atualizar Dados** para disparar o pipeline e visualizar KPIs, gráfico de temperatura vs média móvel (3h), precipitação e tabela de registros.

### 3. Executar o ETL manualmente (opcional)
```bash
poetry run python -m src.etl
```

### 4. Qualidade de Código
```bash
poetry run task lint
poetry run task format
```
