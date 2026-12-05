import streamlit as st

st.set_page_config(page_title="Paschoalotto", page_icon="💰")
st.title("💰 Paschoalotto")
st.write("Consulte sua dívida aqui")

cpf = st.text_input("Digite seu CPF:")

if st.button("Consultar"):
    if cpf == "":
        st.warning("Digite o CPF primeiro!")
    else:
        st.success("Cliente encontrado!")
        st.write("**Nome:** Maria da Silva")
        st.write("**Valor da dívida:** R$ 1.250,00")
        st.write("**Com desconto:** R$ 875,00")
        st.write("---")
        st.write("Quer negociar? Chama no WhatsApp:")
        st.link_button("💬 Chamar no WhatsApp", "https://wa.me/5511000000000")2
