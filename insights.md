# Relatório de Insights — Segmentação de Perfis de Desempenho e Retenção em Turmas de Graduação da UFRN

**Disciplina:** IMD1151 — Ciência de Dados (2026.2)  
**Fonte dos dados:** Portal de Dados Abertos da UFRN (`2022.1` a `2025.2`, exceto `2024.1`)  
**Escopo analítico:** 35.597 turmas de graduação distribuídas em 19 centros e unidades acadêmicas  
**Abordagem:** Aprendizado de máquina não supervisionado (*K-Means*) conduzido sob o fluxo CRISP-DM

---

## 1. Síntese Executiva

A aplicação de técnicas de agrupamento (*clustering*) sobre os registros públicos de matrículas, turmas e componentes curriculares da UFRN permitiu identificar padrões estruturais de desempenho acadêmico e retenção que não se encontram explicitamente rotulados na base original. Os principais achados são:

1. **Estrutura bimodal de desempenho (`k = 2`):** Aproximadamente um terço das turmas analisadas (**32,7%**; 11.645 turmas) compõe um perfil de desempenho inferior, caracterizado por menor taxa de aprovação mediana (**62,0%** vs. **91,7%**), notas médias mais baixas (**5,87** vs. **8,37**), maior incidência de faltas (**19,2%** vs. **4,4%**) e forte dispersão interna das notas.
2. **Polarização interna nas turmas críticas:** O desvio-padrão mediano das notas no grupo de desempenho inferior é quase três vezes maior que no grupo de bom desempenho (**2,83** vs. **1,01**), indicando que essas turmas não apresentam rendimento uniformemente baixo, mas elevada heterogeneidade entre discentes que acompanham o componente e discentes que reprovam ou abandonam.
3. **Forte associação com o centro acadêmico:** A unidade acadêmica é o principal fator externo associado à distribuição dos perfis. Centros das áreas de Exatas e Tecnologia concentram a maior proporção de turmas no grupo crítico — com destaque para **ECT (86,4%)**, **ICe (78,9%)**, **CCET (63,1%)**, **IQ (63,1%)**, **IPP (61,9%)** e **IMD (61,0%)** —, enquanto unidades da área da Saúde apresentam predominância quase absoluta no grupo de bom desempenho — **EMCM (99,9%)**, **FACISA (97,8%)** e **CCS (95,4%)**.
4. **Concentração por carga horária, turno e componentes introdutórios:** **82,1%** das turmas críticas pertencem às faixas de **46h a 90h**, o turno **noturno** registra a maior proporção crítica entre os turnos informados (**40,5%**) e disciplinas introdutórias de computação, química e matemática figuram entre as mais recorrentes no grupo crítico.
5. **Granularidade complementar (`k = 4`):** Uma partição exploratória em quatro grupos complementa a leitura ao decompor o bloco crítico em dois mecanismos distintos — reprovação associada à frequência/faltas (**13,9%**) e reprovação por nota (**9,1%**).

> **Nota metodológica:** Todos os resultados descritos neste documento representam **associações estatísticas** entre perfis de turmas e variáveis observadas, não permitindo inferência causal.

---

## 2. Preparação e Engenharia dos Dados

A construção da base analítica (`00_juntar_dados.ipynb`, `01_preprocessamento.ipynb` e `mapa_centros.py`) seguiu etapas sucessivas de limpeza, ajuste de granularidade, integração e padronização:

