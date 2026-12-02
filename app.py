import streamlit as st
from core.database import init_db
from views.dashboard import show_dashboard
from views.lancamentos import show_lancamentos
from views.planejamento import show_planejamento
from datetime import datetime

init_db()

st.sidebar.title("Filtros")
mes_ano = st.sidebar.date_input("Mês e Ano", value=datetime.now(), format="YYYY-MM")
mes, ano = mes_ano.month, mes_ano.year

st.sidebar.title("Adicionar Transação")
descricao = st.sidebar.text_input("Descrição")
valor = st.sidebar.number_input("Valor", min_value=0.01, step=0.01)
tipo = st.sidebar.selectbox("Tipo", ["Receita", "Despesa"])
categoria = st.sidebar.text_input("Categoria")
conta = st.sidebar.selectbox("Conta", ["Conta Corrente", "Cartão de Crédito", "Carteira"])
data = st.sidebar.date_input("Data", value=datetime.now(), format="YYYY-MM-DD")
parcelas = st.sidebar.number_input("Parcelas", min_value=1, max_value=24, value=1)
recorrente = st.sidebar.checkbox("Despesa Fixa / Recorrente")

if st.sidebar.button("Adicionar"):
    from core.services import add_transaction
    add_transaction(descricao, valor, tipo, categoria, conta, data.strftime('%Y-%m-%d'), parcelas, recorrente)
    st.sidebar.success("Transação adicionada com sucesso!")

if st.sidebar.button("Importar Despesas Fixas do Mês Anterior"):
    from core.services import importar_despesas_fixas
    importar_despesas_fixas(mes, ano)
    st.sidebar.success("Despesas fixas importadas com sucesso!")

st.title("Dashboard")
show_dashboard()

st.title("Lançamentos")
show_lancamentos()

st.title("Planejamento & Metas")
show_planejamento()
