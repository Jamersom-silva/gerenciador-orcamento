import streamlit as st
import pandas as pd
from core.database import get_db_connection

def show_lancamentos():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT t.id, t.descricao, t.valor, t.tipo, t.categoria, c.nome AS conta, t.data, t.status, t.parcela_atual, t.total_parcelas
        FROM transacoes t
        JOIN contas c ON t.conta_id = c.id
    ''')
    lancamentos = cursor.fetchall()
    df_lancamentos = pd.DataFrame(lancamentos, columns=['id', 'descricao', 'valor', 'tipo', 'categoria', 'conta', 'data', 'status', 'parcela_atual', 'total_parcelas'])
    
    st.dataframe(df_lancamentos)
    
    conn.close()
