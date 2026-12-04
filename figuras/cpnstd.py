"""Padrão único das figuras de CPN do E-IPG (rev12).
- lugar: elipse; esquema de cor em itálico, embaixo e à direita do lugar (todas as figuras);
- transição de substituição: borda dupla e etiqueta com o nome do submódulo, como no CPN Tools;
- transição: retângulo desenhado como tabela HTML com portas no meio de cada terço dos lados
  (t1..t3 no topo, b1..b3 na base, l1..l3 à esquerda e r1..r3 à direita), para que nenhum arco
  saia ou chegue pelos cantos;
- arcos retos; inscrição posicionada pelo ponto médio do arco, com deslocamento explícito;
- declarações (colset, var, fun) em quadro de texto dentro da figura."""
import math
import graphviz

OUT = './'
GEO = {}          # geometria dos nós: nome -> (tipo, x, y, w, h)
_cnt = [0]


def fig(name):
    GEO.clear()
    g = graphviz.Digraph(name, format='png', engine='neato')
    g.attr(dpi='220', splines='line', overlap='true', fontname='Helvetica', forcelabels='true', pad='0.15')
    g.attr('node', fontname='Helvetica', fontsize='12', color='black', penwidth='1.2', style='solid',
           fillcolor='white', fixedsize='true')
    g.attr('edge', fontname='Helvetica', fontsize='10', color='black', arrowsize='0.8', penwidth='1.0')
    return g


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def tw(t, fs=10):
    """largura aproximada do texto (pol.)"""
    return max(len(s) for s in t.split('\n')) * fs * 0.0078


def lab(g, n, t, x, y, fs=10, align='CENTER', italic=False):
    s = esc(t).replace('\n', f'<BR ALIGN="{align}"/>')
    if italic:
        s = f'<I>{s}</I>'
    g.node(n, f'<<FONT POINT-SIZE="{fs}">{s}</FONT>>', shape='plaintext', fixedsize='false', width='0.1',
           height='0.1', margin='0', pos=f'{x},{y}!')


def place(g, n, name, cs, x, y, w=1.2, h=0.56, fs=12, dx=0.0, dy=0.0):
    g.node(n, name, shape='ellipse', width=str(w), height=str(h), pos=f'{x},{y}!', fontsize=str(fs))
    GEO[n] = ('P', x, y, w, h)
    # esquema de cor: embaixo, à direita (canto inferior direito do retângulo envolvente)
    lx = x + w / 2 - 0.05 + tw(cs) / 2 + dx
    lab(g, n + '_cs', cs, lx, y - h / 2 - 0.02 + dy, italic=True)


def trans(g, n, name, x, y, w=1.3, h=0.52, guard=None, fs=12):
    s = esc(name).replace('\n', '<BR/>')
    if guard:
        s += f'<BR/><FONT POINT-SIZE="10">{esc(guard)}</FONT>'
    W, H = int(round(w * 72)), int(round(h * 72))
    a = (W - 4) // 3
    b = W - 4 - 2 * a
    m = (H - 4) // 3
    m3 = H - 4 - 2 * m
    def td(port, wd, ht, extra=''):
        p = f' PORT="{port}"' if port else ''
        return f'<TD{p} WIDTH="{wd}" HEIGHT="{ht}" FIXEDSIZE="TRUE"{extra}></TD>'
    rows = ('<TR>' + td(None, 2, 2) + td('t1', a, 2) + td('t2', b, 2) + td('t3', a, 2) + td(None, 2, 2) + '</TR>'
            '<TR>' + td('l1', 2, m) +
            f'<TD PORT="c" COLSPAN="3" ROWSPAN="3" WIDTH="{W - 4}" HEIGHT="{H - 4}" FIXEDSIZE="TRUE">'
            f'<FONT POINT-SIZE="{fs}">{s}</FONT></TD>' + td('r1', 2, m) + '</TR>'
            '<TR>' + td('l2', 2, m) + td('r2', 2, m) + '</TR>'
            '<TR>' + td('l3', 2, m3) + td('r3', 2, m3) + '</TR>'
            '<TR>' + td(None, 2, 2) + td('b1', a, 2) + td('b2', b, 2) + td('b3', a, 2) + td(None, 2, 2) + '</TR>')
    tab = (f'<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="0" BGCOLOR="white" COLOR="black">'
           f'{rows}</TABLE>>')
    g.node(n, tab, shape='plain', fixedsize='false', pos=f'{x},{y}!')
    GEO[n] = ('T', x, y, w, h)


