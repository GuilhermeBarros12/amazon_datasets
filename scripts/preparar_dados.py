"""
Script de preparação de dados para o Data Warehouse da Olist.
Versão corrigida - com nomes de colunas ajustados.
"""
import pandas as pd
# pyrefly: ignore [missing-import]
import numpy as np
import os
import re
from datetime import datetime

print("=" * 70)
print("🚀 INICIANDO PREPARAÇÃO DOS DADOS OLIST (CORRIGIDO)")
print("=" * 70)

# =============================================================================
# 1. CARREGAR OS CSVs DA OLIST
# =============================================================================

DATA_DIR = "dados/"

# Lista de arquivos necessários
arquivos = [
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_products_dataset.csv",
    "olist_customers_dataset.csv",
    "olist_order_payments_dataset.csv",
    "product_category_name_translation.csv"
]

for arq in arquivos:
    if not os.path.exists(os.path.join(DATA_DIR, arq)):
        print(f"❌ Arquivo não encontrado: {DATA_DIR}{arq}")
        exit(1)

print("\n📂 Carregando tabelas da Olist...")

df_orders = pd.read_csv(os.path.join(DATA_DIR, "olist_orders_dataset.csv"))
df_items = pd.read_csv(os.path.join(DATA_DIR, "olist_order_items_dataset.csv"))
df_products = pd.read_csv(os.path.join(DATA_DIR, "olist_products_dataset.csv"))
df_customers = pd.read_csv(os.path.join(DATA_DIR, "olist_customers_dataset.csv"))
df_payments = pd.read_csv(os.path.join(DATA_DIR, "olist_order_payments_dataset.csv"))
df_category_translation = pd.read_csv(os.path.join(DATA_DIR, "product_category_name_translation.csv"))

print(f"✅ Pedidos: {len(df_orders)} linhas")
print(f"✅ Itens de pedido: {len(df_items)} linhas")
print(f"✅ Produtos: {len(df_products)} linhas")
print(f"✅ Clientes: {len(df_customers)} linhas")
print(f"✅ Pagamentos: {len(df_payments)} linhas")
print(f"✅ Categorias: {len(df_category_translation)} linhas")

# =============================================================================
# 2. LIMPEZA E PADRONIZAÇÃO
# =============================================================================
print("\n🧹 Aplicando limpeza e padronização...")

# Converter colunas de data
df_orders['order_purchase_timestamp'] = pd.to_datetime(df_orders['order_purchase_timestamp'])
df_orders['order_approved_at'] = pd.to_datetime(df_orders['order_approved_at'])
df_orders['order_delivered_carrier_date'] = pd.to_datetime(df_orders['order_delivered_carrier_date'])
df_orders['order_delivered_customer_date'] = pd.to_datetime(df_orders['order_delivered_customer_date'])
df_orders['order_estimated_delivery_date'] = pd.to_datetime(df_orders['order_estimated_delivery_date'])

# Traduzir categorias para inglês (opcional)
df_products = df_products.merge(df_category_translation, on='product_category_name', how='left')
df_products['product_category_name'] = df_products['product_category_name_english'].fillna(df_products['product_category_name'])

# Remover linhas com product_id nulo (se houver)
df_items = df_items.dropna(subset=['product_id'])
df_products = df_products.dropna(subset=['product_id'])

# Preços e valores: já estão numéricos, mas garantimos
df_items['price'] = df_items['price'].astype(float)
df_items['freight_value'] = df_items['freight_value'].astype(float)

# =============================================================================
# 3. CRIAR A DIMENSÃO PRODUTO
# =============================================================================
print("\n🏗️ Criando dimensão PRODUTO...")

dim_produto = df_products[[
    'product_id', 
    'product_category_name', 
    'product_name_lenght',
    'product_description_lenght',
    'product_photos_qty',
    'product_weight_g',
    'product_length_cm',
    'product_height_cm',
    'product_width_cm'
]].copy()

dim_produto = dim_produto.rename(columns={
    'product_category_name': 'categoria',
    'product_name_lenght': 'tamanho_nome',
    'product_description_lenght': 'tamanho_descricao',
    'product_photos_qty': 'quantidade_fotos',
    'product_weight_g': 'peso_g',
    'product_length_cm': 'comprimento_cm',
    'product_height_cm': 'altura_cm',
    'product_width_cm': 'largura_cm'
})

dim_produto = dim_produto.drop_duplicates(subset=['product_id'])
print(f"   ✅ Dimensão PRODUTO: {len(dim_produto)} produtos")

# =============================================================================
# 4. CRIAR A DIMENSÃO CLIENTE (CORRIGIDO)
# =============================================================================
print("\n🏗️ Criando dimensão CLIENTE...")

# Verificar nomes das colunas
print(f"   Colunas em df_customers: {df_customers.columns.tolist()}")

# A Olist tem 'customer_unique_id' como identificador único do cliente
# Vamos agrupar por customer_unique_id para obter clientes únicos
if 'customer_unique_id' in df_customers.columns:
    clientes_unicos = df_customers.drop_duplicates(subset=['customer_unique_id']).copy()
else:
    # Fallback: usar customer_id se não existir unique_id
    clientes_unicos = df_customers.drop_duplicates(subset=['customer_id']).copy()
    clientes_unicos['customer_unique_id'] = clientes_unicos['customer_id']  # criar alias

