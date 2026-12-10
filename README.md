# Segmentação de Perfis de Desempenho e Retenção em Turmas de Graduação da UFRN

Projeto da 3ª Unidade da disciplina **IMD1151 — Ciência de Dados (2026.2)**, com foco em aprendizado de máquina não supervisionado (**clustering**) aplicado a dados educacionais públicos.

---

## Sobre o Projeto

O projeto identifica perfis distintos de desempenho acadêmico e retenção entre turmas de graduação da Universidade Federal do Rio Grande do Norte (UFRN), indo além das estatísticas descritivas para revelar agrupamentos que não aparecem rotulados na base.

### Perguntas de Pesquisa
1. Quais perfis de desempenho e retenção (aprovação, notas, faltas e trancamento) emergem naturalmente entre as turmas de graduação da UFRN?
2. Como esses perfis se distribuem entre diferentes centros acadêmicos, turnos e modalidades de ensino?
3. Existem grupos de turmas com alta polarização de notas ou alta evasão concentrados em características específicas?

---

## Principais Resultados

O K-Means com **k = 4** separou as 35.597 turmas analisadas em quatro perfis (medianas por grupo):

| Grupo | Turmas | Alunos | Aprovação | Média das notas | Característica principal |
|---|---|---|---|---|---|
| Turmas pequenas sem reprovação | 34,9% | 11 | 100% | 8,8 | Notas muito homogêneas e quase nenhuma falta |
| Turmas grandes de desempenho regular | 42,1% | 35 | 83% | 7,8 | Perfil intermediário, com alguma evasão |
| Turmas com muitas faltas e reprovação por frequência | 13,9% | 26 | 57% | 5,4 | Reprovação por falta de cerca de 19% e muitas faltas |
| Turmas com reprovação por nota | 9,1% | 28 | 53% | 5,0 | Reprovação por nota de cerca de 28% |

**Achado central:** as turmas com problema de rendimento não são todas iguais. Há dois tipos distintos, um ligado à frequência e outro à reprovação por nota, e ambos se concentram em unidades específicas.

- Unidades da área de saúde (Enfermagem, Medicina Clínica, Escola Multicampi de Ciências Médicas e FACISA) têm a grande maioria de suas turmas no grupo de turmas pequenas sem reprovação.
- A Escola de Ciências e Tecnologia (76%) e o Instituto de Química (53%) têm mais turmas nos dois grupos críticos que o conjunto geral (23%).
- O turno diferencia pouco os grupos; a evasão (trancamento e desistência) acompanha o problema de frequência em vez de formar um grupo próprio.

> Os resultados descrevem associações entre perfis de turmas e características observadas. Não indicam causas.

---

## Estrutura do Repositório

| Arquivo | Função |
|---|---|
| `01_preprocessamento.ipynb` | Baixa os dados, limpa, agrega por turma, faz o merge com turmas e componentes, trata assimetria e escalona. Gera `turmas_preparadas.csv` e `turmas_X_scaled.csv`. |
| `02_clustering.ipynb` | Escolha de k (cotovelo, silhueta e hierárquico Ward), K-Means, estabilidade, PCA, tabela de perfis, boxplots, cruzamento com variáveis externas e nomes dos grupos. Gera `turmas_clusterizadas.csv`. |
| `script_juntar_dados.py` | Junta os CSVs brutos de turmas e componentes (um por semestre) em `turmas_ufrn.csv` e `componentes_ufrn.csv`. |
| `requirements.txt` | Dependências do projeto. |

---

## Como Executar

Requisito: **Python 3.11 ou superior**.

