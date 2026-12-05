import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import io
st.title("App Supervisor - Paschoalotto")
aba_ranking, aba_reneg, aba_bases, aba_pastas = st.tabs(["📊 Ranking", "🔄 Renegociacao", "📁 Bases Operacionais", "🗂️ Pastas do Supervisor"])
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
with aba_reneg:
    st.header("Renegociacao - Cruzar Contratos")
    st.write("Igual sua macro: ARQUIVO_1 col A x ARQUIVO_2 col B")
    arq1 = st.file_uploader("1 - ARQUIVO_1 (nucontratogestao na col A)", type=["xlsx"], key="r1")
    arq2 = st.file_uploader("2 - ARQUIVO_2 (CONTRATO_GESTAO na col B)", type=["xlsx"], key="r2")
    if arq1 and arq2:
        df_ref = pd.read_excel(arq1)
        df_base = pd.read_excel(arq2)
        col_a = df_ref.iloc[:, 0].astype(str).str.strip()
        lista_ref = set(col_a.tolist())
        col_b = df_base.iloc[:, 1].astype(str).str.strip()
        df_base["RENEGOCIACAO"] = col_b.apply(lambda x: "APTO" if x in lista_ref else "NAO APTO")
        df_aptos = df_base[df_base["RENEGOCIACAO"] == "APTO"].copy()
        st.success(f"Total: {len(df_base)} | APTOS: {len(df_aptos)} | NAO APTOS: {len(df_base) - len(df_aptos)}")
        st.subheader("Todos com RENEGOCIACAO")
        st.dataframe(df_base)
        st.subheader("So APTOS - igual aba APTOS da macro")
        st.dataframe(df_aptos)
        buffer_r = io.BytesIO()
        with pd.ExcelWriter(buffer_r, engine="openpyxl") as writer:
            df_base.to_excel(writer, sheet_name="BASE_COMPLETA", index=False)
            df_aptos.to_excel(writer, sheet_name="APTOS", index=False)
            ws = writer.sheets["BASE_COMPLETA"]
            from openpyxl.styles import PatternFill
            verde = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
            for idx, val in enumerate(df_base["RENEGOCIACAO"], start=2):
                if val == "APTO":
                    for c in range(1, len(df_base.columns) + 1):
                        ws.cell(row=idx, column=c).fill = verde
        st.download_button("Baixar Renegociacao (.xlsx)", data=buffer_r.getvalue(), file_name="RENEGOCIACAO_APTOS.xlsx")
with aba_bases:
    st.header("Bases pra Operacao")
    nome = st.text_input("Nome do cliente")
    cpf = st.text_input("CPF")
    telefone = st.text_input("Telefone")
    veiculo = st.text_input("Veiculo")
    valor = st.text_input("Valor / Risco")
    supervisor = st.text_input("Supervisor")
    if st.button("Gerar Base"):
        df_base2 = pd.DataFrame([{"Nome": nome, "CPF": cpf, "Telefone": telefone, "Veiculo": veiculo, "Valor": valor, "Supervisor": supervisor}])
        st.dataframe(df_base2)
        buffer2 = io.BytesIO()
        with pd.ExcelWriter(buffer2, engine="openpyxl") as writer:
            df_base2.to_excel(writer, sheet_name="BASE_OPERACAO", index=False)
        st.download_button("Baixar Base Operacional (.xlsx)", data=buffer2.getvalue(), file_name="BASE_OPERACIONAL.xlsx")
with aba_pastas:
    st.header("Minhas Pastas")
    busca = st.text_input("Buscar por nome ou CPF")
    st.info("Cada base gerada pode ser salva aqui.")
    st.dataframe(pd.DataFrame({"Cliente": ["Exemplo - Joao"], "CPF": ["000.000.000-00"], "Veiculo": ["HB20"], "Status": ["Pronto pra operacao"]}))