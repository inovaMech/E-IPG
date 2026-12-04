#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
E-IPG - Modulo de execucao: CPM em CPN temporizada, com equipes por funcao.

Estrutura (7 lugares, 4 transicoes):
  FRENTES  (PROJ, temporizado)  marca (obra, ativ, eqp, dur); timestamp = termino (EF) do pacote em curso
  EQUIPES  (FUNC, temporizado)  uma marca por integrante; timestamp = instante em que fica livre
  HIST     (HIST)               (obra, ativ, ES, dur) registrado no inicio de cada pacote (calculo progressivo)
  CONS     (CONS)               (n, m): municipios concluidos e maior termino (juncao por maximo)
  ATV-00   (DIAS)               termino do projeto T
  REV      (REV)                (obra, ativ, LF) marca do calculo regressivo
  FOLGAS   (FOLGA)              (obra, ativ, ES, LS, FT)
  Avancar     [ativ != ACB]  consome x e a equipe comp(prox(ativ)); devolve-a @+dur; ES = time()
  Consolidar  [ativ = ACB]   (n, m) -> (n+1, max(m, time()))
  Fechar      [n = 5]        T = m; cria uma marca REV (obra, ACB, T) por municipio
  Retroceder  [mesma obra e pacote em REV e HIST]  LS = LF - dur; FT = LS - ES; LF do anterior = LS

Semantica temporizada (Jensen; Kristensen, 2009): uma transicao so usa marcas com timestamp <= relogio; o relogio
so avanca quando nada esta habilitado. Ajustes sobre o CPN-Py 0.2.1 (subclasse TimedCPN):
  (1) o consumo retira marcas prontas (timestamp <= relogio); a biblioteca retira a de maior timestamp, o que
      poderia consumir um integrante ainda ocupado;
  (2) o relogio avanca ate a proxima habilitacao (a biblioteca avanca um unico passo);
  (3) as variaveis sao ligadas por arco (cada variavel so recebe marcas do seu lugar).