### 1. Ambiente
```bash
python -m venv .venv

# Linux / macOS
source .venv/bin/activate
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### 2. Dados e notebooks (caminho rápido)
O notebook `01_preprocessamento.ipynb` baixa do Google Drive os três arquivos consolidados (`matriculas_ufrn.csv`, `turmas_ufrn.csv` e `componentes_ufrn.csv`) com `gdown`. Basta executar os notebooks em ordem, de cima para baixo:

1. `01_preprocessamento.ipynb`
2. `02_clustering.ipynb`

Os arquivos `.csv` não são versionados no Git por causa do tamanho (estão no `.gitignore`).

### 3. Dados a partir da fonte original (opcional)
1. Acesse o [Portal de Dados Abertos da UFRN](https://dados.ufrn.br/) e baixe os CSVs de:
   * *Ensino > Matrículas em Componentes*
   * *Ensino > Turmas* (um arquivo por semestre)
   * *Ensino > Componentes Curriculares*
2. Salve os arquivos de turmas e de componentes na pasta `dados/`. Os de turmas precisam ter o semestre no nome (por exemplo, `turmas-2022.1.csv`), e os de componentes devem começar com `componentes`.
3. Na raiz do projeto, execute:
   ```bash
   python script_juntar_dados.py
   ```
   O script gera `turmas_ufrn.csv` e `componentes_ufrn.csv` na raiz do projeto.

---

## Base de Dados

Dados públicos e anonimizados do [Portal de Dados Abertos da UFRN](https://dados.ufrn.br/). Período analisado: semestres de **2022.1 a 2025.2** (7 semestres; ver Limitações).

* **Matrículas em Componentes:** registros individuais com nota final, número de faltas e situação (`APROVADO`, `REPROVADO`, `REPROVADO POR FALTAS`, `TRANCADO` etc.).
* **Turmas:** metadados das turmas, como `id_turma`, `id_componente_curricular` e turno.
* **Componentes Curriculares:** nome, carga horária, nível de ensino e unidade responsável.

---

## Metodologia

Seguimos o fluxo do CRISP-DM: entendimento do problema, preparação dos dados, modelagem e interpretação.

### Preparação (`01_preprocessamento.ipynb`)
1. **Seleção de semestres e situações finais.** Remoção de matrículas sem desfecho (por exemplo, `MATRICULADO`, `AGUARDANDO DEFERIMENTO`, `INDEFERIDO`, `CUMPRIU` e `DISPENSADO`).
2. **Granularidade.** A base original tem uma linha por aluno, turma e unidade; foi reduzida para uma linha por aluno e turma.
3. **Merge** com turmas e componentes. Foram mantidas apenas turmas de **graduação**, sem TCC, estágio e monografia, com carga horária válida e **pelo menos 5 alunos**.
4. **Agregação por turma:** taxas de aprovação, reprovação por nota, reprovação por falta, trancamento e desistência; média e desvio das notas; taxa média de faltas (normalizada pela carga horária); total de alunos.
5. **Transformação e escala.** `log1p` apenas nas variáveis com assimetria positiva (> 1) e `StandardScaler`.

**Variáveis do modelo:** `total_alunos`, `media_notas`, `desvio_notas`, `taxa_aprovacao`, `taxa_reprovacao_nota`, `taxa_reprovacao_falta`, `taxa_trancamento`, `taxa_desistencia`, `media_taxa_faltas`.

**Variáveis externas (interpretação):** unidade responsável, turno, carga horária e semestre.

### Modelagem (`02_clustering.ipynb`)
* **Algoritmo:** K-Means, escolhido por ser eficiente em grandes volumes e fácil de interpretar e comunicar.
* **Escolha de k:** método do cotovelo e silhueta (k de 2 a 10), complementados por um dendrograma do agrupamento hierárquico (Ward) em uma amostra de 5 mil turmas. O dendrograma e a silhueta apoiam k = 2 como a divisão mais clara. Adotamos **k = 4** porque separa dois tipos de turma com problema (frequência e nota) que uma divisão em dois grupos misturaria.
* **Estabilidade:** com 10 sementes diferentes, o índice de Rand ajustado médio foi de **0,98**.
* **Interpretação:** tabela de medianas e intervalos interquartis por grupo, comparação com a mediana geral, boxplots, gráfico PCA e tabelas de contingência com proporções.

