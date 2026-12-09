import httpx
import pandas as pd
import streamlit as st

URL_API = "http://127.0.0.1:8000"
CIDADES = ["Aracaju-SE", "Itabaiana-SE"]


def executar_atualizacao() -> dict:
    """Dispara o pipeline ETL através do endpoint POST /pipeline/run."""
    resposta = httpx.post(f"{URL_API}/pipeline/run", timeout=20.0)
    resposta.raise_for_status()
    return resposta.json()


def buscar_dados_clima(cidade: str, limite: int = 72) -> pd.DataFrame:
    """Busca registros meteorológicos filtrados por cidade via GET /weather."""
    resposta = httpx.get(
        f"{URL_API}/weather",
        params={"city": cidade, "limit": limite},
        timeout=10.0,
    )
    resposta.raise_for_status()
    dados = resposta.json()
    if not dados:
        return pd.DataFrame()

    df = pd.DataFrame(dados)
    return df.sort_values("timestamp").reset_index(drop=True)


def renderizar_dashboard() -> None:
    """Monta a interface interativa do dashboard no Streamlit."""
    st.set_page_config(
        page_title="Monitoramento Meteorológico - Sergipe",
        layout="wide",
    )
    st.title("Monitoramento Meteorológico - Sergipe")

    with st.sidebar:
        st.header("Filtros")
        cidade_selecionada = st.selectbox("Cidade", CIDADES)

        if st.button("Atualizar Dados", width="stretch"):
            try:
                resultado = executar_atualizacao()
                inseridos = resultado.get("registros_inseridos", 0)
                st.success(f"Atualização concluída ({inseridos} novos registros).")
            except httpx.HTTPError as erro:
                st.error(f"Erro ao atualizar pipeline: {erro}")

    try:
        df = buscar_dados_clima(cidade_selecionada)
    except httpx.HTTPError:
        st.error(
            "Não foi possível conectar à API FastAPI. "
            "Inicie o servidor com `poetry run task api`."
        )
        return

    if df.empty:
        st.warning(
            "Nenhum dado encontrado. Clique em 'Atualizar Dados' na barra lateral."
        )
        return

    ultimo = df.iloc[-1]
    col1, col2, col3 = st.columns(3)
    col1.metric("Temperatura Atual", f"{ultimo['temperature_c']:.1f} °C")
    col2.metric("Média Móvel (3h)", f"{ultimo['temp_moving_avg_3h']:.1f} °C")
    col3.metric("Conforto Térmico", str(ultimo["thermal_status"]))

    st.subheader("Temperatura vs Média Móvel (3h)")
    st.line_chart(df.set_index("timestamp")[["temperature_c", "temp_moving_avg_3h"]])

    st.subheader("Precipitação (mm)")
    st.bar_chart(df.set_index("timestamp")[["precipitation_mm"]])

    st.subheader("Dados Recentes")
    st.dataframe(
        df.sort_values("timestamp", ascending=False),
        width="stretch",
        hide_index=True,
    )


if __name__ == "__main__":
    renderizar_dashboard()
