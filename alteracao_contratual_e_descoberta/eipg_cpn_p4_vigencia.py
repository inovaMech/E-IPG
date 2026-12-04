#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
E-IPG - Pagina P4 (controle de alteracao contratual) como CPN, versao com DUAS datas de referencia,
alimentada pelo Quadro 2 (16 TAs de prazo do Contrato 102/2021).
Ficha TA = (ID, DE, DV): DE = assinatura - termino de EXECUCAO vigente; DV = assinatura - termino de VIGENCIA vigente (dias).
Guardas: t3a [DV<=0 andalso DE<=0]  ; t3b [DV<=0 andalso DE>0] (execucao vencida, vigencia aberta) ; t3c [DV>0].
Termino de execucao anterior = novo termino - dias aditados [C]/[R]. Termino de vigencia anterior = vigencia declarada
no TA anterior que a declara [R]; na falta, hipotese [H]: execucao anterior + 105 dias (padrao observado nos 11 TAs que
declaram vigencia). Colour sets (CPN ML): colset ID=string; colset DIAS=int; colset PAR=product DIAS*DIAS; colset TA=product ID*PAR;
Uso: python3 eipg_cpn_p4_vigencia.py
"""
from datetime import date, timedelta as td
from cpnpy.cpn.cpn_imp import *
from cpnpy.analysis.analyzer import StateSpaceAnalyzer

d = lambda s: date(int(s[6:]), int(s[3:5]), int(s[:2]))
# (TA, assinatura, dias, novo termino de execucao, nova vigencia declarada ou None)  -- Quadro 2
TAS = [(1,"01/08/2022",60,"27/09/2022",None),(3,"05/10/2022",30,"27/10/2022","09/02/2023"),
 (4,"27/10/2022",60,"26/12/2022",None),(6,"22/12/2022",60,"24/02/2023",None),
 (8,"06/03/2023",60,"25/04/2023",None),(9,"18/04/2023",60,"24/06/2023",None),
 (10,"26/06/2023",60,"23/08/2023","06/12/2023"),(12,"23/08/2023",60,"22/10/2023","04/02/2024"),
 (13,"31/10/2023",60,"21/12/2023","04/04/2024"),(14,"21/12/2023",45,"04/02/2024","19/05/2024"),
 (15,"15/02/2024",60,"04/04/2024","18/07/2024"),(16,"16/04/2024",60,"03/06/2024","16/09/2024"),
 (18,"18/07/2024",60,"02/08/2024","15/11/2024"),(19,"02/08/2024",60,"01/10/2024","14/01/2025"),
 (20,"27/09/2024",60,"30/11/2024","15/03/2025"),(21,"20/02/2025",90,"28/02/2025","13/06/2025")]
EV01 = {3, 4, 8, 9, 10}

rows, last_vig = [], None
for ta, ass, dias, fim, vig in TAS:
    ass, fim = d(ass), d(fim)
    prev_exec = fim - td(days=dias)
    if last_vig is not None:
        prev_vig, src = last_vig, "[R] vigencia declarada no TA anterior"
    else:
        prev_vig, src = prev_exec + td(days=105), "[H] execucao anterior + 105 d"
    DE, DV = (ass - prev_exec).days, (ass - prev_vig).days
    rows.append((ta, DE, DV, src))
    if vig: last_vig = d(vig)
    elif last_vig is not None: last_vig = None  # TA sem vigencia declarada: cadeia documentada interrompida

DEFS = "colset ID = string;\ncolset DIAS = int;\ncolset PAR = product(DIAS, DIAS);\ncolset TA = product(ID, PAR);"
PL = ["p0","p1","pAi","pBi","pA","pB","p3","p4","pAL","pF","p5"]
T = {"t1":(["p0"],["p1"],None),"ts":(["p1"],["pAi","pBi"],None),"ta":(["pAi"],["pA"],None),
     "tb":(["pBi"],["pB"],None),"t2":(["pA","pB"],["p3"],None),"t2r":(["pA","pB"],["p1"],None),
     "t3a":(["p3"],["p4"],"x[1][1] <= 0 and x[1][0] <= 0"),
     "t3b":(["p3"],["p4","pAL"],"x[1][1] <= 0 and x[1][0] > 0"),
     "t3c":(["p3"],["p4","pF"],"x[1][1] > 0"),
     "t4":(["p4"],["p5"],None)}

def build():
    cs = ColorSetParser().parse_definitions(DEFS)
    cpn = CPN(); pl = {n: Place(n, cs["TA"]) for n in PL}
    for p in pl.values(): cpn.add_place(p)
    for n,(i,o,g) in T.items():
        t = Transition(n, guard=g, variables=["x"]); cpn.add_transition(t)
        for p in i: cpn.add_arc(Arc(pl[p], t, "x"))
        for p in o: cpn.add_arc(Arc(t, pl[p], "x"))
    return cpn

def mk(tokens):
    m = Marking()
    for p in PL: m.set_tokens(p, [], [])
    m.set_tokens("p0", tokens, [0]*len(tokens)); return m

def replay(cpn, ctx, x):
    m = mk([x]); used = None
    for n in ["t1","ts","ta","tb","t2",None,"t4"]:
        if n is None:
            for c in ("t3a","t3b","t3c"):
                t = cpn.get_transition_by_name(c)
                if cpn.is_enabled(t, m, ctx, binding={"x": x}):
                    cpn.fire_transition(t, m, ctx, binding={"x": x}); used = c; break
        else:
            cpn.fire_transition(cpn.get_transition_by_name(n), m, ctx, binding={"x": x})
    return used

if __name__ == "__main__":
    ctx = EvaluationContext(None); cpn = build(); out = []
    an = StateSpaceAnalyzer(cpn, mk([("S1",(-3,-90)),("S2",(5,-90)),("S3",(5,3))]), ctx)
    out.append("A. ESPACO DE ESTADOS (3 marcas: uma por ramo de guarda)")
    for k,v in an.summarize().items(): out.append(f"   {k}: {v}")
    out.append(f"   limites: {an.get_place_bounds()}")
    out.append(f"   marcacoes mortas: {len(an.list_dead_markings())} | home: {len(an.list_home_markings())}")
    out.append(f"   transicoes mortas: {an.list_dead_transitions()}")
    out.append("\nB. REPRODUCAO DE MARCAS - 16 TAs de prazo (Quadro 2). DE = assinatura - termino de execucao; DV = ... - vigencia")
    out.append("   TA   | DE (d) | DV (d) | transicao | origem do termino de vigencia | EV-01")
    cont = {"t3a":0,"t3b":0,"t3c":0}
    for ta,DE,DV,src in rows:
        u = replay(cpn, ctx, (f"TA{ta}", (DE, DV))); cont[u] += 1
        out.append(f"   TA{ta:<3d}| {DE:+6d} | {DV:+6d} | {u}       | {src} | {'sim' if ta in EV01 else ''}")
    out.append(f"\n   Totais (16 TAs): t3a={cont['t3a']} (assinado no termo de execucao), "
               f"t3b={cont['t3b']} (execucao vencida, vigencia aberta), t3c={cont['t3c']} (fora da vigencia)")
    ev = [r for r in rows if r[0] in EV01]
    out.append(f"   EV-01 (5 TAs): DE>0 em {sum(1 for r in ev if r[1]>0)}; DE=0 em {sum(1 for r in ev if r[1]==0)}; "
               f"DE<0 em {sum(1 for r in ev if r[1]<0)}; DV>0 em {sum(1 for r in ev if r[2]>0)}")
    doc = sum(1 for r in rows if r[3].startswith('[R]'))
    out.append(f"   Vigencia anterior documentada [R]: {doc} de {len(rows)}; hipotese [H] (+105 d): {len(rows)-doc}")
    open("eipg_p4_cpn_vigencia_relatorio.txt","w",encoding="utf-8").write("\n".join(out)); print("\n".join(out))