| Etapa do Pipeline | Volume Resultante | Procedimento Adotado |
|---|---|---|
| **1. Base bruta de matrículas** | **6.214.094** registros (~521 MB) | Dados originais no nível `discente × turma × unidade` (avaliações parciais). |
| **2. Limpeza e ajuste de granularidade** | **1.619.524** registros (0 duplicatas) | Seleção dos semestres `2022.1`–`2025.2`, remoção de `unidade > 3` e notas fora do intervalo `[0, 10]`, com consolidação para 1 registro por `discente × turma`. |
| **3. Filtragem de desfechos finais** | **1.451.738** registros (-10,36%) | Exclusão de situações sem resultado acadêmico final (`INDEFERIDO`, `MATRICULADO`, `CUMPRIU`, `DISPENSADO` e `AGUARDANDO DEFERIMENTO`), preservando `TRANCADO` e `DESISTENCIA`. |
| **4. Integração e agregação por turma** | **35.597** turmas válidas | Junção com metadados de turmas e componentes; restrição à **Graduação**; exclusão de TCC, estágio e monografia; filtro de `total_alunos >= 5`, `carga_horaria > 0` e indicadores válidos. |
| **5. Padronização institucional** | **19** centros/unidades | Mapeamento exato de `unidade_responsavel` para centros acadêmicos via dicionário normalizado (`mapa_centros.py`), eliminando ambiguidades de correspondência parcial de siglas. |
| **6. Transformação e escalonamento** | **9** variáveis numéricas | Normalização das faltas pela carga horária (`clip [0, 1]`), aplicação de `log1p` apenas às variáveis com assimetria positiva superior a 1,0 (ex.: `total_alunos` passou de assimetria **2,488** para **-0,161**; `media_taxa_faltas` de **1,087** para **0,818**) e padronização via `StandardScaler`. |

---

## 3. Seleção do Modelo e Avaliação do Agrupamento

O algoritmo **K-Means** (`n_init=10`, `random_state=42`) foi avaliado para valores de `k` entre 2 e 10 utilizando o método do cotovelo (inércia), o coeficiente de silhueta médio (amostra de 10.000 turmas) e um dendrograma hierárquico pelo método de Ward (amostra de 5.000 turmas).

| Número de Clusters (`k`) | Inércia | Silhueta Média | Avaliação |
|---:|---:|---:|---|
| **2** | **226.244** | **0,330** | **Configuração adotada no notebook.** Separação mais nítida no dendrograma e altíssima estabilidade (**ARI médio = 0,997** em 10 sementes). |
| 3 | 194.382 | 0,331 | Silhueta equivalente a `k = 2`, com redução adicional de inércia. |
| **4** | **168.376** | **0,221** | **Configuração exploratória alternativa.** Menor silhueta, porém estável (**ARI médio = 0,98**) e com maior detalhamento diagnóstico. |
| 5 a 10 | 151.622 → 107.340 | 0,214 – 0,234 | Reduções marginais de inércia sem ganho relevante de separação. |

Na visualização bidimensional via **Análise de Componentes Principais (PCA)**, os dois primeiros componentes explicam **59,3%** da variância total das variáveis padronizadas (`PC1` = **43,6%**; `PC2` = **15,7%**), evidenciando separação consistente entre os agrupamentos.

---

## 4. Caracterização dos Perfis Identificados (`k = 2`)

### 4.1 Medianas e Desvio em Relação à Mediana Geral

| Variável | Grupo 0 — Bom Desempenho (67,3% \| 23.952 turmas) | Grupo 1 — Desempenho Inferior (32,7% \| 11.645 turmas) | Interpretação |
|---|---:|---:|---|
| **Total de alunos** | 21 (-12,5%) | 30 (+25,0%) | Turmas do perfil crítico tendem a ser maiores (+9 discentes na mediana). |
| **Média das notas** | **8,37** (+7,7%) | **5,87** (-24,4%) | Diferença mediana de 2,50 pontos entre os perfis. |
| **Desvio-padrão das notas** | **1,01** (-42,9%) | **2,83** (+59,8%) | Elevada dispersão interna no Grupo 1, caracterizando polarização de notas. |
| **Taxa de aprovação** | **91,7%** (+6,7 p.p.) | **62,0%** (-23,0 p.p.) | Diferença de 29,7 pontos percentuais na aprovação mediana. |
| **Reprovação por nota** | 0,0% (0,0 p.p.) | **7,7%** (+7,7 p.p.) | Concentrada no Grupo 1 (intervalo interquartil de 20,5 p.p.). |
| **Reprovação por falta** | 0,0% (0,0 p.p.) | **10,3%** (+10,3 p.p.) | Supera a reprovação por nota na mediana do Grupo 1. |
| **Taxa de trancamento** | 0,0% (0,0 p.p.) | **3,8%** (+3,8 p.p.) | Retenção por trancamento acompanha as turmas de menor rendimento. |
| **Taxa de desistência** | 0,0% (0,0 p.p.) | **0,9%** (+0,9 p.p.) | Incidência concentrada no Grupo 1. |
| **Taxa média de faltas** | **4,4%** (-4,0 p.p.) | **19,2%** (+10,8 p.p.) | Frequência de faltas 4,4 vezes superior no Grupo 1. |

