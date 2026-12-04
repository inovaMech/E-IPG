#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
E-IPG - Pagina de RASTREABILIDADE como CPN (CPN-Py 0.2.1).
Esquemas de cor: ID, TIPO, RTIPO, STATUS = string (em CPN Tools: TIPO e RTIPO como 'with ...'), ELEM = (id, tipo, status),
REL = (id, origem, rtipo, destino, status). Marcacao inicial: Elementos (11 elementos) e Candidatas (11 relacoes: 8 validas, uma por tipo, e 3 de teste).
Guardas (como na Figura 3): Registrar [regra(e, r, f)] e Rejeitar [viola(e, r, f)]; as duas exigem liga(e, r, f),
isto e, e e f sao a origem e o destino de r, e diferem so na terna de tipos (em REGRAS ou fora). Consultas = funcoes sobre a marcacao.
Dados: eipg_relacoes.csv (56 relacoes) + 3 relacoes invalidas de teste (devem ser rejeitadas).
Uso: python3 eipg_cpn_rastreabilidade.py
"""
import csv, time
from frozendict import frozendict
from cpnpy.cpn.cpn_imp import *

REGRAS = {("NEC","DERIVA","REQ"), ("VER","VERIFICA","REQ"), ("ETI","ATENDE","REQ"), ("ETI","DECOMPÕE-SE","ATV"),
          ("ETI","MATERIALIZA-SE","BIM"), ("EV","AFETA","REQ"), ("EV","EVIDENCIADO-POR","EVD"), ("EV","DECIDIDO-POR","DEC")}
tipo = lambda i: i.split("-")[0]
rels = [(r["REL"], r["origem"], r["tipo_relacao"], r["destino"], r["status"])
        for r in csv.DictReader(open("eipg_relacoes.csv", encoding="utf-8-sig"), delimiter=";")]
teste = [("T1", "NEC-01", "VERIFICA", "ETI-MUN-PRE", "H"),   # NEC nao verifica ETI
         ("T2", "EVD-TA03", "AFETA", "REQ-02", "H"),         # EVD nao afeta requisito
         ("T3", "REQ-01", "DERIVA", "NEC-01", "H")]          # sentido invertido
amostra, vistos = [], set()
for r in rels:                      # uma relacao valida de cada tipo (8 tipos), a primeira de cada
    if r[2] not in vistos: vistos.add(r[2]); amostra.append(r)
exec_rels = amostra
ids = sorted({x for r in exec_rels + teste for x in (r[1], r[3])})
def st_elem(i):  # status do elemento: EV, EVD e DEC-01/06 documentados nos TAs; demais propostos
    return "C" if tipo(i) in ("EV", "EVD") or i in ("DEC-01", "DEC-06") else "H"
elems = [(i, tipo(i), st_elem(i)) for i in ids]

DEFS = ("colset ID = string;\ncolset TS = product(ID, ID);\ncolset ELEM = product(ID, TS);\n"
        "colset OR = product(ID, ID);\ncolset RR = product(OR, TS);\ncolset REL = product(ID, RR);")
# ELEM = (id, (tipo, status)); REL = (id, ((origem, rtipo), (destino, status))). CPN-Py so aceita produto binario.
nel = lambda e: (e[0], (e[1], e[2])); nrel = lambda r: (r[0], ((r[1], r[2]), (r[3], r[4])))
CODE = "REGRAS=%r\n" % (REGRAS,)
cs = ColorSetParser().parse_definitions(DEFS)
cpn = CPN()
P = {n: Place(n, cs[c]) for n, c in dict(Elementos="ELEM", Candidatas="REL", Relacoes="REL", Rejeitadas="REL").items()}
for p in P.values(): cpn.add_place(p)
# regra(e, r, f) = liga(e, r, f) andalso terna em REGRAS; viola(e, r, f) = liga(e, r, f) andalso terna fora de REGRAS
guard_ok = "e[0]==r[1][0][0] and f[0]==r[1][1][0] and (e[1][0], r[1][0][1], f[1][0]) in REGRAS"
guard_no = "e[0]==r[1][0][0] and f[0]==r[1][1][0] and (e[1][0], r[1][0][1], f[1][0]) not in REGRAS"
for nome, g, saida in (("Registrar", guard_ok, "Relacoes"), ("Rejeitar", guard_no, "Rejeitadas")):
    t = Transition(nome, guard=g, variables=["r", "e", "f"]); cpn.add_transition(t)
    cpn.add_arc(Arc(P["Candidatas"], t, "r"))
    cpn.add_arc(Arc(P["Elementos"], t, "e")); cpn.add_arc(Arc(t, P["Elementos"], "e"))   # leitura sem consumo
    cpn.add_arc(Arc(P["Elementos"], t, "f")); cpn.add_arc(Arc(t, P["Elementos"], "f"))
    cpn.add_arc(Arc(t, P[saida], "r"))
m = Marking()
for n in P: m.set_tokens(n, [], [])
m.set_tokens("Elementos", [nel(e) for e in elems], [0]*len(elems))
pass
ctx = EvaluationContext(CODE)

# marcacao inicial de Candidatas: as 8 relacoes validas da amostra e as 3 de teste, todas de uma vez
pend = [nrel(r) for r in exec_rels + teste]
m.set_tokens("Candidatas", pend, [0]*len(pend))
t0 = time.time(); disparos = 0
while True:
    fired = False
    for t in list(cpn.transitions):
        if cpn.is_enabled(t, m, ctx):
            cpn.fire_transition(t, m, ctx); disparos += 1; fired = True
    if not fired: break
vals = lambda p: [x.value for x in m.get_multiset(p).tokens]
flat = lambda r: (r[0], r[1][0][0], r[1][0][1], r[1][1][0], r[1][1][1])
R, J, Pp = [flat(r) for r in vals("Relacoes")], [flat(r) for r in vals("Rejeitadas")], vals("Candidatas")
out = [f"Pagina de rastreabilidade (CPN-Py): {len(elems)} elementos; amostra de {len(exec_rels)} relacoes (uma por tipo) + {len(teste)} de teste",
       f"Disparos: {disparos}; tempo {time.time()-t0:.1f} s",
       f"Registradas: {len(R)}; rejeitadas: {len(J)} -> {[r[0] for r in J]}; ainda candidatas: {len(Pp)}"]
assert len(R) == len(exec_rels) and sorted(r[0] for r in J) == ["T1","T2","T3"] and not Pp
completa_ok = all((tipo(o), rt, tipo(d)) in REGRAS for _, o, rt, d, _ in rels)
out.append(f"Instancia completa: {len(rels)} relacoes; todas satisfazem a regra de tipagem (verificada fora da CPN): {completa_ok}")
# consultas como funcoes sobre a marcacao Relacoes
afeta = lambda ev: sorted(r[3] for r in R if r[1] == ev and r[2] == "AFETA")
evid = lambda ev: sorted(r[3] for r in R if r[1] == ev and r[2] == "EVIDENCIADO-POR")
dec = lambda ev: sorted(r[3] for r in R if r[1] == ev and r[2] == "DECIDIDO-POR")
for ev in ("EV-01", "EV-02"):
    out.append(f"{ev}: requisitos afetados {afeta(ev)}; evidencias {evid(ev)}; decisoes {dec(ev)}")
from collections import Counter
out.append("Status das relacoes registradas: " + str(dict(Counter(r[4] for r in R))))
open("eipg_rastreabilidade_cpn_relatorio.txt", "w", encoding="utf-8").write("\n".join(out)); print("\n".join(out))