# Criar um ID sequencial para a dimensão
clientes_unicos['customer_id_dim'] = range(1, len(clientes_unicos) + 1)

# Selecionar colunas para a dimensão
dim_cliente = clientes_unicos[[
    'customer_id_dim',
    'customer_unique_id',
    'customer_zip_code_prefix',
    'customer_city',
    'customer_state'
]].copy()

# Renomear
dim_cliente = dim_cliente.rename(columns={
    'customer_id_dim': 'customer_id',
    'customer_unique_id': 'customer_global_id',
    'customer_zip_code_prefix': 'cep_prefixo',
    'customer_city': 'cidade',
    'customer_state': 'estado'
})

print(f"   ✅ Dimensão CLIENTE: {len(dim_cliente)} clientes")

# Guardar mapping para usar na fato (customer_global_id -> customer_id)
customer_mapping = dim_cliente.set_index('customer_global_id')['customer_id'].to_dict()

# =============================================================================
# 5. CRIAR A DIMENSÃO DATA (CORRIGIDO)
# =============================================================================
print("\n🏗️ Criando dimensão DATA...")

# Extrair datas de compra (já são datetime)
datas = df_orders['order_purchase_timestamp'].dropna().unique()
datas = sorted(set(datas))

# Criar DataFrame com as datas (mantendo tipo datetime)
dim_data = pd.DataFrame({'data': datas})

# Garantir que é datetime
if not pd.api.types.is_datetime64_any_dtype(dim_data['data']):
    dim_data['data'] = pd.to_datetime(dim_data['data'])

# Agora podemos usar .dt
dim_data['data_id'] = dim_data['data'].dt.strftime('%Y%m%d').astype(int)
dim_data['ano'] = dim_data['data'].dt.year
dim_data['mes'] = dim_data['data'].dt.month
dim_data['mes_nome'] = dim_data['data'].dt.strftime('%B')
dim_data['dia'] = dim_data['data'].dt.day
dim_data['dia_semana'] = dim_data['data'].dt.weekday
dim_data['dia_semana_nome'] = dim_data['data'].dt.strftime('%A')
dim_data['trimestre'] = dim_data['data'].dt.quarter

print(f"   ✅ Dimensão DATA: {len(dim_data)} datas")
print(f"   Período: {dim_data['data'].min()} até {dim_data['data'].max()}")

# =============================================================================
# 6. CRIAR A TABELA FATO
# =============================================================================
print("\n🏗️ Criando tabela FATO...")

# Merge items com orders para obter dados do pedido (datas, cliente)
fato = df_items.merge(df_orders, on='order_id', how='inner')

# Adicionar customer_global_id para mapear o cliente
fato = fato.merge(df_customers[['customer_id', 'customer_unique_id']], on='customer_id', how='left')

# Mapear customer_unique_id para o customer_id da dimensão
fato['customer_id_dim'] = fato['customer_unique_id'].map(customer_mapping)

# Adicionar data_id (usando order_purchase_timestamp)
fato['data_id'] = fato['order_purchase_timestamp'].dt.strftime('%Y%m%d').astype(int)

# Selecionar e renomear colunas para a fato
fato_final = fato[[
    'order_id',
    'product_id',
    'customer_id_dim',
    'data_id',
    'price',
    'freight_value',
    'order_item_id'
]].copy()

fato_final = fato_final.rename(columns={
    'customer_id_dim': 'customer_id',
    'price': 'preco_item',
    'freight_value': 'frete',
    'order_item_id': 'quantidade_itens'
})

fato_final['valor_total_item'] = fato_final['preco_item'] + fato_final['frete']

# Remover linhas com valores nulos
fato_final = fato_final.dropna(subset=['order_id', 'product_id', 'customer_id'])
print(f"   ✅ Tabela FATO: {len(fato_final)} linhas")

# =============================================================================
# 7. SALVAR ARQUIVOS CSV
# =============================================================================
print("\n💾 Salvando arquivos CSV preparados...")

fato_final.to_csv('dados/fato_vendas.csv', index=False)
dim_produto.to_csv('dados/dim_produto.csv', index=False)
dim_data.to_csv('dados/dim_data.csv', index=False)
dim_cliente.to_csv('dados/dim_cliente.csv', index=False)

print("   ✅ fato_vendas.csv")
print("   ✅ dim_produto.csv")
print("   ✅ dim_data.csv")
print("   ✅ dim_cliente.csv")

# =============================================================================
# 8. RELATÓRIO FINAL
# =============================================================================
print("\n" + "=" * 70)
print("📊 RELATÓRIO FINAL")
print("=" * 70)
print(f"\n🔹 FATO: {len(fato_final)} linhas")
print(f"🔹 DIM_PRODUTO: {len(dim_produto)} linhas")
print(f"🔹 DIM_DATA: {len(dim_data)} linhas")
print(f"🔹 DIM_CLIENTE: {len(dim_cliente)} linhas")
print("\n" + "=" * 70)
print("🎉 PREPARAÇÃO CONCLUÍDA COM SUCESSO!")
print("=" * 70)
print("\n📁 Agora execute 'carregar_bigquery.py' para subir os dados.")