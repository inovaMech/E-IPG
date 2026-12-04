#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
E-IPG - Verificacao independente do modulo de execucao (sem CPN-Py).
(1) CPM classico por grafo (networkx): ES, EF, LS, LF e folga total dos 25 pacotes.
(2) Enumerador de despachos com equipes: mesma regra de tempo da CPN (um pacote inicia assim que o anterior
    termina e a equipe esta livre; o tempo so avanca quando nenhum pacote pode iniciar), explorando todas as
    ordens de atendimento em empates. Devolve o conjunto de terminos possiveis.
"""
from functools import lru_cache
import networkx as nx

OBRAS = ["ESP", "IGU", "MAI", "MSJ", "POC"]
PAC = ["PRE", "FUN", "VED", "INS", "ACB"]
DUR = {"ESP": dict(PRE=25, FUN=70, VED=55, INS=55, ACB=40), "IGU": dict(PRE=30, FUN=75, VED=55, INS=55, ACB=40),
       "MAI": dict(PRE=30, FUN=80, VED=60, INS=60, ACB=40), "MSJ": dict(PRE=25, FUN=75, VED=60, INS=55, ACB=40),
       "POC": dict(PRE=30, FUN=75, VED=60, INS=55, ACB=40)}
COMP = {"PRE": ["ENG", "MESTRE"], "FUN": ["ENG", "MESTRE", "PEDR", "PEDR", "PEDR"],
        "VED": ["MESTRE", "PEDR", "PEDR", "PEDR"], "INS": ["MESTRE", "ELET", "ELET"], "ACB": ["MESTRE", "PEDR", "PEDR"]}
FUNC = ["ENG", "MESTRE", "PEDR", "ELET"]


def d(o, a, var):
    return DUR[o][a] + var.get((o, a), 0)


def cpm_grafo(var=None):
    var = var or {}
    G = nx.DiGraph()
    for o in OBRAS:
        for i, a in enumerate(PAC):
            G.add_node((o, a), d=d(o, a, var))
            if i:
                G.add_edge((o, PAC[i - 1]), (o, a))
    es, ef = {}, {}
    for n in nx.topological_sort(G):
        es[n] = max([ef[p] for p in G.predecessors(n)] or [0])
        ef[n] = es[n] + G.nodes[n]["d"]
    T = max(ef.values())
    lf, ls = {}, {}
    for n in reversed(list(nx.topological_sort(G))):
        lf[n] = min([ls[s] for s in G.successors(n)] or [T])
        ls[n] = lf[n] - G.nodes[n]["d"]
    tab = {n: dict(ES=es[n], EF=ef[n], LS=ls[n], LF=lf[n], FT=ls[n] - es[n]) for n in G.nodes}
    return T, tab


def despachos(cap, var=None):
    """Conjunto de terminos possiveis com capacidade cap (dict funcao -> integrantes)."""
    var = var or {}
    need = {a: {f: COMP[a].count(f) for f in FUNC} for a in PAC}

    @lru_cache(maxsize=None)
    def rec(tau, fr, un):
        # fr: tupla por obra (k, fim); k = pacotes iniciados (0..5); un: tupla por funcao de instantes livres
        livres = {f: sum(1 for x in un[i] if x <= tau) for i, f in enumerate(FUNC)}
        cand = []
        for j, (k, fim) in enumerate(fr):
            if k < 5 and fim <= tau:
                a = PAC[k]
                if all(livres[f] >= need[a][f] for f in FUNC):
                    cand.append(j)
        if cand:
            res = set()
            for j in cand:
                k, fim = fr[j]; a = PAC[k]; du = d(OBRAS[j], a, var)
                nun = []
                for i, f in enumerate(FUNC):
                    xs = sorted(un[i]); q = need[a][f]
                    # integrantes livres sao equivalentes: ocupa q deles ate tau + du
                    xs = [tau + du if (n < q) else x for n, x in enumerate(xs)] if q else xs
                    nun.append(tuple(sorted(max(x, tau) for x in xs)))
                nfr = list(fr); nfr[j] = (k + 1, tau + du)
                res |= rec(tau, tuple(nfr), tuple(nun))
            return frozenset(res)
        if all(k == 5 for k, _ in fr) and all(fim <= tau for _, fim in fr):
            return frozenset({max(fim for _, fim in fr)})
        fut = [fim for _, fim in fr if fim > tau] + [x for xs in un for x in xs if x > tau]
        if not fut:
            raise RuntimeError("bloqueio")
        nt = min(fut)
        nfr = tuple((k, fim) if (k == 5 or fim > nt) else (k, nt) for k, fim in fr)
        nun = tuple(tuple(sorted(max(x, nt) for x in xs)) for xs in un)
        return rec(nt, nfr, nun)

    fr0 = tuple((0, 0) for _ in OBRAS)
    un0 = tuple(tuple([0] * cap[f]) for f in FUNC)
    out = rec(0, fr0, un0)
    rec.cache_clear()
    return sorted(out)


if __name__ == "__main__":
    T, tab = cpm_grafo()
    print("CPM por grafo: T =", T)
    for o in OBRAS:
        print(o, [(a, tab[(o, a)]["ES"], tab[(o, a)]["LS"], tab[(o, a)]["FT"]) for a in PAC])
    for f, n in [("ENG", 4), ("ELET", 8), ("ENG", 3), ("PEDR", 12)]:
        cap = {"ENG": 5, "MESTRE": 5, "PEDR": 15, "ELET": 10}; cap[f] = n
        Ts = despachos(cap)
        print(f, n, "terminos:", Ts[0], "a", Ts[-1], "|", len(Ts), "valores")
