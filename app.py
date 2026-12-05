import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import io

st.title("App Supervisor - Ranking / Reversão")
st.write("Suba as 3 bases que o app faz o ranking sozinho, sem macro!")

arquivo1 = st.file_uploader("1 - Suba a Planilha1", type=["xlsx"])
arquivo2 = st.file_uploader("2 - Suba a Planilha2", type=["xlsx"])
arquivo_rank = st.file_uploader("3 - Suba o RANKING", type=["xlsx"])

if arquivo1 and arquivo2 and arquivo_rank:
    df1 = pd.read_excel(arquivo1, sheet_name="Planilha1")
    df2 = pd.read_excel(arquivo2, sheet_name="Planilha2")
    df_rank = pd.read_excel(arquivo_rank, sheet_name="RANKING")

    # PASSO 1: PROCV AT = VLOOKUP(B2, Planilha2!D:U, 18)
    # B = 2ª coluna da Planilha1, D = 4ª da Planilha2, U = 21ª da Planilha2
    mapa_procv = dict(zip(df2.iloc[:, 3], df2.iloc[:, 20]))
    df1["PROCV_PLANILHA2"] = df1.iloc[:, 1].map(mapa_procv)

    # PASSO 2: TABELA DINÂMICA - agrupa por PROCV, conta CONTRATO e soma RISCO
    tabela = df1.groupby("PROCV_PLANILHA2", dropna=False).agg(
        Contagem_CONTRATO=("CONTRATO", "count"),
        Soma_RISCO=("RISCO", "sum")
    ).reset_index()

    st.subheader("Tabela Dinâmica")
    st.dataframe(tabela)

    # PASSO 3: RANKING H = PROCV do RANKING na Tabela
    # D = 4ª coluna do RANKING
    mapa_tabela = dict(zip(tabela["PROCV_PLANILHA2"], tabela["Soma_RISCO"]))
    df_rank["RECEBIMENTO"] = df_rank.iloc[:, 3].map(mapa_tabela)

    # PASSO 4: BASE_REVERSÃO - CORRIGIDO
    df_base_rev = df1.copy()
    data_limite = datetime.now() - timedelta(days=120)

    # Coluna R = 18ª coluna (índice 17)
    col_R = df_base_rev.iloc[:, 17]

    if pd.api.types.is_datetime64_any_dtype(col_R):
        # É DATA: mantém só os últimos 120 dias
        df_base_rev = df_base_rev[col_R >= data_limite]
        tipo_R = "DATA - usou 120 dias atrás"
    else:
        # É NÚMERO: mantém só <= 120
        df_base_rev = df_base_rev[pd.to_numeric(col_R, errors='coerce') <= 120]
        tipo_R = "NÚMERO - usou <= 120"

    # Coluna AQ = 43ª coluna (índice 42) - apaga quem tem AQ = 1
    col_AQ = df_base_rev.iloc[:, 42]
    df_base_rev = df_base_rev[pd.to_numeric(col_AQ, errors='coerce') != 1]

    st.success(f"Pronto! Planilha1: {len(df1)} linhas | Base Reversão: {len(df_base_rev)} linhas | Coluna R era: {tipo_R}")

    # PASSO 5: REVERSÃO - mesma dinâmica mas só na base limpa
    reversao = df_base_rev.groupby("PROCV_PLANILHA2", dropna=False).agg(
        Contagem_CONTRATO=("CONTRATO", "count"),
        Soma_RISCO=("RISCO", "sum")
    ).reset_index()

    # RANKING J = PROCV na REVERSÃO
    mapa_rev = dict(zip(reversao["PROCV_PLANILHA2"], reversao["Soma_RISCO"]))
    df_rank["PLUS_REVERSAO"] = df_rank.iloc[:, 3].map(mapa_rev)

    # PASSO 6: L e M - IPF FINAL e IPF
    # L = H + I + J + K  |  M = L / G
    # H = RECEBIMENTO (coluna 8), I, J, K já existem no RANKING
    # Garante que são números
    for col in ["RECEBIMENTO", "PLUS_REVERSAO"]:
        df_rank[col] = pd.to_numeric(df_rank[col], errors='coerce').fillna(0)

    # I e K e G são colunas originais do RANKING: I=9ª, K=11ª, G=7ª
    df_rank["IPF_FINAL"] = df_rank["RECEBIMENTO"] + pd.to_numeric(df_rank.iloc[:, 8], errors='coerce').fillna(0) + df_rank["PLUS_REVERSAO"] + pd.to_numeric(df_rank.iloc[:, 10], errors='coerce').fillna(0)
    df_rank["IPF"] = df_rank["IPF_FINAL"] / pd.to_numeric(df_rank.iloc[:, 6], errors='coerce').replace(0, pd.NA)

    st.subheader("RANKING Final")
    st.dataframe(df_rank.head(20))

    # BAIXAR - .xlsx que abre no Excel e no LibreOffice
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df1.to_excel(writer, sheet_name="Planilha1", index=False)
        tabela.to_excel(writer, sheet_name="Tabela Dinamica", index=False)
        df_base_rev.to_excel(writer, sheet_name="BASE_REVERSAO", index=False)
        reversao.to_excel(writer, sheet_name="REVERSAO", index=False)
        df_rank.to_excel(writer, sheet_name="RANKING", index=False)

    st.download_button(
        "📥 Baixar Base Pronta pra Operação (.xlsx)",
        data=buffer.getvalue(),
        file_name="BASE_PARA_OPERACAO.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    st.info("Esse .xlsx abre igual no Excel e no LibreOffice Calc!")