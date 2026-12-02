import streamlit as st
import plotly.graph_objects as go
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
    labels = [row[0] for row in despesas_por_categoria]
    values = [row[1] for row in despesas_por_categoria]
    fig_pie = go.Figure(data=[go.Pie(labels=labels, values=values, title='Despesas por Categoria')])
    st.plotly_chart(fig_pie)
    
    cursor.execute('''
        SELECT c.nome, SUM(t.valor) FROM transacoes t JOIN contas c ON t.conta_id = c.id GROUP BY c.nome
    ''')
    despesas_por_conta = cursor.fetchall()
    labels = [row[0] for row in despesas_por_conta]
    values = [row[1] for row in despesas_por_conta]
    fig_bar = go.Figure(data=[go.Bar(x=labels, y=values, title='Despesas por Conta/Cartão')])
    st.plotly_chart(fig_bar)
    
    conn.close()
