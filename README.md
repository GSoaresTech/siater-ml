# Sistema Inteligente de Apoio à Triagem de Emergências Rodoviárias

**Interface pública:** [siater-ml.streamlit.app](https://siater-ml.streamlit.app/). Abre no navegador, sem login nem instalação. Se ficar um tempo sem acesso, a plataforma coloca o app em pausa; nesse caso, clique em *Yes, get this app back up!* e aguarde o app reiniciar.

## 1. Problema e Contexto
O atendimento a acidentes em rodovias federais exige decisões rápidas sobre qual tipo de ambulância enviar ao local da ocorrência. Na base de dados abertos da Polícia Rodoviária Federal de 2025 (`datatran2025.csv`), há 72.529 acidentes: 56.181 classificados como com vítimas feridas (77,46%), 11.138 como sem vítimas (15,36%) e 5.209 como com vítimas fatais (7,18%). Um registro não tem classificação, mas informa uma morte; por isso, o alvo definido por `mortos > 0` identifica 5.210 acidentes fatais (7,18%). No estado de Pernambuco, ocorreram 3.013 sinistros no mesmo período, com uma proporção de acidentes fatais de 10,02%, valor superior à média nacional.

Quando ocorre um chamado de socorro, a central de regulação precisa escolher entre dois recursos principais definidos pela Portaria nº 2.048/2002 do Ministério da Saúde:
* **Unidade de Suporte Básico:** ambulância tripulada por um condutor socorrista e um técnico de enfermagem, para atendimento pré-hospitalar quando não se prevê necessidade de intervenção médica no local ou durante o transporte.
* **Unidade de Suporte Avançado:** ambulância de terapia intensiva (UTI móvel) tripulada obrigatoriamente por um médico, um enfermeiro e um condutor socorrista, equipada para estabilizar pacientes com risco iminente de morte.

A disponibilidade de equipes e veículos influencia a resposta aos chamados. A [Portaria GM/MS nº 1.010/2012](https://bvsms.saude.gov.br/bvs/saudelegis/gm/2012/prt1010_21_05_2012_comp.html) estabelece diretrizes para o SAMU 192 e sua central de regulação, posteriormente consolidadas nas normas do SUS. A necessidade concreta de recursos depende da rede e da avaliação local.

## 2. Justificativa Operacional e Legal
Erros na indicação de apoio avançado podem ter consequências distintas:

1. **Falso positivo:** o modelo sinaliza como fatal um acidente que não foi registrado com morte. Um atendimento avançado desnecessário pode ocupar recursos disponíveis para outros chamados.
2. **Falso negativo:** o modelo deixa de sinalizar um acidente que foi registrado com morte, podendo não alertar para um caso que exige atenção. A classe predita não determina, por si só, a necessidade clínica de suporte avançado.

**Enquadramento:** a [Portaria nº 2.048/2002](https://bvsms.saude.gov.br/bvs/saudelegis/gm/2002/prt2048_05_11_2002.html) descreve a regulação médica e a escolha de recursos de atendimento; a Lei nº 12.842/2013 disciplina o exercício da medicina, e a Resolução CFM nº 2.110/2014 aborda o atendimento pré-hospitalar. O sistema é proposto como apoio, e não substitui a avaliação e a decisão do médico regulador. A estimativa de fatalidade não foi validada como decisão clínica.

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
A relação das fontes e o resultado da conferência de cada uma estão em [Referências e conferência das fontes](docs/DOCUMENTATION.md#4-referências-e-conferência-das-fontes). Os valores anteriores sobre custos por acionamento, tempo de resposta em Caruaru e custo mensal das ambulâncias foram removidos por não terem sido confirmados nas fontes citadas.

O [relatório do Ipea de 2015](https://repositorio.ipea.gov.br/bitstream/11058/7456/1/RP_Estimativa_2015.pdf), tabela 3, estima custos médios por acidente nas rodovias federais em valores de dezembro de 2014: R$ 96.747,79 para a categoria “com vítimas” e R$ 664.821,46 para “com fatalidade”. Esses custos sociais históricos não são custo evitável de atendimento nem foram usados para escolher o limiar do modelo.