### 4.2 Variáveis Mais Determinantes (Centróides em Desvios-Padrão)

* **Grupo 0:** `taxa_aprovacao` (**+0,54**), `desvio_notas` (**-0,49**) e `media_notas` (**+0,49**).
* **Grupo 1:** `taxa_aprovacao` (**-1,10**), `media_notas` (**-1,01**) e `desvio_notas` (**+1,00**), seguidos por `taxa_reprovacao_falta` (**+0,87**), `taxa_reprovacao_nota` (**+0,73**) e `media_taxa_faltas` (**+0,70**).

---

## 5. Cruzamento com Variáveis Externas

As variáveis externas não participaram do treinamento do modelo. Seu cruzamento com os clusters revela como os perfis se distribuem na estrutura institucional da universidade.

### 5.1 Centros e Unidades Acadêmicas

| Faixa de Incidência Crítica | Centro / Unidade | Total de Turmas | % Grupo 0 (Bom) | % Grupo 1 (Crítico) |
|---|---|---:|---:|---:|
| **Alta concentração crítica (> 60%)** | **ECT** (Escola de Ciências e Tecnologia) | 1.807 | 13,6% | **86,4%** |
| | **ICe** (Instituto do Cérebro) | 142 | 21,1% | **78,9%** |
| | **CCET** (Centro de Ciências Exatas e da Terra) | 2.576 | 36,9% | **63,1%** |
| | **IQ** (Instituto de Química) | 881 | 36,9% | **63,1%** |
| | **IPP** (Instituto de Políticas Públicas) | 260 | 38,1% | **61,9%** |
| | **IMD** (Instituto Metrópole Digital) | 759 | 39,0% | **61,0%** |
| **Perfil intermediário (25% – 50%)** | **EMUFRN** (Escola de Música) | 543 | 51,2% | 48,8% |
| | **IHEI** (Instituto Humanitas) | 115 | 51,3% | 48,7% |
| | **CT** (Centro de Tecnologia) | 3.787 | 56,9% | 43,1% |
| | **EAJ** (Escola Agrícola de Jundiaí) | 842 | 57,1% | 42,9% |
| | **CCHLA** (Ciências Humanas, Letras e Artes) | 4.495 | 61,8% | 38,2% |
| | **CB** (Centro de Biociências) | 2.185 | 69,4% | 30,6% |
| | **CCSA** (Ciências Sociais Aplicadas) | 3.366 | 69,4% | 30,6% |
| | **CE** (Centro de Educação) | 1.469 | 70,7% | 29,3% |
| | **ESUFRN** (Escola de Saúde) | 261 | 73,9% | 26,1% |
| | **CERES / FELCS** | 2.234 | 74,4% | 25,6% |
| **Alta concentração positiva (< 5% críticas)** | **CCS** (Centro de Ciências da Saúde) | 6.857 | **95,4%** | 4,6% |
| | **FACISA** (Santa Cruz) | 2.007 | **97,8%** | 2,2% |
| | **EMCM** (Caicó) | 1.011 | **99,9%** | 0,1% |

