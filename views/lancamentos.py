import streamlit as st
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
    
    # Criar a tabela Markdown
    table = "| ID | Descrição | Valor | Tipo | Categoria | Conta | Data | Status | Parcela Atual | Total Parcelas |\n"
    table += "|----|-----------|-------|------|-----------|-------|------|--------|--------------|----------------|\n"
    
    for lancamento in lancamentos:
        table += f"| {lancamento[0]} | {lancamento[1]} | {lancamento[2]} | {lancamento[3]} | {lancamento[4]} | {lancamento[5]} | {lancamento[6]} | {lancamento[7]} | {lancamento[8]} | {lancamento[9]} |\n"
    
    st.markdown(table)
    
    conn.close()
