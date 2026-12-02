import streamlit as st
from core.database import get_db_connection
from core.services import get_meta_categoria, get_gasto_categoria, save_meta_categoria, create_caixinha, add_aporte_caixinha, resgatar_caixinha, delete_caixinha

def show_planejamento(mes, ano):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    st.title("Planejamento & Metas")
    
    st.subheader("Tetos por Categoria")
    cursor.execute('''
        SELECT DISTINCT categoria FROM transacoes
    ''')
    categorias = cursor.fetchall()
    
    for categoria in categorias:
        categoria = categoria[0]
        limite_mensal = get_meta_categoria(categoria) or 0
        gasto_atual = get_gasto_categoria(categoria, mes, ano)
        
        limite_mensal = st.number_input(f"Limite Mensal para {categoria}", value=limite_mensal, step=0.01)
        save_meta_categoria(categoria, limite_mensal)
        
        percentual_gasto = (gasto_atual / limite_mensal) * 100 if limite_mensal > 0 else 0
        st.progress(percentual_gasto / 100, text=f"Gasto: R$ {gasto_atual:.2f} / Limite: R$ {limite_mensal:.2f}")
        
        if percentual_gasto > 100:
            st.error(f"Você ultrapassou o limite de {categoria}!")
        elif percentual_gasto > 80:
            st.warning(f"Você está perto do limite de {categoria}!")
    
    st.subheader("Caixinhas & Objetivos")
    cursor.execute('''
        SELECT id, nome, valor_objetivo, valor_atual, prazo FROM caixinhas
    ''')
    caixinhas = cursor.fetchall()
    
    for caixinha in caixinhas:
        caixinha_id, nome, valor_objetivo, valor_atual, prazo = caixinha
        st.write(f"**{nome}**")
        st.write(f"Meta: R$ {valor_objetivo:.2f}")
        st.write(f"Valor Atual: R$ {valor_atual:.2f}")
        st.write(f"Prazo: {prazo}")
        
        percentual_cumprido = (valor_atual / valor_objetivo) * 100 if valor_objetivo > 0 else 0
        st.progress(percentual_cumprido / 100, text=f"Acumulado: R$ {valor_atual:.2f} / Meta: R$ {valor_objetivo:.2f}")
        
        aporte = st.number_input(f"Aporte para {nome}", min_value=0.01, step=0.01)
        if st.button(f"Aportar para {nome}"):
            add_aporte_caixinha(caixinha_id, aporte)
            st.success(f"Aporte de R$ {aporte:.2f} realizado com sucesso!")
        
        resgate = st.number_input(f"Resgate de {nome}", min_value=0.01, step=0.01)
        if st.button(f"Resgatar de {nome}"):
            resgatar_caixinha(caixinha_id, resgate)
            st.success(f"Resgate de R$ {resgate:.2f} realizado com sucesso!")
        
        if st.button(f"Excluir {nome}"):
            delete_caixinha(caixinha_id)
            st.success(f"Caixinha {nome} excluída com sucesso!")
    
    conn.close()
