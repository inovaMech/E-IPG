# E-IPG: dados e códigos

Material de reprodução do artigo *Governança inteligente de projetos estendida (E-IPG): rastreabilidade com MBSE e verificação por redes de Petri coloridas em obras públicas no estado da Bahia*.

Indicações usadas nos dados e relatórios: **[C]** informação documentada; **[R]** valor recalculado; **[H]** hipótese demonstrativa; **[I]** dado ilustrativo, sem correspondência com o contrato.

## Estrutura

| Pasta | Conteúdo | No artigo |
|---|---|---|
| `rastreabilidade/` | Modelo de rastreabilidade (grafo tipado), as 56 relações da instância (`eipg_relacoes.csv`), consultas e módulo de rastreabilidade em CPN | Figura 3; Quadros 4 e 5 |
| `modulo_execucao/` | CPM em CPN temporizada (cálculos progressivo e regressivo, folga total, equipes por função), verificação independente e programação ótima de referência | Figura 4; Quadro 6 |
| `alteracao_contratual_e_descoberta/` | Módulo de alteração contratual (16 TAs de prazo), log sintético, descoberta (Inductive Miner) e promoção a CPN | Figuras 5 e 6; Quadro 2 |
| `figuras/` | Scripts das Figuras 1 a 6; `cpnstd.py` define o padrão comum das CPNs (esquema de cor abaixo e à direita do lugar, arcos fora dos cantos das transições, transições de substituição com borda dupla e etiqueta do submódulo, como no CPN Tools, declarações na figura) | Figuras 1 a 6 (marcações iniciais nas Figuras 3 a 6) |

## Requisitos

Python 3.13; `cpnpy` 0.2.1 (CPN-Py); `networkx` 3.x; `pm4py` 2.7; `scikit-learn` 1.9; `ortools` 9.15; `graphviz` (pacote Python e Graphviz instalado); `matplotlib`; `pandas`.

## Execução

Rode cada script a partir da própria pasta. Os relatórios `.txt` e as tabelas `.csv` são regenerados; os resultados coincidem com os publicados, exceto os tempos de execução.

```
cd modulo_execucao && python3 eipg_cpm_relatorio.py     # CPM, espaço de estados, cenários e equipes (~1 min)
cd rastreabilidade && python3 eipg_modelo_rastreabilidade.py && python3 eipg_cpn_rastreabilidade.py
cd alteracao_contratual_e_descoberta && python3 eipg_cpn_p4_vigencia.py && python3 eipg_cpn_descoberta.py && python3 eipg_cpn_promocao.py
cd figuras && python3 fig4_execucao.py                  # idem para as demais figuras
```

## Módulo de rastreabilidade: notas de método

- `eipg_cpn_rastreabilidade.py`: a marcação inicial é a amostra da Figura 3, `ELEM_AMOSTRA` (11 elementos) em `Elementos` e `REL_AMOSTRA` (8 relações válidas, uma por tipo, e 3 inválidas de teste) em `Candidatas`, todas de uma vez. `Registrar` e `Rejeitar` leem, sem consumir, os elementos de origem e de destino (um arco por sentido). As guardas são `regra(e, r, f)` e `viola(e, r, f)`: as duas exigem `liga(e, r, f)` (e e f são a origem e o destino de r) e diferem só na terna de tipos, dentro ou fora de `REGRAS`. As 56 relações da instância completa são verificadas pela mesma regra, fora da CPN.

## Módulo de execução: notas de método

- Marcação inicial do cenário de referência (Figura 4): cinco marcas em `FRENTES`, uma por obra, a equipe de referência em `EQUIPES` e `1`(0, 0)` em `CONS`, cuja marca (n, m) conta as frentes concluídas e guarda o maior término. Os cenários C0 a C12 estão em `eipg_cpm_relatorio.py`; C10 a C12 aplicam ao C5 as mitigações hipotéticas [H] e comparam a aplicação nas cinco frentes com a aplicação só na frente crítica.

- `eipg_cpm_cpn.py`: a rede (7 lugares, 4 transições) é definida com as classes do CPN-Py. A subclasse `TimedCPN` ajusta a semântica temporizada: (1) o consumo retira apenas marcas prontas (timestamp ≤ relógio), ao passo que a biblioteca retira a de maior timestamp, o que poderia consumir um integrante de equipe ainda ocupado; (2) o relógio avança até a próxima habilitação, e não um único passo; (3) cada variável é ligada às marcas do seu próprio lugar. O espaço de estados usa o analisador do CPN-Py (Berti e van der Aalst, 2025), com marcas prontas tratadas como equivalentes.
- `eipg_cpm_verificacao.py`: verificação independente, sem CPN-Py. Calcula o CPM por grafo (ES, EF, LS, LF e folga total dos 25 pacotes) e enumera todas as ordens de atendimento com equipes limitadas, sob a mesma regra de tempo da CPN.
- `eipg_cpm_otimo.py`: referência fora da CPN. Calcula o término mínimo quando se admite espera deliberada (programação com restrição de recursos, OR-Tools CP-SAT).
- Durações por pacote: [I]. Composições, capacidades de equipe, atrasos e adiantamentos: [H]. Os resultados demonstram o método e não se referem a equipes do contrato.
