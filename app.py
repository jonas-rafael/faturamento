import streamlit as st
import pandas as pd

# 1. Configuração da página
st.set_page_config(page_title="Dashboard de Faturamento", layout="wide", initial_sidebar_state="expanded")

st.title("📊 Painel Interativo de Vendas")
st.markdown("Filtre os dados na barra lateral para atualizar os valores automaticamente.")

# 2. Carregar os Dados
@st.cache_data
def carregar_dados():
    # Agora lê o seu novo ficheiro "base_vendas.csv"
    df = pd.read_csv("base_vendas.csv", sep=",") # Se der erro nas colunas, troque sep="," para sep=";"
    
    # Remove as linhas de totais que vieram do SQL para não somar a dobrar
    # AGORA USA "NOME_CLIENTE" em vez de "NOME_LOJA"
    df = df[~df['NOME_CLIENTE'].str.contains("TOTAL", na=False)]
    
    # Limpa valores nulos e garante que Mês e Ano ficam como texto (ex: "01", "02")
    df['ANO'] = df['ANO'].fillna(0).astype(int).astype(str)
    df['MES'] = df['MES'].fillna(0).astype(int).astype(str).str.zfill(2)
    
    # Remover eventuais zeros resultantes de linhas vazias
    df = df[df['ANO'] != '0']
    
    return df

df = carregar_dados()

# 3. Criar a Barra Lateral (Filtros)
st.sidebar.header("Filtros de Pesquisa")

# Obter listas únicas para os filtros
lista_anos = sorted(df['ANO'].unique().tolist())
lista_meses = sorted(df['MES'].unique().tolist())
# AGORA USA "NOME_CLIENTE"
lista_clientes = sorted(df['NOME_CLIENTE'].dropna().unique().tolist())

# Widgets de Filtro
ano_selecionado = st.sidebar.multiselect("Selecione o Ano", lista_anos, default=lista_anos)
mes_selecionado = st.sidebar.multiselect("Selecione o Mês", lista_meses, default=lista_meses)
cliente_selecionado = st.sidebar.multiselect("Selecione o Cliente", lista_clientes)

# 4. Aplicar os Filtros na Base de Dados
df_filtrado = df.copy()

if ano_selecionado:
    df_filtrado = df_filtrado[df_filtrado['ANO'].isin(ano_selecionado)]
if mes_selecionado:
    df_filtrado = df_filtrado[df_filtrado['MES'].isin(mes_selecionado)]
if cliente_selecionado:
    # AGORA USA "NOME_CLIENTE"
    df_filtrado = df_filtrado[df_filtrado['NOME_CLIENTE'].isin(cliente_selecionado)]

# 5. Criar as Caixas de Resumo (KPIs) dinâmicas
st.subheader("Resumo do Período Filtrado")

total_bruto = df_filtrado['VALOR_BRUTO_VENDA'].sum()
total_devolucao = df_filtrado['VALOR_DEVOLUCAO'].sum()
total_liquido = df_filtrado['VALOR_LIQUIDO'].sum()

col1, col2, col3 = st.columns(3)

# Formatação em Reais (R$)
col1.metric("Venda Bruta", f"R$ {total_bruto:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
col2.metric("Devoluções", f"R$ {total_devolucao:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
col3.metric("Valor Líquido", f"R$ {total_liquido:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))

st.divider()

# 6. Mostrar a Tabela de Dados
st.subheader("Detalhamento")
st.dataframe(df_filtrado, use_container_width=True, hide_index=True)