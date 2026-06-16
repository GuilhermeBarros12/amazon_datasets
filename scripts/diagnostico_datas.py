import pandas as pd
import os

# Carregar o dataset
df_vendas = pd.read_csv("dados/amazon_sales_dataset.csv")

print("=" * 60)
print("📊 DIAGNÓSTICO DE DATAS")
print("=" * 60)

# 1. Verificar colunas de data disponíveis
colunas_data = [col for col in df_vendas.columns if 'date' in col.lower()]
print(f"\n🔹 Colunas com 'date': {colunas_data}")

# 2. Verificar valores únicos antes da conversão
for col in colunas_data:
    if col in df_vendas.columns:
        print(f"\n🔹 Coluna: {col}")
        print(f"   - Total de linhas: {len(df_vendas)}")
        print(f"   - Valores nulos: {df_vendas[col].isna().sum()}")
        print(f"   - Valores únicos (antes da conversão): {df_vendas[col].nunique()}")
        print(f"   - Exemplos: {df_vendas[col].dropna().head(5).tolist()}")

# 3. Testar conversão com pandas padrão
print("\n" + "=" * 60)
print("🧪 TESTE DE CONVERSÃO")
print("=" * 60)

for col in colunas_data:
    if col in df_vendas.columns:
        # Tentar converter
        try:
            df_vendas[col + '_converted'] = pd.to_datetime(df_vendas[col], errors='coerce')
            validas = df_vendas[col + '_converted'].notna().sum()
            unicas = df_vendas[col + '_converted'].nunique()
            print(f"\n🔹 {col}:")
            print(f"   - Convertidas com sucesso: {validas} de {len(df_vendas)}")
            print(f"   - Datas únicas: {unicas}")
            if unicas > 0:
                print(f"   - Período: {df_vendas[col + '_converted'].min()} até {df_vendas[col + '_converted'].max()}")
        except Exception as e:
            print(f"\n🔹 {col}: ERRO - {e}")