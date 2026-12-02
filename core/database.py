import sqlite3
import os

def get_db_connection():
    if not os.path.exists('data'):
        os.makedirs('data')
    conn = sqlite3.connect('data/orcamento.db')
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS contas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            tipo TEXT NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descricao TEXT NOT NULL,
            valor REAL NOT NULL,
            tipo TEXT NOT NULL,
            categoria TEXT NOT NULL,
            conta_id INTEGER NOT NULL,
            data TEXT NOT NULL,
            status TEXT NOT NULL,
            parcela_atual INTEGER NOT NULL,
            total_parcelas INTEGER NOT NULL,
            grupo_parcela_id INTEGER,
            recorrente INTEGER DEFAULT 0
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS metas_categoria (
            categoria TEXT PRIMARY KEY,
            limite_mensal REAL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS caixinhas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            valor_objetivo REAL NOT NULL,
            valor_atual REAL NOT NULL,
            prazo TEXT NOT NULL
        )
    ''')
    
    cursor.execute('''
        SELECT COUNT(*) FROM contas
    ''')
    count = cursor.fetchone()[0]
    
    if count == 0:
        cursor.execute('''
            INSERT INTO contas (nome, tipo) VALUES (?, ?)
        ''', ('Conta Corrente', 'Conta'))
        cursor.execute('''
            INSERT INTO contas (nome, tipo) VALUES (?, ?)
        ''', ('Cartão de Crédito', 'Cartão'))
        cursor.execute('''
            INSERT INTO contas (nome, tipo) VALUES (?, ?)
        ''', ('Carteira', 'Carteira'))
    
    conn.commit()
    conn.close()
