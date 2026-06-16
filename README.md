# 🛍️ Projeto de BI & Data Warehouse - Olist E-Commerce

Este repositório contém o projeto prático desenvolvido para a disciplina de **Banco de Dados**. O objetivo principal é estruturar um ambiente de **Business Intelligence (BI)** utilizando o conceito de **Data Warehouse (DW)** com modelagem dimensional (Star Schema) hospedado no **Google BigQuery**, processando dados reais de e-commerce brasileiro (Olist).

---

## 📌 Visão Geral do Projeto

A partir dos dados brutos disponibilizados pela Olist no Kaggle, o projeto realiza um pipeline completo de **ETL (Extract, Transform, Load)** para alimentar um Data Warehouse no ecossistema Google Cloud. Com a modelagem dimensional implementada, o DW torna-se otimizado para a conexão direta com ferramentas de visualização (como Looker Studio ou Power BI), facilitando a tomada de decisões de negócios.

```mermaid
graph TD
    A[Kaggle: Olist Dataset] -->|download_kaggle.py| B[dados/ olist_*.csv]
    B -->|preparar_dados.py| C[CSV Modelados: Fato & Dimensões]
    C -->|carregarbigquery.py| D[Google BigQuery: amazon_dw]
    D --> E[Dashboard: Looker Studio / Power BI]
```

---

## 🎯 Perguntas de Negócio Respondidas

Com a estrutura deste DW, a equipe de negócio pode facilmente consultar e responder a perguntas estratégicas:
*   **Faturamento & Vendas:** Qual o faturamento total (GMV), receita líquida de produtos e arrecadação de frete por período?
*   **Performance de Produtos:** Quais categorias e produtos possuem maior volume de vendas e maior ticket médio?
*   **Distribuição Geográfica:** Onde estão concentrados os clientes (cidades/estados) e como o comportamento de compra varia geograficamente?
*   **Análise Temporal:** Qual a sazonalidade das vendas por dia da semana, mês, trimestre ou ano?

---

## 🏗️ Modelagem Dimensional (Star Schema)

Os dados brutos foram transformados seguindo o modelo **Star Schema (Esquema Estrela)** para otimizar a performance de consultas analíticas (OLAP). O modelo é composto por uma tabela Fato e três tabelas de Dimensão:

```mermaid
erDiagram
    fato_vendas {
        string order_id
        string product_id FK
        int customer_id FK
        int data_id FK
        float preco_item
        float frete
        int quantidade_itens
        float valor_total_item
    }
    dim_produto {
        string product_id PK
        string categoria
        int tamanho_nome
        int tamanho_descricao
        int quantidade_fotos
        int peso_g
        int comprimento_cm
        int altura_cm
        int largura_cm
    }
    dim_cliente {
        int customer_id PK
        string customer_global_id
        int cep_prefixo
        string cidade
        string estado
    }
    dim_data {
        int data_id PK
        datetime data
        int ano
        int mes
        string mes_nome
        int dia
        int dia_semana
        string dia_semana_nome
        int trimestre
    }

    fato_vendas }|--|| dim_produto : "contém"
    fato_vendas }|--|| dim_cliente : "comprado_por"
    fato_vendas }|--|| dim_data : "realizado_em"
```

### Detalhes das Tabelas

#### 1. Tabela Fato: `fato_vendas`
Armazena as métricas numéricas e chaves de ligação do processo de negócio (venda de itens de pedidos).
*   `order_id`: Identificador único do pedido.
*   `product_id`: ID do produto (chave estrangeira para `dim_produto`).
*   `customer_id`: ID numérico do cliente (chave estrangeira para `dim_cliente`).
*   `data_id`: ID numérico da data da compra no formato `YYYYMMDD` (chave estrangeira para `dim_data`).
*   `preco_item`: Preço unitário cobrado pelo item.
*   `frete`: Valor do frete associado ao item.
*   `quantidade_itens`: Contagem sequencial de itens dentro do mesmo pedido.
*   `valor_total_item`: Valor total (Preço + Frete) do item.

