import sys, re, html, json, math, os, time, glob, base64, struct
from pathlib import Path
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units_data import SCHEMES as SCH0
import units_v7 as V

src, out_html = sys.argv[1], sys.argv[2]
out_drawio = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else None
LIVE = '--live' in sys.argv

s = open(src, encoding='utf8').read()
srcroot = ET.fromstring(json.loads(html.unescape(re.search(r'data-mxgraph="([^"]*)"', s).group(1)))['xml'])

COLW, NODEW, GAPY, X0 = 270, 245, 14, 30
F = 'fontFamily=Noto Sans,Arial,sans-serif;'
MARK = {
 'A': ('#2F855A', '#1C4532', 'Я'), 'E': ('#E53E3E', '#742A2A', 'В'), 'F': ('#63B3ED', '#2A4365', 'С'),
 'S': ('#76E4F7', '#0987A0', 'Щ'), 'T': ('#975A16', '#5F370E', 'Л'), 'N': ('#A0AEC0', '#2D3748', 'Н'),
 'B': ('#68D391', '#22543D', 'З'), 'X': ('#FAF089', '#975A16', '×'), 'R': ('#F6AD55', '#C05621', 'О'),
 'C': ('#B7791F', '#5F370E', 'К'), 'I': ('#D6BCFA', '#553C9A', 'И'), 'K': ('#FEB2B2', '#742A2A', '†'),
 'H': ('#4A5568', '#1A202C', '?'), 'Z': ('#FED7D7', '#E53E3E', '·'), 'G': ('#A0AEC0', '#4A5568', '●'),
 'W': ('#BEE3F8', '#2B6CB0', '❄'), 'P': ('#C3DAFE', '#4C51BF', '✦'), 'U': ('#E2E8F0', '#4A5568', '☠'),
}
LEGEND_EXTRA = [('W', 'лёд'), ('P', 'дух'), ('U', 'скелет'), ('D', 'сюда придёт удар')]
MARK['D'] = ('#FEFCBF', '#D69E2E', '')
# warning triangle with «!» inside; direction=north keeps the text upright (rotation would turn the «!» too)
WARN = 'triangle;direction=north;html=1;fillColor=#E53E3E;strokeColor=#9B2C2C;strokeWidth=1;fontColor=#FFFFFF;fontStyle=1;fontSize={fs};verticalAlign=bottom;align=center;spacingBottom={sb};'
def warn(p, x, y, w, h, fs=11):
    p.add('!', WARN.format(fs=fs, sb=-2 if fs > 9 else -3), x, y, w, h)  # shown only where a scheme uses them
LEGEND = [('A', 'юнит со способностью'), ('E', 'враг'), ('F', 'союзник'), ('S', 'союзник со щитом'), ('X', 'клетка, куда встаёт'),
          ('T', 'ловушка'), ('N', 'сеть'), ('B', 'зверь'), ('R', 'огонь'), ('C', 'катапульта'), ('I', 'иллюзия'), ('K', 'убитый враг'),
          ('H', 'невидимый'), ('Z', 'зона контроля'), ('G', 'куда падает камень')]

