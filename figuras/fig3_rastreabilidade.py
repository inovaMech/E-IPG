from cpnstd import *

g = fig('rastr')
place(g, 'P', 'Candidatas', 'REL', 0.9, 0.95, w=1.35)
trans(g, 'T1', 'Registrar', 3.2, 1.9, w=1.75, h=0.62, guard='[regra (e, r, f)]')
place(g, 'R', 'Relações', 'REL', 5.6, 1.9, w=1.2)
place(g, 'E', 'Elementos', 'ELEM', 3.2, 0.95, w=1.3)
trans(g, 'T2', 'Rejeitar', 3.2, 0.0, w=1.75, h=0.62, guard='[not (regra (e, r, f))]')
place(g, 'J', 'Rejeitadas', 'REL', 5.6, 0.0, w=1.3)
arc(g, 'P:n', 'T1:l2', 'r', side='nw', at=0.45)
arc(g, 'P:s', 'T2:l2', 'r', side='sw', at=0.45)
arc(g, 'T1:r2', 'R:w', 'r', side='n')
arc(g, 'T2:r2', 'J:w', 'r', side='n')
arc(g, 'E:n', 'T1:b2', "1`e ++ 1`f", side='w', both=True)
arc(g, 'E:s', 'T2:t2', "1`e ++ 1`f", side='w', both=True)
L = ['colset ID = string;  colset RELACAO = string;  colset STATUS = with C | R | H | I;',
     'colset TIPO = with NEC | REQ | VER | ETI | ATV | BIM | EV | EVD | DEC;',
     'colset ELEM = product ID * TIPO * STATUS;',
     'colset REL = product ID * ID * RELACAO * ID * STATUS;',
     'var e, f : ELEM;  var r : REL;',
     'val REGRAS = [(NEC, "DERIVA", REQ), (VER, "VERIFICA", REQ), (ETI, "ATENDE", REQ),',
     '   (ETI, "DECOMPÕE-SE", ATV), (ETI, "MATERIALIZA-SE", BIM), (EV, "AFETA", REQ),',
     '   (EV, "EVIDENCIADO-POR", EVD), (EV, "DECIDIDO-POR", DEC)];',
     'fun regra (e, r, f) = #1 e = #2 r andalso #1 f = #4 r',
     '   andalso mem REGRAS (#2 e, #3 r, #2 f);']
decl(g, 'D', L, 3.25, -1.32, fs=10, anchor='c')
done(g, 'eipg_cpn_rastreabilidade')