#### 2. Dimensão: `dim_produto`
Contém as características técnicas e categorização dos produtos.
*   `product_id`: Código de barras/identificador único do produto.
*   `categoria`: Nome da categoria do produto (traduzido para o inglês).
*   `tamanho_nome` / `tamanho_descricao`: Quantidade de caracteres do nome e descrição.
*   `quantidade_fotos`: Quantidade de fotos publicadas do produto.
*   `peso_g` / `comprimento_cm` / `altura_cm` / `largura_cm`: Dimensões físicas para análise logística.

#### 3. Dimensão: `dim_cliente`
Contém a geolocalização e identificadores dos compradores.
*   `customer_id`: Chave surrogate gerada sequencialmente.
*   `customer_global_id`: Identificador único e persistente do cliente final.
*   `cep_prefixo`: Primeiros dígitos do CEP do cliente.
*   `cidade`: Cidade de residência.
*   `estado`: Sigla da Unidade Federativa.

#### 4. Dimensão: `dim_data`
Tabela de tempo gerada a partir das datas de compra para permitir análises detalhadas por períodos.
*   `data_id`: Chave primária no formato `YYYYMMDD`.
*   `data`: Data completa.
*   `ano` / `mes` / `dia`: Decomposições numéricas.
*   `mes_nome`: Nome do mês por extenso (ex: *June*).
*   `dia_semana` / `dia_semana_nome`: Dia da semana numérico e por extenso (ex: *Tuesday*).
*   `trimestre`: Trimestre do ano (1 a 4).

---

## 🛠️ Tecnologias & Bibliotecas Utilizadas

*   **Linguagem principal:** Python 3.x
*   **Manipulação de Dados:** `pandas`, `numpy`
*   **Integração com Cloud:** `pandas-gbq` (carregamento direto para o BigQuery)
*   **Obtenção de Dados:** `kagglehub` (download automático via API do Kaggle)
*   **Banco de Dados & DW:** Google BigQuery
*   **Modelagem de Dados:** Star Schema (OLAP)

---

## 📁 Estrutura de Diretórios

```text
├── dados/                       # Datasets brutos (Olist) e preparados (Fato/Dimensões)
│   ├── olist_*.csv              # Arquivos baixados da API do Kaggle
│   ├── fato_vendas.csv          # Tabela Fato preparada para upload
│   └── dim_*.csv                # Tabelas de Dimensão preparadas para upload
├── scripts/                     # Scripts do pipeline de dados
│   ├── download_kaggle.py       # Faz o download automático dos dados do Kaggle
│   ├── preparar_dados.py        # Limpa os dados brutos e gera o modelo Star Schema
│   ├── carregarbigquery.py      # Faz a carga dos CSVs tratados para o BigQuery
│   └── diagnostico_datas.py     # Script auxiliar de teste para parsing de datas
├── chave.json                   # Credenciais da conta de serviço GCP (Ignorado no Git)
├── .gitignore                   # Regras de exclusão do Git
└── README.md                    # Documentação do projeto (este arquivo)
```

---

## 🚀 Como Executar o Projeto

### 1. Pré-requisitos
Certifique-se de ter o Python instalado e instale as bibliotecas necessárias:
```bash
pip install pandas pandas-gbq kagglehub
```

### 2. Configurar Autenticação no GCP
1. No console da Google Cloud Platform (GCP), crie um projeto.
2. Crie uma **Conta de Serviço** com permissões de administração para o BigQuery.
3. Gere uma chave privada no formato **JSON**, renomeie-a para `chave.json` e coloque-a na raiz deste projeto.

### 3. Execução do Pipeline

Execute os scripts na ordem correta:

**Passo 1: Baixar os dados brutos**
```bash
python scripts/download_kaggle.py
```
*Este comando baixa a última versão do dataset Olist Brazilian E-Commerce.*

**Passo 2: Processar e modelar os dados**
```bash
python scripts/preparar_dados.py
```
*O script carrega os arquivos baixados, executa a limpeza de tipos, faz o JOIN relacional e exporta as tabelas dimensionais na pasta `dados/`.*

**Passo 3: Carregar para o DW (BigQuery)**
```bash
python scripts/carregarbigquery.py
```
*Este script realiza o upload de todas as tabelas em lote para o dataset BigQuery configurado (`amazon_dw`).*

---

## 🧑‍🎓 Créditos

Projeto desenvolvido como parte dos requisitos práticos da disciplina de **Banco de Dados**.
