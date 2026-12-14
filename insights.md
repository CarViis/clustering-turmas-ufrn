# Insights para Apresentação — Clustering de Turmas de Graduação da UFRN

> **Disciplina:** IMD1151 — Ciência de Dados (2026.2)  
> **Tema:** Segmentação de Perfis de Desempenho e Retenção em Turmas de Graduação da UFRN  
> **Base:** Portal de Dados Abertos da UFRN (semestres `2022.1` a `2025.2`, exceto `2024.1`)  
> **Escopo analisado:** 35.597 turmas de graduação (a partir de 6,21 milhões de registros brutos de matrícula)

---

## 1. Resumo Executivo (Mensagem Central)

A aplicação de aprendizado não supervisionado (**K-Means**) sobre dados públicos educacionais da UFRN revelou que o desempenho acadêmico das turmas não se distribui de forma homogênea pela universidade, mas forma **perfis fortemente polarizados por área do conhecimento, carga horária e estrutura da turma**:

1. **Quase 1 em cada 3 turmas (32,7%) está no perfil crítico (`k = 2`)**, caracterizado não apenas por notas menores (mediana **5,87** vs. **8,37**), mas por **alta dispersão interna de notas** (desvio-padrão quase **3x maior**: 2,83 vs. 1,01) e **mais de 4x mais faltas** (19,2% vs. 4,4%).
2. **O maior divisor de águas é o Centro Acadêmico:** enquanto unidades de **Exatas e Tecnologia** concentram a maioria das turmas no grupo crítico (**ECT 86,4%**, **CCET 63,1%**, **IQ 63,1%**, **IMD 61,0%**), unidades da **Área da Saúde** concentram quase a totalidade no grupo de bom desempenho (**EMCM 99,9%**, **FACISA 97,8%**, **CCS 95,4%**).
3. **Disciplinas introdutórias de Computação e Exatas lideram o grupo crítico**, com *Lógica de Programação* (143 turmas), *Química Geral* (142), *Linguagem de Programação* (114) e *Cálculo I* (66) no topo.
4. **Trade-off metodológico (`k = 2` vs. `k = 4`):** o modelo atual do notebook (`k = 2`) tem a melhor separação estatística e estabilidade (**Silhueta 0,330 | ARI 0,997**), enquanto a segmentação em `k = 4` (documentada no `README.md`, **ARI 0,98**) aprofunda o diagnóstico ao mostrar que as turmas críticas se dividem em **dois mecanismos distintos**: reprovação por frequência/faltas (13,9%) vs. reprovação por nota (9,1%).

> **Ressalva obrigatória na apresentação:** todos os achados descrevem **associações estatísticas**, não relações de causa e efeito.

---

## 2. Pipeline de Engenharia de Dados (Funil de Preparação)

Um dos pontos fortes técnicos do projeto — ótimo para valorizar em uma disciplina de TI — é o rigor do pré-processamento (`01_preprocessamento.ipynb`, `script_juntar_dados.py` e `mapa_centros.py`):

| Etapa | Volume | O que foi feito e por quê |
|---|---|---|
| **1. Base bruta (`matriculas_ufrn.csv`)** | **6.214.094** linhas (~521 MB) | Registros no nível `aluno × turma × unidade` (1ª, 2ª e 3ª unidades). |
| **2. Limpeza e correção de granularidade** | **1.619.524** linhas (0 duplicatas) | Filtro de semestres válidos (`2022.1`–`2025.2`), remoção de `unidade > 3` e notas fora de `[0, 10]`, colapso para 1 linha por `aluno × turma`. |
| **3. Remoção de status sem desfecho** | **1.451.738** linhas (-167.786 / -10,36%) | Removidos `INDEFERIDO` (8,73%), `MATRICULADO` (1,31%), `CUMPRIU` (0,27%), `DISPENSADO` (0,04%) e `AGUARDANDO DEFERIMENTO` (0,02%). Preservados `TRANCADO` e `DESISTENCIA`. |
| **4. Merge + Filtros + Agregação por turma** | **35.597** turmas válidas | Merge com `turmas_ufrn.csv` e `componentes_ufrn.csv`; apenas **Graduação**; remoção de TCC, Estágio e Monografia; turmas com `>= 5` alunos e `carga_horaria > 0`. |
| **5. Mapeamento institucional (`mapa_centros.py`)** | **19** centros/unidades | Dicionário exato (texto normalizado sem acentos) para evitar falsos positivos de busca por substring (ex.: siglas `"CT"` e `"CE"` dentro de outras palavras). Validado via `assert`. |
| **6. Transformação e escala** | **9 features** escalonadas | Faltas normalizadas pela carga horária (`clip [0, 1]`), `log1p` aplicado apenas onde `skew > 1,0` (ex.: `total_alunos` caiu de **2,488** para **-0,161**; `media_taxa_faltas` de **1,087** para **0,818**) e `StandardScaler`. |

