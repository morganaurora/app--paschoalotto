import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import io

st.title("App Supervisor - Paschoalotto")

aba_ranking, aba_bases, aba_pastas = st.tabs([
    "📊 Ranking",
    "📁 Bases Operacionais",
    "🗂️ Pastas do Supervisor"
])

# ===== ABA 1 - RANKING =====
with aba_ranking:
    st.header("Ranking / Reversão")
    st.write("Suba as 3 bases que o app faz tudo sozinho, sem macro!")

    arquivo1 = st.file_uploader("1 - Planilha1", type=["xlsx"], key="p1")
    arquivo2 = st.file_uploader("2 - Planilha2", type=["xlsx"], key="p2")
    arquivo_rank = st.file_uploader("3 - RANKING", type=["xlsx"], key="rk")

    if arquivo1 and arquivo2 and arquivo_rank:
        df1 = pd.read_excel(arquivo1, sheet_name="Planilha1")
        df2 = pd.read_excel(arquivo2, sheet_name="Planilha2")
        df_rank = pd.read_excel(arquivo_rank, sheet_name="RANKING")

        # PASSO 1: PROCV - B da Planilha1 com D:U da Planilha2
        mapa_procv = dict(zip(df2.iloc[:, 3], df2.iloc[:, 20]))
        df1["PROCV_PLANILHA2"] = df1.iloc[:, 1].map(mapa_procv)

        # PASSO 2: Tabela Dinâmica - conta CONTRATO, soma RISCO
        tabela = df1.groupby("PROCV_PLANILHA2", dropna=False).agg(
            Contagem_CONTRATO=("CONTRATO", "count"),
            Soma_RISCO=("RISCO", "sum")
        ).reset_index()

        # RANKING H
        mapa_tabela = dict(zip(tabela["PROCV_PLANILHA2"], tabela["Soma_RISCO"]))
        df_rank["RECEBIMENTO"] = df_rank.iloc[:, 3].map(mapa_tabela)

        # PASSO 4: BASE_REVERSÃO - R é DATA ou NÚMERO
        df_base_rev = df1.copy()
        data_limite = datetime.now() - timedelta(days=120)
        col_R = df_base_rev.iloc[:, 17]

        if pd.api.types.is_datetime64_any_dtype(col_R):
            df_base_rev = df_base_rev[col_R >= data_limite]
            tipo_R = "DATA"
        else:
            df_base_rev = df_base_rev[pd.to_numeric(col_R, errors='coerce') <= 120]
            tipo_R = "NÚMERO"

        # AQ = 1 apaga
        col_AQ = df_base_rev.iloc[:, 42]
        df_base_rev = df_base_rev[pd.to_numeric(col_AQ, errors='coerce') != 1]

        # REVERSÃO + RANKING J
        reversao = df_base_rev.groupby("PROCV_PLANILHA2", dropna=False).agg(
           