def subst(g, n, name, x, y, module, w=1.6, h=0.6, fs=12, tag_side='b', tag_dx=0.0):
    """transição de substituição no estilo do CPN Tools: borda dupla e etiqueta retangular
    com o nome do submódulo, encostada na borda inferior (tag_side='b') ou superior ('t')."""
    s = esc(name).replace('\n', '<BR/>')
    W, H = int(round(w * 72)), int(round(h * 72))
    a = (W - 4) // 3
    b = W - 4 - 2 * a
    m = (H - 4) // 3
    m3 = H - 4 - 2 * m
    def td(port, wd, ht):
        p = f' PORT="{port}"' if port else ''
        return f'<TD{p} WIDTH="{wd}" HEIGHT="{ht}" FIXEDSIZE="TRUE"></TD>'
    inner = (f'<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="0" COLOR="black" '
             f'WIDTH="{W - 7}" HEIGHT="{H - 7}" FIXEDSIZE="TRUE"><TR><TD WIDTH="{W - 9}" HEIGHT="{H - 9}" '
             f'FIXEDSIZE="TRUE"><FONT POINT-SIZE="{fs}">{s}</FONT></TD></TR></TABLE>')
    rows = ('<TR>' + td(None, 2, 2) + td('t1', a, 2) + td('t2', b, 2) + td('t3', a, 2) + td(None, 2, 2) + '</TR>'
            '<TR>' + td('l1', 2, m) +
            f'<TD PORT="c" COLSPAN="3" ROWSPAN="3" WIDTH="{W - 4}" HEIGHT="{H - 4}" FIXEDSIZE="TRUE" '
            f'CELLPADDING="1">{inner}</TD>' + td('r1', 2, m) + '</TR>'
            '<TR>' + td('l2', 2, m) + td('r2', 2, m) + '</TR>'
            '<TR>' + td('l3', 2, m3) + td('r3', 2, m3) + '</TR>'
            '<TR>' + td(None, 2, 2) + td('b1', a, 2) + td('b2', b, 2) + td('b3', a, 2) + td(None, 2, 2) + '</TR>')
    tab = (f'<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="0" BGCOLOR="white" COLOR="black">'
           f'{rows}</TABLE>>')
    g.node(n, tab, shape='plain', fixedsize='false', pos=f'{x},{y}!')
    GEO[n] = ('T', x, y, w, h)
    # etiqueta do submódulo (substitution tag)
    th = 0.22
    tw_ = max(0.5, len(module) * 9 * 0.0074 + 0.16)
    ty = y - h / 2 - th / 2 + 0.005 if tag_side == 'b' else y + h / 2 + th / 2 - 0.005
    g.node(n + '_tag', f'<<FONT POINT-SIZE="9">{esc(module)}</FONT>>', shape='box', fixedsize='true',
           width=f'{tw_:.3f}', height=f'{th:.3f}', margin='0.02,0.0', penwidth='0.9', style='filled',
           fillcolor='white', pos=f'{x + tag_dx},{ty}!')


def pt(spec):
    """coordenadas (pol.) do ponto de ligação 'no:porta' e a especificação graphviz correspondente"""
    parts = spec.split(':')
    n = parts[0]
    k, x, y, w, h = GEO[n]
    if k == 'P':
        c = parts[1] if len(parts) > 1 else 'c'
        d = {'n': (0, 1), 's': (0, -1), 'e': (1, 0), 'w': (-1, 0), 'ne': (1, 1), 'nw': (-1, 1), 'se': (1, -1),
             'sw': (-1, -1)}[c]
        if d[0] and d[1]:
            f = 1 / math.sqrt(2)
            px, py = x + d[0] * w / 2 * f, y + d[1] * h / 2 * f
        else:
            px, py = x + d[0] * w / 2, y + d[1] * h / 2
        return (px, py), f'{n}:{c}'
    p = parts[1]
    s, i = p[0], int(p[1])
    if s in 'tb':
        a = (w - 4 / 72) / 3
        px = x - w / 2 + 2 / 72 + a * (i - 0.5)
        py = y + h / 2 if s == 't' else y - h / 2
        comp = 'n' if s == 't' else 's'
    else:
        m = (h - 4 / 72) / 3
        py = y + h / 2 - 2 / 72 - m * (i - 0.5)
        px = x - w / 2 if s == 'l' else x + w / 2
        comp = 'w' if s == 'l' else 'e'
    return (px, py), f'{n}:{p}:{comp}'


