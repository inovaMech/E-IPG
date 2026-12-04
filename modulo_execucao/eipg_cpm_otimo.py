#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
E-IPG - Referencia fora da CPN: termino minimo com equipes limitadas quando se admite espera deliberada
(programacao com restricao de recursos resolvida por programacao por restricoes, OR-Tools CP-SAT).
Serve para comparar o despacho imediato da CPN com a melhor programacao possivel [H].
"""
from ortools.sat.python import cp_model
from eipg_cpm_verificacao import OBRAS, PAC, DUR, COMP, FUNC

def otimo(cap, var=None, limite=60.0):
    var = var or {}
    m = cp_model.CpModel(); H = 2000
    S, E, I = {}, {}, {}
    for o in OBRAS:
        for i, a in enumerate(PAC):
            d = DUR[o][a] + var.get((o, a), 0)
            S[o, a] = m.NewIntVar(0, H, f"s_{o}_{a}"); E[o, a] = m.NewIntVar(0, H, f"e_{o}_{a}")
            I[o, a] = m.NewIntervalVar(S[o, a], d, E[o, a], f"i_{o}_{a}")
            if i: m.Add(S[o, a] >= E[o, PAC[i - 1]])
    for f in FUNC:
        iv = [(I[o, a], COMP[a].count(f)) for o in OBRAS for a in PAC if COMP[a].count(f)]
        m.AddCumulative([x for x, _ in iv], [q for _, q in iv], cap[f])
    T = m.NewIntVar(0, H, "T"); m.AddMaxEquality(T, [E[o, "ACB"] for o in OBRAS]); m.Minimize(T)
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = limite; s.parameters.num_workers = 4
    r = s.Solve(m)
    return int(s.Value(T)), s.StatusName(r)

if __name__ == "__main__":
    base = {"ENG": 5, "MESTRE": 5, "PEDR": 15, "ELET": 10}
    for f, n in [(None, None), ("ENG", 4), ("ENG", 3), ("ELET", 8), ("PEDR", 14), ("PEDR", 12), ("MESTRE", 4)]:
        cap = dict(base)
        if f: cap[f] = n
        print(f, n, otimo(cap), flush=True)
