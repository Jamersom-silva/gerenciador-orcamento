import csv
import sqlite3
from datetime import datetime

def detect_separator(file_bytes):
    sample = file_bytes[:1024].decode('utf-8-sig')
    if ',' in sample and ';' not in sample:
        separator = ','
    elif ';' in sample and ',' not in sample:
        separator = ';'
    else:
        separator = ','
    
    return separator

def ler_csv_extrato(arquivo_bytes):
    try:
        encoding = 'utf-8-sig'
        sample = arquivo_bytes[:1024].decode(encoding)
    except UnicodeDecodeError:
        encoding = 'latin-1'
        sample = arquivo_bytes[:1024].decode(encoding)
    
    separator = detect_separator(arquivo_bytes)
    
    with open(arquivo_bytes, 'r', encoding=encoding, newline='') as csvfile:
        reader = csv.DictReader(csvfile, delimiter=separator)
        transacoes = []
        
        for row in reader:
            data = datetime.strptime(row['Data'], '%d/%m/%Y').date()
            valor = float(row['Valor'].replace(',', '.'))
            descricao = row['Descrição/Título/Histórico']
            transacoes.append({
                'data': data,
                'descricao': descricao,
                'valor': valor
            })
    
    return transacoes

def categorizar_automaticamente(descricao):
    palavras_chave = {
        'Transporte': ['uber', '99', 'posto'],
        'Alimentação': ['ifood', 'mercado', 'restaurante', 'padaria'],
        'Moradia': ['aluguel', 'energia', 'água', 'internet'],
        'Saúde': ['farmácia', 'hospital'],
        'Lazer': ['netflix', 'spotify', 'cinema'],
        'Salário': ['salário', 'pix recebido']
    }
    
    descricao = descricao.lower()
    for categoria, keywords in palavras_chave.items():
        if any(keyword in descricao for keyword in keywords):
            return categoria
    
    return 'Outros'

def verificar_duplicata(data, descricao, valor, conta_id):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT COUNT(*) FROM transacoes
        WHERE data = ? AND descricao = ? AND valor = ? AND conta_id = ?
    ''', (data, descricao, valor, conta_id))
    
    count = cursor.fetchone()[0]
    conn.close()
    
    return count > 0