def arc(g, a, b, t=None, side=None, at=0.5, off=0.06, fs=10, both=False, dxy=(0, 0)):
    """arco de a para b; a inscrição t fica no ponto 'at' do arco, deslocada para 'side'
    (n, s, e, w, ne, nw, se, sw) ou em dxy (pol.)."""
    (x1, y1), sa = pt(a)
    (x2, y2), sb = pt(b)
    kw = dict(dir='both') if both else {}
    g.edge(sa, sb, **kw)
    if t:
        mx, my = x1 + (x2 - x1) * at, y1 + (y2 - y1) * at
        lw = tw(t, fs)
        nl = t.count('\n') + 1
        lh = nl * fs / 72 * 1.2
        dx = dy = 0.0
        if side:
            if 'e' in side:
                dx = off + lw / 2
            if 'w' in side:
                dx = -(off + lw / 2)
            if 'n' in side:
                dy = off + lh / 2
            if 's' in side:
                dy = -(off + lh / 2)
        _cnt[0] += 1
        lab(g, f'_a{_cnt[0]}', t, mx + dx + dxy[0], my + dy + dxy[1], fs=fs)


def decl(g, n, lines, x, y, fs=10, anchor='w'):
    """quadro de declarações; (x, y) é o ponto médio da borda esquerda (anchor='w') ou o centro"""
    rows = ''.join(f'<TR><TD ALIGN="LEFT">{esc(l)}</TD></TR>' for l in lines)
    wid = max(len(l) for l in lines) * fs * 0.0071
    cx = x + wid / 2 if anchor == 'w' else x
    g.node(n, f'<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="0" CELLPADDING="0">{rows}</TABLE>>',
           shape='plaintext', fontsize=str(fs), pos=f'{cx},{y}!', fixedsize='false', margin='0', width='0.1',
           height='0.1')


def done(g, name):
    g.render(OUT + name, cleanup=True)


def arcp(g, a, b, via, t=None, seg=0, side=None, at=0.5, off=0.06, fs=10, dxy=(0, 0)):
    """arco com dobras nos pontos 'via' [(x, y), ...]; a inscrição fica no segmento 'seg' (0 = primeiro)"""
    (x1, y1), sa = pt(a)
    (x2, y2), sb = pt(b)
    pts = [(x1, y1)] + list(via) + [(x2, y2)]
    names = [sa]
    for vx, vy in via:
        _cnt[0] += 1
        n = f'_v{_cnt[0]}'
        g.node(n, '', shape='point', width='0.001', height='0.001', pos=f'{vx},{vy}!', style='invis')
        names.append(n)
    names.append(sb)
    for i in range(len(names) - 1):
        kw = {}
        if i < len(names) - 2:
            kw['arrowhead'] = 'none'
            kw['headclip'] = 'false'
        if i > 0:
            kw['tailclip'] = 'false'
        g.edge(names[i], names[i + 1], **kw)
    if t:
        (sx1, sy1), (sx2, sy2) = pts[seg], pts[seg + 1]
        mx, my = sx1 + (sx2 - sx1) * at, sy1 + (sy2 - sy1) * at
        lw = tw(t, fs)
        lh = (t.count('\n') + 1) * fs / 72 * 1.2
        dx = dy = 0.0
        if side:
            if 'e' in side:
                dx = off + lw / 2
            if 'w' in side:
                dx = -(off + lw / 2)
            if 'n' in side:
                dy = off + lh / 2
            if 's' in side:
                dy = -(off + lh / 2)
        _cnt[0] += 1
        lab(g, f'_a{_cnt[0]}', t, mx + dx + dxy[0], my + dy + dxy[1], fs=fs)