---

## 3. Escolha do Modelo e Número de Clusters (`02_clustering.ipynb`)

Foram avaliados `k` de 2 a 10 com K-Means (`n_init=10`, `SEED=42`), apoiados por método do cotovelo, índice de silhueta (amostra de 10.000) e dendrograma hierárquico de Ward (amostra de 5.000):

| k | Inércia | Silhueta Média | Leitura |
|---:|---:|---:|---|
| **2** | **226.244** | **0,330** | **Modelo atual do notebook.** Separação mais clara no dendrograma e alta estabilidade (**ARI = 0,997** em 10 sementes). |
| 3 | 194.382 | 0,331 | Silhueta praticamente empatada com `k = 2`. |
| **4** | **168.376** | **0,221** | **Modelo descrito no README.** Queda na silhueta, mas boa estabilidade (**ARI = 0,98**) e maior granularidade diagnóstica. |
| 5–10 | 151.622 → 107.340 | 0,214 – 0,234 | Ganhos marginais de inércia sem melhora clara de separação. |

* **Projeção PCA (2D):** `PC1` explica **43,6%** e `PC2` explica **15,7%** da variância (**59,3%** acumulada em 2 componentes), permitindo boa visualização da separação global dos grupos.

---

## 4. Insights dos Perfis de Turmas (`k = 2` — Execução Atual)

### 4.1 Comparativo dos Grupos (Medianas e Diferença vs. Mediana Geral)

| Métrica | Grupo 0 — Bom Desempenho (67,3% \| 23.952 turmas) | Grupo 1 — Desempenho Inferior (32,7% \| 11.645 turmas) | Destaque |
|---|---:|---:|---|
| **Total de alunos** | 21 (-12,5%) | 30 (+25,0%) | Turmas críticas tendem a ser **maiores** (+9 alunos na mediana). |
| **Média das notas** | **8,37** (+7,7%) | **5,87** (-24,4%) | Diferença de **2,5 pontos** na média mediana. |
| **Desvio-padrão das notas** | **1,01** (-42,9%) | **2,83** (+59,8%) | **Alta polarização:** notas muito mais espalhadas no Grupo 1. |
| **Taxa de aprovação** | **91,7%** (+6,7 p.p.) | **62,0%** (-23,0 p.p.) | Queda de quase **30 p.p.** entre os dois grupos. |
| **Reprovação por nota** | 0,0% (0,0 p.p.) | **7,7%** (+7,7 p.p.) | Concentrada no Grupo 1 (IQR = 20,5 p.p.). |
| **Reprovação por falta** | 0,0% (0,0 p.p.) | **10,3%** (+10,3 p.p.) | Reprovação por falta supera a reprovação por nota na mediana. |
| **Trancamento** | 0,0% (0,0 p.p.) | **3,8%** (+3,8 p.p.) | Evasão acompanha as turmas de baixo rendimento. |
| **Desistência** | 0,0% (0,0 p.p.) | **0,9%** (+0,9 p.p.) | Presente quase exclusivamente no Grupo 1. |
| **Taxa média de faltas** | **4,4%** (-4,0 p.p.) | **19,2%** (+10,8 p.p.) | Faltas são **4,4x maiores** no Grupo 1. |

