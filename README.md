# Segmentação de Perfis de Desempenho e Retenção em Turmas de Graduação da UFRN

Projeto da 3ª Unidade da disciplina **IMD1151 — Ciência de Dados (2026.2)**, com foco em aprendizado de máquina não supervisionado (**Clustering**) aplicado a dados educacionais públicos.

## Sobre o Projeto

Este projeto tem como objetivo identificar perfis distintos de desempenho acadêmico e retenção entre turmas de graduação da Universidade Federal do Rio Grande do Norte (UFRN), indo além de estatísticas descritivas gerais para revelar agrupamentos que não aparecem explicitamente rotulados na base.

### Perguntas de Pesquisa
1. Quais perfis de desempenho e retenção (aprovação, notas, faltas e trancamento) emergem naturalmente entre as turmas de graduação da UFRN?
2. Como esses perfis se distribuem entre diferentes centros acadêmicos, turnos e modalidades de ensino?
3. Existem grupos de turmas com alta polarização de notas ou alta evasão concentrados em características específicas?

---

## Base de Dados

Os dados são públicos e anonimizados, obtidos diretamente no [Portal de Dados Abertos da UFRN](https://dados.ufrn.br/).

### Conjuntos de Dados Utilizados
* **Matrículas em Componentes:** registros individuais anonimizados com nota final, número de faltas e situação (`APROVADO`, `REPROVADO`, `REPROVADO POR FALTAS`, `TRANCADO`, etc.).
* **Turmas:** metadados das turmas (`id_turma`, `id_componente_curricular`, ano/período, capacidade, modalidade e horário).
* **Componentes Curriculares:** informações das disciplinas (nome, carga horária e unidade/centro responsável).

### Como Obter os Dados
1. Acesse [dados.ufrn.br](https://dados.ufrn.br/) e baixe os arquivos CSV referentes aos semestres selecionados em:
   * *Ensino > Matrículas em Componentes*
   * *Ensino > Turmas*
   * *Ensino > Componentes Curriculares*
2. Salve os arquivos brutos na pasta `dados/` (não versionada no Git devido ao tamanho dos arquivos).
3. Execute o ´script_juntar_dados.py´.

### Como obter os dados sem download
1. Instale as dependências
```
python3 -m venv .venv
source .venv/bin/activate
pip install ipykernel pandas numpy matplotlib seaborn gdown
```
2. Siga os scripts do notebook.

---

## Variáveis do Estudo

A unidade de análise é a **turma de graduação** (após filtragem de atividades atípicas como TCCs, estágios e turmas com baixo número de matriculados).

### Variáveis Candidatas ao Agrupamento (Modelo)
* Taxa de aprovação
* Taxa de reprovação por falta / desistência / trancamento
* Média (ou mediana) das notas finais
* Desvio-padrão das notas finais
* Média de faltas por turma
* Total de discentes matriculados

### Variáveis Externas (Interpretação e Cruzamento)
* Centro Acadêmico / Unidade responsável
* Turno (Matutino, Vespertino, Noturno — extraído do horário)
* Carga horária da disciplina
* Modalidade (Presencial vs. EAD)

---

## Metodologia

1. **Preparação e EDA Orientada ao Clustering:** análise de distribuições, assimetria, outliers, correlação entre variáveis, transformações (ex.: logarítmica) e escalonamento.
2. **Modelagem:** aplicação de algoritmos de agrupamento (ex.: K-Means, Agrupamento Hierárquico ou DBSCAN) com justificativa do método e escolha do número de grupos (método do cotovelo, índice de silhueta e conhecimento de domínio).
3. **Interpretação dos Grupos:** construção de tabela de perfis (medianas, intervalos interquartis e comparação com o valor geral), nomeação interpretável dos clusters e cruzamento com as variáveis externas.
4. **Comunicação:** relatório técnico, apresentação oral e (opcionalmente) dashboard interativo em Streamlit.
