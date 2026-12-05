import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import io
st.title("App Supervisor - Paschoalotto")
aba_ranking, aba_bases, aba_pastas = st.tabs(["📊 Ranking", "📁 Bases Operacionais", "🗂️ Pastas do Supervisor"])
with aba_ranking:
    st.header("Ranking / Reversão")
    arquivo1 = st.file_uploader("1 - Planilha1", type=["xlsx"], key="p1")
    arquivo2 = st.file_uploader("2 - Planilha2", type=["xlsx"], key="p2")
    arquivo_rank = st.file_uploader("3 - RANKING", type=["xlsx"], key="rk")
    if arquivo1 and arquivo2 and arquivo_rank:
        df1 = pd.read_excel(arquivo1, sheet_name="Planilha1")
        df2 = pd.read_excel(arquivo2, sheet_name="Planilha2")
        df_rank = pd.read_excel(arquivo_rank, sheet_name="RANKING")
        mapa_procv = dict(zip(df2.iloc[:, 3], df2.iloc[:, 20]))
        df1["PROCV_PLANILHA2"] = df1.iloc[:, 1].map(mapa_procv)
        tabela = df1.groupby("PROCV_PLANILHA2", dropna=False).agg({"CONTRATO": "count", "RISCO": "sum"}).reset_index()
        tabela.columns = ["PROCV_PLANILHA2", "Contagem_CONTRATO", "Soma_RISCO"]
        mapa_tabela = dict(zip(tabela["PROCV_PLANILHA2"], tabela["Soma_RISCO"]))
        df_rank["RECEBIMENTO"] = df_rank.iloc[:, 3].map(mapa_tabela)
        df_base_rev = df1.copy()
        data_limite = datetime.now() - timedelta(days=120)
        col_R = df_base_rev.iloc[:, 17]
        if pd.api.types.is_datetime64_any_dtype(col_R):
            df_base_rev = df_base_rev[col_R >= data_limite]
            tipo_R = "DATA"
        else:
            df_base_rev = df_base_rev[pd.to_numeric(col_R, errors="coerce") <= 120]
            tipo_R = "NUMERO"
        col_AQ = df_base_rev.iloc[:, 42]
        df_base_rev = df_base_rev[pd.to_numeric(col_AQ, errors="coerce") != 1]
        reversao = df_base_rev.groupby("PROCV_PLANILHA2", dropna=False).agg({"CONTRATO": "count", "RISCO": "sum"}).reset_index()
        reversao.columns = ["PROCV_PLANILHA2", "Contagem_CONTRATO", "Soma_RISCO"]
        mapa_rev = dict(zip(reversao["PROCV_PLANILHA2"], reversao["Soma_RISCO"]))
        df_rank["PLUS_REVERSAO"] = df_rank.iloc[:, 3].map(mapa_rev)
        df_rank["RECEBIMENTO"] = pd.to_numeric(df_rank["RECEBIMENTO"], errors="coerce").fillna(0)
        df_rank["PLUS_REVERSAO"] = pd.to_numeric(df_rank["PLUS_REVERSAO"], errors="coerce").fillna(0)
        col_I = pd.to_numeric(df_rank.iloc[:, 8], errors="coerce").fillna(0)
        col_K = pd.to_numeric(df_rank.iloc[:, 10], errors="coerce").fillna(0)
        col_G = pd.to_numeric(df_rank.iloc[:, 6], errors="coerce").replace(0, pd.NA)
        df_rank["IPF_FINAL"] = df_rank["RECEBIMENTO"] + col_I + df_rank["PLUS_REVERSAO"] + col_K
        df_rank["IPF"] = df_rank["IPF_FINAL"] / col_G
        st.success(f"Pronto! Planilha1: {len(df1)} | Base Reversao: {len(df_base_rev)} | Coluna R: {tipo_R}")
        st.subheader("Tabela Dinamica")
        st.dataframe(tabela)
        st.subheader("RANKING Final")
        st.dataframe(df_rank)
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df1.to_excel(writer, sheet_name="Planilha1", index=False)
            tabela.to_excel(writer, sheet_name="Tabela Dinamica", index=False)
            df_base_rev.to_excel(writer, sheet_name="BASE_REVERSAO", index=False)
            reversao.to_excel(writer, sheet_name="REVERSAO", index=False)
            df_rank.to_excel(writer, sheet_name="RANKING", index=False)
        st.download_button("Baixar Base Pronta (.xlsx)", data=buffer.getvalue(), file_name="BASE_PARA_OPERACAO.xlsx")
with aba_bases:
    st.header("Bases pra Operacao")
    st.write("Monta a base e baixa em .xlsx - abre no Excel e no LibreOffice!")
    nome = st.text_input("Nome do cliente")
    cpf = st.text_input("CPF")
    telefone = st.text_input("Telefone")
    veiculo = st.text_input("Veiculo")
    valor = st.text_input("Valor / Risco")
    supervisor = st.text_input("Supervisor")
    if st.button("Gerar Base"):
        df_base = pd.DataFrame([{"Nome": nome, "CPF": cpf, "Telefone": telefone, "Veiculo": veiculo, "Valor": valor, "Supervisor": supervisor}])
        st.dataframe(df_base)
        buffer2 = io.BytesIO()
        with pd.ExcelWriter(buffer2, engine="openpyxl") as writer:
            df_base.to_excel(writer, sheet_name="BASE_OPERACAO", index=False)
        st.download_button("Baixar Base Operacional (.xlsx)", data=buffer2.getvalue(), file_name="BASE_OPERACIONAL.xlsx")
with aba_pastas:
    st.header("Minhas Pastas")
    st.write("Aqui fica salvo tudo que voce ja montou, como uma pasta!")
    busca = st.text_input("Buscar por nome ou CPF")
    st.info("Cada base gerada na aba anterior pode ser salva aqui.")
    st.dataframe(pd.DataFrame({"Cliente": ["Exemplo - Joao"], "CPF": ["000.000.000-00"], "Veiculo": ["HB20"], "Status": ["Pronto pra operacao"]}))