### 4.2 O que mais define cada grupo (Centróides em Desvios-Padrão)
* **Grupo 0:** `taxa_aprovacao` (**+0,54**), `desvio_notas` (**-0,49**), `media_notas` (**+0,49**).
* **Grupo 1:** `taxa_aprovacao` (**-1,10**), `media_notas` (**-1,01**), `desvio_notas` (**+1,00**), seguidos de perto por `taxa_reprovacao_falta` (**+0,87**) e `taxa_reprovacao_nota` (**+0,73**).

**Insight-chave:** o Grupo 1 não é composto por turmas onde "todos tiram nota baixa", mas sim por turmas **fortemente polarizadas** (`desvio_notas` = +1,00 DP), onde parte da turma acompanha bem e outra parte acumula faltas, tranca ou reprova com notas muito baixas.

---

## 5. Insights do Cruzamento com Variáveis Externas (O "Ouro" da Análise)

> As diferenças nas variáveis do modelo existem por construção; o valor real do clustering aparece quando cruzamos os grupos com atributos **externos** que o algoritmo nunca viu.

### 5.1 Centros Acadêmicos: Duas UFRNs Diferentes

| Perfil | Centro / Unidade | Total de Turmas | % Grupo 0 (Bom) | % Grupo 1 (Crítico) |
|---|---|---:|---:|---:|
| **Mais Críticos** | **ECT** (Escola de Ciências e Tecnologia) | 1.807 | 13,6% | **86,4%** |
| | **ICe** (Instituto do Cérebro) | 142 | 21,1% | **78,9%** |
| | **CCET** (Ciências Exatas e da Terra) | 2.576 | 36,9% | **63,1%** |
| | **IQ** (Instituto de Química) | 881 | 36,9% | **63,1%** |
| | **IPP** (Instituto de Políticas Públicas) | 260 | 38,1% | **61,9%** |
| | **IMD** (Instituto Metrópole Digital) | 759 | 39,0% | **61,0%** |
| **Intermediários** | **EMUFRN** (Música) | 543 | 51,2% | 48,8% |
| | **IHEI** (Humanitas) | 115 | 51,3% | 48,7% |
| | **CT** (Centro de Tecnologia) | 3.787 | 56,9% | 43,1% |
| | **EAJ** (Escola Agrícola de Jundiaí) | 842 | 57,1% | 42,9% |
| | **CCHLA** (Humanas, Letras e Artes) | 4.495 | 61,8% | 38,2% |
| | **CB** / **CCSA** | 2.185 / 3.366 | 69,4% | 30,6% |
| | **CE** (Educação) | 1.469 | 70,7% | 29,3% |
| | **ESUFRN** / **CERES-FELCS** | 261 / 2.234 | 73,9% / 74,4% | 26,1% / 25,6% |
| **Melhor Desempenho** | **CCS** (Ciências da Saúde) | 6.857 | **95,4%** | 4,6% |
| | **FACISA** (Saúde do Trairi - Santa Cruz) | 2.007 | **97,8%** | 2,2% |
| | **EMCM** (Ciências Médicas - Caicó) | 1.011 | **99,9%** | 0,1% |

**Insights para destacar na fala:**
* **Forte contraste Saúde vs. Exatas/Tecnologia:** o **CCS** sozinho responde por **27,3%** de todas as turmas do Grupo 0, mas apenas **2,7%** do Grupo 1. Já **ECT + CCET + CT + IQ + IMD** juntos somam metade (**50,2%**) de todas as turmas críticas da UFRN!
* **Gancho direto para a plateia (disciplina do IMD):** o próprio **IMD** aparece entre os 6 centros com maior proporção de turmas críticas (**61,0%** no Grupo 1), alinhado ao padrão de **ECT (86,4%)** e **CCET (63,1%)** — centros que concentram o ciclo básico de computação, matemática e ciências exatas.

### 5.2 Carga Horária (`faixa_ch`): O "Gargalo" das Disciplinas de 46h a 90h

