#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
E-IPG - Promocao manual da rede descoberta a CPN. Etapas:
 1) log sintetico [I] (mesma geracao de eipg_cpn_descoberta.py, seed 7);
 2) Inductive Miner (pm4py) -> rede de Petri simples;
 3) PROMOCAO (manual, feita por este script): lugares recebem o colour set TA = product(ID, DIAS);
    todos os arcos recebem a inscricao x; as duas transicoes de assinatura recebem guardas da arvore de decisao
    ([DE <= 0] e [DE > 0]);
 4) a CPN resultante e executada em CPN-Py: cada um dos 16 TAs de prazo (Quadro 2) e uma marca (TAi, DE).
Uso: python3 eipg_cpn_promocao.py   (executar nesta pasta)
"""
import random, re, sys, warnings, pandas as pd, pm4py
warnings.filterwarnings("ignore")
from sklearn.tree import DecisionTreeClassifier
from cpnpy.cpn.cpn_imp import *
sys.path.insert(0, ".")
from eipg_cpn_p4_vigencia import rows          # (TA, DE, DV, origem) dos 16 TAs

random.seed(7); N = 200; base = pd.Timestamp("2024-01-01"); R = []
for i in range(N):
    delta = random.randint(-20, 25); t = base + pd.Timedelta(days=i*3)
    seq = ["Registrar justificativa", "Encaminhar a instrucao"]; par = ["Parecer tecnico", "Parecer juridico"]
    random.shuffle(par); seq += par
    while random.random() < 0.15: seq += ["Devolver para ajuste", "Encaminhar a instrucao"] + par
    seq += ["Aprovar aditivo", "Assinar fora do termo" if delta > 0 else "Assinar no termo", "Publicar extrato"]
    for a in seq:
        t += pd.Timedelta(days=random.randint(1, 5)); R.append((f"TA{i}", a, t, delta))
df = pd.DataFrame(R, columns=["case:concept:name", "concept:name", "time:timestamp", "case:delta"])
df = pm4py.format_dataframe(df, case_id="case:concept:name", activity_key="concept:name", timestamp_key="time:timestamp")
net, im, fm = pm4py.discover_petri_net_inductive(df)

c = df.groupby("case:concept:name").agg(delta=("case:delta", "first"),
        fora=("concept:name", lambda s: int("Assinar fora do termo" in set(s))))
clf = DecisionTreeClassifier(max_depth=1, random_state=0).fit(c[["delta"]], c["fora"])
thr = clf.tree_.threshold[0]                       # 0,5 -> [DE <= 0] / [DE > 0]
G = {"Assinar no termo": "x[1] <= 0", "Assinar fora do termo": "x[1] > 0"}

# --- promocao a CPN ---
nm = lambda e: re.sub(r"\W", "_", e.label or e.name)[:40] if hasattr(e, "label") else e.name
cs = ColorSetParser().parse_definitions("colset ID = string;\ncolset DIAS = int;\ncolset TAE = product(ID, DIAS);")
cpn = CPN(); pl = {}
for p in net.places: pl[p] = Place("L_" + p.name, cs["TAE"]); cpn.add_place(pl[p])
tr = {}
for t in net.transitions:
    n = "T_" + re.sub(r"\W", "_", t.label or t.name)[:30]
    tr[t] = Transition(n, guard=G.get(t.label), variables=["x"]); cpn.add_transition(tr[t])
for a in net.arcs:
    if a.source in pl: cpn.add_arc(Arc(pl[a.source], tr[a.target], "x"))
    else:              cpn.add_arc(Arc(tr[a.source], pl[a.target], "x"))

src = [p for p in net.places if p.name == "source"][0]; snk = [p for p in net.places if p.name == "sink"][0]
ctx = EvaluationContext(None); out = []
out.append(f"Rede descoberta promovida a CPN: {len(net.places)} lugares, {len(net.transitions)} transicoes, "
           f"{len(net.arcs)} arcos; colour set TA = ID x DIAS; guardas em 2 transicoes (limiar da arvore = {thr:.2f}).")

def run(x):
    m = Marking()
    for p in net.places: m.set_tokens(pl[p].name, [], [])
    m.set_tokens(pl[src].name, [x], [0]); sig = None; seq = []
    for _ in range(40):
        if m.marking[pl[snk].name].tokens if hasattr(m, "marking") else False: break
        en = [t for t in net.transitions if cpn.is_enabled(tr[t], m, ctx, binding={"x": x})]
        if not en: break
        en.sort(key=lambda t: (t.label == "Devolver para ajuste"))         # evita o laco de devolucao
        t = en[0]; cpn.fire_transition(tr[t], m, ctx, binding={"x": x}); seq.append(t.label or "tau")
        if t.label in G: sig = t.label
        if t.label == "Publicar extrato": break
    return sig, seq

out.append("\nReproducao dos 16 TAs de prazo na CPN promovida (marca = (TA, DE)):")
cont = {"Assinar no termo": 0, "Assinar fora do termo": 0}; ok = True
for ta, DE, DV, s in rows:
    sig, seq = run((f"TA{ta}", DE)); cont[sig] += 1
    esperado = "Assinar no termo" if DE <= 0 else "Assinar fora do termo"; ok &= (sig == esperado)
    out.append(f"  TA{ta:<3d} DE={DE:+4d}  -> {sig}")
out.append(f"\nTotais: no termo = {cont['Assinar no termo']}; fora do termo (DE > 0) = {cont['Assinar fora do termo']}; "
           f"coincide com a classificacao da pagina de alteracao contratual: {ok}")
open("eipg_promocao_relatorio.txt", "w", encoding="utf-8").write("\n".join(out)); print("\n".join(out))
