import pandas as pd
# pyrefly: ignore [missing-import]
import pandas_gbq
import os
import json

# Configurações
with open("chave.json", 'r') as f:
    cred_data = json.load(f)
    PROJECT_ID = cred_data.get('project_id')

DATASET_ID = "amazon_dw"

# Configurar autenticação
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = "chave.json"

# Tabelas para carregar
tabelas = [
    ("dados/fato_vendas.csv", "fato_vendas"),
    ("dados/dim_produto.csv", "dim_produto"),
    ("dados/dim_data.csv", "dim_data"),
    ("dados/dim_cliente.csv", "dim_cliente"),
]

print("🚀 Carregando dados com pandas-gbq...")

for arquivo, tabela in tabelas:
    if not os.path.exists(arquivo):
        print(f"⚠️ {arquivo} não encontrado - pulando")
        continue
    
    df = pd.read_csv(arquivo)
    tabela_destino = f"{DATASET_ID}.{tabela}"
    
    try:
        pandas_gbq.to_gbq(
            dataframe=df,
            destination_table=tabela_destino,
            project_id=PROJECT_ID,
            if_exists='replace',  # substitui a tabela se existir, ou cria
            credentials=None
        )
        print(f"✅ {tabela}: {len(df)} linhas carregadas")
    except Exception as e:
        print(f"❌ Erro em {tabela}: {e}")

print("🎉 Concluído!")