| Faixa de Carga Horária | % Grupo 0 (Bom) | % Grupo 1 (Crítico) | Participação no Grupo 1 |
|---|---:|---:|---:|
| até 30h | 77,8% | 22,2% | 13,4% |
| 31–45h | 87,5% | 12,5% | 3,8% |
| **46–60h** | 60,4% | **39,6%** | **70,9%** |
| **61–90h** | 54,7% | **45,3%** | **11,2%** |
| mais de 90h | **94,0%** | 6,0% | 0,7% |

* **82,1% das turmas críticas** concentram-se entre **46h e 90h** (especialmente o padrão de 60h, típico de disciplinas teóricas obrigatórias).
* Disciplinas com **mais de 90h** têm **94,0%** de presença no Grupo 0 — forte indício de componentes práticos/clínicos de longa duração (como internatos da saúde).

### 5.3 Turno: Efeito Moderado + Sinal de Alerta nos Dados Faltantes

| Turno | % Grupo 0 (Bom) | % Grupo 1 (Crítico) |
|---|---:|---:|
| **Integral/Misto** | **79,9%** | 20,1% |
| **Vespertino** | 69,5% | 30,5% |
| **Matutino** | 69,0% | 31,0% |
| **Noturno** | 59,5% | **40,5%** |
| **Não informado** | 24,1% | **75,9%** |

* **Noturno** tem cerca de **10 p.p. a mais** de turmas críticas em relação ao Matutino e Vespertino (possível relação com perfil de estudantes trabalhadores, embora o dado não prove causalidade).
* **Integral/Misto** tem o melhor desempenho (quase 80% no Grupo 0).
* **Achado de Engenharia de Dados:** turmas com turno `"Não informado"` caem **75,9%** no Grupo 1 (representando 5,3% do Grupo 1 contra apenas 0,8% do Grupo 0) — vale investigar se são turmas EAD, especiais ou falhas de cadastro de horário no SIGAA.

### 5.4 Evolução Semestral (`2022.1` a `2025.2`): Estabilidade com Melhora Recente

| Semestre | 2022.1 | 2022.2 | **2023.1** | 2023.2 | 2024.2 | 2025.1 | **2025.2** |
|---|---:|---:|---:|---:|---:|---:|---:|
| **% Grupo 0 (Bom)** | 66,4% | 66,9% | 62,5% | 67,7% | 68,7% | 67,3% | **71,6%** |
| **% Grupo 1 (Crítico)** | 33,6% | 33,1% | **37,5%** | 32,3% | 31,3% | 32,7% | **28,4%** |

* O fenômeno é **estrutural e estável** ao longo dos anos (~31%–34% de turmas críticas).
* **Pico crítico em `2023.1` (37,5%)** e **melhor patamar em `2025.2` (28,4%)** — queda de 9,1 p.p. em relação ao pico (merece ressalva se `2025.2` já estava 100% consolidado na data da coleta).

### 5.5 Disciplinas Mais Frequentes em Cada Grupo

* **Top Grupo 1 (Crítico):** *Lógica de Programação* (143), *Química Geral* (142), *Linguagem de Programação* (114), *LIBRAS* (81), *Cálculo I* (66), *Computação Numérica* (62), *Ciência e Tecnologia dos Materiais* (60), *Química Experimental* (57).
* **Top Grupo 0 (Bom):** *LIBRAS* (139), *Saúde e Cidadania / SACI II* (255 turmas somando variações de acentuação), *Internato em Pediatria I* (64), *Patologia Geral para Farmácia* (60), *Internato em Clínica Médica II* (54), *Dietoterapia I - Prática* (53).
* **Curiosidade analítica:** *LIBRAS* aparece no topo dos **dois grupos** (139 no Grupo 0 e 81 no Grupo 1), mostrando que o mesmo componente pode ter desempenhos bem distintos dependendo da oferta/turma.

---

## 6. Visão Complementar: O que `k = 4` (README) Adiciona à Discussão

Na exploração anterior registrada no `README.md` (`k = 4`, ARI = 0,98), o modelo abriu os dois grandes blocos em **quatro perfis**:

