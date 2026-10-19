# Sistema Inteligente de Apoio à Triagem de Emergências Rodoviárias

## 1. Problema e Contexto
O atendimento a acidentes em rodovias federais exige decisões rápidas sobre qual tipo de ambulância enviar ao local da ocorrência. De acordo com a base de dados abertos da Polícia Rodoviária Federal de 2025 (`datatran2025.csv`), o Brasil registou 72.529 acidentes em rodovias federais, dos quais 56.181 deixaram vítimas feridas (77,46%), 11.138 ocorreram sem vítimas (15,36%) e 5.209 resultaram em mortes (7,18%). No estado de Pernambuco, ocorreram 3.013 sinistros no mesmo período, com uma proporção de acidentes fatais de 10,02%, valor superior à média nacional.

Quando ocorre um chamado de socorro, a central de regulação precisa escolher entre dois recursos principais definidos pela Portaria nº 2.048/2002 do Ministério da Saúde:
* **Unidade de Suporte Básico:** ambulância tripulada por um condutor socorrista e um técnico de enfermagem, destinada ao transporte de feridos sem risco imediato de morte.
* **Unidade de Suporte Avançado:** ambulância de terapia intensiva (UTI móvel) tripulada obrigatoriamente por um médico, um enfermeiro e um condutor socorrista, equipada para estabilizar pacientes com risco iminente de morte.

A disponibilidade de Unidades de Suporte Avançado é escassa. A Portaria nº 1.010/2012 do Ministério da Saúde estabelece a proporção de uma ambulância avançada para cada 400.000 a 450.000 habitantes, contra uma ambulância básica para cada 100.000 a 150.000 habitantes. Em polos regionais como Caruaru, no Agreste de Pernambuco, uma única saída de ambulância avançada na rodovia BR-232 ou BR-104 mantém o veículo ocupado por até três horas entre deslocamento, resgate, entrega hospitalar e higienização.

## 2. Justificativa Financeira e Legal
Erros na alocação do tipo de ambulância geram dois impactos críticos para a gestão pública e para as concessionárias privadas de rodovias:

1. **Envio desnecessário de ambulância avançada (Falso Positivo):** segundo os parâmetros de custeio do Ministério da Saúde (Portarias nº 1.010/2012 e nº 288/2018), manter uma ambulância avançada em operação durante 24 horas custa entre R$ 100.000 e R$ 150.000 por mês, quase o triplo do custo de uma ambulância básica (R$ 38.000 a R$ 55.000 mensais). Cada acionamento indevido gera um desperdício operacional direto estimado entre R$ 650 e R$ 1.150 por saída e deixa a região descoberta para emergências reais.
2. **Não envio de ambulância avançada em acidente grave (Falso Negativo):** a ausência de suporte médico avançado reduz drasticamente a probabilidade de sobrevivência na primeira hora após o trauma. Segundo o levantamento do Instituto de Pesquisa Econômica Aplicada (IPEA) em conjunto com a Polícia Rodoviária Federal, o custo económico e social médio de um acidente com vítima ferida é de aproximadamente R$ 120.000, mas ultrapassa R$ 660.000 quando ocorre um óbito (somando gastos hospitalares, perda de capacidade produtiva e custos previdenciários). Em rodovias concedidas à iniciativa privada, o atraso no envio do socorro adequado também resulta em multas contratuais aplicadas pela Agência Nacional de Transportes Terrestres (Resolução nº 6.000/2022).

**Enquadramento Legal:** conforme a Lei Federal nº 12.842/2013 (Lei do Ato Médico) e a Resolução nº 2.110/2014 do Conselho Federal de Medicina, a decisão final sobre o despacho de ambulâncias é um ato exclusivo do médico regulador. Por esse motivo, este sistema atua como uma ferramenta de apoio à decisão clínica e operacional, calculando em segundos a probabilidade de letalidade do sinistro a partir dos dados iniciais do chamado.

## 3. Objetivo do Projeto
Desenvolver um projeto aplicado de classificação supervisionada utilizando a base de dados pública da Polícia Rodoviária Federal para prever a probabilidade de ocorrência de vítimas fatais em acidentes rodoviários, disponibilizando a metodologia, a análise exploratória e a avaliação dos modelos de Inteligência Artificial numa interface interativa aberta ao público.

## 4. Escopo de Treinamento e Escopo de Atuação
* **Escopo de Treinamento (Nacional):** utiliza os 72.528 registos válidos de todo o território nacional em 2025 para assegurar volume estatístico e capacidade de generalização aos modelos.
* **Escopo de Atuação e Estudo de Caso (Pernambuco):** direciona a validação operacional para a malha rodoviária federal de Pernambuco (`SPRF-PE`, com 3.108 acidentes registados) e para o apoio às centrais regionais de regulação médica do estado.

## 5. Arquitetura do Repositório

```text
siater-ml/
├── data/
│   ├── raw/                  # Base original datatran2025.csv da Polícia Rodoviária Federal
│   └── processed/            # Dados limpos e pré-processados prontos para modelagem
├── notebooks/
│   ├── 01_analise_e_selecao.ipynb      # Análise exploratória, seleção de variáveis e gráficos
│   ├── 02_preprocessamento.ipynb       # Limpeza, codificação, padronização e divisão treino/teste
│   └── 03_modelagem_e_avaliacao.ipynb  # Validação cruzada, Grid Search e métricas de desempenho
├── src/
│   └── pipeline.py           # Funções modulares de transformação e pipeline de dados
├── models/
│   └── modelo_final.joblib   # Modelo otimizado exportado para execução na interface
├── app/
│   └── app.py                # Interface interativa dividida nas quatro partes obrigatórias
├── docs/
│   ├── DOCUMENTACAO_BASE.md  # Fundamentação teórica, regras de negócio e metodologia
│   └── fluxograma.drawio        # Diagrama sequencial da metodologia
├── requirements.txt          # Dependências do projeto em Python
└── README.md                 # Documentação principal do repositório
```

## 6. Fontes e Referências Principais
* **Polícia Rodoviária Federal:** Portal de Dados Abertos, Base de Acidentes 2025 (`datatran2025.csv`).
* **Ministério da Saúde:** Portaria GM/MS nº 2.048/2002 e Portaria GM/MS nº 1.010/2012 (Consolidada na Portaria GM/MS nº 3/2017 e Portaria GM/MS nº 288/2018).
* **Legislação Médica:** Lei Federal nº 12.842/2013 e Resolução do Conselho Federal de Medicina nº 2.110/2014.
* **Instituto de Pesquisa Econômica Aplicada (IPEA):** Relatório de Custos dos Acidentes de Trânsito nas Rodovias Federais.
* **Agência Nacional de Transportes Terrestres (ANTT):** Resolução nº 6.000/2022.