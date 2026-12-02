from datetime import datetime, timedelta
import sqlite3

def add_transaction(descricao, valor, tipo, categoria, conta_id, data, parcelas=1):
    conn = sqlite3.connect('data/orcamento.db')
    cursor = conn.cursor()
    
    for i in range(1, parcelas + 1):
        parcela_data = (datetime.strptime(data, '%Y-%m-%d') + timedelta(days=30 * (i - 1))).strftime('%Y-%m-%d')
        cursor.execute('''
            INSERT INTO transacoes (descricao, valor, tipo, categoria, conta_id, data, status, parcela_atual, total_parcelas, grupo_parcela_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (f"{descricao} ({i}/{parcelas})", valor / parcelas, tipo, categoria, conta_id, parcela_data, 'Pendente', i, parcelas, None))
    
    conn.commit()
    conn.close()
