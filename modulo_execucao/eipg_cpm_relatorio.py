#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
E-IPG - Relatorio do modulo de execucao (CPM em CPN temporizada com equipes por funcao).
Gera: eipg_cpm_relatorio.txt, eipg_cpm_25_pacotes.csv, eipg_cpm_cenarios.csv
Uso: python3 eipg_cpm_relatorio.py
"""
import csv, time
from eipg_cpm_cpn import (OBRAS, PAC, NOME, CAP0, PRAZO, build, marcacao, simular, espaco_de_estados, termino,
                          folgas, hist)
from eipg_cpm_verificacao import cpm_grafo, despachos, DUR
from eipg_cpm_otimo import otimo

out = []
def p(s=""):
    out.append(s); print(s, flush=True)

FT_FRENTE = {}

# 1. CPM sem restricao de equipe: CPN x grafo
cpn, ctx = build()
m = simular(cpn, ctx, marcacao())
T, F, H = termino(m), folgas(m), hist(m)
Tg, tab = cpm_grafo()
p("1. CPM SEM RESTRICAO DE EQUIPE (capacidade = demanda simultanea maxima: %s)" % CAP0)
p(f"   termino CPN = {T} dias | termino CPM por grafo = {Tg} dias")
ok = True
rows = []
for o in OBRAS:
    for a in PAC:
        es, ls, ft = F[(o, a)]["ES"], F[(o, a)]["LS"], F[(o, a)]["FT"]
        d = H.get((o, a), {}).get("dur")
        g = tab[(o, a)]
        same = (es, es + DUR[o][a], ls, ls + DUR[o][a], ft) == (g["ES"], g["EF"], g["LS"], g["LF"], g["FT"])
        ok &= same
        rows.append([o, NOME[a], DUR[o][a], es, es + DUR[o][a], ls, ls + DUR[o][a], ft, "sim" if ft == 0 else "", same])
    FT_FRENTE[o] = F[(o, "PRE")]["FT"]
p(f"   25 pacotes: ES, EF, LS, LF e folga total identicos ao grafo: {ok}")
p("   folga total por frente: " + ", ".join(f"{o} {FT_FRENTE[o]}" for o in OBRAS) +
  " | duracao por frente: " + ", ".join(f"{o} {sum(DUR[o].values())}" for o in OBRAS))
with open("eipg_cpm_25_pacotes.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["obra", "pacote", "duracao", "ES", "EF", "LS", "LF", "folga_total", "critico", "confere_grafo"])
    w.writerows(rows)

# 2. Espaco de estados do modulo completo (com calculo regressivo), sem restricao de equipe
t0 = time.time()
an = espaco_de_estados(cpn, ctx, marcacao())
st = an.get_statistics(); mortas = an.list_dead_markings(); home = an.list_home_markings()
p("\n2. ESPACO DE ESTADOS (modulo completo, sem restricao de equipe)")
p(f"   nos = {st['RG_nodes']} | arcos = {st['RG_arcs']} | tempo = {time.time() - t0:.1f} s")
p(f"   limites (min, max) = {an.get_place_bounds()}")
p(f"   marcacoes mortas = {len(mortas)} | home = {len(home)} | morta e home: {set(mortas) == set(home)}")
p(f"   transicoes mortas = {an.list_dead_transitions()}")

# 3. Cenarios de variacao de duracao (atraso +, adiantamento -), sem restricao de equipe
CEN = [("Linha de base", {}),
       ("REQ-02: +30 em PRE, cinco municipios", {(o, "PRE"): 30 for o in OBRAS}),
       ("REQ-03: +20 em INS/EQP, cinco municipios", {(o, "INS"): 20 for o in OBRAS}),
       ("REQ-04: +20 em FUN/EST, Mairi", {("MAI", "FUN"): 20}),
       ("+30 em PRE, so Esplanada (folga 25)", {("ESP", "PRE"): 30}),
       ("Os tres primeiros combinados", {**{(o, "PRE"): 30 for o in OBRAS}, **{(o, "INS"): 20 for o in OBRAS},
                                         ("MAI", "FUN"): 20}),
       ("Adiantamento: -20 em FUN/EST, Mairi", {("MAI", "FUN"): -20}),
       ("Adiantamento: -10 em PRE, so Esplanada", {("ESP", "PRE"): -10})]
# mitigacoes [H] sobre o cenario combinado (340 dias): PRE -15 (REQ-02), INS/EQP -20 (REQ-03), FUN/EST -20 em Mairi (REQ-04)
COMB = dict(CEN[5][1])
def mitiga(d):
    v = dict(COMB)
    for k, x in d.items(): v[k] = v.get(k, 0) + x
    return v
CEN += [("C10: combinado com PRE -15 e INS/EQP -20, cinco municipios",
         mitiga({**{(o, "PRE"): -15 for o in OBRAS}, **{(o, "INS"): -20 for o in OBRAS}})),
        ("C11: C10 e FUN/EST -20, Mairi",
         mitiga({**{(o, "PRE"): -15 for o in OBRAS}, **{(o, "INS"): -20 for o in OBRAS}, ("MAI", "FUN"): -20})),
        ("C12: combinado com as tres medidas so em Mairi",
         mitiga({("MAI", "PRE"): -15, ("MAI", "INS"): -20, ("MAI", "FUN"): -20}))]
p("\n3. CENARIOS DE VARIACAO DE DURACAO [H] (sem restricao de equipe)")
p("   cenario | termino CPN | variacao sobre 270 | termino grafo | confere | frente(s) critica(s)")
linhas = []
for nome, var in CEN:
    c, x = build(var)
    mm = simular(c, x, marcacao())
    Tc = termino(mm); Tg2, tb = cpm_grafo(var)
    crit = sorted({o for o in OBRAS if tb[(o, "PRE")]["FT"] == 0})
    p(f"   {nome} | {Tc} | {Tc - PRAZO:+d} | {Tg2} | {Tc == Tg2} | {','.join(crit)}")
    linhas.append([nome, Tc, Tc - PRAZO, ",".join(crit), "", "", "", ""])

# 4. Equipes limitadas: espaco de estados (sem calculo regressivo), enumeracao independente, regra e otimo
def menor_folga(en):
    av = [(t, b) for t, b in en if t.name == "Avancar"]
    return min(av, key=lambda tb: (FT_FRENTE[tb[1]["x"][0]], tb[1]["x"][0])) if av else en[0]

p("\n4. EQUIPES LIMITADAS [H] (despacho imediato: o tempo so avanca quando nenhum pacote pode iniciar)")
p("   cenario | nos | arcos | marcacoes mortas | termino min-max (CPN) | enumeracao independente | confere |"
  " regra menor folga | otimo c/ espera deliberada (CP-SAT)")
for f, n in [("ENG", 4), ("ENG", 3), ("ELET", 8), ("PEDR", 14), ("PEDR", 12)]:
    cap = dict(CAP0); cap[f] = n
    c, x = build(reversa=False)
    a2 = espaco_de_estados(c, x, marcacao(cap))
    Ts = sorted({a2.RG.nodes[dm]["marking"].get_multiset("ATV-00").tokens[0].value for dm in a2.list_dead_markings()})
    Te = despachos(cap)
    regra = termino(simular(c, x, marcacao(cap), menor_folga))
    opt, status = otimo(cap)
    p(f"   {f} = {n} | {a2.RG.number_of_nodes()} | {a2.RG.number_of_edges()} | {len(a2.list_dead_markings())} | "
      f"{Ts[0]}-{Ts[-1]} | {Te[0]}-{Te[-1]} | {Ts == Te} | {regra} | {opt} ({status})")
    linhas.append([f"{f} = {n} (de {CAP0[f]})", f"{Ts[0]}-{Ts[-1]}", f"{Ts[0] - PRAZO:+d} a {Ts[-1] - PRAZO:+d}", "",
                   regra, opt, a2.RG.number_of_nodes(), a2.RG.number_of_edges()])

# 5. Capacidade minima sem prorrogacao (uma funcao por vez; enumeracao independente)
p("\n5. CAPACIDADE MINIMA SEM PRORROGACAO (uma funcao reduzida por vez; demais na demanda maxima)")
for f in ["ENG", "PEDR", "ELET"]:
    cap = dict(CAP0); cap[f] = CAP0[f] - 1
    Te = despachos(cap)
    p(f"   {f}: com {CAP0[f]} -> 270 dias; com {CAP0[f] - 1} -> {Te[0]} a {Te[-1]} dias")
cap = dict(CAP0); cap["MESTRE"] = 4
c, x = build(reversa=False)
p(f"   MESTRE: com 5 -> 270 dias; com 4 -> regra menor folga {termino(simular(c, x, marcacao(cap), menor_folga))} dias;"
  f" otimo com espera deliberada {otimo(cap)[0]} dias (espaco de estados nao gerado: explosao combinatoria)")

with open("eipg_cpm_cenarios.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["cenario", "termino", "variacao_sobre_270", "frentes_criticas", "regra_menor_folga",
                "otimo_espera_deliberada", "nos", "arcos"])
    w.writerows(linhas)
open("eipg_cpm_relatorio.txt", "w", encoding="utf-8").write("\n".join(out))
