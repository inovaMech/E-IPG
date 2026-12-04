from cpnstd import *

g = fig('cpm')
X1, X2, X3, X4 = 1.25, 3.55, 5.85, 7.75
Y1, Y2, Y3 = 4.0, 2.7, 1.5
place(g, 'FR', 'FRENTES', 'PROJ', X1, Y1, w=1.25)
trans(g, 'AV', 'Avançar', X2, Y1, w=1.3, h=0.62, guard='[a <> ACB]')
place(g, 'EQ', 'EQUIPES', 'EQUIPE', X3, Y1, w=1.25)
trans(g, 'CO', 'Consolidar', X1, Y2, w=1.3, h=0.62, guard='[a = ACB]')
place(g, 'HI', 'HIST', 'HIST', X2, Y2, w=1.0)
trans(g, 'RE', 'Retroceder', X3, Y2, w=1.3, h=0.52)
place(g, 'FO', 'FOLGAS', 'FOLGA', X4, Y2, w=1.1)
place(g, 'CS', 'CONS', 'CONS', X1, Y3, w=1.0)
trans(g, 'FE', 'Fechar', X2, Y3, w=1.1, h=0.62, guard='[n = 5]')
place(g, 'RV', 'REV', 'REV', X3, Y3, w=0.95)
place(g, 'AT', 'ATV-00', 'DIAS', 0.7, 0.45, w=1.05)

# cálculo progressivo
arc(g, 'FR:ne', 'AV:l1', 'x', side='n')
arc(g, 'AV:l3', 'FR:e', 'nova (x)\n@+ d′', side='s', at=0.22, dxy=(-0.08, -0.13))
arc(g, 'EQ:nw', 'AV:r1', 'comp (prox a)', side='n')
arc(g, 'AV:r3', 'EQ:sw', 'comp (prox a)\n@+ d′', side='s')
arc(g, 'AV:b2', 'HI:n', '(o, prox a, time (), d′)', side='e', at=0.62)
arc(g, 'FR:s', 'CO:t2', 'x', side='w')
arc(g, 'CS:nw', 'CO:b1', '(n, m)', side='w')
arc(g, 'CO:b3', 'CS:ne', '(n + 1,\nmax (m, time ()))', side='e')
arc(g, 'CS:e', 'FE:l2', '(n, m)', side='n')
arc(g, 'FE:l3', 'AT:ne', 'm', side='se', at=0.55)
arc(g, 'FE:r2', 'RV:w', 'revs (m)', side='n')
# cálculo regressivo
arc(g, 'HI:e', 'RE:l2', '(o, a, es, d)', side='n')
arc(g, 'RV:ne', 'RE:b3', '(o, a, lf)', side='e')
arc(g, 'RE:b1', 'RV:nw', 'if a = PRE then empty\nelse 1`(o, ant a, ls)', side='w')
arc(g, 'RE:r2', 'FO:w', '(o, a, es,\nls, ft)', side='n', dxy=(0.08, 0.02))

L = ['colset OBRA = with ESP | IGU | MAI | MSJ | POC;  colset DIAS = int;',
     'colset ATIV = with INICIO | PRE | FUN | VED | INS | ACB;',
     'colset FUNC = with ENG | MESTRE | PEDR | ELET;  colset EQP = list FUNC;',
     'colset EQUIPE = FUNC timed;  colset CONS = product DIAS * DIAS;',
     'colset PROJ = product OBRA * ATIV * EQP * DIAS timed;',
     'colset HIST = product OBRA * ATIV * DIAS * DIAS;',
     'colset REV = product OBRA * ATIV * DIAS;',
     'colset FOLGA = product OBRA * ATIV * DIAS * DIAS * DIAS;',
     'var o : OBRA;  var a : ATIV;  var eqp : EQP;  var d, n, m, es, lf : DIAS;',
     'fun prox a, ant a: pacote seguinte e anterior;  fun comp a: equipe do pacote a;',
     'fun dur (o, a): dias do pacote a na obra o; PRE 25–30, FUN 70–80, VED e INS 55–60, ACB 40;',
     'fun nova (o, a, eqp, d) = (o, prox a, comp (prox a), dur (o, prox a));',
     'fun revs m = 1`(ESP, ACB, m) ++ ... ++ 1`(POC, ACB, m);',
     'fun max (m, t) = if m > t then m else t;  time (): relógio global;',
     'x = (o, a, eqp, d);  d′ = dur (o, prox a);  ls = lf − d;  ft = ls − es']
decl(g, 'D', L, 2.6, 0.95 - len(L) * 0.167 / 2, fs=10)
done(g, 'eipg_cpn_execucao')
