import streamlit as st
from core.database import init_db
from views.dashboard import show_dashboard
from views.lancamentos import show_lancamentos
from views.planejamento import show_planejamento
from datetime import datetime

st.set_page_config(page_title="Gerenciador de Orçamento", layout="wide")
init_db()

# --- BARRA LATERAL ---
st.sidebar.title("Filtros")
col_mes, col_ano = st.sidebar.columns(2)
hoje = datetime.now()

meses = {
    1: "Jan", 2: "Fev", 3: "Mar", 4: "Abr", 5: "Mai", 6: "Jun",
    7: "Jul", 8: "Ago", 9: "Set", 10: "Out", 11: "Nov", 12: "Dez"
}
mes = col_mes.selectbox("Mês", options=list(meses.keys()), format_func=lambda x: meses[x], index=hoje.month - 1)
ano = col_ano.number_input("Ano", min_value=2020, max_value=2035, value=hoje.year, step=1)

st.sidebar.divider()
st.sidebar.title("Adicionar Transação")
descricao = st.sidebar.text_input("Descrição")
valor = st.sidebar.number_input("Valor (R$)", min_value=0.01, step=0.01)
tipo = st.sidebar.selectbox("Tipo", ["Despesa", "Receita"])
categoria = st.sidebar.selectbox(
    "Categoria",
    ["Alimentação", "Moradia", "Transporte", "Lazer", "Saúde", "Educação", "Salário", "Investimentos", "Outros"]
)
conta = st.sidebar.selectbox("Conta", ["Conta Corrente", "Cartão de Crédito", "Carteira"])
data = st.sidebar.date_input("Data", value=hoje, format="DD/MM/YYYY")
parcelas = st.sidebar.number_input("Parcelas", min_value=1, max_value=24, value=1)
recorrente = st.sidebar.checkbox("Despesa Fixa / Recorrente")

if st.sidebar.button("Adicionar", use_container_width=True):
    if not descricao.strip():
        st.sidebar.warning("Informe uma descrição.")
    else:
        from core.services import add_transaction
        add_transaction(descricao, valor, tipo, categoria, conta, data.strftime('%Y-%m-%d'), parcelas, recorrente)
        st.sidebar.success("Transação adicionada!")
        st.rerun()

st.sidebar.divider()
if st.sidebar.button("Importar Despesas Fixas do Mês Anterior", use_container_width=True):
    from core.services import importar_despesas_fixas
    importar_despesas_fixas(mes, ano)
    st.sidebar.success("Despesas fixas importadas!")
    st.rerun()

# --- CONTEÚDO PRINCIPAL EM ABAS ---
st.title("💰 Gerenciador de Orçamento Pessoal")
aba1, aba2, aba3 = st.tabs(["📊 Dashboard", "📋 Lançamentos", "🎯 Planejamento & Metas"])

with aba1:
    show_dashboard()

with aba2:
    show_lancamentos()

with aba3:
    show_planejamento(mes, ano)