SCHEMES = dict(SCH0)
SCHEMES.update({
 'S15': ('Бумеранг', {(0,1):'A',(1,0):'E',(2,0):'X',(3,1):'E',(1,2):'X',(2,2):'E'}, [((0,1),(3,1),'петлёй: туда верхом, назад низом',-52)], 'Летит петлёй: цель получает полный удар, враги на клетках петли 60%. По прямой между ними не бьёт. Пойманный бумеранг усиливает следующий бросок.'),
 # Великан (D = клетка, куда придёт удар; 'E!' = враг в такой клетке)
 'G1': ('Удар дубиной (с замахом)', {(2,1):'A',(3,0):'E!',(3,1):'D!',(3,2):'F!',(5,1):'E',(0,1):'F'},
        [((3,1),(5,1),'успел отойти',-26)], 'Ход 1: великан замахивается, 3 клетки перед ним помечаются ⚠, их видят все. Ход 2: 100 урона всем, кто остался в них, и своим тоже. Враг справа успел уйти.'),
 'G2': ('Прыжок пузом', {(3,1):'A',(3,0):'E',(4,1):'E',(3,2):'E',(2,1):'F',(6,1):'E'}, [],
        'Бьёт всех врагов на соседних клетках, своих не задевает. Враги с Лвк ниже 6 получают больше. У Груды мышц прыжок ещё и замедляет.'),
 'G3': ('Провокация и Злой прыжок', {(3,1):'A',(1,1):'E',(5,1):'E',(4,0):'E',(2,2):'F'},
        [((1,1),(3,1),'бьёт его',-26),((5,1),(3,1),'бьёт его',26)], 'Враги в радиусе 2 тратят ход на удар по великану. У Вожака великанов после их ударов он сразу прыгает на всех вокруг, не тратя хода.'),
 'G4': ('Катящийся камень', {(0,1):'A',(2,1):'E',(4,1):'E',(5,1):'E'},
        [((0,1),(5,1),'100% → 80% → 60%',-26)], 'Камень катится по прямой и бьёт каждого на пути. Каждая следующая цель получает на 20% меньше предыдущей. Своих тоже задевает.'),
 'G5': ('Валун', {(0,1):'A',(4,1):'G',(4,0):'E',(5,1):'E',(3,1):'E',(4,2):'F',(6,1):'E'},
        [((0,1),(4,1),'3 клетки',-26)], 'Валун падает в выбранную клетку: 55 урона всем на ней и вокруг (радиус 1). Дальний враг не задет.'),
 # Долина великанов (предложение): шаман и мамонт
 'V2': ('Ещё раз!', {(1,1):'A',(3,1):'F',(5,1):'E'}, [((1,1),(3,1),'ходит снова',-26),((3,1),(5,1),'второй удар',26)],
        'Союзник, который уже ходил в этом круге, получает ещё один ход: может дойти и ударить снова.'),
 'V3': ('Снежная буря', {(0,1):'A',(4,1):'W',(3,1):'W',(5,1):'E',(4,0):'W',(5,0):'W',(4,2):'E',(5,2):'W'}, [((0,1),(4,1),'до 4 клеток',-26)],
        'Снежная буря стоит 2 хода. Враги внутри теряют здоровье в начале хода и проходят на 2 клетки меньше. Своих не трогает.'),
 'V4': ('Разбег мамонта', {(0,1):'A',(2,1):'E',(3,1):'E',(4,1):'X',(2,0):'D',(3,2):'D'}, [((0,1),(4,1),'насквозь',-26)],
        'Бежит по прямой и бьёт каждого на пути. Врагов раскидывает на соседние клетки. Простой Мамонт останавливается у первого врага.'),
 'V5': ('Бросок через себя', {(1,1):'D',(3,1):'A',(4,1):'E!',(1,0):'E'}, [((4,1),(1,1),'через спину',-34)],
        'Мамонт поддевает соседа бивнями и кидает за спину. Упавший пропускает ход. У Грозы ущелья достаётся и тем, кто стоял рядом с местом падения.'),
 'V6': ('Живая стена', {(3,1):'A',(2,1):'F',(2,0):'F',(2,2):'F',(6,1):'E'}, [((6,1),(3,1),'стрела не проходит',-26)],
        'Союзник прямо за мамонтом закрыт от стрел. От чар и камней великанов мамонт не спасает. У Ходячей крепости закрыты трое.'),
 # Колдун: сильнейшие чары
 'K1': ('Огненный дождь', {(0,1):'A',(4,1):'E',(3,1):'R',(5,1):'R',(4,0):'R',(5,0):'E',(4,2):'R',(5,2):'R',(3,0):'R',(3,2):'E'},
        [((0,1),(4,1),'до 5 клеток',-26)], 'Огонь падает на выбранную клетку и всё вокруг в радиусе 2: 90% урона каждому врагу, клетки горят 2 хода. Своих не задевает. Перезарядка 2 хода.'),
 'K2': ('Ледяная стена', {(1,1):'A',(3,0):'W',(3,1):'W',(3,2):'W',(5,1):'E',(5,0):'E',(0,1):'F'},
        [((5,1),(3,1),'не пройти',-26)], 'Стена льда из 3 клеток на 2 хода. Сквозь неё нельзя пройти и выстрелить: враг идёт в обход, стрелки за стеной в безопасности.'),
 'K3': ('Жатва душ', {(3,1):'A',(1,1):'K',(5,1):'K',(4,0):'E',(2,2):'F'},
        [((1,1),(3,1),'+10% урона',-26),((5,1),(3,1),'+15% ОЗ',26)], 'Каждая смерть в радиусе 3, чужая или своя, даёт +10% урона и лечит 15% ОЗ. До 5 раз за бой.'),
 'K4': ('Круг духов', {(1,1):'A',(2,0):'P',(2,2):'P',(5,1):'E',(5,0):'E'},
        [((2,0),(5,0),'+20% урона',-26)], 'Раз за бой рядом появляются 2 Огонька (или 1 Призрак) и сразу ходят. Пока заклинатель жив, все духи отряда +20% урона.'),
 'K5': ('Бессмертие лича', {(2,1):'K',(4,1):'U',(5,0):'U',(6,1):'E'},
        [((4,1),(2,1),'жив скелет → встаёт',-26)], 'Лич погиб, но тело на клетке. Пока жив хоть один его Скелет, через 2 хода встаёт с 50% ОЗ. Убейте сначала скелетов.'),
 'S17': ('Крюк', {(0,1):'A',(3,1):'E',(4,0):'X'}, [((0,1),(4,0),'в обход щита',-28),((4,0),(3,1),'в спину',30)], 'Враг держит щит перед собой, а крюковой бумеранг огибает его и бьёт сзади. Мастер крюка подтягивает цель, срыватель уносит её щит.'),
 'S18': ('Ястреб', {(0,1):'A',(4,1):'X',(3,1):'E',(5,1):'E',(6,1):'T',(4,0):'E',(4,2):'R'}, [((5,1),(6,1),'в капкан',-28),((3,1),(2,1),'',)], 'Ястреб кружит над точкой и бросается вниз. Враги рядом отскакивают прочь: в капкан, огонь или воду.'),
 'S16': ('Вихрь', {(3,1):'A',(1,1):'E',(5,1):'E',(2,0):'E',(4,2):'F'}, [], 'Бумеранг облетает круг ровно в 2 клетках от метателя и бьёт всех врагов на нём. Союзников и тех, кто вплотную, не задевает.'),
 'T1': ('Знамя', {(3,1):'A',(2,1):'F',(4,1):'F',(3,0):'F',(4,2):'F',(2,2):'F'}, [], 'Союзники вокруг знаменосца крепче и не бегут от страха. Знамя князя действует на 3 клетки.'),
 'C1': ('Исцеление', {(1,1):'A',(4,1):'F',(6,1):'E'}, [((1,1),(4,1),'лечит 25%',-28)], 'Лекарь лечит соседа, целитель на 3 клетки. Святитель раз за бой поднимает павшего.'),
 'C2': ('Набат', {(3,1):'A',(1,1):'F',(5,1):'F',(4,0):'E',(4,2):'E'}, [], 'Колокол ускоряет союзников. Набат ускоряет весь отряд и оглушает нежить рядом.'),
 'C3': ('Немота и печать молчания', {(1,1):'A',(4,1):'E',(5,0):'E',(5,1):'E'}, [((1,1),(4,1),'немота',-28)], 'Маг-цель не колдует 2 хода. Печать молчания глушит и магов рядом с целью.'),
 'S2': ('Налёт', {(0,1):'A',(3,1):'X',(5,1):'E'}, [((0,1),(3,1),'подбежал'),((3,1),(5,1),'выстрел'),((3,1),(1,2),'отбежал')], 'Налётчик подбегает, стреляет и отбегает за один ход.'),
 'S8': ('Топот', {(0,1):'A',(2,1):'E',(3,1):'E',(5,1):'X'}, [((0,1),(5,1),'сквозь строй')], 'Буря степи проходит насквозь, раня каждого. Сабельник после разгона отбрасывает цель.'),
 'S12': ('Навесной бросок и тяжёлый камень', {(0,1):'A',(1,1):'F',(2,1):'S',(4,1):'E',(5,1):'X'}, [((0,1),(4,1),'по дуге через своих',-28),((4,1),(5,1),'отброс',28)], 'Камень летит по дуге над союзниками. Тяжёлый камень отбрасывает цель, валун ломает щит.'),
 'S13': ('Град камней', {(0,1):'A',(4,1):'G',(3,1):'G',(5,1):'E',(4,0):'E',(4,2):'G',(3,0):'G'}, [((0,1),(4,1),'до 4 клеток',-28)], 'Камни падают в область радиусом 1. Мастер града бьёт радиусом 2 и замедляет.'),
 'S14': ('Рикошет', {(0,1):'A',(3,1):'E',(4,0):'E',(5,1):'E'}, [((0,1),(3,1),'100%',-28),((3,1),(4,0),''),((4,0),(5,1),'')], 'Камень бьёт цель (100%) и отскакивает в соседнего врага (60%). У мастера пращи до 2 отскоков: 70% и 50%.'),
 'P8': ('Казнь', {(2,1):'A',(3,1):'E'}, [((2,1),(3,1),'ОЗ < 25%')], 'Цель с ОЗ ниже 25% погибает сразу (у верховного палача 30%). Босс вместо этого получает ×2.'),
 'P9': ('Щиты для всех', {(3,1):'A',(2,0):'S',(4,1):'S',(5,1):'S',(1,1):'S',(3,2):'S'}, [], 'Все союзники в радиусе 2 получают щит на 1 удар.'),
 'P10': ('Таран', {(0,1):'A',(1,0):'S',(4,1):'E',(3,1):'X'}, [((0,1),(3,1),'рывок 3'),((3,1),(4,1),'110%')], 'Союзник у пути получает щит. Кто бьёт таранщика вплотную, получает 25% своего урона.'),
 'P6': ('Прикрытие и телохранитель', {(2,1):'A',(3,1):'F',(5,1):'E'}, [((5,1),(3,1),'удар'),((2,1),(3,1),'вышел вперёд',30)], 'Один подопечный, только справа или слева. Защитник выходит вперёд и принимает ближний удар на себя. От стрел и чар не закрывает.'),
 'S10': ('Рёв и защита медведя', {(3,1):'B',(2,1):'A',(4,1):'E',(3,0):'E',(4,0):'E',(3,2):'E',(0,1):'E'}, [((0,1),(2,1),'удар по ловцу → принял медведь',-28)], 'Рёв может оглушить всех соседей. Медведь-страж стоит справа или слева от ловца и принимает ближние удары по нему.'),
 'P5': ('Копьё, алебарда, пики', {(1,1):'A',(2,1):'E',(3,1):'E'}, [((1,1),(2,1),'соседняя клетка'),((1,1),(3,1),'«Стена пик»',30)], 'Копья и алебарды бьют только соседнюю клетку. На 2 клетки вперёд достаёт одна «Стена пик» Мастера пик.'),
 'J1': ('Отскок', {(3,1):'A',(2,1):'E',(4,1):'X'}, [((2,1),(3,1),'удар'),((3,1),(4,1),'отскок')], 'Ловкость выше, чем у атакующего: отскакивает на противоположную клетку без урона и отвечает.'),
 'J4': ('Невидимость и удар в спину', {(1,1):'H',(3,1):'E',(4,1):'X'}, [((1,1),(4,1),'в обход'),((4,1),(3,1),'в спину')], 'Невидимый обходит врага и бьёт сзади: ×1.5 из невидимости, ×1.3 в спину у ночного убийцы. Одних видно с соседней клетки, других не видно, пока не ударят: это написано у каждого.'),
 'J6': ('Метка смерти', {(2,1):'A',(3,1):'E'}, [((2,1),(3,1),'метка')], 'Метка срабатывает в начале хода цели: 120% сквозь броню и щиты.'),
 'J7': ('Парирование и выпад', {(2,1):'A',(3,1):'E'}, [((3,1),(2,1),'удар'),((2,1),(3,1),'ответ')], 'Дуэлянт блокирует первую атаку вплотную и отвечает. Мастер клинка бьёт выпадом на 180%.'),
 'J8': ('Глаз тени', {(1,1):'A',(4,1):'H',(3,2):'T'}, [((1,1),(4,1),'видит')], 'Видит невидимых и ловушки в радиусе 3. Око ночи видит всё поле.'),
 'J10': ('Насмешка и провокация', {(3,1):'A',(5,1):'E',(1,0):'E',(1,2):'E',(5,2):'F'}, [((5,1),(3,1),'только в шута',-28)], 'Враг под насмешкой идёт бить шута, даже если рядом с ним стоит раненый союзник.'),
 'J11': ('Подмена и кручу-верчу', {(1,1):'A',(4,1):'F',(6,1):'E'}, [((1,1),(4,1),'обмен местами')], 'Шут меняется местами с союзником. Напёрсточник крутит до 3 юнитов, враг теряет цель.'),
 'J12': ('Ложный приказ', {(0,1):'A',(2,1):'E',(4,1):'R'}, [((2,1),(4,1),'2 шага в огонь')], 'Враг делает 2 шага туда, куда укажет шут: в огонь, в капкан или из строя.'),
 'J13': ('Марионетка', {(1,1):'A',(3,1):'E',(5,1):'E'}, [((3,1),(5,1),'бьёт своего')], 'Раненый враг 1 ход действует за вас и может ударить своего.'),
 'J14': ('Огненный плевок и салют', {(1,1):'A',(2,1):'R',(2,0):'R',(2,2):'R',(3,1):'R',(5,1):'E'}, [], 'Плевок жжёт конус на 2 клетки. Салют бьёт по области вдали и ослепляет.'),
 'J15': ('Краплёная карта', {(1,1):'A',(5,1):'E'}, [((5,1),(1,1),'ход украден')], 'Шулер меняется с врагом местами в очереди ходов. Король шулеров раз за бой забирает ход совсем.'),
 'J16': ('Песня в бою', {(3,1):'A',(2,1):'F',(4,1):'F',(3,0):'F',(4,2):'F',(6,1):'E'}, [], 'Союзники рядом сильнее, пока поёт гусляр. Гимн певца славы действует на весь отряд.'),
 'Z1': ('Зона контроля', {(3,1):'A',(2,1):'Z',(4,1):'Z',(3,0):'Z',(4,0):'Z',(3,2):'Z',(4,2):'Z',(6,1):'E'}, [((6,1),(4,1),'стоп',28)], 'Враг, вошедший в соседнюю клетку бойца ближнего боя, останавливается. Дальше идти нельзя.'),
 'Z2': ('Кто проходит сквозь зону', {(2,1):'Z',(3,1):'E',(4,1):'Z',(3,0):'Z',(4,0):'Z',(3,2):'Z',(4,2):'Z',(1,1):'H',(5,1):'X'}, [((1,1),(5,1),'невидимый, прыжок',28)], 'Акробат перепрыгивает, невидимый, летающий и вся конница проходят, телепорт шута её не замечает.'),
 'Z3': ('Пикинёр держит 2 клетки', {(1,1):'A',(2,1):'Z',(3,1):'Z',(2,0):'Z',(2,2):'Z',(5,1):'E'}, [((5,1),(3,1),'стоп и удар',28)], 'Стена пик продлевает зону контроля на 2 клетки вперёд и бьёт входящего.'),
})

NOTE_ZOC = {  # extra zone-of-control lines added to existing skills
}

root = ET.Element('mxfile', {'host': 'severa-design'})
PAGES = []

class Page:
    def __init__(self, name, pid, width):
        self.d = ET.SubElement(root, 'diagram', {'name': name, 'id': pid})
        self.w = width
        self.gm = ET.SubElement(self.d, 'mxGraphModel', {'dx': '1240', 'dy': '845', 'grid': '1', 'gridSize': '10', 'guides': '1', 'tooltips': '1',
            'connect': '1', 'arrows': '1', 'fold': '1', 'page': '1', 'pageScale': '1', 'pageWidth': str(width), 'pageHeight': '1000', 'math': '0', 'shadow': '0'})
        self.rt = ET.SubElement(self.gm, 'root')
        ET.SubElement(self.rt, 'mxCell', {'id': '0'}); ET.SubElement(self.rt, 'mxCell', {'id': '1', 'parent': '0'})
        self.n = 0
    def add(self, value, style, x=0, y=0, w=0, h=0, vertex=True, offset=None, **kw):
        self.n += 1; cid = 'c%d' % self.n
        el = ET.SubElement(self.rt, 'mxCell', {'id': cid, 'parent': '1', 'value': value, 'style': style, **({'vertex': '1'} if vertex else {'edge': '1'}), **kw})
        g = ET.SubElement(el, 'mxGeometry', {'as': 'geometry', **({'x': str(round(x, 1)), 'y': str(round(y, 1)), 'width': str(w), 'height': str(h)} if vertex else {'relative': '1'})})
        if offset is not None: ET.SubElement(g, 'mxPoint', {'as': 'offset', 'x': '0', 'y': str(offset)})
        return cid
    def title(self, t, sub=None):
        self.add(html.escape(t), 'text;html=1;align=center;verticalAlign=middle;whiteSpace=wrap;fontSize=22;fontStyle=1;fontColor=#1A202C;' + F, 30, 18, self.w - 60, 34)
        if sub: self.add(sub, 'text;html=1;align=center;verticalAlign=middle;whiteSpace=wrap;fontSize=13;fontColor=#4A5568;' + F, 30, 52, self.w - 60, 22)
    def box(self, htm, x, y, w, h, fill='#FFFAF0', stroke='#DD6B20', fs=12):
        return self.add(htm, f'rounded=1;html=1;whiteSpace=wrap;align=left;verticalAlign=top;spacing=10;fontSize={fs};fontColor=#2D3748;fillColor={fill};strokeColor={stroke};arcSize=4;' + F, x, y, w, h)
    def finish(self, bottom):
        self.gm.set('pageHeight', str(int(bottom + 40)))