**Principais observações:**
* **Polarização por área do conhecimento:** O **CCS** responde isoladamente por **27,3%** de todas as turmas do Grupo 0 e por apenas **2,7%** do Grupo 1. Em contraste, **ECT, CCET, CT, IQ e IMD** reúnem **50,2%** de todas as turmas do Grupo 1.
* **Unidades de menor volume:** Centros como **ICe** (142 turmas) e **IHEI** (115 turmas) possuem bases amostrais reduzidas, o que demanda cautela na comparação percentual direta com centros de grande porte.

### 5.2 Carga Horária

| Faixa de Carga Horária | % Grupo 0 (Bom) | % Grupo 1 (Crítico) | Participação no Grupo 1 |
|---|---:|---:|---:|
| Até 30h | 77,8% | 22,2% | 13,4% |
| 31–45h | 87,5% | 12,5% | 3,8% |
| **46–60h** | 60,4% | **39,6%** | **70,9%** |
| **61–90h** | 54,7% | **45,3%** | **11,2%** |
| Mais de 90h | **94,0%** | 6,0% | 0,7% |

* **Concentração no núcleo teórico padrão:** **82,1%** das turmas críticas situam-se entre **46h e 90h**, faixa que concentra grande parte das disciplinas obrigatórias teóricas (especialmente componentes de 60h).
* **Componentes extensos:** Turmas com carga horária superior a **90h** apresentam **94,0%** de alocação no Grupo 0, perfil compatível com internatos e atividades práticas intensivas da área da saúde.

### 5.3 Turno

| Turno | % Grupo 0 (Bom) | % Grupo 1 (Crítico) | Participação no Grupo 1 |
|---|---:|---:|---:|
| Integral / Misto | **79,9%** | 20,1% | 8,1% |
| Vespertino | 69,5% | 30,5% | 26,3% |
| Matutino | 69,0% | 31,0% | 30,9% |
| **Noturno** | 59,5% | **40,5%** | 29,5% |
| **Não informado** | 24,1% | **75,9%** | 5,3% |

* Entre os turnos regulares, o **Noturno** exibe a maior proporção de turmas críticas (**40,5%**), aproximadamente 10 pontos percentuais acima de **Matutino (31,0%)** e **Vespertino (30,5%)**, enquanto turmas de turno **Integral/Misto** concentram o melhor desempenho (**79,9%** no Grupo 0).
* Turmas com horário **Não informado** apresentam forte presença no Grupo 1 (**75,9%**), sugerindo a existência de ofertas com dinâmica diferenciada (como turmas especiais ou sem grade padrão no SIGAA) que merecem investigação específica.

### 5.4 Evolução Semestral (`2022.1` a `2025.2`)

| Semestre Letivo | 2022.1 | 2022.2 | 2023.1 | 2023.2 | 2024.2 | 2025.1 | 2025.2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **% Grupo 0 (Bom)** | 66,4% | 66,9% | 62,5% | 67,7% | 68,7% | 67,3% | **71,6%** |
| **% Grupo 1 (Crítico)** | 33,6% | 33,1% | **37,5%** | 32,3% | 31,3% | 32,7% | **28,4%** |

* A distribuição dos perfis mantém-se estruturalmente estável ao longo do período analisado, oscilando majoritariamente entre **31,3%** e **33,6%** de turmas críticas.
* Observa-se um pico de turmas críticas em **2023.1 (37,5%)** e o menor índice da série em **2025.2 (28,4%)**, redução de 9,1 pontos percentuais em relação ao pico.

### 5.5 Componentes Curriculares Mais Recorrentes por Grupo

* **Mais frequentes no Grupo 1 (Desempenho Inferior):** *Lógica de Programação* (143 turmas), *Química Geral* (142), *Linguagem de Programação* (114), *Língua Brasileira de Sinais - LIBRAS* (81), *Cálculo I* (66), *Computação Numérica* (62), *Ciência e Tecnologia dos Materiais* (60) e *Química Experimental* (57). Predominam componentes introdutórios de computação, matemática e ciências exatas.
* **Mais frequentes no Grupo 0 (Bom Desempenho):** *Língua Brasileira de Sinais - LIBRAS* (139 turmas), *Saúde e Cidadania / SACI II* (255 turmas considerando variações de nomenclatura e acentuação), *Internato em Pediatria I* (64), *Patologia Geral para Farmácia* (60), *Internato em Clínica Médica II* (54) e *Dietoterapia I - Prática* (53).
* **Heterogeneidade intracomponente:** A presença de *LIBRAS* entre os componentes mais frequentes de ambos os grupos (139 no Grupo 0 e 81 no Grupo 1) demonstra que o desempenho não é determinado exclusivamente pela ementa da disciplina, variando significativamente entre turmas.

