from datetime import datetime, timedelta
import sqlite3

def add_transaction(descricao, valor, tipo, categoria, conta_id, data, parcelas=1, recorrente=0):
    conn = sqlite3.connect('data/orcamento.db')
    cursor = conn.cursor()
    
    for i in range(1, parcelas + 1):
        parcela_data = (datetime.strptime(data, '%Y-%m-%d') + timedelta(days=30 * (i - 1))).strftime('%Y-%m-%d')
        cursor.execute('''
            INSERT INTO transacoes (descricao, valor, tipo, categoria, conta_id, data, status, parcela_atual, total_parcelas, grupo_parcela_id, recorrente)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (f"{descricao} ({i}/{parcelas})", valor / parcelas, tipo, categoria, conta_id, parcela_data, 'Pendente', i, parcelas, None, recorrente))
    
    conn.commit()
    conn.close()

def save_meta_categoria(categoria, limite_mensal):
    conn = sqlite3.connect('data/orcamento.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT OR REPLACE INTO metas_categoria (categoria, limite_mensal) VALUES (?, ?)
    ''', (categoria, limite_mensal))
    
    conn.commit()
    conn.close()

def get_meta_categoria(categoria):
    conn = sqlite3.connect('data/orcamento.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT limite_mensal FROM metas_categoria WHERE categoria = ?
    ''', (categoria,))
    meta = cursor.fetchone()
    
    conn.close()
    
    return meta[0] if meta else None

def get_gasto_categoria(categoria, mes, ano):
    conn = sqlite3.connect('data/orcamento.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT SUM(valor) FROM transacoes WHERE tipo = 'Despesa' AND categoria = ? AND strftime('%m', data) = ? AND strftime('%Y', data) = ?
    ''', (categoria, str(mes).zfill(2), str(ano)))
    gasto = cursor.fetchone()
    
    conn.close()
    
    return gasto[0] if gasto else 0

def importar_despesas_fixas(mes, ano):
    conn = sqlite3.connect('data/orcamento.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM transacoes WHERE recorrente = 1 AND strftime('%m', data) = ? AND strftime('%Y', data) = ?
    ''', (str(mes).zfill(2), str(ano)))
    transacoes_recorrentes = cursor.fetchall()
    
    for transacao in transacoes_recorrentes:
        nova_data = (datetime.strptime(transacao[6], '%Y-%m-%d') + timedelta(days=30)).strftime('%Y-%m-%d')
        cursor.execute('''
            INSERT INTO transacoes (descricao, valor, tipo, categoria, conta_id, data, status, parcela_atual, total_parcelas, grupo_parcela_id, recorrente)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (transacao[1], transacao[2], transacao[3], transacao[4], transacao[5], nova_data, transacao[7], transacao[8], transacao[9], transacao[10], transacao[11]))
    
    conn.commit()
    conn.close()

def create_caixinha(nome, valor_objetivo, prazo):
    conn = sqlite3.connect('data/orcamento.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO caixinhas (nome, valor_objetivo, valor_atual, prazo)
        VALUES (?, ?, ?, ?)
    ''', (nome, valor_objetivo, 0, prazo))
    
    conn.commit()
    conn.close()

def add_aporte_caixinha(caixinha_id, valor):
    conn = sqlite3.connect('data/orcamento.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE caixinhas SET valor_atual = valor_atual + ? WHERE id = ?
    ''', (valor, caixinha_id))
    
    conn.commit()
    conn.close()

def resgatar_caixinha(caixinha_id, valor):
    conn = sqlite3.connect('data/orcamento.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE caixinhas SET valor_atual = valor_atual - ? WHERE id = ?
    ''', (valor, caixinha_id))
    
    conn.commit()
    conn.close()

def delete_caixinha(caixinha_id):
    conn = sqlite3.connect('data/orcamento.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        DELETE FROM caixinhas WHERE id = ?
    ''', (caixinha_id,))
    
    conn.commit()
    conn.close()
