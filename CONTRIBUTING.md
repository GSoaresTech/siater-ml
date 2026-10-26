# Guia de Contribuição

Regras de trabalho da equipe no SIATER-ML. Leia antes de pegar a primeira Issue. Dúvidas sobre o processo vão para @GSoaresTech; dúvidas sobre método viram Issue com a label `duvida-metodologica`.

## 1. Fluxo de trabalho

1. Pegue uma Issue atribuída a você no milestone atual.
2. Atualize a `main` e crie a branch da Issue a partir dela.
3. Trabalhe em commits pequenos.
4. Antes do PR, rode o notebook do início ao fim (**Kernel > Restart & Run All**) e confira os Critérios de Aceite da Issue.
5. Abra o PR, peça revisão e só faça o merge depois da aprovação.

```bash
git switch main
git pull
git switch -c data/3-ausentes-e-alvo
```

Uma Issue, uma branch, um PR. Se a Issue ficou grande demais, avise @GSoaresTech para quebrar em sub-issues.

## 2. Nomenclatura

A regra geral: **estrutura do repositório e documentos (`.md`, `.pdf`) em inglês; código, notebooks e demais arquivos em português sempre que possível.** O conteúdo dos documentos continua em português.

| O quê | Idioma | Padrão | Exemplo |
|---|---|---|---|
| Pastas | inglês | minúsculas | `data/raw/`, `docs/figures/`, `docs/adr/`, `models/results/`, `app/pages/` |
| Arquivos `.md` | inglês | MAIÚSCULAS na raiz e em `docs/` | `README.md`, `CONTRIBUTING.md`, `docs/GLOSSARY.md`, `docs/DOCUMENTATION.md` |
| Documentos de referência | inglês | `kebab-case` | `docs/project-guidelines.pdf` |
| ADRs | inglês | `NNNN-titulo-em-kebab-case.md` | `docs/adr/0002-target-variable.md` |
| Módulos Python | português | `snake_case.py` | `src/dados.py`, `src/graficos.py` |
| Notebooks | português | `NNx_descricao.ipynb` | `notebooks/01a_ausentes_e_alvo.ipynb` |
| Funções e variáveis | português | `snake_case`, função começa com verbo | `carregar_datatran()`, `criar_alvo()`, `taxa_fatal` |
| Constantes | português | `MAIUSCULAS` | `RANDOM_STATE`, `METRICA_OTIMIZACAO` |
| Figuras e resultados | português | `snake_case` | `docs/figures/taxa_fatal_por_fase_dia.png`, `models/results/random_forest.json` |
| Branches | tipo em inglês, descrição em português | `<tipo>/<n>-<descricao>` | `feat/22-estrutura-interface` |

Observações:

- **Colunas da base ficam com o nome original da PRF**, inclusive `condicao_metereologica` com o erro de grafia. Renomear quebra a comparação com a fonte.
- Termos técnicos sem tradução natural ficam em inglês no código: `pipeline`, `preprocessador`, `cv`. Não force traduções como "tubulação".
- Nomes da API do scikit-learn não mudam: `fit`, `predict`, `best_params_`.

### Numeração dos notebooks

O primeiro dígito é a etapa e a letra é a Issue dentro da etapa.

| Prefixo | Etapa |
|---|---|
| `01` | Análise exploratória |
| `02` | Seleção de variáveis e gráficos vs alvo |
| `03` | Pré-processamento |
| `04` | Modelagem |
| `05` | Avaliação |

## 3. Branches

Formato: `<tipo>/<numero-da-issue>-<descricao-curta>`, tudo em minúsculas, sem acento, palavras separadas por hífen.

O tipo vem do título da Issue:

| Issue | Branch | Commit |
|---|---|---|
| `[FEAT]` | `feat/` | `feat:` |
| `[DATA]` | `data/` | `data:` |
| `[DOCS]` | `docs/` | `docs:` |
| `[CHORE]` | `chore/` | `chore:` |
| `[FIX]` | `fix/` | `fix:` |
| `[REFACTOR]` | `refactor/` | `refactor:` |
| `[TEST]` | `test/` | `test:` |

## 4. Commits