def lines(t, per=40): return max(1, math.ceil(len(t) / per))

ERR = []
def resolve(chain):
    """chain: list of nodes root..node. Returns ordered skill list with status for the last node."""
    sk = {}
    order = []
    for i, n in enumerate(chain):
        last = i == len(chain) - 1
        for op, sid, name, text in n['delta']:
            if op == '-':  # this line does not get the skill
                if sid in sk: del sk[sid]; order.remove(sid)
                continue
            if op == '+':
                if sid in sk: ERR.append(f'{n["name"]}: skill {sid} already exists')
                order.append(sid)
            elif sid not in sk:
                ERR.append(f'{n["name"]}: upgrade of missing skill {sid}'); order.append(sid)
            sk[sid] = dict(name=name, text=text, src=n['name'], status=('new' if op == '+' else 'up') if last else 'old')
    res = [sk[k] for k in order]
    if len([k for k in order if k != 'selfpay']) > (4 if chain[-1]['over'].get('boss') else 3): ERR.append(f'{chain[-1]["name"]}: {len(res)} skills')
    return res

NEED = V.NEED
def node_html(n, skills, col, up=None, grows=False):
    st = V.stats(n['role'], n['tier'], n['over'])
    rng = 'ближний' if st['range'] == 1 else str(st['range'])
    name = n['name'].split('|')[0]
    h = (f'<div style="text-align:center;font-size:13px"><b>{html.escape(name)}</b></div>'
         f'<div style="font-size:10px;color:#2D3748;text-align:center;margin:2px 0 3px">'
         f'ОЗ <b>{st["hp"]}</b> · Атк <b>{st["atk"]}</b> · Брн <b>{st["def"]}</b> · Иниц <b>{st["ini"]}</b><br>'
         f'Лвк <b>{st["agi"]}</b> · Ход <b>{st["move"]}</b> · Дальн. <b>{rng}</b></div>')
    hire, upkeep, how = V.cost(n['role'], n['tier'], n['over'])
    if n['over'].get('boss'): h += '<div style="font-size:10px;color:#744210;text-align:center;margin:0 0 3px">Босс: нанять нельзя</div>'
    else: h += (f'<div style="font-size:10px;color:#744210;text-align:center;margin:0 0 3px">'
          + (f'Найм <b>{hire}</b>' if hire is not None else how.capitalize()) + ' · Содержание '
          + (f'<b>0</b>, в лагере <b>{V.camp(upkeep)}</b>/день<br>Приносит <b>{V.PURSE[max(0, n["tier"])]}</b> золота в день</div>' if n['over'].get('free_upkeep') else f'{f"{up} → " if up else ""}<b>{upkeep}</b>/день</div>'))
    if grows: h += f'<div style="font-size:10px;color:#2C5282;text-align:center;margin:0 0 3px">Опыт до тира {n["tier"] + 1}: <b>{n["over"].get("xp") or (n["over"].get("bal") or [0] * 5)[4] or NEED[n["tier"]]}</b></div>'
    pw = n['over'].get('pw', 0)
    if pw:
        h += (f'<div style="font-size:9.5px;color:#9B2C2C;text-align:center;margin:0 0 3px">Цена силы {"●" * pw}{"○" * (3 - pw)}: '
              f'{V.price_text(n["over"])}</div>')
    fin = bool(n['over'].get('final'))
    if fin: h += f'<div style="font-size:9.5px;color:#7B341E;background:#FBD38D;border-radius:3px;text-align:center;margin:0 0 3px">Конец ветки: сила тира {n["tier"]},5</div>'
    if n['tag']:
        h += f'<div style="font-size:9.5px;color:#FFFFFF;background:#6B46C1;border-radius:3px;text-align:center;margin:0 0 3px">нужен {html.escape(n["tag"])} в отряде</div>'
    h += f'<div style="font-size:10.5px;text-align:left;border-top:1px solid {col};padding-top:3px;line-height:1.25">'
    nl = 0
    parts = []
    for sk in skills:
        if sk['status'] == 'new':
            parts.append(f'<span style="color:#2F855A">★</span> <b style="color:{col}">{html.escape(sk["name"])}</b> <span style="color:#2F855A;font-size:9px">новое</span>. {html.escape(sk["text"])}')
            nl += lines(sk['name'] + sk['text'] + '      новое')
        elif sk['status'] == 'up':
            parts.append(f'<span style="color:#C05621">▲</span> <b style="color:{col}">{html.escape(sk["name"])}</b> <span style="color:#C05621;font-size:9px">улучшено</span>. {html.escape(sk["text"])}')
            nl += lines(sk['name'] + sk['text'] + '       улучшено')
        else:
            src = sk['src'].split('|')[0]
            parts.append(f'<span style="color:#A0AEC0">● {html.escape(sk["name"])} (от: {html.escape(src)})</span>')
            nl += lines(sk['name'] + src + '  (от: )', 44)
    if not skills and not n['note']:
        parts.append('<span style="color:#718096">Без навыков.</span>'); nl += 1
    if n['note']:
        parts.append(f'<i style="color:#4A5568">{html.escape(n["note"])}</i>'); nl += lines(n['note'])
    h += '<br>'.join(parts)
    if n['sch']:
        h += f'<br><i style="color:#718096">Схема {n["sch"]}</i>'; nl += 1
    h += '</div>'
    height = 58 + 13.5 * nl + (15 if grows else 0) + (16 if n['tag'] else 0) + (16 if fin else 0) + ((15 if len(V.price_text(n['over'])) <= 34 else 27) if pw else 0) + 15 + 14
    return h, math.ceil(height)

# ---------- unit pictures: a card with a picture is a table, text on the left, picture on the right ----------
HERE = os.path.dirname(os.path.abspath(__file__))
def img_tag(data, w, h, name):
    return (f'<img src="data:image/png;base64,{base64.b64encode(data).decode()}" width="{w}" height="{h}" '
            f'style="image-rendering:pixelated;display:block" alt="{html.escape(name)}">')
def branch_pics(branch):      # calm stance from art/<branch>/idle64, one scale (x2) for everybody, so higher tiers really look bigger
    d = os.path.join(HERE, '..', 'art', branch); out = {}
    for f in sorted(glob.glob(os.path.join(d, 'sheets', '*.json'))):
        m = json.load(open(f, encoding='utf8')); b = open(os.path.join(d, 'idle64', m['id'] + '.png'), 'rb').read()
        k = round(128 * m.get('scale', 1)); out[m['name']] = (b, k, k)      # великаны растянуты на четверть
    return out
def folk_pics(branch):        # страницы 4–7: картинки из art/folk, их делает art/folk/pics.py
    d = os.path.join(HERE, '..', 'art', 'folk'); out = {}
    for n, (i, w, h, k) in json.load(open(os.path.join(d, 'pics.json'), encoding='utf8'))[branch].items(): out[n] = (open(os.path.join(d, 'idle64', i + '.png'), 'rb').read(), round(w * 2 * k), round(h * 2 * k))
    return out
PICS = {}
BETA = '<div style="text-align:center;font-size:11px;font-weight:bold;color:#C05621;margin-top:2px">бета</div>'      # модельку автор ещё не утвердил: слово стоит под каждой картинкой
DONE = ('Святой воитель',)      # утверждённые модельки на страницах с «бетой»: под ними слова нет
WAIT = ()      # если не пусто: «бета» на странице только у этих, остальные утверждены
BETAS = False      # на каких страницах под картинками стоит «бета»: сейчас 4–11
def with_pic(n, h_, height):
    if n['name'] not in PICS: return h_, height
    b, w, h = PICS[n['name']]
    return (f'<table style="border-collapse:collapse;width:100%"><tr><td style="width:237px;vertical-align:top;padding:0">{h_}</td>'
            f'<td style="vertical-align:middle;text-align:center;padding:0 0 0 6px">{img_tag(b, w, h, n["name"])}{BETA if BETAS and n["name"] not in DONE and (not WAIT or n["name"] in WAIT) else ""}</td></tr></table>'), max(height, h + 12 + 18 * BETAS)

STYLE = 'rounded=1;whiteSpace=wrap;html=1;align=center;verticalAlign=top;arcSize=6;spacingLeft=4;spacingRight=4;fontColor=#1A202C;' + F
NO_OVERLAP = True
def tree(p, nodes, y0, mint, fill, stroke, used):
    V.mark_final(nodes)      # правило 12
    by = {n['name']: n for n in nodes}
    kids = {}
    for n in nodes:
        if n['parent']: kids.setdefault(n['parent'], []).append(n['name'])
    def chain(nm):
        c = []
        while nm: c.append(by[nm]); nm = by[nm]['parent']
        return c[::-1]
    for k, v in kids.items():
        if len(v) > V.MAX_CHILDREN: ERR.append(f'{k}: {len(v)} потомков, можно не больше {V.MAX_CHILDREN}')
    for n in nodes:
        n['skills'] = resolve(chain(n['name']))
        tagged = bool(n['tag'])
        col = '#6B46C1' if tagged else stroke
        par = by.get(n['parent']); up = V.cost(par['role'], par['tier'], par['over'])[1] if par else None
        if up is not None and V.cost(n['role'], n['tier'], n['over'])[1] <= up:   # rule 10
            ERR.append(f'{n["name"]}: содержание не растёт ({up} → {V.cost(n["role"], n["tier"], n["over"])[1]})')
        n['html'], n['h'] = with_pic(n, *node_html(n, n['skills'], col, up, n['name'] in kids))
        if n['sch']: used.append(n['sch'])
    ycur = [y0]
    def sub(nm):
        return [nm] + [x for k in kids.get(nm, []) for x in sub(k)]
    def place(nm):
        n = by[nm]; ch = kids.get(nm, []); start = ycur[0]
        if not ch:
            n['y'] = ycur[0]; ycur[0] += n['h'] + GAPY
        else:
            for k in ch: place(k)
            top = by[ch[0]]['y']; bot = by[ch[-1]]['y'] + by[ch[-1]]['h']
            n['y'] = max((top + bot) / 2 - n['h'] / 2, y0)
            if NO_OVERLAP:  # new pages only: a tall parent must not overlap the branch above or below
                if n['y'] < start:
                    d = start - n['y']
                    for x in sub(nm): by[x]['y'] += d
                    ycur[0] += d
                ycur[0] = max(ycur[0], n['y'] + n['h'] + GAPY)
    roots = [n['name'] for n in nodes if not n['parent']]
    for r in roots: place(r)
    ids = {}
    for n in nodes:
        STYLE_ = STYLE if not PICS or n['name'] in PICS else STYLE.replace('spacingRight=4', f'spacingRight={NODEW - 241}')      # no picture: keep the text on the left
        if n['tag']:
            st = STYLE_ + 'fillColor=#FAF5FF;strokeColor=#6B46C1;strokeWidth=2;dashed=1;'
        else:
            st = STYLE_ + f'fillColor={fill};strokeColor={stroke};strokeWidth=1.5;'
        ids[n['name']] = p.add(n['html'], st, X0 + (n['tier'] - mint) * COLW, n['y'], NODEW, n['h'])
    for n in nodes:
        if n['parent']:
            dashed = 'dashed=1;' if n['tag'] else ''
            ec = '#6B46C1' if n['tag'] else stroke
            p.add('', f'edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor={ec};strokeWidth=1.6;endArrow=block;endFill=1;endSize=5;exitX=1;exitY=0.5;entryX=0;entryY=0.5;{dashed}',
                  vertex=False, source=ids[n['parent']], target=ids[n['name']])
    return max(n['y'] + n['h'] for n in nodes)