---

## 6. Análise de Granularidade Alternativa (`k = 4`)

Em paralelo à configuração de maior separação estatística (`k = 2`), a segmentação exploratória em **quatro grupos** (com **ARI médio = 0,98**) evidencia uma subdivisão relevante dos dois grandes blocos:

| Grupo (`k = 4`) | % Turmas | Alunos (med.) | Aprovação (med.) | Média das Notas | Característica Predominante |
|---|---:|---:|---:|---:|---|
| **1. Turmas pequenas sem reprovação** | 34,9% | 11 | 100% | 8,8 | Notas homogêneas e incidência mínima de faltas; forte presença na área da Saúde. |
| **2. Turmas grandes de desempenho regular** | 42,1% | 35 | 83% | 7,8 | Perfil intermediário de rendimento, com retenção moderada. |
| **3. Muitas faltas e reprovação por frequência** | 13,9% | 26 | 57% | 5,4 | Reprovação por falta próxima a 19%, acompanhada por trancamentos e desistências. |
| **4. Reprovação por nota** | 9,1% | 28 | 53% | 5,0 | Reprovação por nota próxima a 28%, com menor peso relativo de faltas. |

Essa leitura evidencia o compromisso clássico em problemas de agrupamento: enquanto **`k = 2`** maximiza coesão e separação geométrica (Silhueta **0,330**), **`k = 4`** diferencia dois fenômenos pedagógicos distintos — absenteísmo/evasão versus dificuldade de aproveitamento avaliativo — que demandam estratégias institucionais diferentes.

---

## 7. Limitações Metodológicas e Direções Futuras

### Limitações Identificadas
* **Cobertura temporal incompleta:** O semestre **`2024.1`** não consta na base consolidada de turmas disponível nos dados abertos, totalizando 7 semestres analisados no intervalo `2022.1`–`2025.2`.
* **Indisponibilidade da modalidade de ensino:** A coluna `modalidade_educacao` não esteve presente na integração final dos metadados, impedindo a comparação direta entre turmas presenciais e a distância.
* **Colinearidade entre atributos do modelo:** Indicadores como `taxa_aprovacao`, `media_notas` e as taxas de reprovação possuem interdependência matemática natural, o que influencia a geometria das distâncias euclidianas no K-Means.
* **Variações textuais nos metadados:** Pequenas inconsistências de grafia e acentuação nos nomes dos componentes curriculares (por exemplo, `SAUDE E CIDADANIA` e `SAÚDE E CIDADANIA`) fragmentam contagens nominais quando não normalizadas previamente.
* **Escopo não causal:** O agrupamento descreve padrões observados nos dados históricos, sem isolar fatores causais como perfil socioeconômico de ingresso, pré-requisitos curriculares, metodologia docente ou critérios de avaliação.

### Trabalhos Futuros
1. **Modelos probabilísticos e baseados em densidade:** Comparar os resultados do K-Means com *Gaussian Mixture Models (GMM)* e *HDBSCAN* para avaliar agrupamentos de formatos não esféricos e atribuições probabilísticas.
2. **Análise por período do curso e pré-requisitos:** Integrar a posição do componente na grade curricular para verificar em que medida o grupo crítico se concentra no ciclo básico (1º e 2º semestres).
3. **Acompanhamento longitudinal de intervenções:** Monitorar semestralmente a migração de turmas entre clusters em disciplinas críticas recorrentes após ações de monitoria, nivelamento ou revisão pedagógica.
