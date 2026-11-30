# Sistema Inteligente de Apoio à Triagem de Emergências Rodoviárias

**Interface pública:** [siater-ml.streamlit.app](https://siater-ml.streamlit.app/). Abre no navegador, sem login nem instalação. Se ficar um tempo sem acesso, a plataforma coloca o app em pausa; nesse caso, clique em *Yes, get this app back up!* e aguarde o app reiniciar.

## 1. Problema e Contexto
O atendimento a acidentes em rodovias federais exige decisões rápidas sobre qual tipo de ambulância enviar ao local da ocorrência. Na base de dados abertos da Polícia Rodoviária Federal de 2025 (`datatran2025.csv`), há 72.529 acidentes: 56.181 classificados como com vítimas feridas (77,46%), 11.138 como sem vítimas (15,36%) e 5.209 como com vítimas fatais (7,18%). Um registro não tem classificação, mas informa uma morte; por isso, o alvo definido por `mortos > 0` identifica 5.210 acidentes fatais (7,18%). No estado de Pernambuco, ocorreram 3.013 sinistros no mesmo período, com uma proporção de acidentes fatais de 10,02%, valor superior à média nacional.

Quando ocorre um chamado de socorro, a central de regulação precisa escolher entre dois recursos principais definidos pela Portaria nº 2.048/2002 do Ministério da Saúde:
* **Unidade de Suporte Básico:** ambulância tripulada por um condutor socorrista e um técnico de enfermagem, destinada ao transporte de feridos sem risco imediato de morte.
* **Unidade de Suporte Avançado:** ambulância de terapia intensiva (UTI móvel) tripulada obrigatoriamente por um médico, um enfermeiro e um condutor socorrista, equipada para estabilizar pacientes com risco iminente de morte.

A disponibilidade de Unidades de Suporte Avançado é escassa. A Portaria nº 1.010/2012 do Ministério da Saúde estabelece a proporção de uma ambulância avançada para cada 400.000 a 450.000 habitantes, contra uma ambulância básica para cada 100.000 a 150.000 habitantes. Em polos regionais como Caruaru, no Agreste de Pernambuco, uma única saída de ambulância avançada na rodovia BR-232 ou BR-104 mantém o veículo ocupado por até três horas entre deslocamento, resgate, entrega hospitalar e higienização.

## 2. Justificativa Financeira e Legal
Erros na alocação do tipo de ambulância geram dois impactos críticos para a gestão pública e para as concessionárias privadas de rodovias:

1. **Envio desnecessário de ambulância avançada (Falso Positivo):** segundo os parâmetros de custeio do Ministério da Saúde (Portarias nº 1.010/2012 e nº 288/2018), manter uma ambulância avançada em operação durante 24 horas custa entre R$ 100.000 e R$ 150.000 por mês, quase o triplo do custo de uma ambulância básica (R$ 38.000 a R$ 55.000 mensais). Cada acionamento indevido gera um desperdício operacional direto estimado entre R$ 650 e R$ 1.150 por saída e deixa a região descoberta para emergências reais.
2. **Não envio de ambulância avançada em acidente grave (Falso Negativo):** a ausência de suporte médico avançado reduz drasticamente a probabilidade de sobrevivência na primeira hora após o trauma. Segundo o levantamento do Instituto de Pesquisa Econômica Aplicada (IPEA) em conjunto com a Polícia Rodoviária Federal, o custo econômico e social médio de um acidente com vítima ferida é de aproximadamente R$ 120.000, mas ultrapassa R$ 660.000 quando ocorre um óbito (somando gastos hospitalares, perda de capacidade produtiva e custos previdenciários). Em rodovias concedidas à iniciativa privada, o atraso no envio do socorro adequado também resulta em multas contratuais aplicadas pela Agência Nacional de Transportes Terrestres (Resolução nº 6.000/2022).

**Enquadramento Legal:** conforme a Lei Federal nº 12.842/2013 (Lei do Ato Médico) e a Resolução nº 2.110/2014 do Conselho Federal de Medicina, a decisão final sobre o despacho de ambulâncias é um ato exclusivo do médico regulador. Por esse motivo, este sistema atua como uma ferramenta de apoio à decisão clínica e operacional, calculando em segundos a probabilidade de letalidade do sinistro a partir dos dados iniciais do chamado.

## 3. Objetivo do Projeto
Desenvolver um projeto aplicado de classificação supervisionada utilizando a base de dados pública da Polícia Rodoviária Federal para prever a probabilidade de ocorrência de vítimas fatais em acidentes rodoviários, disponibilizando a metodologia, a análise exploratória e a avaliação dos modelos de Inteligência Artificial numa interface interativa aberta ao público.

## 4. Escopo de Treinamento e Escopo de Atuação
* **Escopo de Treinamento (Nacional):** a base contém 72.529 registros de todo o território nacional em 2025, incluindo a linha sem `classificacao_acidente`, cujo alvo fatal é conhecido por `mortos = 1` ([ADR 0002](docs/adr/0002-target-variable.md)). A divisão estratificada proposta de 80% para treino e 20% para teste reserva 58.023 registros para treino e 14.506 para teste ([ADR 0005](docs/adr/0005-statistical-feature-selection.md)).
* **Escopo de Atuação e Estudo de Caso (Pernambuco):** utiliza os 3.013 acidentes de 2025 registrados com `uf == "PE"`, incluindo ocorrências registradas por outras regionais da PRF. O recorte geográfico apoia o estudo estadual, mas não comprova qual central de regulação médica atende cada local ([ADR 0003](docs/adr/0003-pernambuco-scope.md)).

## 5. Arquitetura do Repositório

Estrutura prevista. Cada arquivo é criado pela Issue da etapa correspondente.

```text
siater-ml/
├── app/
│   ├── app.py                  # Interface Streamlit com as quatro partes obrigatórias
│   └── pages/                  # Uma página por parte da interface
├── data/
│   ├── raw/                    # Base original datatran2025.csv da Polícia Rodoviária Federal
│   └── processed/              # Dados limpos e pré-processados
├── docs/
│   ├── adr/                    # Registro de decisões (ADRs)
│   ├── figures/                # Gráficos gerados pelos notebooks
│   ├── DOCUMENTATION.md        # Introdução, metodologia, resultados e referências
│   ├── GLOSSARY.md             # Glossário de termos do projeto
│   ├── PRESENTATION.md         # Roteiro da apresentação
│   ├── fluxograma.drawio       # Diagrama sequencial da metodologia
│   └── project-guidelines.pdf  # Diretriz da disciplina
├── models/
│   ├── results/                # Melhores hiperparâmetros e métricas de cada modelo
│   └── modelo_final.joblib     # Pipeline final exportado para a interface
├── notebooks/
│   ├── 01*.ipynb               # Análise exploratória
│   ├── 02*.ipynb               # Seleção de variáveis e gráficos vs alvo
│   ├── 03*.ipynb               # Pré-processamento
│   ├── 04*.ipynb               # Modelagem com validação cruzada e Grid Search
│   └── 05*.ipynb               # Avaliação final e estudo de caso de Pernambuco
├── src/
│   ├── config.py               # Caminhos e constantes compartilhados
│   ├── dados.py                # Leitura da base, alvo e divisão treino/teste
│   ├── graficos.py             # Funções de plot reaproveitáveis
│   └── pipeline.py             # Features derivadas e pré-processamento
├── CONTRIBUTING.md             # Regras de trabalho da equipe
├── requirements.txt            # Dependências do projeto em Python
└── README.md
```

## 6. Ambiente de Desenvolvimento

Requer Python 3.12 ou superior.

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Para conferir a instalação, a partir da raiz do projeto:

```bash
python -c "from src.dados import carregar_datatran; print(carregar_datatran().shape)"
# (72529, 30)
```

No VS Code, selecione o interpretador `.venv` como *kernel* dos notebooks.

Para abrir a interface, também a partir da raiz:

```bash
streamlit run app/app.py
```

O Streamlit mostra o endereço local (por padrão, `http://localhost:8501`). As quatro partes da interface ficam no menu lateral, e cada página nova precisa ser registrada em `app/app.py`.

## 7. Como Contribuir

Fluxo de Issues, branches, commits, PRs, nomenclatura e registro de decisões estão em [CONTRIBUTING.md](CONTRIBUTING.md). As decisões metodológicas ficam em [docs/adr/](docs/adr/).

O vocabulário técnico do projeto está no [glossário](docs/GLOSSARY.md).

## 8. Fontes e Referências Principais
* **Polícia Rodoviária Federal:** Portal de Dados Abertos, Base de Acidentes 2025 (`datatran2025.csv`).
* **Ministério da Saúde:** Portaria GM/MS nº 2.048/2002 e Portaria GM/MS nº 1.010/2012 (Consolidada na Portaria GM/MS nº 3/2017 e Portaria GM/MS nº 288/2018).
* **Legislação Médica:** Lei Federal nº 12.842/2013 e Resolução do Conselho Federal de Medicina nº 2.110/2014.
* **Instituto de Pesquisa Econômica Aplicada (IPEA):** Relatório de Custos dos Acidentes de Trânsito nas Rodovias Federais.
* **Agência Nacional de Transportes Terrestres (ANTT):** Resolução nº 6.000/2022.
