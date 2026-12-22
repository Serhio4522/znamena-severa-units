import sys, re, html, json, math
import xml.etree.ElementTree as ET
sys.path.insert(0, '.')
from units_data import U, SCHEMES, stats

src = sys.argv[1]; out_html = sys.argv[2]; out_drawio = sys.argv[3]
s = open(src, encoding='utf8').read()
cfg = json.loads(html.unescape(re.search(r'data-mxgraph="([^"]*)"', s).group(1)))
root = ET.fromstring(cfg['xml'])

COLW, NODEW, GAPY, X0 = 270, 245, 16, 30
FAMILY_COL = {'#F7FAFC': '#4A5568', '#EBF8FF': '#2B6CB0', '#E6FFFA': '#2C7A7B', '#FFF5F5': '#C53030'}
MARK = {  # fill, stroke, label
 'A': ('#2F855A', '#1C4532', 'Я'), 'E': ('#E53E3E', '#742A2A', 'В'), 'F': ('#63B3ED', '#2A4365', 'С'),
 'S': ('#76E4F7', '#0987A0', 'Щ'), 'T': ('#975A16', '#5F370E', 'Л'), 'N': ('#A0AEC0', '#2D3748', 'Н'),
 'B': ('#68D391', '#22543D', 'З'), 'X': ('#FAF089', '#975A16', '×'), 'R': ('#F6AD55', '#C05621', 'О'),
 'C': ('#B7791F', '#5F370E', 'К'), 'I': ('#D6BCFA', '#553C9A', 'И'), 'K': ('#FEB2B2', '#742A2A', '†'),
 'H': ('#4A5568', '#1A202C', '?'),
}
LEGEND = [('A', 'юнит со способностью'), ('E', 'враг'), ('F', 'союзник'), ('S', 'союзник со щитом'), ('X', 'клетка, куда встаёт'),
          ('T', 'ловушка'), ('N', 'сеть'), ('B', 'зверь'), ('R', 'огонь'), ('C', 'катапульта'), ('I', 'иллюзия'), ('K', 'убитый враг'), ('H', 'невидимый')]

def text(v): return re.sub(r'<[^>]+>', '', html.unescape(v or '')).strip()

def node_html(name, tier, color):
    e = U[name]; st = stats(name, tier)
    ab, desc, sch = e[1], e[2], e[3]
    rng = 'ближний' if st['range'] == 1 else str(st['range'])
    h = (f'<div style="text-align:center;font-size:13px"><b>{html.escape(name)}</b></div>'
         f'<div style="font-size:10px;color:#2D3748;text-align:center;margin:2px 0 4px">'
         f'ОЗ <b>{st["hp"]}</b> · Атк <b>{st["atk"]}</b> · Брн <b>{st["def"]}</b> · Иниц <b>{st["ini"]}</b><br>'
         f'Лвк <b>{st["agi"]}</b> · Ход <b>{st["move"]}</b> · Дальн. <b>{rng}</b></div>'
         f'<div style="font-size:10.5px;text-align:left;border-top:1px solid {color};padding-top:3px">')
    if ab: h += f'<b style="color:{color}">{html.escape(ab)}.</b> '
    h += html.escape(desc)
    if sch: h += f'<br><i style="color:#718096">Схема {sch}</i>'
    return h + '</div>'

def node_height(name):
    e = U[name]; n = len(e[1]) + len(e[2]) + (10 if e[3] else 0)
    return 64 + 13 * math.ceil(n / 40) + (8 if e[3] else 0)