| Grupo (`k = 4`) | % Turmas | Alunos (med.) | Aprovação | Nota Média | Característica Principal |
|---|---:|---:|---:|---:|---|
| 1. Turmas pequenas sem reprovação | 34,9% | 11 | 100% | 8,8 | Notas homogêneas, quase zero faltas (forte na Saúde) |
| 2. Turmas grandes de desempenho regular | 42,1% | 35 | 83% | 7,8 | Perfil intermediário, com alguma evasão |
| 3. Muitas faltas e reprovação por frequência | 13,9% | 26 | 57% | 5,4 | ~19% de reprovação por falta; evasão acompanha faltas |
| 4. Reprovação por nota | 9,1% | 28 | 53% | 5,0 | ~28% de reprovação por nota |

**Por que citar isso na apresentação?**  
Mostra maturidade em Ciência de Dados: a equipe testou múltiplas granularidades (`k = 2`, `3` e `4`, visível inclusive no histórico Git) e entendeu o **trade-off clássico de clustering** — `k = 2` maximiza qualidade geométrica/estatística (Silhueta 0,330), enquanto `k = 4` oferece maior riqueza para ações pedagógicas diferenciadas (combater absenteísmo ≠ combater dificuldade conceitual/avaliação).

---

## 7. Checklist Crítico Antes de Apresentar (Inconsistências Encontradas nos Arquivos)

Ao vasculhar todos os arquivos do repositório, foram identificados pontos que **devem ser alinhados ou explicados** antes da entrega/apresentação:

1. **Desalinhamento `README.md` vs. `02_clustering.ipynb`:** o `README.md` apresenta os números de **`k = 4`**, mas o notebook `02_clustering.ipynb` foi commitado por último com **`K_ESCOLHIDO = 2`** (commit `6478803`). **Ação:** definir qual `k` é o oficial da apresentação e manter README, notebook e slides consistentes.
2. **Bug na célula 18 de `02_clustering.ipynb`:** o cálculo de `pct_criticas` por disciplina faz `s.isin([2, 3]).mean()` (herança do `k = 4`). Com `k = 2` (clusters `0` e `1`), **todas as disciplinas ficaram com `pct_criticas = 0.0`**, invalidando o ranking "Disciplinas com mais/menos turmas nos grupos críticos". **Ação:** corrigir para `(s == 1).mean()` se mantiver `k = 2`, ou voltar `K_ESCOLHIDO = 4`.
3. **Output desatualizado na célula 21 de `02_clustering.ipynb`:** o dicionário `NOMES` no código diz `"Turmas com bom desempenho"` / `"Turmas de desempenho ruim"`, mas o output salvo ainda exibe `"Turmas de ótimo desempenho"` / `"Turmas de desempenho inferior"`. **Ação:** re-executar o notebook de cima a baixo.
4. **Nomes de disciplinas sem normalização de acentos:** na célula 18, `SAUDE E CIDADANIA` (103) e `SAÚDE E CIDADANIA` (68) aparecem separadas (o mesmo risco existe para `QUIMICA` vs. `QUÍMICA`). Normalizar antes do `value_counts()` deixa o ranking mais limpo.
5. **Documentação do `mapa_centros.py`:** o arquivo é importado no `01_preprocessamento.ipynb`, mas não aparece listado na tabela de estrutura do `README.md`.
6. **Limitações dos dados para declarar explicitamente (banca adora rigor metodológico):**
   * Semestre **`2024.1` ausente** na base consolidada de turmas.
   * Coluna **`modalidade_educacao` indisponível** nos dados cruzados (o notebook 01 fez fallback copiando `turno`, e o notebook 02 corretamente detectou e ignorou).
   * **Redundância/colinearidade** entre variáveis do modelo (`taxa_aprovacao` soma-se com reprovações/trancamento e correlaciona fortemente com `media_notas`).
   * **Associação ≠ Causalidade.**

---

## 8. Sugestão de Roteiro de Slides (Apresentação de 10–15 min)

