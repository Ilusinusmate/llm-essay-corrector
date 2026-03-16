# LLM Essay Corrector — Correção Automatizada de Redações ENEM via LLM

> Material complementar do artigo: **Avaliação Automatizada de Redações com Grandes Modelos de Linguagem: Um Estudo Experimental no Contexto do ENEM**

Este repositório contém o código-fonte, os dados e os notebooks de análise utilizados no experimento descrito no artigo. O objetivo é avaliar a viabilidade do uso de Large Language Models (LLMs) como corretores automatizados de redações no formato ENEM, comparando as notas atribuídas pelo modelo com as notas oficiais de referência.

---

## Índice

- [Visão Geral](#visão-geral)
- [Metodologia](#metodologia)
- [Estrutura do Repositório](#estrutura-do-repositório)
- [Pré-requisitos](#pré-requisitos)
- [Como Reproduzir o Experimento](#como-reproduzir-o-experimento)
- [Descrição dos Dados](#descrição-dos-dados)
- [Análise dos Resultados](#análise-dos-resultados)
- [Licença](#licença)

---

## Visão Geral

O ENEM (Exame Nacional do Ensino Médio) avalia redações dissertativo-argumentativas em 5 competências, cada uma pontuada em uma escala discreta: **{0, 40, 80, 120, 160, 200}**. A nota total varia de 0 a 1000.

Este experimento investiga se um LLM (especificamente o modelo **GPT**) é capaz de reproduzir, com acurácia aceitável, o processo de correção humana dessas redações, empregando uma estratégia de múltiplas correções e resolução de discrepâncias inspirada no próprio processo oficial do ENEM.

---

## Metodologia

O pipeline de correção automatizada segue três etapas sequenciais, análogas ao processo oficial de correção do ENEM:

### 1. Primeira Correção (Prompt 1 — zero-shot)

Cada redação é submetida ao LLM com um prompt **zero-shot** que descreve os critérios das 5 competências do ENEM. O modelo retorna um JSON com as notas de cada competência e uma breve descrição.

### 2. Segunda Correção (Prompt 2 — few-shot)

A mesma redação é submetida novamente ao LLM, desta vez com um prompt **few-shot** que inclui exemplos de redações já corrigidas (com notas de referência), além dos critérios. Essa abordagem visa reduzir a variância das notas.

### 3. Detecção de Discrepância e Terceira Correção (Prompt 3 — few-shot com contexto de arbitragem)

Após as duas primeiras correções, o sistema verifica se há **discrepância** entre as notas atribuídas. Uma discrepância é definida como uma diferença ≥ 40 pontos em qualquer competência individual entre os dois corretores.

- **Se não houver discrepância**: a nota final de cada competência é a **mediana** das duas correções.
- **Se houver discrepância**: a redação é submetida a uma **terceira correção** com um prompt especializado que informa ao modelo seu papel como árbitro final. A nota final de cada competência passa a ser a **mediana** das três correções.

### Modelo Utilizado

- **Modelo**: GPT (OpenAI API)
- **Parâmetros**: `max_output_tokens=256`
- **Formato de saída**: JSON estruturado com as 5 competências e uma descrição

### Prompts

Os três prompts utilizados estão disponíveis no diretório [`prompts/`](prompts/):

| Arquivo       | Estratégia            | Descrição                                            |
| ------------- | --------------------- | ---------------------------------------------------- |
| `prompt1.txt` | Zero-shot             | Critérios das 5 competências, sem exemplos           |
| `prompt2.txt` | Few-shot              | Critérios + exemplos de redações corrigidas          |
| `prompt3.txt` | Few-shot (arbitragem) | Critérios + exemplos + contexto de terceiro corretor |

---

## Estrutura do Repositório

```
llm-essay-corrector/
├── README.md                  # Este arquivo
├── LICENSE                    # Licença MIT
├── requirements.txt           # Dependências do projeto
├── .gitignore                 # Arquivos ignorados pelo Git
│
├── data/                      # Dados de entrada e saída do experimento
│   ├── train_data.xlsx        # Redações + notas oficiais de referência
│   └── result_data.xlsx       # Resultados brutos das 3 correções do LLM
│
├── src/                       # Código-fonte do pipeline de correção
│   ├── __init__.py
│   ├── main.py                # Script principal — executa as 3 correções
│   ├── llm_client.py          # Cliente OpenAI — chamada ao modelo
│   ├── formater.py            # Carregamento e formatação dos prompts
│   ├── .env.example           # Exemplo de variáveis de ambiente
│   └── requirements.txt       # Dependências completas (pip freeze)
│
├── prompts/                   # Prompts utilizados nas correções
│   ├── prompt1.txt            # Prompt 1 — zero-shot
│   ├── prompt2.txt            # Prompt 2 — few-shot
│   └── prompt3.txt            # Prompt 3 — few-shot (arbitragem)
│
└── notebooks/                 # Análise exploratória e visualizações
    ├── analysis.ipynb         # Notebook principal de análise
    └── data/                  # Figuras e dados exportados pela análise
        ├── analysis_result.xlsx
        ├── barplot_medias.png
        ├── boxplot_erros_por_corretor.png
        ├── heatmap_mae.png
        ├── hist_erros.png
        ├── scatter_real_vs_final.png
        ├── total_por_redacao.png
        └── variancia_erros.png
```

---

## Pré-requisitos

- **Python** 3.12+
- Uma **chave de API da OpenAI** válida com acesso ao modelo utilizado
- **pip** para instalação de dependências

---

## Como Reproduzir o Experimento

### 1. Clonar o repositório

```bash
git clone https://github.com/Ilusinusmate/enemLLMWEI2026
cd enemLLMWEI2026
```

### 2. Criar e ativar ambiente virtual

```bash
python -m venv venv
source venv/bin/activate        # Linux/macOS
# venv\Scripts\activate         # Windows
```

### 3. Instalar dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar a chave da API

Copie o arquivo de exemplo e insira sua chave:

```bash
cp src/.env.example src/.env
```

Edite `src/.env` e preencha:

```
API_KEY=sk-...
```

### 5. Executar o pipeline de correção

```bash
python -m src.main
```

O script irá:

1. Ler as redações de `data/train_data.xlsx`
2. Submeter cada redação aos 3 prompts via API da OpenAI
3. Salvar os resultados em `data/result_data.xlsx`

> **Nota:** A execução completa consome créditos da API da OpenAI. O arquivo `data/result_data.xlsx` já contém os resultados obtidos no experimento original.

### 6. Executar a análise

Abra o notebook de análise:

```bash
jupyter notebook notebooks/analysis.ipynb
```

O notebook realiza:

- Cálculo das notas finais por competência (mediana das correções)
- Detecção de discrepâncias entre correções
- Comparação com notas oficiais de referência
- Geração de gráficos e métricas estatísticas (MAE, erro por competência, etc.)

Os resultados da análise (gráficos e tabelas) são exportados para `notebooks/data/`.

---

## Descrição dos Dados

### `data/train_data.xlsx` — Dados de Entrada

Contém as redações utilizadas no experimento com as respectivas notas oficiais:

| Coluna              | Descrição                                          |
| ------------------- | -------------------------------------------------- |
| `TEMA`              | Tema da redação                                    |
| `REDAÇÃO`           | Texto integral da redação                          |
| `NOTA 1` a `NOTA 5` | Notas oficiais de referência para cada competência |
| `NOTA TOTAL`        | Soma das 5 competências (nota oficial total)       |

### `data/result_data.xlsx` — Resultados do LLM

Contém os mesmos dados de entrada acrescidos das notas atribuídas pelo LLM:

| Coluna                                      | Descrição                                      |
| ------------------------------------------- | ---------------------------------------------- |
| `LLM1_competencia{1-5}`                     | Notas da 1ª correção (zero-shot)               |
| `LLM1_TOTAL`                                | Total da 1ª correção                           |
| `LLM2_competencia{1-5}`                     | Notas da 2ª correção (few-shot)                |
| `LLM2_TOTAL`                                | Total da 2ª correção                           |
| `LLM3_competencia{1-5}`                     | Notas da 3ª correção (arbitragem)              |
| `LLM3_TOTAL`                                | Total da 3ª correção                           |
| `RESULTADO 1`, `RESULTADO 2`, `RESULTADO 3` | JSON bruto retornado pelo LLM em cada correção |

### `notebooks/data/analysis_result.xlsx` — Resultado Final da Análise

Contém as notas finais consolidadas (`FINAL_competencia{1-5}`, `FINAL_TOTAL`), flags de discrepância e motivo da discrepância.

---

## Análise dos Resultados

O notebook [`notebooks/analysis.ipynb`](notebooks/analysis.ipynb) gera as seguintes visualizações:

| Arquivo                          | Descrição                                              |
| -------------------------------- | ------------------------------------------------------ |
| `barplot_medias.png`             | Comparação de médias por competência (oficial vs. LLM) |
| `boxplot_erros_por_corretor.png` | Distribuição dos erros por corretor                    |
| `heatmap_mae.png`                | Heatmap do MAE por competência e corretor              |
| `hist_erros.png`                 | Histograma da distribuição de erros                    |
| `scatter_real_vs_final.png`      | Dispersão: nota oficial × nota final do LLM            |
| `total_por_redacao.png`          | Nota total por redação (oficial vs. LLM)               |
| `variancia_erros.png`            | Variância dos erros entre corretores                   |

---

## Licença

Este projeto está licenciado sob a [Licença MIT](LICENSE).