Seguimos o [Conventional Commits](https://www.conventionalcommits.org/pt-br/v1.0.0/): `<tipo>: <descrição>`. O tipo fica em inglês (tabela acima) e a descrição em português, no imperativo, minúscula, sem ponto final, com até 72 caracteres.

```text
data: adiciona tabela de nulos por coluna
feat: cria função criar_alvo em src/dados.py
fix: corrige leitura do csv sem decimal=","
docs: registra ADR do recorte de Pernambuco
```

Um commit deve fazer uma coisa só. "Ajustes", "update" ou "wip" não são descrições.

## 5. Pull Requests

- Título igual ao da Issue: `[DATA] Análise de Valores Ausentes e Definição da Variável-Alvo`.
- Corpo com `Closes #<n>` para fechar a Issue no merge, um resumo do que mudou e como o revisor verifica.
- Pelo menos uma aprovação antes do merge. @GSoaresTech revisa todos; peça também a quem depende da sua entrega.
- Merge por **Squash and merge**, para cada Issue virar um commit na `main`.
- Quem abriu o PR faz o merge depois de aprovado e apaga a branch.

Ao revisar, rode o notebook ou o código. Ler o diff não basta para notebook.

## 6. Notebooks

- Um notebook por Issue. Dois integrantes não editam o mesmo notebook ao mesmo tempo: o arquivo é JSON e o conflito de merge é praticamente irrecuperável.
- Primeira célula padrão, para conseguir importar de `src/`:

  ```python
  import sys
  from pathlib import Path

  sys.path.append(str(Path.cwd().parent))

  from src.dados import carregar_datatran
  ```

- Leia a base sempre com `carregar_datatran()`. Nada de `read_csv` com caminho absoluto da sua máquina.
- Use `RANDOM_STATE` de `src/config.py` em tudo que tem aleatoriedade.
- Commit com as saídas (gráficos e tabelas) visíveis, mas só depois de um **Restart & Run All** limpo.
- Cada seção tem uma célula markdown dizendo o que foi feito e o que se concluiu. O notebook é parte da entrega, não rascunho.
- Código que for usado em mais de um notebook sai para `src/`.

## 7. Regras metodológicas

Valem para todo mundo e o revisor deve barrar o PR que quebrar alguma:

1. **Colunas de desfecho nunca entram como preditoras**: `mortos`, `feridos_leves`, `feridos_graves`, `feridos`, `ilesos`, `ignorados` e `classificacao_acidente`.
2. **O conjunto de teste só é usado na avaliação final** (#19 e #20). Seleção, ajuste de hiperparâmetros, balanceamento e escolha de limiar usam só o treino.
3. **Todo ajuste que aprende com os dados fica dentro do `Pipeline`**: imputação, codificação, escala e reamostragem.
4. Divisão treino e teste sempre por `dividir_treino_teste()`, para todos usarem a mesma.
5. Métrica e validação cruzada sempre importadas de `src/config.py` (`METRICA_OTIMIZACAO` e `CV`).

## 8. Decisões (ADR)

Toda decisão metodológica ou de arquitetura que alguém possa questionar vira um ADR (*Architecture Decision Record*, registro de decisão) em `docs/adr/`. Exemplos: critério do recorte de PE, manter ou remover `causa_acidente`, métrica de otimização, estratégia de balanceamento, limiar de decisão.

1. Copie `docs/adr/0000-template.md` para o próximo número livre.
2. Preencha com status **Proposto** e inclua no PR da Issue.
3. A discussão acontece no PR. No merge, o status passa para **Aceito**.
4. ADR aceito não se edita. Se a decisão mudar, crie um novo ADR e marque o antigo como **Substituído por ADR NNNN**.

O índice fica em `docs/adr/README.md`. Os ADRs alimentam a Metodologia da documentação e respondem boa parte das perguntas da apresentação.

## 9. Glossário

Termo técnico novo que apareceu no seu trabalho entra em `docs/GLOSSARY.md` no mesmo PR: definição em uma ou duas frases e um exemplo com os dados de acidentes.

## 10. Issues

Título no formato `[TIPO] Substantivo de Ação + Objeto`, por exemplo `[DATA] Análise Temporal dos Acidentes`. O corpo tem sempre três seções, nesta ordem:

```markdown
## Contexto
## Detalhes Técnicos
## Critérios de Aceite (Definition of Done)
```

Use também a label de etapa (`etapa:analise`, `etapa:modelagem` etc.) e o milestone. Termos em inglês vão em itálico na primeira aparição.
