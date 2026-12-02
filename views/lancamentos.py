import streamlit as st
from core.database import get_db_connection
from core.services import add_transaction
from core.importer import ler_csv_extrato, categorizar_automaticamente, verificar_duplicata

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

def importar_extrato():
    st.title("Importar Extrato CSV")
    
    uploaded_file = st.file_uploader("Escolha um arquivo CSV", type=["csv"])
    conta_id = st.selectbox("Selecione a Conta/Cartão", [1, 2, 3])  # Exemplo de contas
    
    if uploaded_file is not None:
        transacoes = ler_csv_extrato(uploaded_file)
        
        for transacao in transacoes:
            transacao['categoria'] = categorizar_automaticamente(transacao['descricao'])
            transacao['duplicata'] = verificar_duplicata(transacao['data'], transacao['descricao'], transacao['valor'], conta_id)
        
        st.write("Pré-visualização das transações:")
        for transacao in transacoes:
            st.write(f"Data: {transacao['data']}, Descrição: {transacao['descricao']}, Valor: {transacao['valor']}, Categoria: {transacao['categoria']}, Duplicata: {'Sim' if transacao['duplicata'] else 'Não'}")
        
        if st.button("Confirmar Importação"):
            for transacao in transacoes:
                if not transacao['duplicata']:
                    add_transaction(transacao['descricao'], transacao['valor'], 'Débito', transacao['categoria'], conta_id, transacao['data'])
            st.success("Transações importadas com sucesso!")
            show_lancamentos()

if __name__ == "__main__":
    importar_extrato()