def tier_heads(p, y, mint, maxt):
    for t in range(mint, maxt + 1):
        p.add(f'Тир {t}', 'text;html=1;align=center;verticalAlign=middle;fontSize=12;fontStyle=1;fontColor=#4A5568;' + F, X0 + (t - mint) * COLW, y, NODEW, 22)

def legend_skills(p, x, y):
    p.add('<span style="color:#2F855A">★</span> новый навык &nbsp;&nbsp; <span style="color:#C05621">▲</span> улучшение прежнего навыка &nbsp;&nbsp; '
          '<span style="color:#A0AEC0">● навык остался от прежнего тира</span>',
          'text;html=1;align=left;verticalAlign=middle;fontSize=12;fontColor=#2D3748;' + F, x, y, 900, 22)

def hex_cards(p, keys, top, title='Как работают способности на поле боя'):
    keys = list(dict.fromkeys(keys))
    keys.sort(key=lambda k: (k[0], int(re.sub(r'\D', '', k) or 0)))
    if not keys: return top
    p.add(html.escape(title), 'text;html=1;align=center;fontSize=20;fontStyle=1;fontColor=#1A202C;' + F, 30, top, p.w - 60, 32)
    y = top + 40; lx = 30
    used_marks = {m for k in keys for m in SCHEMES[k][1].values()}
    for k, label in LEGEND + [x for x in LEGEND_EXTRA if x[0] in used_marks]:
        f, st, l = MARK[k]
        p.add(l, f'shape=hexagon;perimeter=hexagonPerimeter2;html=1;fillColor={f};strokeColor={st};fontColor={st if k in "WPU" else "#FFFFFF"};fontStyle=1;fontSize=10;size=0.25;', lx, y, 26, 22)
        if k == 'D': warn(p, lx + 6, y + 3, 14, 15, 8)
        p.add(label, 'text;html=1;align=left;verticalAlign=middle;fontSize=10;fontColor=#2D3748;', lx + 29, y, 115, 22)
        lx += 148
        if lx > min(p.w, WIDE) - 150: lx = 30; y += 28
    y += 40
    CW, CH = 360, 245; PER = max(1, (min(p.w, WIDE) - 40) // 370); HW, HH = 44, 48
    for i, key in enumerate(keys):
        ttl, marks, arrows, cap = SCHEMES[key]
        cx = 30 + (i % PER) * 370; cy = y + (i // PER) * (CH + 14)
        p.add('', 'rounded=1;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E0;arcSize=4;', cx, cy, CW, CH)
        p.add(f'<b>{key}</b>. {html.escape(ttl)}', 'text;html=1;align=left;fontSize=12;fontColor=#1A202C;spacingLeft=6;', cx + 4, cy + 4, CW - 8, 22)
        ids = {}; gx0 = cx + (CW - (HW * 7 + HW / 2)) / 2; gy0 = cy + 30
        for c in range(7):
            for r in range(3):
                x = gx0 + c * HW + (HW / 2 if r % 2 else 0); yy = gy0 + r * HH * 0.75
                m = marks.get((c, r)); danger = bool(m) and m.endswith('!')
                if danger: m = m[:-1] or 'D'
                if m:
                    f, st, l = MARK[m]; fc = '#9B2C2C' if m == 'Z' else (st if m in 'WPU' else '#FFFFFF')
                    style = f'shape=hexagon;perimeter=hexagonPerimeter2;direction=south;html=1;fillColor={f};strokeColor={st};fontColor={fc};fontStyle=1;fontSize=12;size=0.25;'
                else:
                    l = ''; style = 'shape=hexagon;perimeter=hexagonPerimeter2;direction=south;html=1;fillColor=#EDF2F7;strokeColor=#A0AEC0;size=0.25;'
                if danger and m != 'D': style = re.sub(r'strokeColor=[^;]*;', 'strokeColor=#D69E2E;strokeWidth=3;', style)
                ids[(c, r)] = p.add(l, style, x, yy, HW, HH)
                if danger:
                    if m == 'D': warn(p, x + 10, yy + 12, 24, 22, 13)
                    else: warn(p, x + 26, yy + 2, 14, 13, 8)
        for j, arw in enumerate(arrows):
            a, b, lab = arw[:3]; off = arw[3] if len(arw) > 3 else (-26 if j % 2 == 0 else 26)
            p.add(html.escape(lab), 'edgeStyle=none;html=1;endArrow=block;endFill=1;strokeColor=#C53030;strokeWidth=2;dashed=1;fontSize=10;fontColor=#C53030;fontStyle=1;labelBackgroundColor=#FFFFFF;',
                  vertex=False, offset=off if lab else None, source=ids[a], target=ids[b])
        p.add(html.escape(cap), 'text;html=1;align=left;verticalAlign=top;whiteSpace=wrap;fontSize=11;fontColor=#2D3748;spacingLeft=6;spacingRight=6;', cx + 4, cy + 162, CW - 8, 80)
    return y + math.ceil(len(keys) / PER) * (CH + 14) + 20

# ---------- trees from the user's file ----------
def from_drawio(title_prefix):
    T = lambda v: re.sub(r'<[^>]+>', '', html.unescape(v or '')).strip().replace('Голиаф', 'Богатырь')      # Голиаф только у великанов
    for d in srcroot.findall('diagram'):
        if title_prefix not in d.get('name'): continue
        cs = d.findall('.//mxCell')
        units = {c.get('id'): c for c in cs if c.get('style', '').startswith('rounded=1')}
        par = {c.get('target'): c.get('source') for c in cs if c.get('edge') == '1'}
        nodes = []
        for i, c in sorted(units.items(), key=lambda kv: float(kv[1].find('mxGeometry').get('y'))):
            g = c.find('mxGeometry'); name = T(c.get('value'))
            role, over = V.role_of(name)
            if role is None: ERR.append('no role ' + name); role = 'rag'
            tier = round((float(g.get('x')) - 40) / 205) - 1
            nodes.append(V.N(name, tier, T(units[par[i]].get('value')) if i in par else None, role, V.SK.get(name, []), V.SCH.get(name), over=over))
        # parents must precede children for chain(); order kept by y for DFS
        for n in nodes:
            if not n['delta'] and n['tier'] >= 0 and n['name'] not in ('Крестьянин', 'Пастух', 'Дровосек', 'Кузнец', 'Пращник', 'Лучник', 'Кочевник'):
                ERR.append('no skill ' + n['name'])
        if nodes[0]['name'] != 'Оборванец':
            nodes.sort(key=lambda n: n['parent'] is not None)
        for n in nodes:
            if n['name'] == 'Оборванец': n['note'] = V.START_NOTE
            if n['name'] == 'Кузнец': n['note'] = V.SMITH_NOTE
        drop = set()
        for pr in V.PRUNE:
            stack = [pr]
            while stack:
                x = stack.pop(); drop.add(x); stack += [m['name'] for m in nodes if m['parent'] == x]
        nodes = [n for n in nodes if n['name'] not in drop]
        if 'Крестьянина' in title_prefix: nodes += [dict(n) for n in V.PEASANT_EXTRA]
        if 'Пастуха' in title_prefix: nodes += [dict(n) for n in V.SHEPHERD_EXTRA]
        for n in nodes:
            old = n['name']
            if old in V.UNIT_RENAME:
                n['name'] = V.UNIT_RENAME[old]
                if n['name'] in V.SK: n['delta'] = V.SK[n['name']]
            if n['parent'] in V.UNIT_RENAME: n['parent'] = V.UNIT_RENAME[n['parent']]
        return V.balance('peasant' if 'Крестьянина' in title_prefix else 'shepherd', nodes)
    raise SystemExit('no diagram ' + title_prefix)

WIDE = X0 + 6 * COLW + 20

def tree_page(name, pid, title, sub, nodes, fill, stroke, extra=None, pics=None, nodew=None):
    global COLW, NODEW, PICS, GAPY, NO_OVERLAP
    old = COLW, NODEW, PICS, GAPY, NO_OVERLAP; w = WIDE; NO_OVERLAP = NO_OVERLAP or bool(pics)
    if pics:      # wider cards: text plus picture
        COLW, NODEW, PICS, GAPY = nodew + 25, nodew, pics, 18
        w = max(1000, X0 * 2 + (max(n['tier'] for n in nodes) - min(n['tier'] for n in nodes) + 1) * COLW - 25)      # страница из одной колонки: текст сверху не должен сжиматься
    p = Page(name, pid, w)
    p.title(title, sub)
    y = 84
    if extra: y = extra(p, y)
    if any(n['delta'] for n in nodes): legend_skills(p, 30, y); y += 30      # у боссов навыков нет: объяснять значки незачем
    mint = min(n['tier'] for n in nodes); maxt = max(n['tier'] for n in nodes)
    tier_heads(p, y, mint, maxt)
    used = []
    bottom = tree(p, nodes, y + 30, mint, fill, stroke, used)
    end = hex_cards(p, used, bottom + 40)
    p.finish(end)
    COLW, NODEW, PICS, GAPY, NO_OVERLAP = old
    return p

# ---------- page 1: the rule ----------
def rule_page():
    p = Page('1. Правило: навыки не забываются', 'v2_rule', WIDE)
    p.title('Правило: навыки не забываются', 'Как растут навыки при повышении и как не дать юнитам стать слишком сильными')
    rules = ('<b>1.</b> При повышении юнит сохраняет все навыки, полученные раньше. Шестовик получил «Навесной бросок», значит и Камнемёт, и Камнебой тоже бросают камень по дуге.<br>'
             '<b>2.</b> Каждое повышение даёт одно из двух: <span style="color:#2F855A">★ новый навык</span> или <span style="color:#C05621">▲ улучшение</span> уже имеющегося. '
             'Улучшение заменяет цифры, а не добавляет вторую копию.<br>'
             '<b>3.</b> У юнита 4 тира не больше 3 навыков. Генератор этой схемы проверяет это сам и падает, если правило нарушено.<br>'
             '<b>4.</b> Навыки высоких тиров слабее по цифрам, чем были бы в одиночку, потому что складываются с прежними. '
             'Пример: «Оглушение» Стенолома срабатывает только по главной цели, а не по всем соседям его кругового удара.<br>'
             '<b>5.</b> Сети и капканы держат на месте не дольше 1 хода. Сильнее ловушка становится за счёт урона и замедления после, а не длительности (варианты на странице «Сети»).<br>'
             '<b>6.</b> Название навыка короткое и понятное. Остались: ' + ', '.join(V.KEPT) + '. Заменены только непонятные (список ниже).<br>'
             '<b>7.</b> Из одного юнита можно вырасти не больше чем в 3 юнита. Генератор это тоже проверяет.<br>'
             '<b>8.</b> <b>Цена силы.</b> Чем сильнее навык, тем слабее юнит в остальном (ниже ОЗ, атака, броня, инициатива или ловкость) или тем он дороже. '
             'На карточке это строка «Цена силы»: ● слабый навык, ●● сильный, ●●● очень сильный. '
             'Снижаем то, что навык не усиливает. Навык усиливает удар (крит, удар по области, добавочный урон): атаку не трогаем, снижаем ОЗ и броню. '
             'Навык даёт броню или защиту: броню не трогаем, снижаем атаку и ОЗ. '
             'Навык не связан ни с уроном, ни с защитой, ни с ОЗ (как у Купца): можно снижать всё сразу. '
             'Юнит без навыка или с простым навыком остаётся в полную силу.<br>'
             '<b>9.</b> <b>Видно по юниту.</b> Цифры должны совпадать с тем, как юнит выглядит и как назван. Надел броню (на рисунке, в имени или описании, как Железный великан) — '
             'броня выше, чем у соседних веток. Взял новое оружие (например, арбалет) — урон выше, чем у соседних веток. '
             'Броня и вес тянут вниз: чем тяжелее доспех и чем толще юнит на вид (как великаны), тем ниже ловкость и инициатива.<br>'
             '<b>10.</b> <b>Рост стоит содержания.</b> Само повышение бесплатное, для него нужен только опыт. Но с каждым повышением боец требует больше золота в день. '
             'На карточке это видно: «Содержание 3 → 7/день», было и стало. Боец в лагере получает 75% обычного содержания, за героя платить не надо. '
             'Купцы в бою сами себя кормят, поэтому у них растёт только плата в лагере. Генератор проверяет, что содержание растёт у каждого.<br>'
             '<b>11.</b> <b>Каждое улучшение пафоснее.</b> С каждым повышением боец выглядит круче, чем был: больше фигура, богаче одежда, заметнее оружие, ярче умение. '
             'Следующий тир никогда не выглядит скромнее прежнего. По виду понятно и то, что боец умеет. Пример: ветка Купца на странице 13.<br>'
             '<b>12.</b> <b>Конец ветки — это плюс полтира.</b> Если ветка кончается раньше тира 4, её последний боец на полтира сильнее: на тире 3 он как тир 3,5, на тире 2 как тир 2,5. '
             'Он чуть сильнее бойца того же тира из соседней ветки, потому что тот ещё вырастет, а этот уже нет. Найм и содержание у него тоже выше на полтира. '
             'На карточке стоит пометка «Конец ветки: сила тира 3,5» или «2,5». Генератор находит таких бойцов сам.<br>'
             '<b>13.</b> <b>За что дают опыт.</b> Бой выигран: каждому в отряде +1. Боец ударил или выстрелил: +1. Применил способность: +1, даже если задел сразу нескольких. Убил врага: +3. '
             'Способности, которые работают сами, опыта не дают.<br>'
             '<b>Сколько нужно в среднем:</b> с тира 0 на 1 — <b>10</b>, с 1 на 2 — <b>30</b>, с 2 на 3 — <b>60</b>, с 3 на 4 — <b>120</b> (всего 220). Оборванцу до тира 0 хватает 5. У сильных бойцов больше, у простых меньше: точное число на карточке. '
             'После повышения счёт начинается заново, лишний опыт не сгорает, а переходит дальше.<br>'
             '<b>Как это растянуто:</b> первый тир за 1–2 боя, второй примерно за 5, третий ближе к концу Севера. Четвёртый приходит в середине и в конце далёких земель, до этого отряд ходит с бойцами 2–3 тира. '
             'На карточке это строка «Опыт до тира 2: 30».<br>'
             '<b>14.</b> <b>Братья разные.</b> Бойцы одного тира отличаются ОЗ, атакой, бронёй, инициативой, опытом и содержанием. Сильная способность: числа скромнее или боец дороже. Крепкий бьёт слабее, быстрый тоньше.<br>'
             '<b>15.</b> <b>Духи.</b> Оружие, стрелы и когти наносят духам четверть урона. Полный урон наносят магия, Паладин-герой и все бойцы Церкви, кроме Послушника.<br>'
             '<b>16.</b> <b>Невидимые.</b> Обычного невидимку видно с соседней клетки. Ночной убийца, Призрак, Неуловимый и Око ночи не видны, пока не ударят.<br>'
             '<b>17.</b> <b>Сочетания.</b> Сильного врага берут не числами, а парой способностей. <b>Молот и нож:</b> молот оглушает, и до конца следующего хода цели убийца бьёт её сильнее (до ×2). '
             '<b>Аркан и капкан:</b> врага притянули на клетку с ловушкой, и весь отряд бьёт попавшегося сильнее (до ×1.75). <b>Стая:</b> звероловы приводят своих зверей, и каждый усиливает всю стаю (вместе до +50%). '
             '<b>Лёд и молот:</b> удар молотом или дубиной по замёрзшему в 1,3 раза сильнее. <b>Яд и огонь:</b> горящий и отравленный враг теряет от огня вдвое больше. <b>Насмешка и стрелы:</b> у врага под насмешкой ниже броня. <b>Толчок и вода:</b> врага можно столкнуть или затащить в воду, лаву и топь.<br>'
             '<b>18.</b> <b>Кто кого закрывает.</b> Стражник, Гвардеец, Гридень и Медведь-страж берегут одного союзника справа или слева и только от ближних ударов. '
             'От стрел закрывают тяжёлые щиты, Бастион и Костяной страж, и только того, кто прямо за ними; камни великанов и катапульты летят поверх.<br>'
             '<b>19.</b> <b>Вода, лава, топь.</b> Врага можно закинуть туда всем, что отбрасывает, притягивает или тащит на аркане. Духов это не касается. '
             '<b>Вода:</b> боец не бьёт, не стреляет и не отвечает, весь следующий ход выбирается на берег. '
             '<b>Лава:</b> то же самое, и он теряет 15% ОЗ сразу, ещё 15% в начале хода и горит 2 хода. '
             '<b>Топь:</b> драться можно, но у бойца −2 клетки хода, и каждая клетка топи стоит двух. В топь можно зайти и самому, в воду и лаву нет.<br>'
             '<b>20.</b> <b>Бумеранги.</b> Каждый бросок летит петлёй: туда одной стороной, назад другой. Цель на развороте получает полный удар, враги на клетках петли 60%.<br>'
             '<b>21.</b> <b>Критический удар.</b> Пока у веток Пастуха (вместе с ловцами) и Церкви: с шансом 20% боец бьёт по-своему и наносит в 1,5 раза больше урона. Удары по области не усиливаются.<br>'
             '<b>22.</b> <b>Большой отряд дорого стоит.</b> До шести бойцов (первый купец не в счёт) отряд просит только своё содержание. За каждого сверх шести прибавляется пятая часть содержания всего отряда, но не меньше 12 золота в день. '
             'Шестеро без купцов живут боями: бой раз в два дня даёт плюс. Шестеро с двумя купцами обходятся почти без боёв. Восьмерым, даже с двумя купцами, надо драться.<br>'
             '<b>23.</b> <b>Поражение.</b> Погибают все, у героя остаётся 1 ОЗ, половины золота нет. Если зелья воскрешения не было, герою дают одно.<br>'
             '<b>24.</b> <b>Хозяева мест.</b> Чёрный барон и другие злодеи, дракон в логове (огненный или ледяной, с приспешниками) и гидра на болоте крепче обычных бойцов своего вида. '
             'Простой отряд им чаще проигрывает, отряд с хорошим сочетанием способностей побеждает.<br>'
             '<b>25.</b> <b>Младшие не падают с одного удара.</b> Бойцы тиров 0 и 1 держат от равного врага не меньше двух ударов, обычно три или четыре. Шутам и самым хрупким новичкам до повышения нужно меньше опыта.')
    D = 96 + 58 + 26 + 50 + 225 + 130  # extra height for rules 8-25
    p.box(rules, 30, 84, WIDE - 60, 160 + D, fs=13)
    # example chain
    p.add('Пример: ветка пращи', 'text;html=1;align=left;fontSize=16;fontStyle=1;fontColor=#1A202C;' + F, 30, 250 + D, 600, 26)
    ex = {n['name']: n for n in V.SHEPHERD_EXTRA}
    nodes = [V.N('Пращник', 1, None, 'ranged', note='Без навыков, просто метает камни.', over={'range': 3}),
             dict(ex['Шестовик']), dict(ex['Камнемёт']), dict(ex['Камнебой'])]
    nodes[1]['parent'] = 'Пращник'; V.balance('shepherd', nodes)
    legend_skills(p, 30, 278 + D)
    tier_heads(p, 304 + D, 1, 4)
    b = tree(p, nodes, 330 + D, 1, '#E6FFFA', '#2C7A7B', [])
    # renames
    y = b + 40
    p.add('Переименованные навыки', 'text;html=1;align=left;fontSize=16;fontStyle=1;fontColor=#1A202C;' + F, 30, y, 600, 26)
    rows = V.RENAMES; half = math.ceil(len(rows) / 2)
    for col in range(2):
        part = rows[col * half:(col + 1) * half]
        t = '<br>'.join(f'<span style="color:#A0AEC0;text-decoration:line-through">{html.escape(a)}</span> → <b>{html.escape(b2)}</b>' for a, b2 in part)
        p.box(t, 30 + col * 560, y + 32, 540, 16 * len(part) + 24, fill='#F7FAFC', stroke='#CBD5E0', fs=12)
    y += 32 + 16 * half + 50
    p.finish(y)

# ---------- zone of control ----------
def zoc_page():
    p = Page('9. Зона контроля', 'v2_zoc', WIDE)
    p.title('Зона контроля', 'Механика из пошаговых стратегий: соседние клетки бойца ближнего боя держат врага')
    p.box('<b>Правило.</b> У каждого бойца ближнего боя есть зона контроля: 6 соседних клеток. Враг, вошедший в неё, останавливается. '
          'Поэтому танки реально прикрывают стрелков: к ним нельзя пройти мимо.<br>'
          'У стрелков, поддержки и шутов зоны нет: их можно обойти.<br>'
          'Зоны нет и у раненого бойца с ОЗ ниже 25%: он уже не держит строй.', 30, 84, WIDE - 60, 96, fs=13)
    cards = [('Вариант 1. Вход останавливает', 'Вошёл в зону, ход закончен. Выйти можно в следующий ход, но сразу в другую зону того же врага нельзя.',
              'Просто и понятно. Строй из 2–3 танков становится стеной для пехоты, но не для конницы.'),
             ('Вариант 2. Выход дорогой', 'Войти можно, но выход из зоны стоит 2 клетки хода. Медленный юнит застревает, быстрый проскакивает.',
              'Мягче. Конница и шуты остаются подвижными, пехота вязнет.')]
    for i, (t, a, b) in enumerate(cards):
        p.box(f'<b>{html.escape(t)}</b><br>{html.escape(a)}<br><i style="color:#4A5568">{html.escape(b)}</i>', 30 + i * 560, 192, 540, 96, fill='#FFF5F5', stroke='#E53E3E', fs=12)
    who = ('<b>Держат сильнее:</b> Пикинёр (зона на 2 клетки вперёд, бьёт входящего), Стражник и Гвардеец (враг в их зоне не может бить никого, кроме них, если они рядом с целью), '
           'Ловчий волк и Волкодав (цель не может выйти из зоны).<br>'
           '<b>Проходят сквозь зону:</b> Акробат и Канатоходец (прыжок), все невидимые (Тень, Ниндзя, Призрак), летающие (драконы), '
           'Фокусник и Напёрсточник (обмен местами — это не шаг), Буря степи («Топот»). <b>Вся конница</b>: зона врагов её не держит.<br>'
           '<b>Насмешка шута</b> работает как зона наоборот: враг сам идёт к шуту.')
    p.box(who, 30, 300, WIDE - 60, 84, fill='#F7FAFC', stroke='#CBD5E0', fs=12)
    end = hex_cards(p, ['Z1', 'Z2', 'Z3'], 430, 'Как это выглядит на поле')
    p.box('<b>Рекомендация:</b> начать с варианта 1 и проверить в бою. Если пехота будет слишком вязкой, перейти на вариант 2.', 30, end, WIDE - 60, 50, fs=12)
    p.finish(end + 60)

# ---------- nets ----------
def nets_page():
    p = Page('8. Сети и капканы', 'v2_nets', WIDE + 166)
    p.title('Сети и капканы', 'Кто их ставит и как они выглядят на поле боя')
    from units_v7 import SK
    sys.path.insert(0, os.path.join(HERE, '..', 'art', 'trapper')); names = dict(lov_zverolov='Зверолов', lov_kapkanshchik='Капканщик', lov_brakoner='Браконьер', lov_setochnik='Сеточник', lov_zhelezny='Железный капкан', lov_titanov='Убийца титанов')
    pics = branch_pics('trapper'); y = 118      # все модельки на этой странице пока бета
    hd = 'text;html=1;align=center;verticalAlign=middle;fontSize=13;fontStyle=1;fontColor=#4A5568;' + F
    for j, t in enumerate(('Поставил: так видит хозяин', 'Так видит враг', 'Враг наступил')): p.add(t, hd, 420 + j * 462, 88, 452, 24)
    for i, name in names.items():
        op, _, sk, txt = SK[name][0]; m = json.load(open(os.path.join(HERE, '..', 'art', 'trapper', 'sheets', i + '.json'), encoding='utf8')); b, w, h = pics[name]
        p.box(f'<table style="border-collapse:collapse;width:100%"><tr><td style="vertical-align:top;padding:0"><b style="font-size:15px">{name}</b> <span style="color:#718096">тир {m["tier"]}</span><br><br><b style="color:#2C7A7B">{sk}.</b> {html.escape(txt)}</td>'
              f'<td style="vertical-align:middle;padding:0 0 0 6px;width:134px">{img_tag(b, w, h, name)}</td></tr></table>', 30, y, 378, 300, fill='#E6FFFA', stroke='#2C7A7B', fs=12)
        for j in range(3): p.add(img_tag(open(os.path.join(HERE, '..', 'art', 'trapper', 'field', f'{i}-{j + 1}.png'), 'rb').read(), 452, 300, name), 'text;html=1;align=center;verticalAlign=middle;spacing=0;' + F, 420 + j * 462, y, 452, 300)
        y += 314
    p.box('<b>Кто что видит.</b> Силок и сеть лежат открыто, их видят все. Капканы враг не видит, пока не наступит: у хозяина они полупрозрачные, у врага клетка пустая. Замечают спрятанное Следопыт, Егерь, Ловец теней и Око ночи.<br>'
          '<b>Кто попадётся.</b> Только враг: свои проходят спокойно. Попался — ход окончен, но ударить соседа он ещё может. Летающие и духи попадаются, только если остановились на этой клетке. Врага можно загнать в ловушку: отбросить, поменять местами или приказать.', 30, y + 4, WIDE - 60, 82, fill='#F7FAFC', stroke='#CBD5E0', fs=12)
    y += 104
    p.add('Сколько держать', 'text;html=1;align=left;fontSize=16;fontStyle=1;fontColor=#1A202C;' + F, 30, y, 900, 26); y += 34
    for i, (t, rule, steps, why) in enumerate(V.NET_VARIANTS):
        p.box(f'<b>{html.escape(t)}</b><br>{html.escape(rule)}', 30, y, 560, 64, fill='#FFFFFF', stroke='#975A16', fs=12)
        prev = None
        for j, stp in enumerate(steps):
            col = ['#FEFCBF', '#FEEBC8', '#C6F6D5'][j]
            cur = p.add(html.escape(stp), f'rounded=1;html=1;whiteSpace=wrap;fontSize=11;fillColor={col};strokeColor=#975A16;' + F, 610 + j * 210, y + 8, 190, 48)
            if prev: p.add('', 'edgeStyle=none;html=1;endArrow=block;strokeColor=#975A16;', vertex=False, source=prev, target=cur)
            prev = cur
        p.add(f'<i>{html.escape(why)}</i>', 'text;html=1;align=left;verticalAlign=top;whiteSpace=wrap;fontSize=11;fontColor=#4A5568;' + F, 1250, y + 4, 400, 60)
        y += 84
    p.box('<b>Рекомендация:</b> В3 «Рвётся от удара» как основное правило для сетей. Капканы держат 1 ход (В1). '
          'В деревьях на остальных страницах цифры уже стоят по В1: держит 1 ход, потом −2 клетки хода.', 30, y + 6, WIDE - 60, 52, fs=12)
    end = hex_cards(p, ['S3'], y + 80, 'Схема')
    p.finish(end)

def my_page():
    p = Page('Моё предложение', 'v3_mine', WIDE)
    p.title('Что я предлагаю', 'Мой выбор по открытым вопросам. Всё можно менять: это черновик для обсуждения.')
    items = [
     ('Шут: выбран вариант А', 'Насмешник дразнит, Фокусник обманывает глаза, Карманник крадёт. Варианты Б и В лежат в v4. '
      'Из них можно позже взять Гусляра (песни для отряда) как редкого юнита с ярмарки и Юродивого как скрытый 4 тир Скомороха.'),
     ('Новое в v7: бумеранг', 'У Метателя бумеранга три своих пути: Крючник (огибает щиты, бьёт в спину, тянет или срывает щит), '
      'Вихревик (кружит вокруг метателя, огненная кромка) и Пугач (пускает ястреба, и тот загоняет врагов в ловушки). Следопыт, Егерь, Ловчий и Мастер охоты ушли к лучникам замка.'),
     ('Новое в v6', 'Лучники ушли из Пастуха в будущую ветку замка: ' + V.CASTLE_RESERVE + '. Пращник растёт в камни (Шестовик) или бумеранг. '
      'Храмовник ушёл в ветку Церкви. Правило: из одного юнита растут не больше 3. У Латника Знаменосец, у Камнемёта Поджигатель.'),
     ('Праща: новая ветка (v5)', 'Пращник → Шестовик (праща на длинном шесте, камень летит по дуге через своих). Дальше три пути: '
      'Камнемёт → Камнебой (тяжёлый камень и валун), Градобой → Мастер града (град камней по области), Меткий пращник → Мастер пращи (рикошет).'),
     ('Убийца: от Наёмника', 'Наёмник нанимается в таверне, дороже новобранца. Невидимость, яды и метки живут только здесь, у Шута их больше нет. '
      'Горный монастырь с Учеником (кунг-фу) оставить на потом как ещё одну редкую ветку.'),
     ('Навыки не забываются', 'Улучшение заменяет цифры старого навыка, а не складывается. Не больше 3 навыков на тир 4. '
      'Самые опасные для баланса: Ярость Берсерка, Марионетка Кукольника, Козырь в рукаве Короля шулеров. Их первыми проверить в бою.'),
     ('Сети: «Рвётся от удара», капканы: 1 ход', 'Сеть держит до 2 ходов, но первый удар по пойманному её рвёт. Капкан держит 1 ход, потом −2 клетки хода. '
      'Никто не выпадает из боя на 3 хода.'),
     ('Зона контроля: вход останавливает', 'Самый простой и понятный вариант. Танки становятся стеной, стрелки за ними в безопасности. '
      'Ловкие (акробат, невидимые, летающие, вся конница) проходят. Если пехота окажется слишком вязкой, перейти на «выход стоит 2 клетки».'),
     ('Звери: ветки открывает хозяин', 'Мелким зверям ветки открывает Псарь, большим Дрессировщик, чудовищам Хозяин чудовищ. Без хозяина зверь просто растёт в статах.'),
     ('Подсказка при выборе ветки', 'В карточке Оборванца теперь написано: Крестьянин — пехота, щиты, ремесло. Шут — ловкость, обман, кража. Пастух — стрелки, звери, всадники. '
      'Так игрок не удивится, что лучники растут из Пастуха.'),
     ('Кузнец и город (новое в v4)', 'Кузнец теперь только ремесло и усиления: оружейник, бронник, механик, инженер, молотобоец. '
      'Строй, стража, Палач и Паладин ушли в городскую ветку Ополченца, которого нанимают в городах. Непонятные имена заменены (страница 3).'),
    ]
    y = 92
    for i, (t, txt) in enumerate(items):
        x = 30 + (i % 2) * 815; yy = y + (i // 2) * 92
        p.box(f'<b style="font-size:14px">{html.escape(t)}</b><br>{html.escape(txt)}', x, yy, 795, 80, fill='#F0FFF4', stroke='#2F855A', fs=12)
    p.finish(y + math.ceil(len(items) / 2) * 92)

def names_page():
    p = Page('Кузнец и имена', 'v4_names', WIDE)
    p.title('Кузнец, городская ветка и новые имена', 'Что поменялось в v4 и почему')
    p.box('<b>Кузнец</b> теперь развивается только в ремесло и усиления отряда:<br>'
          '• Подмастерье → Оружейник → Мастер-оружейник (оружие пробивает броню) или Бронник (латы и щит союзнику)<br>'
          '• Подмастерье → Механик → Инженер (прицел стрелкам, катапульта, защита замка)<br>'
          '• Молотобоец → Щитолом → Стенолом (молот кузнеца: оглушение и пролом щитов)', 30, 84, 795, 120, fill='#EBF8FF', stroke='#2B6CB0', fs=12)
    p.box('<b>Городская ветка Ополченца</b> (страница 5). Ополченца нанимают в городах и замках, он не растёт из Оборванца:<br>'
          '• Копейщик: алебарды, бердыши, пики, сотник<br>'
          '• Стражник: гвардеец и гридень (охрана) или тюремщик и палач (суд)<br>'
          '• Щитник: латник, бастион, таранщик<br>'
          '• Храмовник ушёл в отдельную ветку Церкви (страница 6)', 30 + 815, 84, 795, 120, fill='#FFFFF0', stroke='#B7791F', fs=12)
    y = 222
    p.add('Новые имена', 'text;html=1;align=left;fontSize=16;fontStyle=1;fontColor=#1A202C;' + F, 30, y, 600, 26)
    y += 32
    hdr = 'text;html=1;align=left;verticalAlign=middle;fontSize=12;fontStyle=1;fontColor=#4A5568;' + F
    p.add('Было', hdr, 40, y, 200, 22); p.add('Варианты (★ мой выбор, он уже стоит в деревьях)', hdr, 250, y, 520, 22); p.add('Почему', hdr, 790, y, 800, 22)
    y += 26
    for old, opts, why in V.NAME_OPTIONS:
        p.add('', 'rounded=1;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E0;arcSize=6;', 30, y, WIDE - 60, 52)
        p.add(f'<span style="text-decoration:line-through;color:#A0AEC0">{html.escape(old)}</span>', 'text;html=1;align=left;verticalAlign=middle;fontSize=13;' + F, 40, y, 200, 52)
        o = ' &nbsp;·&nbsp; '.join((f'<b style="color:#2F855A">★ {html.escape(n)}</b>' if c else html.escape(n)) for n, c in opts)
        p.add(o, 'text;html=1;align=left;verticalAlign=middle;fontSize=13;whiteSpace=wrap;' + F, 250, y, 520, 52)
        p.add(html.escape(why), 'text;html=1;align=left;verticalAlign=middle;fontSize=11.5;whiteSpace=wrap;fontColor=#2D3748;' + F, 790, y, WIDE - 830, 52)
        y += 60
    p.box('<b>Другой набор для конницы:</b> Удалец → Витязь → Богатырь. Звучит красиво, но богатыри в былинах бились как раз со степняками, '
          'а линия растёт из Кочевника. Поэтому я выбрал степные слова. Если хочешь былинных героев, их лучше сделать отдельной редкой веткой.',
          30, y + 10, WIDE - 60, 62, fill='#F7FAFC', stroke='#A0AEC0', fs=12)
    p.finish(y + 80)

def items_page(num):
    """предметы игры: картинки и слова выгружает ../znamena-severa-game/tools/gallery.py --items"""
    d = os.path.join(HERE, '..', 'art', 'items'); q = json.load(open(os.path.join(d, 'items.json'), encoding='utf8')); pic = lambda k: img_tag(open(os.path.join(d, k + '.png'), 'rb').read(), 72, 72, k)
    p = Page(num, 'v9_items', WIDE); p.title('Предметы', 'Что делает каждая вещь, сколько стоит и насколько она редкая. Рамка вокруг картинки такая же, как в игре')
    C = [('#F7FAFC', '#A0AEC0'), ('#F0FFF4', '#48BB78'), ('#EBF8FF', '#3182CE'), ('#FAF5FF', '#805AD5'), ('#FFFFF0', '#D69E2E')]; W_ = (WIDE - 60 - 3 * 14) // 4; y = 92
    for i, r in enumerate(q['rank']): p.add(r.capitalize(), f'rounded=1;html=1;align=center;verticalAlign=middle;fontSize=13;fontStyle=1;fontColor=#1A202C;fillColor={C[i][0]};strokeColor={C[i][1]};strokeWidth=2;arcSize=20;' + F, 30 + i * 180, y, 166, 28)
    y += 44; card = lambda n, sub, t, im, c, x, y_: p.add(f'<table style="border-collapse:collapse;width:100%"><tr><td style="width:80px;vertical-align:top;padding:0">{im}</td><td style="vertical-align:top;text-align:left;padding:0 0 0 6px"><b style="font-size:14px">{html.escape(n)}</b><br><span style="color:#718096;font-size:11px">{html.escape(sub)}</span><br>{html.escape(t)}</td></tr></table>', f'rounded=1;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;spacing=6;fontSize=12;fontColor=#2D3748;fillColor={c[0]};strokeColor={c[1]};strokeWidth=2;arcSize=6;' + F, x, y_, W_, 98)
    big = {'weapon': 'Оружие', 'armor': 'Защита', 'charm': 'Сувениры'}
    for w, t in q['who'].items():
        p.add(html.escape(t.capitalize()), 'text;html=1;align=left;verticalAlign=middle;fontSize=20;fontStyle=1;fontColor=#1A202C;' + F, 30, y, 900, 32); y += 36
        for s in q['slot']:
            l = sorted((v['rank'], v['price'], v['n'], k) for k, v in q['items'].items() if v['who'] == w and v['slot'] == s)
            if not l: continue
            p.add(big[s], 'text;html=1;align=left;verticalAlign=middle;fontSize=14;fontStyle=1;fontColor=#4A5568;' + F, 30, y, 400, 22); y += 26
            for i, (r, c, n, k) in enumerate(l): card(n, f"{q['rank'][r]}, {c} золота", q['items'][k]['text'], pic(k), C[r], 30 + i % 4 * (W_ + 14), y + i // 4 * 110)
            y += -(-len(l) // 4) * 110 + 6
        y += 10
    p.add('Зелья', 'text;html=1;align=left;verticalAlign=middle;fontSize=20;fontStyle=1;fontColor=#1A202C;' + F, 30, y, 900, 32); y += 40
    for i, (k, (n, t)) in enumerate(q['drink'].items()): card(n, 'пьют на экране «Отряд»' if 'mana' not in k else 'на карте', t, pic(k), C[0], 30 + i * (W_ + 14), y)
    p.finish(y + 110); return p

# ---------- build all pages ----------
rule_page()
my_page()
names_page()
BETAS = False      # Крестьянина автор утвердил 27 декабря
tree_page('2. Крестьянин', 'v2_peasant', 'Ветка Крестьянина', 'Навыки наследуются. Цифры в черновике, для проверки в бою.',
          from_drawio('Крестьянина'), '#EBF8FF', '#2B6CB0', pics=folk_pics('peasant'), nodew=391)
BETAS = False      # Ополченца, Церковь и Пастуха автор утвердил 27 декабря
tree_page('5. Ополченец', 'v4_town', 'Ветка Ополченца (город)', 'Нанимается в городах и замках. Строй, стража, суд и храм.', V.TOWN, '#FFFFF0', '#B7791F', pics=folk_pics('militia'), nodew=391)
tree_page('6. Церковь', 'v6_church', 'Ветка Церкви', 'Послушника нанимают при церкви. Храмовники, лекари, звонари.', V.CHURCH, '#FAF5FF', '#6B46C1', pics=folk_pics('church'), nodew=391)
tree_page('3. Пастух', 'v2_shepherd', 'Ветка Пастуха', 'Лучники и охотники ушли в будущую ветку замка. Пращник растёт в камни или бумеранг.', from_drawio('Пастуха'), '#E6FFFA', '#2C7A7B', extra=lambda p, y: (p.box(V.BOOMERANG_FACTS, 30, y, WIDE - 60, 84, fill='#F7FAFC', stroke='#A0AEC0', fs=12), y + 96)[1], pics=folk_pics('shepherd'), nodew=391)

BETAS = True      # из зверей ждут только те, кто в WAIT; Шут, Убийца и ловцы утверждены 27 декабря
WAIT = ('Железный клык', 'Молодой дракон', 'Взрослый дракон', 'Огненный дракон', 'Ледяной дракон', 'Гидра', 'Старая гидра', 'Ядовитая гидра')

def beasts_extra(p, y):
    p.box('<b>Без хозяина</b> пойманный зверь растёт по одной ветке: только крепче и сильнее (серые карточки).<br>'
          '<b>Мелким зверям</b> (волк, кабан) ветки навыков открывает <b>Псарь</b> или Повелитель стаи. <b>Большим</b> (медведь, лось) открывает <b>Дрессировщик</b>, '
          '<b>чудовищам</b> (дракон, гидра) открывает <b>Хозяин чудовищ</b>. С ним в отряде зверь получает +50% опыта.<br>'
          'Если хозяин ушёл из отряда, изученные навыки остаются, новые ветки не открываются.', 30, y, p.w - 60, 90, fs=12)
    return y + 102
old = COLW, NODEW, PICS, GAPY; NODEW = 452; COLW = NODEW + 25; PICS = branch_pics('beast'); GAPY = 18; NO_OVERLAP = True
pb = Page('4. Приручённые звери', 'v2_beasts', X0 * 2 + 4 * COLW - 25)
pb.title('Приручённые звери'); y = beasts_extra(pb, 60); legend_skills(pb, 30, y); y += 30
tier_heads(pb, y, 1, 4); y += 30; used = []
for t in V.BEASTS2:
    for n in t:
        if not n['tag'] and not n['delta'] and not n['note']: n['note'] = 'Без навыков.'
    b = tree(pb, t, y, 1, '#EDF2F7', '#718096', used)
    pb.add('', 'line;strokeWidth=1;html=1;strokeColor=#CBD5E0;dashed=1;', 30, b + 10, X0 + 4 * COLW - 40, 4)
    y = b + 26
pb.finish(hex_cards(pb, used, y + 10)); COLW, NODEW, PICS, GAPY = old; WAIT = ()

def jester_extra(text):
    def f(p, y):
        p.box(text, 30, y, p.w - 60, 88, fill='#FFF5F5', stroke='#C53030', fs=12)
        return y + 100
    return f
BETAS = False
tree_page('5. Шут', 'v2_jester_a', 'Ветка Шута (выбран вариант А «Три ремесла»)', 'Три линии, у каждой одно ремесло. Варианты Б и В остались в файле v4.', V.JESTER_A, '#FFF5F5', '#C53030',
          jester_extra('<b>Насмешник</b> управляет врагами словами: насмешки, провокации, передразнивание, ложные приказы.<br>'
                       '<b>Фокусник</b> обманывает глаза: подмены, двойники, миражи, а ещё жонглирует ножами и огнём.<br>'
                       '<b>Карманник</b> крадёт всё: золото, усиления, ходы врага, добычу из сундуков.'), pics=branch_pics('jester2'), nodew=391)

def assassin_extra(p, y):
    p.box('<b>Откуда берётся.</b> Ветка убийцы не растёт из Оборванца. Наёмника нанимают в тавернах и лагерях наёмников, он дороже обычных новобранцев.<br>'
          'Три линии: <b>Тень</b> (невидимость), <b>Отравитель</b> (яды и метки), <b>Дуэлянт</b> (поединок один на один).<br>'
          '<b>В запасе, пока не придумано:</b> горный монастырь, где можно нанять Ученика (кунг-фу, защита от магии). Там же могут быть и другие редкие ветки.',
          30, y, p.w - 60, 84, fill='#EDF2F7', stroke='#1A202C', fs=12)
    return y + 96
tree_page('8. Убийца (новая ветка)', 'v2_assassin', 'Ветка Убийцы', 'Отдельная ветка: начинается с Наёмника, а не с Оборванца.', V.ASSASSIN, '#EDF2F7', '#1A202C', assassin_extra, pics=branch_pics('assassin'), nodew=391)
nets_page()
zoc_page()

# ---------- v7 pages 13-17: new branches with «цена силы» ----------
def note_h(htm, per=205):
    """height of a full-width note box: ~205 characters per line at font 12"""
    plain = [re.sub(r'<[^>]+>', '', s) for s in htm.split('<br>')]
    return 22 + 17 * sum(max(1, math.ceil(len(html.unescape(s)) / per)) for s in plain)

def price_extra(*texts):
    def f(p, y):
        for t in (V.PRICE_NOTE,) + texts:
            fill, stroke = ('#FFF5F5', '#9B2C2C') if t is V.PRICE_NOTE else ('#F7FAFC', '#A0AEC0')
            h = note_h(t); p.box(t, 30, y, p.w - 60, h, fill=fill, stroke=stroke, fs=12); y += h + 12
        return y
    return f
BETAS = True      # Купца и Великана автор будет перерабатывать
tree_page('13. Купец', 'v7_merchant', 'Ветка Купца', 'Торговля, удача и богатство. Сам почти не бьёт, зато приносит отряду деньги и превращает золото в силу.',
          V.MERCHANT, '#FFFFF0', '#975A16', price_extra(V.MIDAS_NOTE), pics=branch_pics('merchant'), nodew=391)
BETAS = False
tree_page('14. Колдун', 'v7_sorcerer', 'Ветка Колдуна', 'Огонь и лёд, проклятия и духи, некромантия. Сильные чары, но мало ОЗ и слабый удар.',
          V.SORCERER, '#F0FFF4', '#276749', price_extra(V.SORCERER_NOTE), pics=branch_pics('sorcerer'), nodew=391)
tree_page('15. Лучник', 'v7_archer', 'Ветка Лучника (замок)', 'Арбалеты, вольные стрелки, охотники. Лучники из резерва замка.',
          V.ARCHER, '#EBF8FF', '#2C5282', price_extra(), pics=branch_pics('archer'), nodew=391)
tree_page('16. Скелет', 'v7_skeleton', 'Ветка Скелета', 'Поднятые мертвецы. Серые карточки растут без хозяина, фиолетовые только при Некроманте в отряде.',
          V.SKELETON, '#EDF2F7', '#4A5568', price_extra(), pics=branch_pics('skeleton'), nodew=391)
tree_page('17. Дух', 'v7_spirit', 'Ветка Духа', 'Призванные духи. Ветки Призрака и Полтергейста растут сами. Ветка Хранителя и фиолетовые улучшения открываются только при Шамане в отряде.',
          V.SPIRIT, '#EBF4FF', '#4C51BF', price_extra(), pics=branch_pics('spirit'), nodew=391)
def giant_extra(p, y):
    for t in (V.GIANT_NOTE, V.GIANT_SIZE, V.DAVID_NOTE): h = note_h(t); p.box(t, 30, y, p.w - 60, h, fill='#F7FAFC', stroke='#A0AEC0', fs=12); y += h + 12
    return y
NO_OVERLAP = BETAS = True
tree_page('18. Великан', 'v7_giant', 'Ветка Великана', 'Горные великаны: железная дубина, огромная туша или камни. Дорогие и медленные, но каждый держит целый фланг.',
          V.GIANT, '#FFFAF0', '#7B341E', giant_extra, pics=branch_pics('giant'), nodew=423)
BETAS = False
def vale_extra(*notes):
    def f(p, y):
        for t in notes: h = note_h(t, min(205, int((p.w - 80) / 7))); p.box(t, 30, y, p.w - 60, h, fill='#FFFFF0', stroke='#D69E2E', fs=12); y += h + 12
        return y
    return f
NO_OVERLAP = BETAS = True
tree_page('25. Великан-шаман', 'v10_shaman', 'Ветка Великана-шамана', 'Долина великанов: каменный оберег и лечение, боевой бубен или вьюга.', V.SHAMAN, '#F0F4FF', '#434190', vale_extra(V.VALE_NOTE, V.GATE_NOTE), pics=branch_pics('elder'), nodew=423)
tree_page('26. Мамонт', 'v10_mammoth', 'Ветка Мамонта', 'Долина великанов: таран, бросок через себя или живая стена.', V.MAMMOTH, '#F7F3EE', '#744210', vale_extra(V.VALE_NOTE), pics=branch_pics('mammoth'), nodew=423)
tree_page('27. Боссы', 'v11_bosses', 'Боссы долины', 'Страж врат закрывает вход в Долину великанов, Скованный Вожак закрывает дорогу из неё на Олимп.', V.BOSSES, '#FFF5F5', '#9B2C2C', vale_extra(V.BOSS_NOTE, V.BOSS_IDEAS), pics=branch_pics('boss'), nodew=423)
def gods_pics(b):
    d = os.path.join(HERE, '..', 'art', 'gods'); return {n: (open(os.path.join(d, 'pics', i + '.png'), 'rb').read(), round(w * 2 * k), round(h * 2 * k)) for n, (i, w, h, k) in json.load(open(os.path.join(d, 'pics.json'), encoding='utf8'))[b].items()}
for n_, t_, g_, l_, b_, s_, c_ in ((28, 'Небесный страж', 'Небесного стража', V.GUARD, 'gguard', 'Чертоги богов: не пропускает врага, бьёт громом или судит раненых.', ('#FFFFF0', '#B7791F')), (29, 'Провидица', 'Провидицы', V.SEER, 'gseer', 'Чертоги богов: переплетает судьбы, назначает час или режет нить.', ('#F5F0FF', '#553C9A')), (30, 'Грифон', 'Грифона', V.GRIFFIN, 'griffin', 'Чертоги богов: падает с неба, закрывает своих крыльями или сметает врагов.', ('#F7F3EE', '#975A16')),
        (31, 'Кузнец богов', 'Кузнеца богов', V.SMITH, 'gforge', 'Чертоги богов: бьёт молотом, заряжает чужие мечи или одевает своих в золото.', ('#FFF5F0', '#9C4221')), (32, 'Горгона', 'Горгоны', V.GORGON, 'gorgon', 'Чертоги богов: стреляет из лука и превращает врагов в камень.', ('#F0FFF4', '#276749'))):
    tree_page(f'{n_}. {t_}', 'v12_' + b_, 'Ветка ' + g_, s_, l_, *c_, vale_extra(V.GODS_NOTE), pics=gods_pics(b_), nodew=423)
BETAS = False

# order pages by their number
# renumber nets/zoc after assassin
names = ['1. Что я предлагаю', '2. Правила', '3. Кузнец и новые имена', '4. Крестьянин', '5. Ополченец (город)', '6. Церковь', '7. Пастух',
         '8. Приручённые звери', '9. Шут', '10. Убийца', '11. Сети и капканы', '12. Зона контроля',
         '13. Купец', '14. Колдун', '15. Лучник', '16. Скелет', '17. Дух', '18. Великан']
order = {'v3_mine': 0, 'v2_rule': 1, 'v4_names': 2, 'v2_peasant': 3, 'v4_town': 4, 'v6_church': 5, 'v2_shepherd': 6, 'v2_beasts': 7, 'v2_jester_a': 8,
         'v2_assassin': 9, 'v2_nets': 10, 'v2_zoc': 11, 'v7_merchant': 12, 'v7_sorcerer': 13, 'v7_archer': 14, 'v7_skeleton': 15, 'v7_spirit': 16, 'v7_giant': 17}
from hero_page import make_hero_page, make_blank_page, BLANKS
root.append(make_hero_page(Path(HERE).parent / 'art' / 'hero', '19. Герои'))
names.append('19. Герои')
order['v7_heroes'] = 18
# страницы 20–23 заполняет автор. Если они уже есть в unit_trees_v7.drawio, берутся оттуда как есть, иначе рисуются пустыми
mine_ = Path(HERE).parent / 'unit_trees_v7.drawio'
mine_ = {d.get('id'): d for d in ET.parse(mine_).getroot().findall('diagram')} if mine_.exists() else {}
for k_, (ident_, nm_, page_, pid_) in enumerate(BLANKS):
    root.append(mine_[pid_] if pid_ in mine_ else make_blank_page(Path(HERE).parent / 'art' / 'hero', ident_, nm_, page_, pid_)); names.append(page_); order[pid_] = 19 + k_
items_page('24. Предметы'); names.append('24. Предметы'); order['v9_items'] = len(names) - 1
for pid_, nm_ in (('v10_shaman', '25. Великан-шаман'), ('v10_mammoth', '26. Мамонт'), ('v11_bosses', '27. Боссы'), ('v12_gguard', '28. Небесный страж'), ('v12_gseer', '29. Провидица'), ('v12_griffin', '30. Грифон'), ('v12_gforge', '31. Кузнец богов'), ('v12_gorgon', '32. Горгона')): order[pid_] = len(names); names.append(nm_)      # Долина великанов, предложение от 30.12
# страницы, которые автор завёл сам («Копия 19. Герои»), остаются как есть, в конце
for pid_, d_ in mine_.items():
    if pid_ not in order: order[pid_] = len(names); names.append(d_.get('name')); root.append(d_)
ds = sorted(root.findall('diagram'), key=lambda d: order[d.get('id')])
for d in ds: root.remove(d)
for d in ds: d.set('name', names[order[d.get('id')]]); root.append(d)

if ERR:
    print('ERRORS:'); [print(' ', e) for e in ERR]; sys.exit(1)
xml = ET.tostring(root, encoding='unicode')
if out_drawio: open(out_drawio, 'w', encoding='utf8').write(xml)
page_idx = int(os.environ.get('PAGE', '0'))
cfg = {'highlight': '#0000ff', 'nav': True, 'resize': True, 'toolbar': 'pages zoom layers lightbox edit', 'edit': '_blank', 'page': page_idx, 'xml': xml}
live = ('<script>let v=null;setInterval(async()=>{try{const t=await (await fetch("stamp.txt?"+Date.now())).text();'
        'if(v&&t!==v)location.reload();v=t}catch(e){}},2000)</script>\n') if LIVE else ''
out = ('<!DOCTYPE html>\n<html><head><meta charset="utf-8"/><title>Знамёна Севера — ветки юнитов v7</title></head>\n<body>\n'
       '<div class="mxgraph" style="max-width:100%;border:1px solid transparent;" data-mxgraph="' + html.escape(json.dumps(cfg, ensure_ascii=False), quote=True) + '"></div>\n'
       '<script type="text/javascript" src="https://viewer.diagrams.net/js/viewer-static.min.js"></script>\n' + live + '</body></html>\n')
open(out_html, 'w', encoding='utf8').write(out)
if LIVE: open(os.path.join(os.path.dirname(out_html), 'stamp.txt'), 'w').write(str(time.time()))
print('ok', len(xml), 'bytes,', len(ds), 'pages')
