#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
E-IPG - Rota de descoberta: log -> rede de Petri (Inductive Miner, pm4py) -> promocao a CPN
(guarda por mineracao de decisao sobre o atributo de caso delta). LOG SINTETICO [I]:
gerado com a regra "assinatura fora do termo se delta > 0" INJETADA; o teste mostra o mecanismo,
nao constitui achado empirico. Uso: python3 eipg_cpn_descoberta.py
"""
import random, warnings, pandas as pd, pm4py
warnings.filterwarnings("ignore")
from sklearn.tree import DecisionTreeClassifier, export_text

random.seed(7)
N = 200
base = pd.Timestamp("2024-01-01")
rows = []
for i in range(N):
    delta = random.randint(-20, 25)
    t = base + pd.Timedelta(days=i * 3)
    seq = ["Registrar justificativa", "Encaminhar a instrucao"]
    par = ["Parecer tecnico", "Parecer juridico"]
    random.shuffle(par)
    seq += par
    while random.random() < 0.15:                       # laco: devolver para ajuste
        seq += ["Devolver para ajuste", "Encaminhar a instrucao"] + par
    seq += ["Aprovar aditivo",
            "Assinar fora do termo" if delta > 0 else "Assinar no termo", "Publicar extrato"]
    for a in seq:
        t += pd.Timedelta(days=random.randint(1, 5))
        rows.append((f"TA{i}", a, t, delta))
df = pd.DataFrame(rows, columns=["case:concept:name", "concept:name", "time:timestamp", "case:delta"])
df = pm4py.format_dataframe(df, case_id="case:concept:name", activity_key="concept:name",
                            timestamp_key="time:timestamp")
out = [f"Log sintetico [I]: {N} casos, {len(df)} eventos, {df['concept:name'].nunique()} atividades"]
net, im, fm = pm4py.discover_petri_net_inductive(df)
out.append(f"Inductive Miner: {len(net.places)} lugares, {len(net.transitions)} transicoes "
           f"({sum(1 for t in net.transitions if t.label is None)} silenciosas), {len(net.arcs)} arcos")
fit = pm4py.fitness_token_based_replay(df, net, im, fm)
out.append(f"Aderencia (fitness) por reproducao de marcas do modelo descoberto no proprio log: {fit['log_fitness']:.3f}")
dp = [p for p in net.places if len(p.out_arcs) > 1 and
      {a.target.label for a in p.out_arcs} == {"Assinar fora do termo", "Assinar no termo"}]
out.append(f"Pontos de decisao 'assinar no termo' x 'fora do termo': {len(dp)}")
c = df.groupby("case:concept:name").agg(
    delta=("case:delta", "first"),
    fora=("concept:name", lambda s: int("Assinar fora do termo" in set(s))))
clf = DecisionTreeClassifier(max_depth=1, random_state=0).fit(c[["delta"]], c["fora"])
thr = clf.tree_.threshold[0]
out.append(f"Guarda por arvore de decisao (profundidade 1): delta <= {thr:.2f} -> no termo; "
           f"> {thr:.2f} -> fora do termo | acuracia = {clf.score(c[['delta']], c['fora']):.3f} (n={len(c)})")
out.append("Como delta e inteiro, o limiar 0,50 equivale a guarda [delta <= 0] / [delta > 0] da CPN P4.")
out.append("\nLimites: (1) regra injetada na simulacao; (2) cpnpy.discovery.traditional.apply nao descobriu guardas "
           "neste teste (guardas = None) e falhou com enable_timing_discovery=True (IndentationError ao compor o codigo);"
           " (3) exportacao direta para CPN Tools nao testada.")
open("eipg_descoberta_relatorio.txt", "w", encoding="utf-8").write("\n".join(out))
print("\n".join(out))
