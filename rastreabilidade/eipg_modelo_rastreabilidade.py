#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
E-IPG - Modelo de rastreabilidade como grafo dirigido tipado (MBSE minimo).

Gera:
  - eipg_relacoes.csv      : lista de relacoes (visao tabular do modelo; detalha o Quadro 5)
  - eipg_metamodelo.png    : Figura do metamodelo (tipos de elementos e de relacoes)
  - eipg_instancia.png     : grafo instanciado (Contrato 102/2021)
  - eipg_consultas.txt     : resultados das consultas de rastreabilidade

Todos os dados vem do proprio artigo. Indicacoes: C = informacao documentada (inclui as
decisoes registradas nos TAs), R = valor recalculado, H = hipotese demonstrativa.

Uso: python3 eipg_modelo_rastreabilidade.py
"""
import csv
from collections import Counter, defaultdict
import networkx as nx
import graphviz

# ----------------------------------------------------------------------------
# 1. Metamodelo: tipos de elementos e regras de tipagem das relacoes
# ----------------------------------------------------------------------------
TIPOS = {
    "NEC": "Necessidade", "REQ": "Requisito", "VER": "Critério de verificação",
    "ETI": "Entrega / pacote EAP", "ATV": "Atividade", "BIM": "Elemento BIM",
    "EV": "Evento", "EVD": "Evidência documental", "DEC": "Decisão",
}
# relacao: (tipo_origem, tipo_destino)
REGRAS = {
    "DERIVA":          ("NEC", "REQ"),
    "VERIFICA":        ("VER", "REQ"),
    "ATENDE":          ("ETI", "REQ"),
    "DECOMPÕE-SE":     ("ETI", "ATV"),
    "MATERIALIZA-SE":  ("ETI", "BIM"),
    "AFETA":           ("EV", "REQ"),
    "EVIDENCIADO-POR": ("EV", "EVD"),
    "DECIDIDO-POR":    ("EV", "DEC"),
}

def tipo(no):
    return no.split("-")[0]

# ----------------------------------------------------------------------------
# 2. Instancia (Quadros 4 e 5 do artigo). (id_rel, origem, relacao, destino, status, base)
# ----------------------------------------------------------------------------
R = []
def rel(rid, o, r, d, st, base):
    R.append((rid, o, r, d, st, base))

# Quadro 4: necessidade -> requisito; criterio -> requisito  (todos [H])
for n in range(1, 7):
    rel(f"REL-0{n}a", f"NEC-0{n}", "DERIVA", f"REQ-0{n}", "H", "Quadro 4")
    rel(f"REL-0{n}b", f"VER-0{n}", "VERIFICA", f"REQ-0{n}", "H", "Quadro 4")

# Quadro 4 (coluna Evento): evento -> requisito afetado
afeta = {"EV-01": ["REQ-01", "REQ-02", "REQ-03", "REQ-04", "REQ-05"],
         "EV-02": ["REQ-03", "REQ-05", "REQ-06"]}
for ev, reqs in afeta.items():
    for q in reqs:
        base = "Quadro 4" if not (ev == "EV-01" and q == "REQ-05") else "REL-06 (EV-01 por layout)"
        rel(f"AFETA-{ev}-{q}", ev, "AFETA", q, "H", base)

# Quadro 5 (colunas Evento e Evidencia): evidencias documentais por evento  [C]
for ta in ("TA03", "TA04", "TA08", "TA09", "TA10"):
    rel(f"EVD-{ta}", "EV-01", "EVIDENCIADO-POR", f"EVD-{ta}", "C", "Quadro 5")
for ta in ("TA02", "TA07", "TA11", "TA17"):
    rel(f"EVD-{ta}", "EV-02", "EVIDENCIADO-POR", f"EVD-{ta}", "C", "Quadro 5")

# Quadro 5: decisoes ([C] registradas nos TAs; [H] propostas pelo E-IPG)
rel("DEC-01", "EV-01", "DECIDIDO-POR", "DEC-01", "C", "TAs 3, 4, 8, 9, 10: prorrogar prazo")
rel("DEC-06", "EV-02", "DECIDIDO-POR", "DEC-06", "C", "TAs 2, 7, 11, 17: aditar meta fisica com aporte")
for d, ev in (("DEC-02", "EV-01"), ("DEC-03", "EV-01"), ("DEC-04", "EV-01"), ("DEC-05", "EV-01"),
              ("DEC-07", "EV-02"), ("DEC-08", "EV-02"), ("DEC-09", "EV-02"), ("DEC-10", "EV-02")):
    rel(d, ev, "DECIDIDO-POR", d, "H", "Quadro 5 (decisao proposta)")

# Quadro 5: entregas e atividades ([H] - TAs nao detalham EAP/atividades)
rel("REL-01c", "ETI-MUN-PRE", "ATENDE", "REQ-02", "H", "REL-01")
rel("REL-01d", "ETI-MUN-PRE", "DECOMPÕE-SE", "ATV-01", "H", "REL-01")
rel("REL-02c", "ETI-MUN-INS/EQP", "ATENDE", "REQ-03", "H", "REL-02")
rel("REL-02d", "ETI-MUN-INS/EQP", "DECOMPÕE-SE", "ATV-02", "H", "REL-02")
rel("REL-02e", "ETI-MUN-INS/EQP", "MATERIALIZA-SE", "BIM-01", "H", "REL-02")
rel("REL-03c", "ETI-MAI-FUN/EST", "ATENDE", "REQ-04", "C", "REL-03: TA 4 associa chuvas a Mairi")
rel("REL-03d", "ETI-MAI-FUN/EST", "DECOMPÕE-SE", "ATV-03", "H", "REL-03")
rel("REL-03e", "ETI-MAI-FUN/EST", "MATERIALIZA-SE", "BIM-02", "H", "REL-03")
rel("REL-04c", "ETI-GLOBAL", "ATENDE", "REQ-01", "H", "REL-04")
rel("REL-04d", "ETI-GLOBAL", "DECOMPÕE-SE", "ATV-00", "H", "REL-04")
rel("REL-05c", "ETI-MUN-BLOCO", "ATENDE", "REQ-05", "H", "REL-05")
rel("REL-05d", "ETI-MUN-BLOCO", "DECOMPÕE-SE", "ATV-04", "H", "REL-05")
rel("REL-05e", "ETI-MUN-BLOCO", "MATERIALIZA-SE", "BIM-03", "H", "REL-05")
rel("REL-06c", "ETI-MUN-PROJ", "ATENDE", "REQ-05", "H", "REL-06")
rel("REL-06d", "ETI-MUN-PROJ", "DECOMPÕE-SE", "ATV-05", "H", "REL-06")
rel("REL-07c", "ETI-GERENC", "ATENDE", "REQ-06", "H", "REL-07/08")
rel("REL-07d", "ETI-GERENC", "DECOMPÕE-SE", "ATV-06", "H", "REL-07/08")

# Verificabilidade com a evidencia disponivel (Quadro 4, coluna Verificavel?; baseada no paragrafo
# que lista os registros ausentes: liberacao de terrenos, versoes de projeto, dados
# pluviometricos, diarios de obra, cronogramas, Boletim de Aditivo do TA 7, memorias de calculo)
VERIFICABILIDADE = {
    "VER-01": ("parcial", "datas de assinatura e termino disponiveis; cronograma fisico-financeiro ausente"),
    "VER-02": ("nao",     "termos de liberacao dos terrenos ausentes"),
    "VER-03": ("nao",     "versoes de projeto aprovadas/congeladas ausentes"),
    "VER-04": ("nao",     "registros pluviometricos ausentes"),
    "VER-05": ("parcial", "metas fisicas nos TAs; Boletim de Aditivo do TA 7 e projeto vigente ausentes"),
    "VER-06": ("parcial", "valores e percentuais nos TAs; memorias de calculo ausentes; base legal pendente"),
}

# ----------------------------------------------------------------------------
# 3. Construcao do grafo + validacao de tipagem
# ----------------------------------------------------------------------------
G = nx.MultiDiGraph()
erros = []
for rid, o, r, d, st, base in R:
    to, td = tipo(o), tipo(d)
    if REGRAS[r] != (to, td):
        erros.append(f"{rid}: {o} -{r}-> {d} viola a tipagem {REGRAS[r]}")
    G.add_node(o, tipo=to)
    G.add_node(d, tipo=td)
    G.add_edge(o, d, rel=r, status=st, rid=rid, base=base)
assert not erros, erros

with open("eipg_relacoes.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["REL", "origem", "tipo_relacao", "destino", "status", "base_documental_ou_quadro"])
    w.writerows(R)

# ----------------------------------------------------------------------------
# 4. Consultas de rastreabilidade
# ----------------------------------------------------------------------------
out = []
def p(s=""):
    out.append(s)

reqs = sorted(n for n, a in G.nodes(data=True) if a["tipo"] == "REQ")
evs = sorted(n for n, a in G.nodes(data=True) if a["tipo"] == "EV")

p(f"Grafo: {G.number_of_nodes()} elementos, {G.number_of_edges()} relacoes (tipagem validada)\n")

p("Q1 - Requisitos sem criterio de verificacao (VERIFICA):")
sem_ver = [q for q in reqs if not any(G.edges[u, v, k]["rel"] == "VERIFICA" for u, v, k in G.in_edges(q, keys=True))]
p("   " + (", ".join(sem_ver) if sem_ver else "nenhum"))

p("\nQ2 - Analise de impacto: requisitos afetados por evento (AFETA) e entregas que os atendem (ATENDE):")
for ev in evs:
    rs = sorted(v for _, v, k in G.out_edges(ev, keys=True) if G.edges[ev, v, k]["rel"] == "AFETA")
    p(f"   {ev} afeta {', '.join(rs)}")
    for q in rs:
        et = sorted(u for u, _, k in G.in_edges(q, keys=True) if G.edges[u, q, k]["rel"] == "ATENDE")
        p(f"      {q}: entregas = {', '.join(et) if et else '(sem entrega associada)'}")

p("\nQ3 - Requisitos afetados que NAO possuem entrega associada (lacuna de rastreabilidade):")
sem_et = [q for q in reqs if not any(G.edges[u, q, k]["rel"] == "ATENDE" for u, _, k in G.in_edges(q, keys=True))]
p("   " + (", ".join(sem_et) if sem_et else "nenhum"))

p("\nQ4 - Distribuicao das relacoes por status:")
c = Counter(a["status"] for _, _, a in G.edges(data=True))
tot = sum(c.values())
for st in ("C", "R", "H"):
    p(f"   [{st}] {c.get(st, 0)} ({100*c.get(st, 0)/tot:.1f}%)")

p("\nQ5 - Verificabilidade com a evidencia disponivel (Quadro 4):")
cv = Counter(v[0] for v in VERIFICABILIDADE.values())
for ver, (nivel, motivo) in VERIFICABILIDADE.items():
    p(f"   {ver}: {nivel:7s} - {motivo}")
p(f"   Resumo: sim={cv.get('sim',0)}, parcial={cv.get('parcial',0)}, nao={cv.get('nao',0)} de {len(VERIFICABILIDADE)}")

p("\nQ6 - Cobertura de evidencia [C]: TAs (EVD) por evento")
for ev in evs:
    n = sum(1 for _, v, k in G.out_edges(ev, keys=True) if G.edges[ev, v, k]["rel"] == "EVIDENCIADO-POR")
    p(f"   {ev}: {n} evidencias documentais")

open("eipg_consultas.txt", "w", encoding="utf-8").write("\n".join(out))
print("\n".join(out))

# ----------------------------------------------------------------------------
# 5. Figuras
# ----------------------------------------------------------------------------
cor = {"NEC": "#cfe8ff", "REQ": "#ffe3b3", "VER": "#e6d5ff", "ETI": "#d4f0d4", "ATV": "#eeeeee",
       "BIM": "#f5f5f5", "EV": "#ffd0d0", "EVD": "#fff7b3", "DEC": "#cfeeee"}

# 5a. Metamodelo
M = graphviz.Digraph("metamodelo", format="png")
M.attr(rankdir="LR", dpi="200", fontname="Helvetica")
M.attr("node", shape="box", style="filled,rounded", fontname="Helvetica", fontsize="11")
for t, nome in TIPOS.items():
    M.node(t, f"{t}\\n{nome}", fillcolor=cor[t])
for r, (a, b) in REGRAS.items():
    M.edge(a, b, label=r, fontname="Helvetica", fontsize="9")
M.render("eipg_metamodelo", cleanup=True)

# 5b. Instancia (sem os BIM n/d para legibilidade)
I = graphviz.Digraph("instancia", format="png")
I.attr(rankdir="LR", dpi="150", fontname="Helvetica", ranksep="0.9", nodesep="0.15")
I.attr("node", shape="box", style="filled", fontname="Helvetica", fontsize="9")
for n, a in G.nodes(data=True):
    I.node(n, n, fillcolor=cor[a["tipo"]])
estilo = {"C": "solid", "G": "bold", "R": "solid", "H": "dashed"}
for u, v, a in G.edges(data=True):
    I.edge(u, v, label=a["rel"] if a["status"] != "H" else "", style=estilo[a["status"]],
           fontsize="7", arrowsize="0.6")
I.render("eipg_instancia", cleanup=True)
print("\nArquivos: eipg_relacoes.csv, eipg_consultas.txt, eipg_metamodelo.png, eipg_instancia.png")