| Slide | Título Sugerido | Foco / Visual |
|---|---|---|
| **1** | Capa & Problema | Título, disciplina (IMD1151), perguntas de pesquisa e por que usar *clustering* (descobrir perfis não rotulados). |
| **2** | Dados & Funil de Engenharia | Diagrama do funil: **6,21M → 1,62M → 1,45M → 35.597 turmas**; destaque para correção de granularidade, `mapa_centros.py` e `log1p`. |
| **3** | Metodologia & Escolha de `k` | Gráficos de Cotovelo, Silhueta e Dendrograma Ward; explicar o trade-off `k = 2` (Silhueta 0,330; ARI 0,997) vs. `k = 4` (ARI 0,98). |
| **4** | Visualização e Perfis dos Grupos | Projeção PCA 2D (59,3% variância) + tabela/boxplots comparando Grupo 0 (67,3%) vs. Grupo 1 (32,7%). Destacar **polarização de notas (2,83 vs. 1,01)**. |
| **5** | O Achado Central: Centros Acadêmicos | Gráfico de barras empilhadas por centro: contraste **ECT (86,4%) / CCET (63,1%) / IMD (61,0%)** vs. **EMCM (99,9%) / FACISA (97,8%) / CCS (95,4%)**. |
| **6** | Carga Horária, Turno e Disciplinas | Gargalo em **46–90h (82% das críticas)**, efeito do **Noturno (40,5%)** e top disciplinas críticas (*Lógica de Programação*, *Química Geral*, *Cálculo I*). |
| **7** | Evolução Temporal (`2022.1`–`2025.2`) | Linha temporal mostrando estabilidade (~32%), pico em `2023.1` (37,5%) e queda em `2025.2` (28,4%). |
| **8** | Aprofundamento (`k = 4`) & Implicações Práticas | Como abrir o grupo crítico em "Faltas" vs. "Notas" ajuda gestores/coordenações a direcionar monitoria, acompanhamento de frequência ou revisão didática. |
| **9** | Limitações, Ética e Trabalhos Futuros | Ausência de `2024.1`, falta de `modalidade`, correlação ≠ causalidade, sugestão futura (DBSCAN/GMM, análise por período do curso, inclusão de perfil socioeconômico/docente). |

---

## 9. Possíveis Perguntas do Professor / Banca (e Como Responder)

1. **"Por que vocês escolheram K-Means e não DBSCAN ou GMM?"**  
   *Resposta:* Pela escalabilidade em 35.597 turmas, facilidade de interpretação dos centróides para gestores acadêmicos e alta estabilidade comprovada via ARI (0,997 em `k=2`; 0,98 em `k=4`). Além disso, validamos a estrutura de agrupamento com Hierárquico (Ward).
2. **"Uma silhueta de 0,33 não é baixa?"**  
   *Resposta:* Em dados educacionais reais e contínuos (sem fronteiras rígidas artificiais), silhuetas entre 0,25 e 0,40 são esperadas. O importante é que a partição é extremamente estável (ARI = 0,997) e gera perfis fortemente diferenciados quando cruzados com variáveis externas não usadas no treino (como Centro Acadêmico e Carga Horária).
3. **"Por que há tanta diferença entre Saúde e Exatas/Tecnologia?"**  
   *Resposta:* Nosso modelo mede associações, não causas. Hipóteses plausíveis para investigação futura incluem estrutura curricular (turmas pequenas práticas/internatos na Saúde vs. turmas grandes teóricas de ciclo básico em ECT/CCET/IMD), critérios avaliativos e perfil de ingresso/retenção inicial.
4. **"Por que aplicar `log1p` só em algumas variáveis?"**  
   *Resposta:* Porque taxas de reprovação, trancamento, desistência e tamanho da turma têm forte assimetria positiva (`skew > 1`), o que distorce a distância euclidiana usada pelo K-Means. Variáveis já próximas da simetria ou com assimetria negativa (`media_notas`, `taxa_aprovacao`) foram preservadas sem log antes do `StandardScaler`.
