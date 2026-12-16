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

O K-Means com **k = 2** separou as 35.597 turmas analisadas em dois grandes perfis (medianas por grupo):

| Grupo | Turmas | Alunos | Aprovação | Média das notas | Característica principal |
|---|---|---|---|---|---|
| Turmas de desempenho regular / alta aprovação *(Grupo 0)* | 67,3% (23.952) | 21 | 91,7% | 8,37 | Notas elevadas e homogêneas (desvio 1,01), baixa taxa média de faltas (4,4%) e mediana zero de reprovação e trancamento |
| Turmas com retenção / baixo rendimento *(Grupo 1)* | 32,7% (11.645) | 30 | 62,0% | 5,87 | Turmas maiores (+25% acima da mediana geral), forte dispersão de notas (desvio 2,83) e concentração de reprovações por falta (10,3%), por nota (7,7%) e trancamento (3,8%) |

**Achado central:** a divisão em dois grupos separa de forma nítida o conjunto majoritário de turmas com bom aproveitamento (~2/3 da base) de um bloco expressivo de turmas críticas (~1/3 da base), no qual se concentram turmas mais numerosas, maior heterogeneidade nas notas (desvio 59,8% acima da mediana geral) e praticamente toda a incidência de reprovação por falta, reprovação por nota e evasão.

- Unidades da área de saúde (como Enfermagem, Medicina Clínica, Escola Multicampi de Ciências Médicas e FACISA) concentram a grande maioria de suas turmas no grupo de maior aprovação *(ajustar proporções conforme tabela de contingência)*.
- Unidades de ciências exatas e tecnologia, como a Escola de Ciências e Tecnologia ([X]%) e o Instituto de Química ([X]%), apresentam proporção de turmas no grupo crítico bem acima da média geral da universidade (32,7%).
- O turno diferencia pouco os perfis em comparação com a unidade responsável e a natureza do componente curricular.

> Os resultados descrevem associações entre perfis de turmas e características observadas. Não indicam causas.

---

## Estrutura do Repositório

| Arquivo | Função |
|---|---|
| `dados/` | Diretório onde ficam os arquivos .csv de entrada e gerados pelos notebooks |
| `01_preprocessamento.ipynb` | Baixa os dados, limpa, agrega por turma, faz o merge com turmas e componentes, trata assimetria e escalona. Gera `turmas_preparadas.csv` e `turmas_X_scaled.csv`. |
| `02_clustering.ipynb` | Escolha de k (cotovelo, silhueta e hierárquico Ward), K-Means (k = 2), estabilidade, PCA, tabela de perfis, boxplots, cruzamento com variáveis externas e nomes dos grupos. Gera `turmas_clusterizadas.csv`. |
| `script_juntar_dados.py` | Junta os CSVs brutos de turmas e componentes (um por semestre) em `turmas_ufrn.csv` e `componentes_ufrn.csv`. |
| `requirements.txt` | Dependências do projeto. |

---

## Como Executar

Requisito: **Python 3.11 ou superior**.

### 1. Ambiente
```bash
python -m venv .venv

# Para Linux / macOS
source .venv/bin/activate
# Para Windows (PowerShell)
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### 2. Executar os notebooks

Execute os notebooks **na ordem abaixo**, a partir da pasta raiz do projeto, com o ambiente virtual ativado. Abra-os no VS Code ou no Jupyter, selecionando o kernel `.venv`.

**Passo opcional: `00_juntar_dados.ipynb`**

Só é necessário se você quiser refazer a junção dos dados brutos. Baixe no [Portal de Dados Abertos da UFRN](https://dados.ufrn.br) os CSVs de turmas e de componentes (um por semestre), coloque-os na pasta `dados/` e execute o notebook.

Isso gera `turmas_ufrn.csv` e `componentes_ufrn.csv`. Se você pular este passo, o notebook 01 baixa as tabelas prontas do Google Drive.

**Passo 1: `01_preprocessamento.ipynb`**

1. Crie a pasta `dados/` na raiz do projeto, caso ela não exista.
2. Execute todas as células, de cima para baixo.
3. O notebook baixa as bases (`matriculas_ufrn.csv`, `turmas_ufrn.csv` e `componentes_ufrn.csv`), limpa os dados, agrega por turma, mapeia as unidades para centros acadêmicos (usando o `mapa_centros.py`) e padroniza as variáveis.
4. Saídas geradas em `dados/`:
   - `turmas_preparadas.csv`: dados interpretáveis, uma linha por turma.
   - `turmas_X_scaled.csv`: matriz padronizada usada no agrupamento.

> O download da base de matrículas tem cerca de 590 MB e pode levar alguns minutos. Se o `assert` do mapeamento de centros falhar, adicione a unidade indicada no erro ao dicionário `MAPA_CENTRO` do `mapa_centros.py`.

**Passo 2: `02_clustering.ipynb`**

1. Execute todas as células, de cima para baixo.
2. O notebook escolhe o número de grupos (cotovelo, silhueta e dendrograma de Ward), treina o K-Means, avalia a estabilidade, projeta os grupos com PCA, gera a tabela de perfis e os boxplots e cruza os grupos com variáveis externas (centro, carga horária, turno e semestre).
3. Saída gerada em `dados/`:
   - `turmas_clusterizadas.csv`: cada turma com o grupo atribuído.

### 3. Reprodutibilidade

- O K-Means usa semente fixa (`SEED = 42`), então os resultados se repetem a cada execução.
- Os números do README foram obtidos com os semestres 2022.1 a 2026.1. Se você atualizar as bases, os valores podem mudar.

### 4. Problemas comuns

| Problema | Solução |
|---|---|
| `ModuleNotFoundError: mapa_centros` | Confirme que `mapa_centros.py` está na mesma pasta do notebook 01. |
| `FileNotFoundError` em `dados/...` | Crie a pasta `dados/` e execute o notebook 01 antes do 02. |
| Erro no `assert` de centros | Adicione a unidade ao dicionário `MAPA_CENTRO` (nome sem acento e em maiúsculas). |
| Falha no download com `gdown` | Verifique a conexão ou baixe os arquivos manualmente e coloque-os em `dados/`. |