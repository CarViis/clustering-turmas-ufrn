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

# Linux / macOS
source .venv/bin/activate
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

pip install -r requirements.txt