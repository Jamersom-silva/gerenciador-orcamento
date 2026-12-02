import streamlit as st
import pandas as pd
import plotly.express as px
from core.database import get_db_connection

def show_dashboard():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT SUM(valor) FROM transacoes WHERE tipo = 'Receita'
    ''')
    total_receitas = cursor.fetchone()[0] or 0
    
    cursor.execute('''
        SELECT SUM(valor) FROM transacoes WHERE tipo = 'Despesa'
    ''')
    total_despesas = cursor.fetchone()[0] or 0
    
    cursor.execute('''
        SELECT SUM(valor) FROM transacoes WHERE tipo = 'Despesa' AND status = 'Pago'
    ''')
    total_despesas_pagas = cursor.fetchone()[0] or 0
    
    saldo_previsto = total_receitas - total_despesas
    saldo_pago = total_receitas - total_despesas_pagas
    
    st.metric("Total Receitas", f"R$ {total_receitas:.2f}")
    st.metric("Total Despesas", f"R$ {total_despesas:.2f}")
    st.metric("Saldo Previsto", f"R$ {saldo_previsto:.2f}")
    st.metric("Saldo Pago", f"R$ {saldo_pago:.2f}")
    
    cursor.execute('''
        SELECT categoria, SUM(valor) FROM transacoes WHERE tipo = 'Despesa' GROUP BY categoria
    ''')
    despesas_por_categoria = cursor.fetchall()
    df_despesas = pd.DataFrame(despesas_por_categoria, columns=['categoria', 'valor'])
    
    fig_pie = px.pie(df_despesas, names='categoria', values='valor', title='Despesas por Categoria')
    st.plotly_chart(fig_pie)
    
    cursor.execute('''
        SELECT c.nome, SUM(t.valor) FROM transacoes t JOIN contas c ON t.conta_id = c.id GROUP BY c.nome
    ''')
    despesas_por_conta = cursor.fetchall()
    df_contas = pd.DataFrame(despesas_por_conta, columns=['conta', 'valor'])
    
    fig_bar = px.bar(df_contas, x='conta', y='valor', title='Despesas por Conta/Cartão')
    st.plotly_chart(fig_bar)
    
    conn.close()