def hex_page(d, cells, top, pagew):
    """Append scheme cards below the tree. Returns new bottom."""
    used = []
    for c in cells.values():
        n = c['name']
        if n in U and U[n][3] and U[n][3] not in used: used.append(U[n][3])
    used.sort(key=lambda k: (k[0], int(k[1:])))
    parent = d.find('.//root')
    nid = [10000]
    def add(value, style, x, y, w, h, vertex=True, **kw):
        nid[0] += 1; cid = 'g%d' % nid[0]
        el = ET.SubElement(parent, 'mxCell', {'id': cid, 'parent': '1', 'value': value, 'style': style, **({'vertex': '1'} if vertex else {'edge': '1'}), **kw})
        g = ET.SubElement(el, 'mxGeometry', {'as': 'geometry', **({'x': str(x), 'y': str(y), 'width': str(w), 'height': str(h)} if vertex else {'relative': '1'})})
        return cid
    add('Как работают способности на поле боя', 'text;html=1;align=center;fontSize=20;fontStyle=1;fontColor=#1A202C;fontFamily=Noto Sans,Arial,sans-serif;', 30, top, pagew - 60, 32)
    y = top + 40
    # legend
    lx = 30
    for k, label in LEGEND:
        f, st, l = MARK[k]
        add(l, f'shape=hexagon;perimeter=hexagonPerimeter2;html=1;fillColor={f};strokeColor={st};fontColor=#FFFFFF;fontStyle=1;fontSize=10;size=0.25;', lx, y, 26, 22)
        add(label, 'text;html=1;align=left;verticalAlign=middle;fontSize=10;fontColor=#2D3748;', lx + 29, y, 115, 22)
        lx += 148
        if lx > pagew - 150: lx = 30; y += 28
    y += 40
    CW, CH, PER = 360, 245, max(1, (pagew - 40) // 370)
    HW, HH = 44, 48
    for i, key in enumerate(used):
        title, marks, arrows, cap = SCHEMES[key]
        cx = 30 + (i % PER) * 370; cy = y + (i // PER) * (CH + 14)
        add('', 'rounded=1;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E0;arcSize=4;', cx, cy, CW, CH)
        add(f'<b>{key}</b>. {html.escape(title)}', 'text;html=1;align=left;fontSize=12;fontColor=#1A202C;spacingLeft=6;', cx + 4, cy + 4, CW - 8, 22)
        ids = {}
        gx0 = cx + (CW - (HW * 7 + HW / 2)) / 2; gy0 = cy + 30
        for c in range(7):
            for r in range(3):
                x = gx0 + c * HW + (HW / 2 if r % 2 else 0); yy = gy0 + r * HH * 0.75
                m = marks.get((c, r))
                if m:
                    f, st, l = MARK[m]; style = f'shape=hexagon;perimeter=hexagonPerimeter2;direction=south;html=1;fillColor={f};strokeColor={st};fontColor=#FFFFFF;fontStyle=1;fontSize=12;size=0.25;'
                else:
                    l = ''; style = 'shape=hexagon;perimeter=hexagonPerimeter2;direction=south;html=1;fillColor=#EDF2F7;strokeColor=#A0AEC0;size=0.25;'
                ids[(c, r)] = add(l, style, round(x, 1), round(yy, 1), HW, HH)
        for j, arw in enumerate(arrows):
            a, b, lab = arw[:3]; off = arw[3] if len(arw) > 3 else (-26 if j % 2 == 0 else 26)
            eid = add(html.escape(lab), 'edgeStyle=none;html=1;endArrow=block;endFill=1;strokeColor=#C53030;strokeWidth=2;dashed=1;fontSize=10;fontColor=#C53030;fontStyle=1;labelBackgroundColor=#FFFFFF;',
                0, 0, 0, 0, vertex=False, source=ids[a], target=ids[b])
            geo = parent.find(f"mxCell[@id='{eid}']/mxGeometry")
            ET.SubElement(geo, 'mxPoint', {'as': 'offset', 'x': '0', 'y': str(off)})
        add(html.escape(cap), 'text;html=1;align=left;verticalAlign=top;whiteSpace=wrap;fontSize=11;fontColor=#2D3748;spacingLeft=6;spacingRight=6;', cx + 4, cy + 162, CW - 8, 80)
    rows = math.ceil(len(used) / PER)
    return y + rows * (CH + 14) + 20

missing = []
for d in root.findall('diagram'):
    cells_el = d.findall('.//mxCell')
    by = {c.get('id'): c for c in cells_el}
    verts = {c.get('id'): {'el': c, 'name': text(c.get('value'))} for c in cells_el if c.get('vertex') == '1'}
    edges = [(c.get('source'), c.get('target')) for c in cells_el if c.get('edge') == '1']
    kids = {}
    for a, b in edges: kids.setdefault(a, []).append(b)
    units = {i: v for i, v in verts.items() if v['el'].get('style', '').startswith('rounded=1')}
    for v in units.values():
        g = v['el'].find('mxGeometry'); v['tier'] = round((float(g.get('x')) - 40) / 205) - 1
        if v['name'] not in U: missing.append(v['name'])
    targets = {b for a, b in edges}
    root_id = [i for i in units if i not in targets][0]
    # layout: leaves stacked by DFS order, parents centred on children
    ycur = [130]
    def place(i):
        v = units[i]; h = node_height(v['name']); v['h'] = h
        ch = [k for k in kids.get(i, []) if k in units]
        ch.sort(key=lambda k: float(units[k]['el'].find('mxGeometry').get('y')))
        if not ch:
            v['y'] = ycur[0]; ycur[0] += h + GAPY
        else:
            for k in ch: place(k)
            top = units[ch[0]]['y']; bot = units[ch[-1]]['y'] + units[ch[-1]]['h']
            v['y'] = max((top + bot) / 2 - h / 2, 0)
    place(root_id)
    pagew = X0 + 6 * COLW + 20
    for i, v in units.items():
        el = v['el']; g = el.find('mxGeometry')
        style = el.get('style'); fill = re.search(r'fillColor=(#[0-9A-Fa-f]+)', style).group(1)
        col = FAMILY_COL.get(fill.upper(), '#2D3748')
        style = re.sub(r'align=center;verticalAlign=middle;', 'align=center;verticalAlign=top;', style)
        el.set('style', style); el.set('value', node_html(v['name'], v['tier'], col))
        g.set('x', str(X0 + (v['tier'] + 1) * COLW)); g.set('y', str(round(v['y'], 1)))
        g.set('width', str(NODEW)); g.set('height', str(v['h']))
    for i, v in verts.items():
        if i in units: continue
        g = v['el'].find('mxGeometry'); n = v['name']
        m = re.match(r'Тир (-?\d+)', n)
        if m:
            t = int(m.group(1)); g.set('x', str(X0 + (t + 1) * COLW)); g.set('width', str(NODEW))
        else:
            g.set('x', '30'); g.set('width', str(pagew - 60))
            if g.get('y') == '50':
                v['el'].set('value', html.escape(n) + ' · ОЗ, атака, броня, инициатива, ловкость, ход, дальность и способности (черновик)')
    for c in cells_el:
        if c.get('edge') == '1':
            g = c.find('mxGeometry')
            if g is not None:
                for arr in g.findall('Array'): g.remove(arr)
    tree_bottom = max(v['y'] + v['h'] for v in units.values()) + 40
    bottom = hex_page(d, units, tree_bottom, pagew)
    gm = d.find('mxGraphModel'); gm.set('pageWidth', str(pagew)); gm.set('pageHeight', str(int(bottom + 40)))

def beast_page():
    from units_data import BEASTS
    d = ET.SubElement(root, 'diagram', {'name': '6. Приручённые звери', 'id': 'page6_beasts'})
    pagew = X0 + 4 * COLW + 40
    gm = ET.SubElement(d, 'mxGraphModel', {'dx': '1240', 'dy': '845', 'grid': '1', 'gridSize': '10', 'guides': '1', 'tooltips': '1', 'connect': '1',
        'arrows': '1', 'fold': '1', 'page': '1', 'pageScale': '1', 'pageWidth': str(pagew), 'pageHeight': '1000', 'math': '0', 'shadow': '0'})
    rt = ET.SubElement(gm, 'root')
    ET.SubElement(rt, 'mxCell', {'id': '0'}); ET.SubElement(rt, 'mxCell', {'id': '1', 'parent': '0'})
    nid = [0]
    F = 'fontFamily=Noto Sans,Arial,sans-serif;'
    def add(value, style, x, y, w, h, vertex=True, **kw):
        nid[0] += 1; cid = 'b%d' % nid[0]
        el = ET.SubElement(rt, 'mxCell', {'id': cid, 'parent': '1', 'value': value, 'style': style, **({'vertex': '1'} if vertex else {'edge': '1'}), **kw})
        ET.SubElement(el, 'mxGeometry', {'as': 'geometry', **({'x': str(x), 'y': str(round(y, 1)), 'width': str(w), 'height': str(h)} if vertex else {'relative': '1'})})
        return cid
    add('Приручённые звери', 'text;html=1;align=center;verticalAlign=middle;whiteSpace=wrap;fontSize=22;fontStyle=1;fontColor=#1A202C;' + F, 30, 18, pagew - 60, 34)
    rule = ('<b>Без дрессировщика</b> у пойманного зверя одна ветка: он просто становится больше и сильнее, новых умений нет (серые карточки).<br>'
            '<b>Дрессировщик в отряде</b> открывает зверям ветки с навыками (фиолетовые карточки с пунктиром) и даёт +50% опыта. '
            'Для чудовищ (драконы, гидры) то же делает <b>Хозяин чудовищ</b>.<br>'
            'Ловят зверей Укротитель, Псарь и Повелитель стаи (волки, кабаны), Дрессировщик (медведь, лось), Хозяин чудовищ (дракон, гидра). '
            'Если дрессировщик ушёл из отряда, изученные навыки остаются, но новые ветки не открываются.')
    add(rule, 'rounded=1;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;spacing=10;fontSize=12;fontColor=#2D3748;fillColor=#FFFAF0;strokeColor=#DD6B20;arcSize=6;' + F, 30, 60, pagew - 60, 96)
    PLAIN = 'rounded=1;whiteSpace=wrap;html=1;align=center;verticalAlign=top;fillColor=#EDF2F7;strokeColor=#718096;strokeWidth=1.5;arcSize=8;spacingLeft=4;spacingRight=4;fontColor=#1A202C;' + F
    TRAIN = 'rounded=1;whiteSpace=wrap;html=1;align=center;verticalAlign=top;fillColor=#FAF5FF;strokeColor=#6B46C1;strokeWidth=2;dashed=1;arcSize=8;spacingLeft=4;spacingRight=4;fontColor=#1A202C;' + F
    E_PLAIN = 'edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#718096;strokeWidth=1.8;endArrow=block;endFill=1;exitX=1;exitY=0.5;entryX=0;entryY=0.5;'
    E_TRAIN = ('edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#6B46C1;strokeWidth=1.8;dashed=1;endArrow=block;endFill=1;exitX=1;exitY=0.5;entryX=0;entryY=0.5;'
               'fontSize=9;fontStyle=1;fontColor=#6B46C1;labelBackgroundColor=#FFFFFF;' + F)
    colx = lambda t: X0 + (t - 1) * COLW
    for t in range(1, 5):
        add(f'Тир {t}', 'text;html=1;align=center;verticalAlign=middle;fontSize=12;fontStyle=1;fontColor=#4A5568;' + F, colx(t), 168, NODEW, 24)
    y = 200; allnames = {}
    for tree in BEASTS:
        info = {n: {'tier': t, 'parent': p, 'needs': nd} for n, t, p, nd in tree}
        kids = {}
        for n, v in info.items():
            if v['parent']: kids.setdefault(v['parent'], []).append(n)
        ycur = [y]
        def place(n):
            v = info[n]; v['h'] = node_height(n) + (16 if v['needs'] else 0)
            ch = kids.get(n, [])
            if not ch:
                v['y'] = ycur[0]; ycur[0] += v['h'] + GAPY
            else:
                for k in ch: place(k)
                top = info[ch[0]]['y']; bot = info[ch[-1]]['y'] + info[ch[-1]]['h']
                v['y'] = max((top + bot) / 2 - v['h'] / 2, y)
        rootn = tree[0][0]; place(rootn)
        ids = {}
        for n, v in info.items():
            col = '#6B46C1' if v['needs'] else '#4A5568'
            h = node_html(n, v['tier'], col)
            if v['needs']:
                badge = f'<div style="font-size:9.5px;color:#FFFFFF;background:#6B46C1;border-radius:3px;text-align:center;margin:0 0 3px">нужен {html.escape(v["needs"])} в отряде</div>'
                h = h.replace('<div style="font-size:10.5px', badge + '<div style="font-size:10.5px', 1)
            ids[n] = add(h, TRAIN if v['needs'] else PLAIN, colx(v['tier']), v['y'], NODEW, v['h'])
            allnames[n] = {'name': n}
        for n, v in info.items():
            if v['parent']:
                add('', E_TRAIN if v['needs'] else E_PLAIN, 0, 0, 0, 0, vertex=False, source=ids[v['parent']], target=ids[n])
        bottom = max(v['y'] + v['h'] for v in info.values())
        y = bottom + 22
        add('', 'line;strokeWidth=1;html=1;strokeColor=#CBD5E0;dashed=1;', 30, y - 12, pagew - 60, 4)
    # reuse the scheme cards, ids must not clash with b*
    end = hex_page(d, allnames, y + 20, pagew)
    gm.set('pageHeight', str(int(end + 40)))

beast_page()
if missing: print('MISSING DATA:', missing); sys.exit(1)
xml = ET.tostring(root, encoding='unicode')
open(out_drawio, 'w', encoding='utf8').write(xml)
cfg2 = {'highlight': '#0000ff', 'nav': True, 'resize': True, 'toolbar': 'pages zoom layers lightbox', 'page': 0, 'xml': xml}
page = ('<!DOCTYPE html>\n<html><head><meta charset="utf-8"/><title>Знамёна Севера — ветки юнитов и способности</title></head>\n<body>\n'
        '<div class="mxgraph" style="max-width:100%;border:1px solid transparent;" data-mxgraph="' + html.escape(json.dumps(cfg2, ensure_ascii=False), quote=True) + '"></div>\n'
        '<script type="text/javascript" src="https://viewer.diagrams.net/js/viewer-static.min.js"></script>\n</body></html>\n')
open(out_html, 'w', encoding='utf8').write(page)
print('ok', len(xml), 'bytes xml')
