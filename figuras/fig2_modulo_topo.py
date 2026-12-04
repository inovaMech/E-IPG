from cpnstd import *

g = fig('topo')
# transições de substituição no estilo do CPN Tools: borda dupla e etiqueta com o nome do submódulo
subst(g, 'R', 'Rastreabilidade', 3.25, 2.25, 'Rastreabilidade', w=2.2, h=0.6)
place(g, 'p1', 'ETI, ATV', 'ELEM', 1.0, 1.2, w=1.3)
place(g, 'p2', 'REQ, VER, EVD', 'ELEM', 5.565, 1.2, w=1.6)
subst(g, 'X', 'Execução', 1.0, 0.25, 'Execução', w=1.5, h=0.6)
place(g, 'p3', 'Término previsto', 'DIAS', 3.2, 0.25, w=1.6)
subst(g, 'P4', 'Alteração contratual', 5.55, 0.25, 'Alteração contratual', w=2.1, h=0.6)
# arcos ligados a transições de substituição: sem inscrição (Jensen e Kristensen, 2009)
arc(g, 'R:b1', 'p1:n')
arc(g, 'R:b3', 'p2:n')
arc(g, 'p1:s', 'X:t2', both=True)      # arco duplo: leitura sem consumo
arc(g, 'p2:s', 'P4:t2', both=True)
arc(g, 'X:r2', 'p3:w')
arc(g, 'p3:e', 'P4:l2')
decl(g, 'D', ['colset ELEM = product ID * TIPO * STATUS;  colset DIAS = int;  (ID, TIPO e STATUS: Figura 3)'],
     3.25, -0.62, fs=10, anchor='c')
done(g, 'eipg_cpn_hierarquia')
