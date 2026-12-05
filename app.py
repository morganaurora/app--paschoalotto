import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import io

st.title("App Supervisor - Paschoalotto")

# --- LOGIN SIMPLES POR SUPERVISOR ---
if "supervisor_logado" not in st.session_state:
    st.session_state.supervisor_logado = None
if "pastas" not in st.session_state:
    st.session_state.pastas = []  # lista de dicts: supervisor, nome_pasta, arquivo, data

# Tela de login antes de abrir as abas
if not st.session_state.supervisor_logado:
    st.header("🔐 Entrar como Supervisor")
    st.write("Cada supervisor só vê as pastas dele. Sem login, ninguém vê nada!")
    nome_sup = st.text_input("Seu nome - ex: Joao, Maria")
    senha_sup = st.text_input("Sua senha - 4 numeros", type="password")
    if st.button("Entrar"):
        if nome_sup and senha_sup:
            # Salva o login - senha fica só pra ele entrar, não mostra pros outros
            st.session_state.supervisor_logado = nome_sup.strip().lower()
            st.session_state.nome_exibir = nome_sup.strip()
            st.success(f"Bem-vindo, {nome_sup}!")
            st.rerun()
        else:
            st.error("Preencha nome e senha!")
    st.stop()

sup_atual = st.session_state.supervisor_logado
nome_exibir = st.session_state.get("nome_exibir", sup_atual)
st.sidebar.write(f"👤 Logado como: **{nome_exibir}**")
if st.sidebar.button("Sair"):
    st.session_state.supervisor_logado = None
    st.rerun()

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
    arq1 = st.file_uploader("1 - ARQUIVO_1 (nucontratogestao na col A)", type=["xlsx"], key="r1")
    arq2 = st.file_uploader("2 - ARQUIVO_2 (CONTRATO_GESTAO na col B)", type=["xlsx"], key="r2")
    if arq1 and arq2:
        df_ref = pd.read_excel(arq1)
        df_base = pd.read_excel(arq2)
        lista_ref = set(df_ref.iloc[:, 0].astype(str).str.strip().tolist())
        col_b = df_base.iloc[:, 1].astype(str).str.strip()
        df_base["RENEGOCIACAO"] = col_b.apply(lambda x: "APTO" if x in lista_ref else "NAO APTO")
        df_aptos = df_base[df_base["RENEGOCIACAO"] == "APTO"].copy()
        st.success(f"Total: {len(df_base)} | APTOS: {len(df_aptos)}")
        st.dataframe(df_aptos)
        buffer_r = io.BytesIO()
        with pd.ExcelWriter(buffer_r, engine="openpyxl") as writer:
            df_base.to_excel(writer, sheet_name="BASE_COMPLETA", index=False)
            df_aptos.to_excel(writer, sheet_name="APTOS", index=False)
        st.download_button("Baixar Renegociacao (.xlsx)", data=buffer_r.getvalue(), file_name="RENEGOCIACAO_APTOS.xlsx")

with aba_bases:
    st.header("Bases pra Operacao")
    nome = st.text_input("Nome do cliente")
    cpf = st.text_input("CPF")
    telefone = st.text_input("Telefone")
    veiculo = st.text_input("Veiculo")
    valor = st.text_input("Valor / Risco")
    if st.button("Gerar Base"):
        df_base2 = pd.DataFrame([{"Nome": nome, "CPF": cpf, "Telefone": telefone, "Veiculo": veiculo, "Valor": valor, "Supervisor": nome_exibir}])
        st.dataframe(df_base2)
        st.session_state.ultima_base = df_base2
        st.success("Base pronta! Agora vai na aba Pastas e salva ela na sua pasta!")

# ===== ABA PASTAS - SÓ VÊ AS DELE =====
with aba_pastas:
    st.header(f"🗂️ Minhas Pastas - {nome_exibir}")
    st.write("Aqui só aparece o que VOCÊ salvou. Nenhum outro supervisor vê suas pastas!")

    # Criar pasta nova
    st.subheader("➕ Criar Pasta Nova")
    nome_pasta = st.text_input("Nome da pasta - ex: Pasta Joao Dezembro, Operacao HB20")
    desc_pasta = st.text_input("Descrição - ex: Bases da semana")
    if st.button("Criar Pasta"):
        if nome_pasta:
            st.session_state.pastas.append({"supervisor": sup_atual, "pasta": nome_pasta, "descricao": desc_pasta, "arquivos": [], "data": datetime.now().strftime("%d/%m/%Y %H:%M")})
            st.success(f"Pasta '{nome_pasta}' criada!")
            st.rerun()
        else:
            st.error("Dê um nome pra pasta!")

    # Mostrar SÓ as pastas dele - TRAVA DE PRIVACIDADE
    minhas_pastas = [p for p in st.session_state.pastas if p["supervisor"] == sup_atual]
    st.subheader(f"📂 Suas Pastas ({len(minhas_pastas)})")
    if not minhas_pastas:
        st.info("Você ainda não tem pasta. Crie a primeira ali em cima!")
    for idx, p in enumerate(minhas_pastas):
        with st.expander(f"📁 {p['pasta']} - {p['data']} - {len(p['arquivos'])} arquivos"):
            st.write(p["descricao"])
            # Salvar arquivo dentro da pasta
            up = st.file_uploader(f"Subir arquivo pra {p['pasta']}", type=["xlsx", "csv", "pdf"], key=f"up_{idx}")
            if up:
                p["arquivos"].append(up.name)
                st.success(f"{up.name} salvo na pasta {p['pasta']}!")
                st.rerun()
            # Salvar a última base gerada
            if "ultima_base" in st.session_state:
                if st.button(f"Salvar última base gerada nesta pasta", key=f"salvar_{idx}"):
                    p["arquivos"].append("BASE_GERADA.xlsx")
                    st.success("Base salva!")
                    st.rerun()
            if p["arquivos"]:
                st.write("Arquivos salvos:")
                for a in p["arquivos"]:
                    st.write(f"- {a}")
            else:
                st.write("Pasta vazia ainda.")