Duracoes ilustrativas [I]; prazo inicial 270 dias [C]; composicoes, capacidades e variacoes [H].
"""
import itertools
from cpnpy.cpn.cpn_imp import *
from cpnpy.analysis import reachability as R
import cpnpy.analysis.analyzer as A

OBRAS = ["ESP", "IGU", "MAI", "MSJ", "POC"]
PAC = ["PRE", "FUN", "VED", "INS", "ACB"]
SEQ = ["INICIO"] + PAC
NOME = {"PRE": "PRE", "FUN": "FUN/EST", "VED": "VED/COB", "INS": "INS/EQP", "ACB": "ACB"}
DUR = {"ESP": dict(PRE=25, FUN=70, VED=55, INS=55, ACB=40), "IGU": dict(PRE=30, FUN=75, VED=55, INS=55, ACB=40),
       "MAI": dict(PRE=30, FUN=80, VED=60, INS=60, ACB=40), "MSJ": dict(PRE=25, FUN=75, VED=60, INS=55, ACB=40),
       "POC": dict(PRE=30, FUN=75, VED=60, INS=55, ACB=40)}
COMP = {"PRE": ["ENG", "MESTRE"], "FUN": ["ENG", "MESTRE", "PEDR", "PEDR", "PEDR"],
        "VED": ["MESTRE", "PEDR", "PEDR", "PEDR"], "INS": ["MESTRE", "ELET", "ELET"], "ACB": ["MESTRE", "PEDR", "PEDR"]}
CAP0 = {"ENG": 5, "MESTRE": 5, "PEDR": 15, "ELET": 10}   # sem restricao: demanda maxima simultanea das 5 frentes
PRAZO = 270

DEFS = """colset OBRA = { 'ESP', 'IGU', 'MAI', 'MSJ', 'POC' };
colset FUNC = { 'ENG', 'MESTRE', 'PEDR', 'ELET' } timed;
colset DIAS = int;
colset PROJ = list string timed;
colset HIST = list string;
colset CONS = product(DIAS, DIAS);
colset REV = list string;
colset FOLGA = list string;"""


class TimedCPN(CPN):
    ctx = None

    def _var_place(self, t):
        return {a.expression.strip(): a.source.name for a in self.get_input_arcs(t)
                if a.expression.strip() in t.variables}

    @staticmethod
    def _ready(marking, place):
        return [k for k in marking.get_multiset(place).tokens if k.timestamp <= marking.global_clock]

    def _find_all_bindings(self, t, marking, context):
        vp = self._var_place(t)
        doms = []
        for v in t.variables:
            vals, seen = [], set()
            for k in self._ready(marking, vp[v]):
                h = R.make_hashable(k.value)
                if h not in seen:
                    seen.add(h); vals.append(k.value)
            doms.append(vals)
        out = []
        for combo in itertools.product(*doms):
            b = dict(zip(t.variables, combo))
            if self._check_enabled_with_binding(t, marking, context, b):
                out.append(b)
        return out

    def _find_binding(self, t, marking, context):
        bs = self._find_all_bindings(t, marking, context)
        return bs[0] if bs else None

    def fire_transition(self, t, marking, context, binding=None):
        if binding is None:
            binding = self._find_binding(t, marking, context)
        b = dict(binding); b["clock"] = marking.global_clock
        for a in self.get_input_arcs(t):
            vals, _ = context.evaluate_arc(a.expression, b)
            ms = marking.get_multiset(a.source.name)
            for v in vals:
                cand = [k for k in ms.tokens if k.value == v and k.timestamp <= marking.global_clock]
                if not cand:
                    raise RuntimeError(f"{t.name}: marca {v} indisponivel em {a.source.name}")
                ms.tokens.remove(min(cand, key=lambda k: k.timestamp))
        for a in self.get_output_arcs(t):
            vals, d = context.evaluate_arc(a.expression, b)
            for v in vals:
                ts = marking.global_clock + t.transition_delay + d if a.target.colorset.timed else 0
                marking.add_tokens(a.target.name, [v], timestamp=ts)

    def enabled(self, marking):
        return [(t, b) for t in self.transitions for b in self._find_all_bindings(t, marking, self.ctx)]

    def advance_global_clock(self, marking):
        while True:
            fut = [k.timestamp for ms in marking._marking.values() for k in ms.tokens
                   if k.timestamp > marking.global_clock]
            if not fut:
                return
            marking.global_clock = min(fut)
            if self.enabled(marking):
                return


def chave(m):
    """Estado = relogio + marcas; timestamps <= relogio sao equivalentes (marca pronta) e normalizados."""
    c = m.global_clock
    return (c, tuple((p, tuple(sorted((R.make_hashable(k.value), max(k.timestamp, c)) for k in ms.tokens)))
                     for p, ms in sorted(m._marking.items())))


CODE = """
OBRAS = %r
SEQ = %r
DUR = %r
COMP = %r
VAR = %r
def prox(a): return SEQ[SEQ.index(a) + 1]
def ant(a): return SEQ[SEQ.index(a) - 1]
def comp(a): return list(COMP[a])
def dur(o, a): return DUR[o][a] + VAR.get((o, a), 0)
def nova(x): return (x[0], prox(x[1]), tuple(COMP[prox(x[1])]), dur(x[0], prox(x[1])))
def revs(T): return [(o, 'ACB', T) for o in OBRAS]
"""


def build(var=None, reversa=True):
    cs = ColorSetParser().parse_definitions(DEFS)
    cpn = TimedCPN()
    P = {n: Place(n, cs[c]) for n, c in [("FRENTES", "PROJ"), ("EQUIPES", "FUNC"), ("HIST", "HIST"), ("CONS", "CONS"),
                                         ("ATV-00", "DIAS"), ("REV", "REV"), ("FOLGAS", "FOLGA")]}
    for p in P.values():
        cpn.add_place(p)

    def T(name, ins, outs, variables, guard=None):
        t = Transition(name, guard=guard, variables=variables); cpn.add_transition(t)
        for p, e in ins: cpn.add_arc(Arc(P[p], t, e))
        for p, e in outs: cpn.add_arc(Arc(t, P[p], e))

    T("Avancar", [("FRENTES", "x"), ("EQUIPES", "comp(prox(x[1]))")],
      [("FRENTES", "nova(x) @+ dur(x[0], prox(x[1]))"),
       ("EQUIPES", "comp(prox(x[1])) @+ dur(x[0], prox(x[1]))"),
       ("HIST", "(x[0], prox(x[1]), clock, dur(x[0], prox(x[1])))")], ["x"], guard="x[1] != 'ACB'")
    T("Consolidar", [("FRENTES", "x"), ("CONS", "c")], [("CONS", "(c[0] + 1, max(c[1], clock))")], ["x", "c"],
      guard="x[1] == 'ACB'")
    T("Fechar", [("CONS", "c")], [("ATV-00", "c[1]")] + ([("REV", "revs(c[1])")] if reversa else []), ["c"],
      guard="c[0] == 5")
    if reversa:
        T("Retroceder", [("REV", "r"), ("HIST", "h")],
          [("FOLGAS", "(h[0], h[1], h[2], r[2] - h[3], r[2] - h[3] - h[2])"),
           ("REV", "[] if h[1] == 'PRE' else [(h[0], ant(h[1]), r[2] - h[3])]")], ["r", "h"],
          guard="r[0] == h[0] and r[1] == h[1]")
    ctx = EvaluationContext(CODE % (OBRAS, SEQ, DUR, COMP, dict(var or {})))
    cpn.ctx = ctx
    return cpn, ctx


def marcacao(cap=None):
    cap = cap or CAP0
    m = Marking()
    for p in ["FRENTES", "EQUIPES", "HIST", "CONS", "ATV-00", "REV", "FOLGAS"]:
        m.set_tokens(p, [], [])
    m.set_tokens("FRENTES", [(o, "INICIO", (), 0) for o in OBRAS], [0] * len(OBRAS))
    unid = [f for f, n in cap.items() for _ in range(n)]
    m.set_tokens("EQUIPES", unid, [0] * len(unid))
    m.set_tokens("CONS", [(0, 0)], [0])
    return m


def simular(cpn, ctx, m, politica=None):
    """Reproducao de marcas ate a marcacao morta. politica(lista de (t, b)) escolhe a ocorrencia."""
    while True:
        en = cpn.enabled(m)
        if not en:
            antes = m.global_clock
            cpn.advance_global_clock(m)
            if m.global_clock == antes:
                return m
            continue
        t, b = politica(en) if politica else en[0]
        cpn.fire_transition(t, m, ctx, b)


def espaco_de_estados(cpn, ctx, m0):
    orig = A.build_reachability_graph
    A.build_reachability_graph = lambda c, m, x: R.build_reachability_graph(c, m, x, marking_equiv_func=chave)
    try:
        return A.StateSpaceAnalyzer(cpn, m0, ctx)
    finally:
        A.build_reachability_graph = orig


def termino(m):
    return m.get_multiset("ATV-00").tokens[0].value


def folgas(m):
    return {(v[0], v[1]): dict(ES=v[2], LS=v[3], FT=v[4]) for v in (k.value for k in m.get_multiset("FOLGAS").tokens)}


def hist(m):
    return {(v[0], v[1]): dict(ES=v[2], dur=v[3]) for v in (k.value for k in m.get_multiset("HIST").tokens)}
