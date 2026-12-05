1import streamlit as st

st.set_page_config(page_title="App Paschoalotto", page_icon="💰", layout="centered")

st.title("💰 App Paschoalotto")
st.write("Bem-vindo ao seu app!")

# Menu lateral
menu = st.sidebar.selectbox("Menu", ["Início", "Simulador", "Sobre"])

if menu == "Início":
    st.subheader("Início")
    st.write("Este é o início do seu aplicativo.")
    nome = st.text_input("Digite seu nome:")
    if nome:
        st.success(f"Olá, {nome}! Seja bem-vindo!")

elif menu == "Simulador":
    st.subheader("Simulador")
    valor = st.number_input("Digite um valor (R$):", min_value=0.0, value=1000.0, step=100.0)
    parcelas = st.slider("Quantas parcelas?", 1, 24, 12)
    if st.button("Simular"):
        parcela_valor = valor / parcelas
        st.info(f"Valor total: R$ {valor:.2f}")
        st.success(f"{parcelas}x de R$ {parcela_valor:.2f}")

elif menu == "Sobre":
    st.subheader("Sobre")
    st.write("App criado por Gabriel para o projeto Paschoalotto.")
    st.write("Versão 1.0")

st.markdown("---")
st.caption("Feito com Streamlit")
