class_name MapGen
extends RefCounted
## Каждый поход рисует новую карту: тропинки с развилками, река с мостами, озёра, леса, горы, снег на севере, осень сбоку.
## Одно и то же зерно всегда даёт одну и ту же карту, поэтому в сохранении лежит только оно.

const OLD_W := 1500  # такой ширины были карты до 1.9.21, старые походы на них и остались
const WIDE := 2100
const TALL := 3420
const NORTH := 2280  # высота карты Севера. Долина длиннее: Vale.H
const Q := 4  # во сколько раз маска мельче карты
const COLS := 4
const ROWS := 7
const KINDS := {
	castle = ["Замок", "Большой город с казармой и лекарем. Кто держит замок, тот получает 30 золота в день."],
	town = ["Город", "Наём, лавка и ночлег. Городу дерутся не рады, зато рады золоту."],
	village = ["Деревня", "Крестьяне и пастухи готовы встать под знамя. Можно переночевать."],
	church = ["Церковь", "Послушники и зелья. Раненых лечат за небольшую плату."],
	mine = ["Рудник", "Приносит 20 золота в день тому, кто его держит."],
	dungeon = ["Подземелье", "Внизу кто-то ходит. Сундуки там полные."],
	graves = ["Кладбище", "По ночам здесь неспокойно."],
	hut = ["Хижина колдуна", "Ученики колдуна ищут, к кому пристать."],
	tavern = ["Таверна", "Тёплая постель, шуты и купцы."],
	camp = ["Лагерь наёмников", "Дерутся за тех, кто платит."],
	lair = ["Логово зверей", "Следы свежие, кости тоже."],
	dragon = ["Драконья гора", "Земля тёплая, и пахнет дымом."],
	hydra = ["Логово гидры", "Вода чёрная, и в ней кто-то ворочается."],
	gates = ["Вход в долину", "Створы в рунах выше любой башни. Перед ними стоит каменный страж с ключом в руках. Обойти его нельзя."],
	throne = ["Дорога на Олимп", ""],
	olymp = ["Конец долины", ""],
	nook = ["Потайная лавка", ""],
	den = ["Разбойничий схрон", ""],
	cairn = ["Забытая могила", ""],
	hollow = ["Находка", ""],
	hermit = ["Отшельник", ""],
	ring = ["Ведьмин круг", ""],
	gate = ["Перевал", "Старая застава. Гарнизон никого не пускает."],
	mill = ["Мельница", "Приносит 8 золота в день. Охраны почти нет."],
	field = ["Хутор", "Приносит 6 золота в день."],
	tower = ["Дозорная башня", "С башни видно всю округу, даже ночью."],
	shrine = ["Святилище", "Вода возвращает силы. Раз в день лечит весь отряд."],
	cross = ["Развилка", "Просто место, где сходятся тропинки."]}
const MORE := {graves = ["Старый погост", "Безымянное кладбище"], tavern = ["Таверна «Три весла»", "Постоялый двор у маяка"], camp = ["Лагерь «Рваный парус»"], field = ["Дальний хутор"]}  # на большой карте мест больше
const NAMES := {
	castle = ["Железный замок", "Воронья крепость", "Белый кремль", "Замок Трёх Ветров", "Соколиный замок", "Лисья крепость"],
	town = ["Град Снеговой", "Новая Пристань", "Торжок", "Медовая слобода"],
	village = ["Малые Ёлки", "Верхние Пеньки", "Косой Брод", "Заячья Горка", "Тихий Омут", "Рябинка"],
	church = ["Церковь на холме", "Белая часовня"], mine = ["Старый рудник", "Медная яма"], dungeon = ["Чёрный склеп", "Гнилой подвал", "Забытые катакомбы"],
	graves = ["Воронье кладбище"], hut = ["Хижина на болоте"], tavern = ["Таверна «Пьяный лось»"], camp = ["Лагерь «Вольные клинки»"],
	lair = ["Волчий яр", "Медвежий угол"], dragon = ["Драконья гора"], hydra = ["Гнилая топь"], gate = ["Северный перевал"], mill = ["Мельница деда Фомы", "Ветряк"], field = ["Хутор Сытый", "Дальний хутор"], tower = ["Дозорная башня"], shrine = ["Светлый ключ"]}

const Vale := preload("res://scripts/vale.gd")
const Coast := preload("res://scripts/coast.gd")
const Nooks := preload("res://scripts/nooks.gd")
var W := OLD_W
var H := NORTH
var form := 0  # 0 — прежняя прямоугольная карта, 1 — у карты своя фигура и потайные места, 2 — за краем лес, а врата бывают и сбоку
var coast: Coast
var rows: Array = []  # узлы по рядам, только у новой формы
var lanes: Array = []  # лазы сквозь чащу к потайным местам
var lane := PackedByteArray()  # 1 — лаз и поляна, 2 — густая чаща вокруг них
var vale := false
var plan := {}  # места, дороги и река долины: Vale.plan
var gated := false  # это карта Долины великанов
var extra: Array = []  # дома, которые просто стоят: [картинка, x, y]
var snow_line := 420.0
var rng = RandomNumberGenerator.new()
var nodes: Array = []  # {p, kind, name}
var edges: Array = []  # {a, b, pts, len}
var adj: Array = []  # узел -> [[сосед, тропинка]]
var props: Array = []  # [имя, x, y, масштаб]
var bridges: Array = []
var mask: ImageTexture
var paths := PackedByteArray()  # то же, что trail
var trail: ImageTexture  # тропинки для ground.gdshader: r — близость к середине, g — насколько протоптано
var start := 0
var boss := 0
var n1 = FastNoiseLite.new()
var n2 = FastNoiseLite.new()
var mw: int
var mh: int
var buf = PackedByteArray()
var river: Array = []
var fall_side := 0
var seed_ := 0

## gated — стоят ли на карте врата Долины великанов: пока только в Творчестве
func _init(seed: int, vale_ := false, gated_ := false, form_ := 0) -> void:
	form = form_
	seed_ = seed
	vale = vale_
	gated = gated_
	rng.seed = seed
	n1.seed = seed
	n1.frequency = 0.0042
	n2.seed = seed + 9
	n2.frequency = 0.0075
	if vale:
		plan = Vale.plan(form, seed)
	H = Vale.high(form) if vale else TALL if form else NORTH
	W = WIDE if form else OLD_W
	flip = form > 0 and absi(hash([seed, "зеркало"])) % 2 == 1
	if form:
		coast = Coast.new(seed, W, H)
		lane.resize(W / Q * (H / Q))
		exit = side_of(seed)
		if form > 1:
			exit = exit_of(seed)
			if exit:
				flip = exit == 3  # у врат хутор, а не крепость
				cold = Vector2((0.0 if exit == 1 else float(W)) if vale else (float(W) if exit == 1 else 0.0), Vale.gate_at(form) if vale else gate_y(seed))
			coast.woods = not vale
			coast.gate = cold.y
			coast.exit = exit
		if not vale:
			coast.north(seed, exit)
			var y := H * (0.20 + absi(hash([seed, "пост"])) % 100 * 0.002)
			post = [Vector2(W / 2.0, 54), Vector2(coast.side(y, 1) - 215, y), Vector2(W * (0.4 + absi(hash([seed, "пост"])) % 100 * 0.002), H - 285), Vector2(coast.side(y, 0) + 215, y)][exit]
			if form > 1 and exit:
				post = Vector2(W - 70 if exit == 1 else 70, cold.y)
	mw = W / Q
	mh = H / Q
	buf.resize(mw * mh * 4)
	fall_side = 1 if rng.randf() < 0.5 else -1
	if vale:
		_valley()
	else:
		_nodes()
		_water()
		_roads()
		_kinds()
	_trail()
	_plants()
	mask = ImageTexture.create_from_image(Image.create_from_data(mw, mh, false, Image.FORMAT_RGBA8, buf))

## герой начинает у одного края карты, врата долины стоят у противоположного. Вверху дорога идёт прямо сквозь врата,
## у других краёв врата стоят в горе, и проход ведёт под ней
var exit := 0
var post := Vector2.ZERO  # где стоят врата
static func side_of(seed: int) -> int:
	return absi(hash([seed, "край"])) / 16 % 4
## новые карты: врата вверху, справа или слева, и долина лежит прямо за ними
static func exit_of(seed: int) -> int:
	return [0, 1, 3][absi(hash([seed, "край"])) / 16 % 3]
static func gate_y(seed: int) -> float:
	var k := absi(hash([seed, "пост"])) % 100 * 0.01
	return roundf((TALL * (0.20 + k * 0.40) if k < 0.5 else TALL * (0.76 + (k - 0.5) * 0.18)) / 30) * 30
## начало долины в точках Севера
static func beyond(seed: int, form_: int) -> Vector2:
	var e := exit_of(seed) if form_ > 1 else 0
	if e == 0:
		return Vector2(0, -Vale.high(form_))
	return Vector2(WIDE if e == 1 else -WIDE, gate_y(seed) - Vale.gate_at(form_))
## у боковых врат снег по обе стороны: из прохода тянет холодом. Это точка на границе карт
var cold := Vector2(-9999, 0)
## точка из vale.gd на этой карте: новая карта шире, и в половине походов долина отражена
var flip := false
func _at(x: float, y: float) -> Vector2:
	return Vector2((OLD_W - x if flip else x) + (W - OLD_W) / 2.0, y)
func land(p: Vector2) -> float:
	return coast.land(p) if form else 9999.0
## докуда стены гор могут подойти к дорогам и домам долины
func _room() -> Array:
	var n := int(H / Coast.STEP) + 1
	var a := PackedFloat32Array()
	var b := PackedFloat32Array()
	a.resize(n)
	a.fill(W * 0.36)
	b.resize(n)
	b.fill(W * 0.64)
	var keep := func(p: Vector2, r: float, up: float) -> void:
		for i in range(maxi(0, int((p.y - up) / Coast.STEP)), mini(n - 1, int((p.y + up * 0.7) / Coast.STEP)) + 1):
			a[i] = minf(a[i], p.x - r)
			b[i] = maxf(b[i], p.x + r)
	for q in nodes:
		keep.call(q.p, 190.0 if q.has("art") else 90.0, 230.0)
	for q in extra:
		keep.call(Vector2(q[1], q[2]), 120.0, 150.0)
	for e in edges:
		for i in range(0, e.pts.size(), 4):
			if cold.x < 0 or absf(e.pts[i].x - cold.x) > 420:
				keep.call(e.pts[i], 80.0, 90.0)
	return [a, b]
## Долина великанов: места, река и дороги из vale.gd
func _valley() -> void:
	snow_line = plan.snow
	var at_ := {}
	for id in plan.spots:
		var q: Array = plan.spots[id]
		var p := _at(q[0], q[1])
		if id == "gates" and form > 1 and exit:
			p = Vector2(Vale.DOOR if exit == 1 else W - Vale.DOOR, plan.side)
			q = q.duplicate()
			q[3] = "v_wgates" if exit == 1 else "v_egates"
		var n := {p = p, kind = q[2], name = "Развилка", c = clampi(int(p.x / W * COLS), 0, COLS - 1), r = clampi(roundi((p.y - 230) / ((H - 420.0) / (ROWS - 1))), 0, ROWS - 1)}
		if q.size() > 3:
			n.merge({art = q[3], name = q[4], label = q[5], text = q[6]}, true)
		at_[id] = nodes.size()
		nodes.append(n)
		adj.append([])
	start = at_[Vale.FROM]
	boss = at_.throne
	for q in plan.extra:
		var p := _at(q[1], q[2])
		extra.append([q[0], p.x, p.y])
	var rift: Array = plan.rift.map(func(q): return _at(q[0], q[1]))
	if flip:
		rift.reverse()
	if form:
		rift.push_front(Vector2(-60, rift[0].y + 30))
		rift.append(Vector2(W + 60, rift[-1].y - 30))
	var l := Vale.curve(rift)
	for i in range(-2, W / 14 + 3):
		var k := 0
		while k < l.size() - 1 and l[k].x < i * 14.0:
			k += 1
		river.append(Vector2(i * 14.0, l[k].y))
	var n5 = FastNoiseLite.new()
	n5.seed = seed_ + 55
	n5.frequency = 0.013
	for i in mw:
		var x = (i + 0.5) * Q
		var c = ry_(x)
		var lean = 1.0 / sqrt(1.0 + pow((ry_(x + 12) - ry_(x - 12)) / 24.0, 2))
		for j in range(maxi(0, int((c - 90) / Q)), mini(mh, int((c + 90) / Q))):
			shore(i, j, 40.0 + n5.get_noise_1d(x) * 9.0 - absf((j + 0.5) * Q - c + n5.get_noise_1d(x + 5000) * 6.0) * lean)
	if form > 1 and exit:
		extra.append(["v_wfront" if exit == 1 else "v_efront", nodes[start].p.x, nodes[start].p.y + 42])
	for w in plan.ways:
		var a: int = at_[w[0]]
		var b: int = at_[w[-1]]
		var pts := Vale.curve(w.map(func(q): return nodes[at_[q]].p if q is String else _at(q[0], q[1])))
		if form > 1 and exit and w[0] == "gates":
			var g0: Vector2 = nodes[a].p
			var s := 1.0 if exit == 1 else -1.0
			pts = Vale.curve([g0, g0 + Vector2(s * 130, 0), g0 + Vector2(s * 410, -34), nodes[b].p + Vector2(-s * 220, -70), nodes[b].p])
		var L := 0.0
		for i in pts.size() - 1:
			L += pts[i].distance_to(pts[i + 1])
		adj[a].append([b, edges.size()])
		adj[b].append([a, edges.size()])
		edges.append({a = a, b = b, pts = pts, len = L})
		for p in pts:
			dab(p.x, p.y, 30 if form > 2 else 21, 1)
	if form:
		coast.valley(seed_, _room())
	for x in plan.bridges:
		var x0 := _at(x, 0)
		bridges.append([Vector2(x0.x, ry_(x0.x)), Vector2(0, -1), 104.0])
	var th: Vector2 = nodes[boss].p
	door2 = PackedVector2Array([th, th + Vector2(0, -60), th + Vector2(0, Vale.RIDGE.x - 30)])
	for n in nodes:
		dab(n.p.x, n.p.y, 34, 1)
	var g: Vector2 = nodes[start].p
	door = PackedVector2Array([g, Vector2(g.x, H - 30), Vector2(g.x, H - 3)])
	if form > 1 and exit:
		var x := 3.0 if exit == 1 else W - 3.0
		door = PackedVector2Array([g, Vector2(lerpf(g.x, x, 0.6), g.y), Vector2(x, g.y)])
	for q in door:
		dab(q.x, q.y, 26, 1)
## земля под домом с наброска вместе с его двором
func plot(name: String, p: Vector2) -> Rect2:
	var a: Array = D.land[name]
	return Rect2(p.x - a[4], p.y + 18 - a[5], a[2], a[3])

## круглый мазок в маску: ch — канал
func dab(x: float, y: float, r: float, ch: int, top := 255.0) -> void:
	var cx = x / Q
	var cy = y / Q
	var q = r / Q
	for j in range(maxi(0, int(cy - q)), mini(mh, int(cy + q) + 2)):
		for i in range(maxi(0, int(cx - q)), mini(mw, int(cx + q) + 2)):
			var d = sqrt((i - cx) * (i - cx) + (j - cy) * (j - cy)) / q
			if d < 1.0:
				var v = int(top * minf(1.0, (1.0 - d) * 1.6))
				var k = (j * mw + i) * 4 + ch
				if buf[k] < v:
					buf[k] = v

## вода под точкой, а за краем карты вода у самого края: дерево, растущее за рамкой, видно поверх моря
func wet_(p: Vector2) -> int:
	return at(Vector2(clampf(p.x, 2, W - 2), clampf(p.y, 2, H - 2)), 0)
func at(p: Vector2, ch: int) -> int:
	var i = int(p.x / Q)
	var j = int(p.y / Q)
	if i < 0 or j < 0 or i >= mw or j >= mh:
		return 0
	return buf[(j * mw + i) * 4 + ch]

## новая форма: ряды идут от берега до берега, в узком месте мест меньше
func _nodes_() -> void:
	const N := 10
	var sy := (H - 440.0) / (N - 1)
	for r in N:
		var y := 230 + r * sy
		var a := coast.side(y, 0) + 125
		var b := coast.side(y, 1) - 125
		var n := clampi(int((b - a) / 385) + 1, 2, 5)
		var dx := (b - a) / (n - 1)
		rows.append([])
		for c in n:
			var p := Vector2(a + c * dx + rng.randf_range(-0.2, 0.2) * dx, y + rng.randf_range(-0.24, 0.24) * sy)
			p.y = clampf(p.y, 205, H - 200)
			p.x = clampf(p.x, coast.side(p.y, 0) + 112, coast.side(p.y, 1) - 112)
			if exit and absf(p.y - post.y + 60) < 250:  # место под гору с вратами
				if exit == 1:
					p.x = minf(p.x, post.x - 265 - (n - 1 - c) * 60)
				elif exit == 3:
					p.x = maxf(p.x, post.x + 265 + c * 60)
				elif absf(p.x - post.x) < 265:
					p.x = post.x + (265 if p.x > post.x else -265)
			rows[r].append(nodes.size())
			nodes.append({p = p, kind = "cross", name = "", c = mini(COLS - 1, int(p.x / W * COLS)), r = roundi(r * 6.0 / (N - 1)), row = r})
	match exit:
		0:
			start = rows[-1][rows[-1].size() / 2]
			boss = rows[0][rng.randi() % rows[0].size()]
		2:
			start = rows[0][rows[0].size() / 2]
			boss = rows[-1][rng.randi() % rows[-1].size()]
		_:
			start = rows[rng.randi_range(4, 7)][0 if exit == 1 else -1]
			boss = rows[clampi(roundi((post.y - 230) / sy) + rng.randi_range(-1, 1), 0, N - 1)][-1 if exit == 1 else 0]
			if form > 1:  # по высоте тоже подальше от врат: бывает, что поход начинается в самом углу карты
				start = rows[rng.randi_range(5, 9) if post.y < H / 2.0 else rng.randi_range(0, 4)][0 if exit == 1 else -1]
	var a := nodes[start].p as Vector2  # чем дальше от деревни к вратам, тем сильнее враги
	var way := (post - a).normalized()
	var far := 1.0
	for n in nodes:
		far = maxf(far, (n.p - a).dot(way))
	for n in nodes:
		if exit:
			n.r = 6 - roundi(6 * clampf((n.p - a).dot(way) / far, 0, 1))
	nodes[start].r = 6
	nodes[boss].r = 0
## море за берегом
func _sea() -> void:
	if form > 1:
		_gulf()
		return
	for j in mh:
		var y := (j + 0.5) * Q
		var spans: Array = [[0, int((coast.side(y, 0) + 60) / Q)], [int((coast.side(y, 1) - 60) / Q), mw]]
		if y > H - 240 or exit and y < 240:
			spans = [[0, mw]]
		var open := y > 150 or exit > 0
		var a := coast.side(y, 0) - 95 / coast.slope(y, 0) if open else -1.0
		var b := coast.side(y, 1) + 95 / coast.slope(y, 1) if open else W + 1.0
		for s in spans:
			for i in range(maxi(0, s[0]), mini(mw, s[1])):
				var x := (i + 0.5) * Q
				if x < a or x > b or y > H - 30:  # открытое море
					buf[(j * mw + i) * 4] = 255
				else:
					shore(i, j, -coast.land(Vector2(x, y)) * 0.9)
## море с одной стороны, дальше берег уходит в лес
func _gulf() -> void:
	for j in mh:
		var y := (j + 0.5) * Q
		if absf(y - coast.bay.y) > coast.bay_r.y + 120:
			continue
		var edge_ := y > H - 240 or exit > 0 and y < 240
		var a := coast.side(y, 0) + 60
		var b := coast.side(y, 1) - 60
		for i in mw:
			var x := (i + 0.5) * Q
			if x > a and x < b and not edge_:
				continue
			var d := -coast.land(Vector2(x, y)) * 0.9
			if d < -32:
				continue
			d = minf(d, coast.sea(Vector2(x, y)))
			if d > -32:
				shore(i, j, d)
func _links() -> Array:
	var want: Array = []
	var add := func(a: int, b: int) -> void:
		if not [a, b] in want:
			want.append([a, b])
	var close := func(i: int, l: Array) -> int:
		var best: int = l[0]
		for k in l:
			if absf(nodes[k].p.x - nodes[i].p.x) < absf(nodes[best].p.x - nodes[i].p.x):
				best = k
		return best
	for r in rows.size():
		for c in rows[r].size() - 1:
			add.call(rows[r][c], rows[r][c + 1])
		if r < rows.size() - 1:
			for i in rows[r]:
				add.call(i, close.call(i, rows[r + 1]))
			for i in rows[r + 1]:
				add.call(close.call(i, rows[r]), i)
	if exit and form == 1:  # сквозь гору с вратами дорог нет
		want = want.filter(func(e): return Geometry2D.get_closest_point_to_segment(post + Vector2(0, -60), nodes[e[0]].p, nodes[e[1]].p).distance_to(post + Vector2(0, -60)) > 185)
	return want
func _nodes() -> void:
	if form:
		_nodes_()
		return
	var sx = (W - 260.0) / (COLS - 1)
	var sy = (H - 420.0) / (ROWS - 1)
	for r in ROWS:
		for c in COLS:
			var p = Vector2(130 + c * sx, 230 + r * sy) + Vector2(rng.randf_range(-0.27, 0.27) * sx, rng.randf_range(-0.27, 0.27) * sy)
			p.x = clampf(p.x, 100, W - 100)
			nodes.append({p = p, kind = "cross", name = "", c = c, r = r})
	start = (ROWS - 1) * COLS + rng.randi_range(1, 2)
	boss = rng.randi_range(0, COLS - 1)

func _water() -> void:
	# река между двумя рядами: берег не задевает развилки
	var r = rng.randi_range(4, 6) if form else rng.randi_range(2, 4)
	var key := "row" if form else "r"
	if form:
		_sea()
	var y := 0.0
	var up := 0.0
	var dn := 99999.0
	for n in nodes:
		if n[key] == r:
			up = maxf(up, n.p.y)
		if n[key] == r + 1:
			dn = minf(dn, n.p.y)
	if dn - up < 130:  # слишком тесно: раздвинуть ряды
		for n in nodes:
			if n[key] == r and n.p.y > up - 70:
				n.p.y -= 70
			if n[key] == r + 1 and n.p.y < dn + 70:
				n.p.y += 70
		up -= 70
		dn += 70
	if form > 1:  # сдвиг рядов мог вынести место за край
		for q in nodes:
			for k in 30:
				if land(q.p) < 70:
					q.p.x = move_toward(q.p.x, (coast.side(q.p.y, 0) + coast.side(q.p.y, 1)) / 2, 12)
	y = (up + dn) / 2
	var room = maxf(12, (dn - up) / 2 - 70)
	var ph = rng.randf() * TAU
	for i in range(-2, W / 14 + 3):
		var x = i * 14.0
		river.append(Vector2(x, y + sin(x * 0.0061 + ph) * room * 0.6 + sin(x * 0.0148 + ph * 2) * room * 0.4))
	# русло разной ширины: где уже и глубже, где разлилось
	var n = FastNoiseLite.new()
	n.seed = seed_ + 55
	n.frequency = 0.011
	for i in mw:
		var x = (i + 0.5) * Q
		var c = ry_(x)
		var lean = 1.0 / sqrt(1.0 + pow((ry_(x + 12) - ry_(x - 12)) / 24.0, 2))
		if land(Vector2(x, c)) < -60 and (form < 2 or at(Vector2(x, c), 0) > 250):
			continue
		var wide = 30.0 + n.get_noise_1d(x) * 15.0
		var skew = n.get_noise_1d(x + 5000) * 7.0
		for j in range(maxi(0, int((c - 90) / Q)), mini(mh, int((c + 90) / Q))):
			shore(i, j, wide - absf((j + 0.5) * Q - c + skew) * lean)

## вода в маске: d точек до берега, внутри озера больше нуля. 128 это сам берег
func shore(i: int, j: int, d: float) -> void:
	var k = (j * mw + i) * 4
	buf[k] = maxi(buf[k], clampi(int(128 + d * 4), 0, 255))
## середина реки без ступенек
func ry_(x: float) -> float:
	var u = clampf(x / 14 + 2, 0, river.size() - 1.001)
	return lerpf(river[int(u)].y, river[int(u) + 1].y, u - int(u))
func _spline(a: Vector2, b: Vector2, straight := false) -> PackedVector2Array:
	return _ashore(_bend(a, b, straight)) if form and not vale else _bend(a, b, straight)
## дорога вдоль моря огибает бухты
func _ashore(l: PackedVector2Array) -> PackedVector2Array:
	var hit := false
	for k in 4:
		for i in range(1, l.size() - 1):
			var y := l[i].y
			var x := clampf(l[i].x, coast.side(y, 0) + 52 / coast.slope(y, 0), coast.side(y, 1) - 52 / coast.slope(y, 1))
			hit = hit or x != l[i].x
			l[i].x = x
			if l[i].y > H - 195:
				l[i].y = H - 195
				hit = true
		if not hit:
			break
		for z in 3:
			var was := l.duplicate()
			for i in range(1, l.size() - 1):
				l[i] = (was[i - 1] + was[i] * 2 + was[i + 1]) / 4
	return l
func _bend(a: Vector2, b: Vector2, straight := false) -> PackedVector2Array:
	var d = b - a
	var n = d.orthogonal().normalized()
	var pts = PackedVector2Array()
	var s = 0.0 if straight else rng.randf_range(-1, 1)
	var t2 = rng.randf_range(-1, 1)
	var L = d.length()
	var c = int(L / 7) + 2
	for i in c + 1:
		var t = float(i) / c
		var o = sin(t * PI) * s * L * 0.14 + sin(t * TAU) * t2 * L * (0.0 if straight else 0.07)
		pts.append(a + d * t + n * o)
	return pts

## рядом уже есть мост: вторая тропинка сворачивает к нему, а не строит свой вплотную. Пусто — свой мост нужен
func _share(pts: PackedVector2Array) -> PackedVector2Array:
	var none := PackedVector2Array()
	if _cross_river(pts) != 1:
		return none
	var k := 0
	while (pts[k].y - ry(pts[k].x)) * (pts[k + 1].y - ry(pts[k + 1].x)) >= 0:
		k += 1
	for b in bridges:
		if b[0].distance_to(pts[k]) > 175:
			continue
		var a := pts[0]
		var z := pts[-1]
		var w: Vector2 = b[1]
		if (a.y - ry(a.x)) * ((b[0] - w * 60).y - ry((b[0] - w * 60).x)) < 0:
			w = -w
		var p1: Vector2 = b[0] - w * (b[2] / 2 + 8)
		var p2: Vector2 = b[0] + w * (b[2] / 2 + 8)
		var r := PackedVector2Array()
		var d1 := a.distance_to(p1) * 0.4
		var d2 := p2.distance_to(z) * 0.4
		var n := maxi(2, int(a.distance_to(p1) / 7))
		for i in n:
			r.append(a.bezier_interpolate(a + (pts[mini(4, pts.size() - 1)] - a).normalized() * d1, p1 - w * d1, p1, float(i) / n))
		n = int(p1.distance_to(p2) / 7)
		for i in n:
			r.append(p1.lerp(p2, float(i) / n))
		n = maxi(2, int(p2.distance_to(z) / 7))
		for i in n + 1:
			r.append(p2.bezier_interpolate(p2 + w * d2, z + (pts[maxi(0, pts.size() - 5)] - z).normalized() * d2, z, float(i) / n))
		if _cross_river(r) == 1:
			return r
	return none

func _cross_river(pts: PackedVector2Array) -> int:
	var c := 0
	for i in pts.size() - 1:
		if (pts[i].y - ry(pts[i].x)) * (pts[i + 1].y - ry(pts[i + 1].x)) < 0:
			c += 1
	return c

func ry(x: float) -> float:
	var i = clampi(int(x / 14) + 2, 0, river.size() - 1)
	return river[i].y

func _roads() -> void:
	var want: Array = _links() if form else []
	for i in 0 if form else nodes.size():
		var n: Dictionary = nodes[i]
		if n.c < COLS - 1:
			want.append([i, i + 1])
		if n.r < ROWS - 1:
			want.append([i, i + COLS])
			if n.c < COLS - 1 and rng.randf() < 0.22:
				want.append([i, i + COLS + 1] if rng.randf() < 0.5 else [i + 1, i + COLS])
	# лишние убираем, но каждое место остаётся доступно с двух сторон
	var order = want.duplicate()
	_mix(order)
	var cut := 0
	var most = int(want.size() * 0.3)
	for e in order:
		if cut >= most:
			break
		var rest = want.filter(func(q): return q != e)
		if _twice(rest):
			want = rest
			cut += 1
	# через реку 2–3 моста
	for i in nodes.size():
		adj.append([])
	for e in want:
		var a: Vector2 = nodes[e[0]].p
		var b: Vector2 = nodes[e[1]].p
		var pts = _spline(a, b)
		if (a.y - ry(a.x)) * (b.y - ry(b.x)) > 0:
			for tries in 8:
				if _cross_river(pts) == 0:
					break
				pts = _spline(a, b, tries > 5)
		else:
			for tries in 8:
				if _cross_river(pts) == 1:
					break
				pts = _spline(a, b, tries > 5)
		var same := _share(pts)
		if same.size():
			pts = same
		var L := 0.0
		for i in pts.size() - 1:
			L += pts[i].distance_to(pts[i + 1])
		adj[e[0]].append([e[1], edges.size()])
		adj[e[1]].append([e[0], edges.size()])
		edges.append({a = e[0], b = e[1], pts = pts, len = L})
		for p in pts:
			dab(p.x, p.y, 21, 1)
		for i in pts.size() - 1:
			if (pts[i].y - ry(pts[i].x)) * (pts[i + 1].y - ry(pts[i + 1].x)) < 0:
				var way = (pts[mini(i + 5, pts.size() - 1)] - pts[maxi(i - 5, 0)]).normalized()
				var flow = Vector2(60, ry(pts[i].x + 30) - ry(pts[i].x - 30)).normalized()
				if same.is_empty():
					bridges.append([(pts[i] + pts[i + 1]) / 2, way, clampf(80.0 / maxf(0.4, absf(way.cross(flow))) + 26, 104, 176)])
	for n in nodes:
		dab(n.p.x, n.p.y, 34, 1)

func _mix(l: Array) -> void:
	for i in range(l.size() - 1, 0, -1):
		var j = rng.randi_range(0, i)
		var t = l[i]
		l[i] = l[j]
		l[j] = t

## нет тупиков: убери любую тропинку, и всё равно дойдёшь куда угодно
func _twice(es: Array) -> bool:
	for skip in range(-1, es.size()):
		var g := {}
		for i in es.size():
			if i == skip:
				continue
			g.get_or_add(es[i][0], []).append(es[i][1])
			g.get_or_add(es[i][1], []).append(es[i][0])
		var seen = {0: 1}
		var st = [0]
		while st.size():
			for k in g.get(st.pop_back(), []):
				if not seen.has(k):
					seen[k] = 1
					st.append(k)
		if seen.size() < nodes.size():
			return false
	return true

func _kinds() -> void:
	nodes[start].kind = "village"
	nodes[boss].kind = "castle"
	var near: Array = adj[start].map(func(e): return e[0])
	var free: Array = []
	for i in nodes.size():
		if i != start and i != boss:
			free.append(i)
	var put = func(kind: String, ok: Callable) -> void:
		var l = free.filter(ok)
		if l.is_empty():
			l = free
		if l.is_empty():
			return
		var i: int = l[rng.randi() % l.size()]
		nodes[i].kind = kind
		free.erase(i)
	var row = func(a: int, b: int) -> Callable: return func(i): return nodes[i].r >= a and nodes[i].r <= b and _far(i, nodes[i].kind)
	put.call("field", func(i): return i in near)
	put.call("graves", func(i): return i in near or nodes[i].r >= 5)
	put.call("castle", row.call(2, 3))
	put.call("castle", row.call(4, 5))
	put.call("dragon", row.call(0, 1))
	put.call("gate", row.call(1, 2))
	put.call("town", row.call(4, 6))
	put.call("town", row.call(1, 3))
	put.call("village", row.call(3, 4))
	put.call("village", row.call(0, 2))
	put.call("church", row.call(4, 6))
	put.call("church", row.call(0, 3))
	put.call("mine", row.call(3, 5))
	put.call("mine", row.call(0, 2))
	put.call("dungeon", row.call(3, 5))
	put.call("dungeon", row.call(0, 2))
	put.call("hut", row.call(2, 5))
	put.call("tavern", row.call(3, 6))
	put.call("camp", row.call(1, 4))
	put.call("lair", row.call(4, 6))
	put.call("lair", row.call(1, 3))
	put.call("mill", row.call(2, 6))
	put.call("tower", row.call(1, 5))
	put.call("shrine", row.call(1, 5))
	if form:  # карта больше, и мест на ней больше
		for q in [["field", 3, 5], ["mill", 1, 4], ["tower", 0, 3], ["graves", 1, 4], ["tavern", 0, 2], ["camp", 4, 5]]:
			if free.size() > 8:
				put.call(q[0], row.call(q[1], q[2]))
	var used := {}
	for n in nodes:
		if NAMES.has(n.kind):
			var l: Array = NAMES[n.kind] + (MORE.get(n.kind, []) if form else [])
			var k: int = used.get(n.kind, rng.randi() % l.size())
			n.name = l[k % l.size()]
			used[n.kind] = k + 1
		else:
			n.name = "Развилка"

func _far(_i: int, _k: String) -> bool:
	return true

## картинка места на карте
func look(i: int, owner: int) -> String:
	if nodes[i].has("art"):
		return nodes[i].art
	var k: String = nodes[i].kind
	match k:
		"castle":
			return ["keep3", "keep0", "keep1", "keep2", "keep4", "keep4"][clampi(owner, 0, 5)]
		"town":
			return ["town3", "town2"][i % 2]
		"village":
			return ["town0", "town1"][i % 2]
		"mine":
			return "mine%d" % (i % 2)
		"field":
			return "field%d" % (i % 2)
		"dragon":
			return ("i" if ice() else "") + ("dragon_" if owner == 1 else "dragon")  # побеждённого дракона на горе нет
		"hydra":
			return "hydra_" if owner == 1 else "hydra"
	return k

## какой дракон живёт на горе в этом походе: ледяной или огненный. Решает зерно карты
func ice() -> bool:
	return absi(hash([seed_, "дракон"])) / 64 % 2 == 1
## что сказано о месте
func about(i: int, done := false) -> String:
	if done and nodes[i].kind == "gates":
		return "Страж рассыпался камнями, его ключ теперь у вас. Врата открыты: за ними Долина великанов."
	if done and nodes[i].kind == "throne":
		return "Цепи порваны, трон пуст. Проход сквозь гору открыт, за ним лестница на Олимп."
	if nodes[i].has("text"):
		return nodes[i].text
	if nodes[i].kind == "hydra" and done:
		return "Гидра ушла на дно, но вода всё такая же чёрная."
	return "Камни в инее, и ветер пахнет снегом." if nodes[i].kind == "dragon" and ice() else KINDS[nodes[i].kind][1]

func label(i: int) -> String:
	return nodes[i].get("label", KINDS[nodes[i].kind][0])

func snowy(p: Vector2) -> bool:
	return p.y < snow_line + n1.get_noise_2d(p.x, p.y) * 170 or vale and cold.x < 0 and p.y > H - 190 + n1.get_noise_2d(p.x, p.y) * 60 or cold.x >= 0 and p.distance_squared_to(cold) < 230000 and p.distance_to(cold) < 400 + n1.get_noise_2d(p.x, p.y) * 130  # у стены гор снег: за ней уже Север

func autumn(p: Vector2) -> float:
	if vale:
		return 0.0
	var side = (p.x / W - 0.5) * 2 * fall_side
	return clampf(side * 1.3 - 0.35 + n2.get_noise_2d(p.x + 900, p.y) * 0.9, 0, 1)

## где тропинка хожена, где заросла: у мест протоптано, в глуши остаются две колеи. Случайности свои, от зерна карты
func _trail() -> void:
	var r = RandomNumberGenerator.new()
	r.seed = seed_ * 17 + 3
	var n = FastNoiseLite.new()
	n.seed = seed_ + 71
	n.frequency = 0.0085
	n.fractal_octaves = 2
	var b = PackedByteArray()
	b.resize(mw * mh * 4)
	for i in mw:
		var c = ry_((i + 0.5) * Q)
		if not vale and form < 2 and land(Vector2((i + 0.5) * Q, c)) < -40:
			continue
		for j in range(maxi(0, int((c - 64) / Q)), mini(mh, int((c + 64) / Q))):
			b[(j * mw + i) * 4 + 2] = 255
			b[(j * mw + i) * 4 + 3] = clampi(int(127.5 + ((j + 0.5) * Q - c) * 2), 0, 255)
	var R0 := 45 if vale and form > 2 else 30  # великаны ходят широко
	var thin := 240.0 / R0
	var spots: Array = nodes.map(func(q): return [q.p, 1.0 if q.kind in ["castle", "town", "village", "tavern"] else 0.65 if q.kind != "cross" else 0.45])
	for e in edges:
		var base: float = [0.34, 0.5, 0.64, 0.8][r.randi_range(0, 3)]
		var pts: PackedVector2Array = e.pts
		for i in pts.size():
			var c: Vector2 = pts[i]
			var way = (pts[mini(i + 1, pts.size() - 1)] - pts[maxi(i - 1, 0)]).normalized()
			var t = base + n.get_noise_2dv(c) * 0.75
			for q in [spots[e.a], spots[e.b]]:
				t = maxf(t, q[1] * (1.25 - c.distance_to(q[0]) / 120.0))
			var g = int(clampf(t, 0.0, 1.0) * 255)
			for y in range(maxi(0, int((c.y - R0) / Q)), mini(mh, int((c.y + R0) / Q) + 2)):
				for x in range(maxi(0, int((c.x - R0) / Q)), mini(mw, int((c.x + R0) / Q) + 2)):
					var u = Vector2((x + 0.5) * Q, (y + 0.5) * Q) - c
					var d = absf(u.cross(way)) if absf(u.dot(way)) < 5.0 else u.length()
					var v = int(255 - d * thin)
					var k = (y * mw + x) * 4
					if v > b[k]:
						b[k] = v
						b[k + 1] = g
	for q in nodes:  # у самих мест и на развилках земля сбита пятном
		var R = 14.0 if q.kind != "cross" else 5.0
		for y in range(maxi(0, int((q.p.y - 46) / Q)), mini(mh, int((q.p.y + 46) / Q) + 2)):
			for x in range(maxi(0, int((q.p.x - 46) / Q)), mini(mw, int((q.p.x + 46) / Q) + 2)):
				var v = int(255 - maxf(0, Vector2((x + 0.5) * Q, (y + 0.5) * Q).distance_to(q.p) - R) * 8)
				var k = (y * mw + x) * 4
				if v > b[k]:
					b[k] = v
				if v > 40:
					b[k + 1] = maxi(b[k + 1], 175)
	if vale:  # дорога уходит под врата и дальше за край карты
		paths = b
		for k in 61:
			_worn(door[0].lerp(door[2] + (door[2] - door[1]).normalized() * 4, k / 60.0), 0.5)
		b = paths
	trail = ImageTexture.create_from_image(Image.create_from_data(mw, mh, false, Image.FORMAT_RGBA8, b))
	paths = b
	for j in mh:  # река не заливает тропинку, что идёт вдоль берега: только под мостом
		for i in mw:
			if b[(j * mw + i) * 4] and buf[(j * mw + i) * 4] > 60:
				var p = Vector2(i + 0.5, j + 0.5) * Q
				if not bridges.any(func(q): return p.distance_to(q[0]) < q[2] * 0.5 + 14):
					_dry(j * mw + i)

## у тропинки земля сухая
func _dry(c: int) -> void:
	if paths[c * 4]:
		buf[c * 4] = mini(buf[c * 4], clampi(128 + 4 * int((255 - paths[c * 4]) / 8.0 - 22), 0, 255))
## озеро: заливы, мысы, иногда островок
func _lake(p: Vector2, R: float, no: int) -> void:
	var n = FastNoiseLite.new()
	n.seed = seed_ + 200 + no
	n.frequency = 0.62
	n.fractal_octaves = 3
	var n4 = FastNoiseLite.new()
	n4.seed = seed_ + 300 + no
	n4.frequency = 0.021
	var tilt = n.get_noise_1d(77) * 0.5
	for j in range(maxi(0, int((p.y - R * 1.5) / Q)), mini(mh, int((p.y + R * 1.5) / Q))):
		for i in range(maxi(0, int((p.x - R * 1.7) / Q)), mini(mw, int((p.x + R * 1.7) / Q))):
			var u = (Vector2((i + 0.5) * Q, (j + 0.5) * Q) - p).rotated(tilt)
			u.y *= 1.32
			var a = u.angle()
			var rim = R * (1.0 + 0.62 * n.get_noise_2d(cos(a) * 1.5, sin(a) * 1.5))
			shore(i, j, minf(minf(rim, R * 1.25) - u.length(), 40.0) * 0.9 + n4.get_noise_2dv(u + p) * 15.0)
			_dry(j * mw + i)

## большие места: сколько земли вокруг занимает рисунок
const ROOM := {dragon = Rect2(-104, -152, 208, 190), hydra = Rect2(-126, -132, 252, 158), gates = Rect2(-96, -60, 192, 132)}
var spur := PackedVector2Array()  # заросшие тропки от дороги к топи и к вратам
## Гнилая топь с гидрой: одна на карту, в стороне от дорог. Своё место в конце списка и свои случайности, поэтому старые походы не сбиваются
func _mire(lakes: Array) -> void:
	var r = RandomNumberGenerator.new()
	r.seed = seed_ * 53 + 11
	for t in 6000:
		var tight := clampf((t - 1500) / 3000.0, 0.0, 1.0)  # не нашлось — просим меньше простора
		var p = Vector2(r.randf_range(134, W - 134), r.randf_range(lerpf(660, 590, tight), H - 330))
		if form and (land(p) < 190 - 40 * tight or p.distance_to(post) < 360):
			continue
		if p.distance_to(nodes[start].p) < 420 - 120 * tight or absf(ry(p.x) - p.y + 40) < 130 - 20 * tight:
			continue
		var box: Rect2 = Rect2(ROOM.hydra.position + p, ROOM.hydra.size)
		if nodes.any(func(n): return box.intersects(Rect2(ROOM.dragon.position + n.p, ROOM.dragon.size) if n.kind == "dragon" else Rect2(n.p - Vector2(34, 50), Vector2(68, 70)) if n.kind == "cross" else Rect2(n.p - Vector2(66, 90), Vector2(132, 134)))):
			continue
		if lakes.any(func(l): return Vector2((l[0].x - p.x) / (l[1] * 1.25 + 112), (l[0].y - p.y + 40) / (l[1] + 62)).length() < 1.0):
			continue
		var ok := true
		var y: float = box.position.y + 34 * tight
		while ok and y < box.end.y:
			var u := clampf((y - box.position.y) / 70.0, 0.62, 1.0)  # кверху уже
			for k in 15:
				if at(Vector2(p.x + (k / 7.0 - 1.0) * 122 * u * (1.0 - 0.06 * tight), y), 1) > 20:
					ok = false
			y += 9
		if not ok:
			continue
		var way := _way_to(p, 230 + 200 * tight)
		if way.is_empty():
			continue
		var c := mini(COLS - 1, int(p.x / W * COLS))
		nodes.append({p = p, kind = "hydra", name = NAMES.hydra[0], c = c, r = clampi(roundi((p.y - 230) / ((H - 420.0) / (ROWS - 1))), 0, ROWS - 1)})
		adj.append([])
		_tread(way)
		return
## Врата великанов: на самом верхнем краю карты, дальше только долина. Само здание и стена гор стоят на карте долины, здесь лишь порог, который держит страж.
## Место в конце списка, поэтому старые походы не сбиваются
func _gates() -> void:
	var p := Vector2(W / 2.0, 54)  # на той же вертикали, что и врата на карте долины: шаг через край не сдвигает героя вбок
	var way := PackedVector2Array()
	for slope in [0.5, 0.15, 0.0]:
		if way.is_empty():
			way = _way_to(p, 900, slope)
	if way.is_empty():  # всюду вода: тогда прямо к ближайшей развилке
		var a: Dictionary = nodes[0]
		for n in nodes:
			if n.p.distance_to(p) < a.p.distance_to(p):
				a = n
		for k in 60:
			way.append(p.lerp(a.p, k / 59.0))
	nodes.append({p = p, kind = "gates", name = "Врата великанов", art = "v_gates", hollow = true, c = mini(COLS - 1, int(p.x / W * COLS)), r = 0})
	adj.append([])
	_tread(way)
	door = PackedVector2Array([p, Vector2(p.x, 28), Vector2(p.x, 4)])
	for q in [p, Vector2(p.x, 26), Vector2(p.x, 0)]:
		dab(q.x, q.y, 34, 1)
	for y in range(0, int(p.y) + 1, 4):
		_worn(Vector2(p.x, y), 0.5)
	trail.update(Image.create_from_data(mw, mh, false, Image.FORMAT_RGBA8, paths))
var door2 := PackedVector2Array()  # проход сквозь гору за троном Вожака
var door := PackedVector2Array()  # проход к другой половине мира. На Севере закрыт, пока жив страж
## натоптать точку тропинки
func _worn(c: Vector2, t: float) -> void:
	for y in range(maxi(0, int((c.y - 26) / Q)), mini(mh, int((c.y + 26) / Q) + 2)):
		for x in range(maxi(0, int((c.x - 26) / Q)), mini(mw, int((c.x + 26) / Q) + 2)):
			var v := int(255 - Vector2((x + 0.5) * Q, (y + 0.5) * Q).distance_to(c) * 8)
			var k := (y * mw + x) * 4
			if v > paths[k]:
				paths[k] = v
				paths[k + 1] = maxi(paths[k + 1], int(255 * t))
## стена гор на южном краю долины: сплошная, просвет только у врат
func _wall(wild: RandomNumberGenerator, rocks: Array) -> void:
	var g: Vector2 = nodes[start].p
	var t: Vector2 = nodes[boss].p
	var side_ := form > 1 and exit > 0
	for row in [[t.y - 182, 84.0, 34.0], [t.y - 124, 78.0, 0.0], [t.y - 66, 90.0, 40.0], [H - 128.0, 92.0, 40.0], [H - 72.0, 74.0, 0.0], [H - 40.0, 78.0, 34.0]]:
		var top_: bool = row[0] < t.y
		var x: float = -30.0 + row[2]
		while x < W + 40:
			var name := "speak%d" % [0, 1, 2, 3, 6, 7][wild.randi_range(0, 5)]
			var k := wild.randf_range(0.95, 1.2)
			var p := Vector2(x + wild.randf_range(-10, 10), row[0] + wild.randf_range(-9, 5))
			var wide: float = D.land[name][2] * k
			x += row[1]
			var gap := absf(p.x - (t.x if top_ else g.x)) - wide * 0.42
			if side_ and not top_:
				gap = 999.0
			if gap < (62.0 if top_ else 46.0 if row[0] < H - 100 else 92.0):
				continue
			if not top_ and gap < 130 and row[0] > H - 60 or [-wide * 0.4, 0.0, wide * 0.4].any(func(v): return at(p + Vector2(v, 0), 0) > 60):
				continue  # перед башнями врат гор нет, в озере тоже
			rocks.append([p, wide])
			props.append([name, p.x, p.y, k])
			cover(name, p, k)
## врата у бокового края: сами они стоят уже на карте долины, сюда выходит только дорога
func _side_gate() -> void:
	var p := post
	var s := -1.0 if exit == 1 else 1.0
	var l: Array = []
	for e in edges:
		for i in range(2, e.pts.size() - 2, 3):
			if (e.pts[i].x - p.x) * s > 150:
				l.append([e.pts[i].distance_to(p + Vector2(s * 150, 0)), e.pts[i]])
	l.sort_custom(func(a, b): return a[0] < b[0])
	var way := PackedVector2Array()
	for k in range(0, mini(l.size(), 500), 4):
		var q: Vector2 = l[k][1]
		var w := Vale.curve([p, p + Vector2(s * 90, 0), p.lerp(q, 0.6) + Vector2(0, 16), q])
		if not (w as Array).any(func(c): return at(c, 0) > 40 or nodes.any(func(n): return n.kind != "cross" and absf(n.p.x - c.x) < 80 and c.y - n.p.y < 36 and c.y - n.p.y > -100)):
			way = w
			break
	if way.is_empty():
		way = Vale.curve([p, p + Vector2(s * 90, 0), l[0][1]])
		for c in way:
			for j in range(maxi(0, int((c.y - 32) / Q)), mini(mh - 1, int((c.y + 32) / Q)) + 1):
				for i in range(maxi(0, int((c.x - 32) / Q)), mini(mw - 1, int((c.x + 32) / Q)) + 1):
					_dry(j * mw + i)
	nodes.append({p = p, kind = "gates", name = "Врата великанов", art = "v_wgates" if exit == 1 else "v_egates", hollow = true, c = mini(COLS - 1, int(p.x / W * COLS)), r = 0})
	adj.append([])
	_tread(way)
	door = PackedVector2Array([p, p - Vector2(s * 30, 0), Vector2(cold.x + s * 4, p.y)])
	for k in 9:
		var c := p.lerp(Vector2(cold.x, p.y), k / 8.0)
		dab(c.x, c.y, 34, 1)
	for k in 31:
		_worn(p.lerp(Vector2(cold.x - s * 4, p.y), k / 30.0), 0.5)
	trail.update(Image.create_from_data(mw, mh, false, Image.FORMAT_RGBA8, paths))
## врата в горе: к ним сворачивает тропка от ближайшей дороги и подходит спереди
func _mount_gate() -> void:
	var p := post
	var l: Array = []
	for e in edges:
		for i in range(2, e.pts.size() - 2, 3):
			l.append([e.pts[i].distance_to(p + Vector2(0, 60)), e.pts[i]])
	l.sort_custom(func(a, b): return a[0] < b[0])
	var way := PackedVector2Array()
	for dry in [40, 255]:
		for k in range(0, mini(l.size(), 400), 4):
			var q: Vector2 = l[k][1]
			var s := 1.0 if q.x > p.x else -1.0
			var bend: Array = [p, p + Vector2(0, 46), p + Vector2(s * 70, 84), q] if q.y > p.y + 60 else [p, p + Vector2(0, 46), p + Vector2(s * 90, 88), p + Vector2(s * 215, 50), q]
			var w := Vale.curve(bend)
			if not (w as Array).any(func(c): return at(c, 0) > dry or land(c) < 26 or c.y < p.y + 6 and absf(c.x - p.x) < 200):
				way = w
				break
		if way.size():
			break
	if way.is_empty():
		way = Vale.curve([p, p + Vector2(0, 50), l[0][1]])
	nodes.append({p = p, kind = "gates", name = "Врата великанов", art = "v_gates", c = mini(COLS - 1, int(p.x / W * COLS)), r = 0})
	adj.append([])
	_tread(way)
	for c in way:
		for j in range(maxi(0, int((c.y - 32) / Q)), mini(mh - 1, int((c.y + 32) / Q)) + 1):
			for i in range(maxi(0, int((c.x - 32) / Q)), mini(mw - 1, int((c.x + 32) / Q)) + 1):
				_dry(j * mw + i)
	_hedge(p + Vector2(0, 50), 105, 44, 1)
	door = PackedVector2Array([p, p + Vector2(0, -12), p + Vector2(0, -24)])
## закрыла бы гора тропинку или воду. Горы могут заходить друг на друга, на дорогу нельзя
func _hides(name: String, p: Vector2, k: float, wet := 70) -> bool:
	var a: Array = D.land[name]
	var y := 0.0
	while y <= 1.0:
		var half: float = a[2] * k * 0.5 * clampf(pow(y / 0.7, 0.7), 0.16, 1.0) + 8
		var c := Vector2(p.x + (a[2] * 0.5 - a[4]) * k, p.y + (a[3] * y - a[5]) * k)
		for u in [-1.0, -0.5, 0.0, 0.5, 1.0]:
			if at(c + Vector2(half * u, 0), 1) > 25 or at(c + Vector2(half * u, 0), 0) > wet:
				return true
		y += 0.1
	return false
## гора вокруг врат
func _massif(wild: RandomNumberGenerator, rocks: Array) -> void:
	for q in [[-214, -128], [-142, -150], [-70, -166], [0, -174], [70, -166], [142, -150], [214, -128], [-178, -84], [-104, -108], [-36, -118], [36, -118], [104, -108], [178, -84], [-226, -40], [-152, -46], [152, -46], [226, -40], [-196, 2], [196, 2]]:
		var p := post + Vector2(q[0] + wild.randf_range(-8, 8), q[1] + wild.randf_range(-6, 6))
		var name := ("speak%d" if snowy(p) else "peak%d") % [0, 1, 2, 3, 6, 7][wild.randi_range(0, 5)]
		var k := wild.randf_range(0.95, 1.2)
		var wide: float = D.land[name][2] * k
		if _hides(name, p, k):
			continue
		rocks.append([p, wide])
		props.append([name, p.x, p.y, k])
		cover(name, p, k)
## стены долины: всё, что за её краем, занимают горы
func _cliffs(wild: RandomNumberGenerator, rocks: Array) -> void:
	var y := 44.0
	var row := 0
	while y < H - 150:
		var x := -20.0 + row % 2 * 40
		while x < W + 40:
			var p := Vector2(x + wild.randf_range(-12, 12), y + wild.randf_range(-9, 9))
			x += 82
			if cold.x >= 0 and absf(p.x - cold.x) < 330 and p.y > cold.y - 64 and p.y < cold.y + 150:  # сами врата и площадка перед ними
				continue
			if land(p) > -12:
				continue
			var name := ("speak%d" if snowy(p) else "peak%d") % [0, 1, 2, 3, 6, 7][wild.randi_range(0, 5)]
			var k := wild.randf_range(0.9, 1.2)
			var wide: float = D.land[name][2] * k
			if [-wide * 0.45, 0.0, wide * 0.45].any(func(v): return at(p + Vector2(v, 0), 1) > 20 or at(p + Vector2(v, 0), 3) > 20 or at(p + Vector2(v, 0), 0) > 60 or at(p + Vector2(v, -24), 0) > 90) or _hides(name, p, k, 90):
				continue
			rocks.append([p, wide])
			props.append([name, p.x, p.y, k])
			cover(name, p, k)
		y += 54
		row += 1
func lane_(p: Vector2) -> int:
	var i := int(p.x / Q)
	var j := int(p.y / Q)
	return lane[j * mw + i] if i >= 0 and j >= 0 and i < mw and j < mh else 0
func _hedge(c: Vector2, rx: float, ry2: float, v: int) -> void:
	for j in range(maxi(0, int((c.y - ry2) / Q)), mini(mh - 1, int((c.y + ry2) / Q)) + 1):
		for i in range(maxi(0, int((c.x - rx) / Q)), mini(mw - 1, int((c.x + rx) / Q)) + 1):
			var k := j * mw + i
			if (v == 1 or lane[k] == 0) and Vector2(((i + 0.5) * Q - c.x) / rx, ((j + 0.5) * Q - c.y) / ry2).length_squared() < 1:
				lane[k] = v
## потайные места: самые глухие углы карты, подальше от дорог и друг от друга. К каждому ведёт извилистый лаз
func _secrets() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = seed_ * 91 + 5
	var road := PackedVector2Array()
	for e in edges:
		for i in range(0, e.pts.size(), 5):
			road.append(e.pts[i])
	for i in range(0, spur.size(), 4):
		road.append(spur[i])
	var found: Array = []
	for t in 2600:
		var p := Vector2(r.randf_range(110, W - 110), r.randf_range(240, H - (300 if vale else 170)))
		if land(p) < (105 if vale else 92) or not vale and p.distance_to(post) < 330 or vale and absf(p.y - nodes[boss].p.y + 130) < 330:
			continue
		var d := 1e9
		for q: Vector2 in road:
			d = minf(d, q.distance_squared_to(p))
			if d < 15000:
				break
		if d < 15000 or nodes.any(func(n): return n.p.distance_to(p) < (215 if n.has("art") or n.kind != "cross" else 150)):
			continue
		if extra.any(func(q): return Vector2(q[1], q[2]).distance_to(p) < 190):
			continue
		var wet := false
		for a in 12:
			for k in [0.5, 1.0]:
				var q: Vector2 = p + Vector2.from_angle(a * TAU / 12) * Vector2(92, 74) * k
				if at(q, 0) > 30 or at(q, 3) > 20 and vale:
					wet = true
		if not wet:
			found.append([minf(sqrt(d), 230.0) + r.randf() * 50, p])
	found.sort_custom(func(a, b): return a[0] > b[0])
	var kinds: Array = Nooks.ALL.keys()
	_shake(kinds, r)
	var took: Array = []
	for far in [560.0, 430.0, 330.0]:
		for q in found:
			if kinds.is_empty() or vale and took.size() >= plan.nooks:
				return
			var p: Vector2 = q[1]
			if took.any(func(z): return z.distance_to(p) < far):
				continue
			var way := _creep(p, road, r)
			if way.is_empty():
				continue
			took.append(p)
			var k: String = kinds.pop_back()
			var a: Array = Nooks.ALL[k]
			var s: Array = a[2 if vale else 1]
			var near := near_road(way[-1])
			nodes.append({p = p, kind = k, name = s[0], art = s[1], label = a[0], text = s[2], secret = true, by = near.a, mouth = way[-1], c = mini(COLS - 1, int(p.x / W * COLS)), r = nodes[near.a].r})
			adj.append([])
			lanes.append(way)
			_hedge(p + Vector2(0, -26), 180, 140, 2)
			for w in way:
				_hedge(w, 74, 62, 2)
			_hedge(p + Vector2(0, 16), 62, 34, 1)
			for w in way:
				_hedge(w, 19, 19, 1)
func _shake(l: Array, r: RandomNumberGenerator) -> void:
	for i in range(l.size() - 1, 0, -1):
		var j := r.randi_range(0, i)
		var t = l[i]
		l[i] = l[j]
		l[j] = t
## лаз от поляны p к дороге: петляет, в воду и под дома не заходит
func _creep(p: Vector2, road: PackedVector2Array, r: RandomNumberGenerator) -> PackedVector2Array:
	var l: Array = []
	for q in road:
		var d := q.distance_to(p)
		if d < 430:
			l.append([d + (90.0 if q.y < p.y else 0.0) + r.randf() * 70, q])  # вход чаще снизу: его не закрывает сам дом
	l.sort_custom(func(a, b): return a[0] < b[0])
	for k in range(0, mini(l.size(), 60), 3):
		for side in [1.0, -1.0]:
			var q: Vector2 = l[k][1]
			var from := p + Vector2(0, 20)
			var d := from.distance_to(q)
			var n := maxi(8, int(d / 7))
			var o: Vector2 = (q - from).orthogonal().normalized() * side
			var w := PackedVector2Array()
			var ok := true
			for i in n + 1:
				var u := float(i) / n
				var c := from.lerp(q, u) + o * (sin(u * PI) * d * 0.20 + sin(u * TAU * 1.5) * 13)
				w.append(c)
				if at(c, 0) > 40 or vale and at(c, 3) > 20 or land(c) < 34 or i > 3 and i < n - 8 and at(c, 1) > 90 or nodes.any(func(z): return z.kind != "cross" and absf(z.p.x - c.x) < 84 and c.y - z.p.y < 50 and c.y - z.p.y > -110):
					ok = false
					break
			if ok:
				return w
	return PackedVector2Array()
## от места p до ближайшей дороги: не через воду и не через саму топь
func _way_to(p: Vector2, far: float, slope := 0.3) -> PackedVector2Array:
	var best := PackedVector2Array()
	var short := far
	for e in edges:
		for i in range(2, e.pts.size() - 2, 2):
			var q: Vector2 = e.pts[i]
			var d := q.distance_to(p)
			if d >= short or q.y - p.y < absf(q.x - p.x) * slope:  # подход снизу, не вдоль берега
				continue
			var l := PackedVector2Array()
			var n := int(d / 7) + 2
			var side := (q - p).orthogonal() * (0.10 if int(p.x) % 2 else -0.10)
			for k in n + 1:
				var u := float(k) / n
				l.append(p.lerp(q, u) + side * sin(u * PI) + Vector2(0, 14 * sin(u * PI)))
			var wet := false
			for w in l:
				if at(w, 0) > 40:
					wet = true
			if not wet:
				best = l
				short = d
	return best
## тропка к топи: едва видна, по ней давно не ходят
func _tread(way: PackedVector2Array) -> void:
	spur.append_array(way)
	for i in way.size():
		var c := way[i]
		dab(c.x, c.y, 18 if i else 30, 1)
		var g := int(255 * (0.22 + 0.10 * sin(i * 0.9)))
		for y in range(maxi(0, int((c.y - 26) / Q)), mini(mh, int((c.y + 26) / Q) + 2)):
			for x in range(maxi(0, int((c.x - 26) / Q)), mini(mw, int((c.x + 26) / Q) + 2)):
				var v := int(236 - Vector2((x + 0.5) * Q, (y + 0.5) * Q).distance_to(c) * 8)
				var k := (y * mw + x) * 4
				if v > paths[k]:
					paths[k] = v
					paths[k + 1] = maxi(paths[k + 1], g)
	trail.update(Image.create_from_data(mw, mh, false, Image.FORMAT_RGBA8, paths))

func _plants() -> void:
	# озёра и болота в стороне от тропинок
	var lakes: Array = []
	for t in 0 if vale else 260:
		if lakes.size() >= 6:
			break
		var p = Vector2(rng.randf_range(90, W - 90), rng.randf_range(200, H - 120))
		var R = rng.randf_range(46, 92)
		var ok = absf(p.y - ry(p.x)) > R + 70 and land(p) > R * 1.5 + 70
		if exit and not vale and absf(p.x - post.x) < 350 + R and p.y > post.y - 290 - R and p.y < post.y + 130 + R:  # там гора с вратами
			ok = false
		for l in lakes:
			if l[0].distance_to(p) < 330:
				ok = false
		if ok:
			for a in 20:
				for f in [0.55, 1.0, 1.28]:
					if at(p + Vector2.from_angle(a * TAU / 20) * Vector2(R, R * 0.85) * f, 1) > 25:
						ok = false
			for n in nodes:
				if n.p.distance_to(p) < R + 80:
					ok = false
		if ok:
			lakes.append([p, R])
			for a in 26:
				var q = p + Vector2.from_angle(a * TAU / 26) * Vector2(R, R * 0.8) * rng.randf_range(0.35, 0.72)
				rng.randf_range(0.42, 0.62)
			_lake(p, R, lakes.size())
	if vale:
		if plan.lake.size():
			var q := _at(plan.lake[0], plan.lake[1])
			lakes.append([q, float(plan.lake[2])])
			_lake(q, plan.lake[2], 1)
		for l in plan.lava:
			for w in Vale.curve(l.map(func(z): return _at(z[0], z[1]))):
				dab(w.x, w.y, 19, 3)
				for z in [Vector2.ZERO, Vector2(-10, 0), Vector2(10, 0), Vector2(0, 8), Vector2(0, -8)]:
					var k := int((w.y + z.y) / Q) * mw + int((w.x + z.x) / Q)
					if (w + z).x > 0 and (w + z).x < W:
						burn[k] = 1
	else:
		_mire(lakes)
		if gated and exit and form > 1:
			_side_gate()
		elif gated and exit:
			_mount_gate()
		elif gated:
			_gates()
	if form:
		_secrets()
	var halls: Array = nodes.filter(func(n): return n.has("art") and not n.has("hollow")).map(func(n): return plot(n.art, n.p)) + extra.map(func(q): return plot(q[0], Vector2(q[1], q[2])))
	for y in 0 if vale else mh:  # осень
		for x in mw:
			if (x + y) % 2 == 0:
				var a = int(autumn(Vector2(x * Q, y * Q)) * 255)
				var k = (y * mw + x) * 4 + 3
				buf[k] = a
				if x + 1 < mw:
					buf[k + 4] = a
	# дальше свой счётчик случайностей: места и тропинки старых походов от него не зависят
	var wild = RandomNumberGenerator.new()
	wild.seed = seed_ * 31 + 7
	var n3 = FastNoiseLite.new()  # прогалины: извилистые проходы сквозь чащу
	n3.seed = seed_ + 40
	n3.frequency = 0.0031
	n3.fractal_octaves = 2
	var hot := Vector2.INF
	var rot := Vector2.INF  # у топи деревья сгнили
	for n in nodes:
		if n.kind == "dragon":
			hot = n.p
		elif n.kind == "hydra":
			rot = n.p
	var clear = func(p: Vector2, r: float, house: float) -> bool:
		if form and lane_(p) == 1:
			return false
		for o in [Vector2.ZERO, Vector2(r, 0), Vector2(-r, 0), Vector2(0, r * 0.7), Vector2(0, -r * 0.5)]:
			if at(p + o, 1) > 60 or wet_(p + o) > 70 or vale and at(p + o, 3) > 20:
				return false
		for r_ in halls:
			if r_.grow_individual(6, 0, 6, 36).has_point(p):
				return false
		for n in nodes:
			if n.kind == "cross" or n.has("art") and not n.has("hollow"):
				continue
			var h = house + {dragon = 44.0, hydra = 56.0}.get(n.kind, 0.0)
			if absf(n.p.x - p.x) < h and p.y - n.p.y > -h * 0.9 and p.y - n.p.y < h * (1.45 if h > 90 and not ROOM.has(n.kind) else 0.75):
				return false
		return true
	# вся картинка целиком: ни кусочка тропинки, воды или дома под горой быть не должно
	var whole = func(name: String, p: Vector2, k: float) -> bool:
		var a: Array = D.land[name]
		var r = Rect2(p.x - a[4] * k, p.y - a[5] * k, a[2] * k, a[3] * k)
		var y = r.position.y
		while y < r.end.y + 12:
			var u = clampf(pow((y - r.position.y) / (r.size.y * 0.7), 0.7), 0.16, 1.0)
			var half = r.size.x / 2 * u + 8 + absf(r.get_center().x - p.x)
			var x = -half
			while x <= half:
				var q = Vector2(r.get_center().x + x, y)
				if at(q, 1) > 25 or wet_(q) > 60 or vale and at(q, 3) > 20 or form and lane_(q):
					return false
				x += 9
			y += 9
		if halls.any(func(z): return r.intersects(z)):
			return false
		for n in nodes:
			if n.has("art") and not n.has("hollow"):
				continue
			var b = Rect2(n.p - Vector2(34, 50), Vector2(68, 70)) if n.kind == "cross" else Rect2(n.p + ROOM[n.kind].position, ROOM[n.kind].size) if ROOM.has(n.kind) else Rect2(n.p - Vector2(58, 84), Vector2(116, 122))
			if r.intersects(b):
				return false
		return true
	busy.resize(mw * mh)
	if hull.is_empty():
		hull = D.js("hull.json")
	for i in nodes.size():
		if nodes[i].kind != "cross" and not nodes[i].has("hollow"):
			cover(look(i, 0), nodes[i].p + Vector2(0, 18), 1.0)
	for q in extra:
		cover(q[0], Vector2(q[1], q[2] + 18), 1.0)
	# горы: хребты из нескольких массивов, на севере стеной
	var rocks: Array = []
	if exit and not vale and gated and form == 1:
		_massif(wild, rocks)
	if vale:
		_wall(wild, rocks)
		if form:
			_cliffs(wild, rocks)
	for t in 9000 if vale else 4200 if form else 2600:
		var p = Vector2(wild.randf_range(0, W), wild.randf_range(60, H))
		var v = n2.get_noise_2d(p.x * 1.2 + 300, p.y * 1.2 + 700)
		var edge = minf(p.x, W - p.x)
		if form > 1 and not vale and land(p) < -70:  # за краем глушь: гор больше
			v += 0.16
			if cold.x >= 0 and absf(p.x - cold.x) < 130 + n1.get_noise_2d(p.y, 40) * 260:  # гряда долины заходит и на эту сторону
				v += 0.4
		if wild.randf() > (0.7 if p.y < 150 else 0.0) + (0.9 if v > (0.06 if vale else 0.26) else 0.0) + (0.5 if edge < 90 and v > 0.05 else 0.0) + (0.4 if p.distance_to(hot) < 330 else 0.0) or at(p, 1) > 25 or at(p, 0) > 60:
			continue
		var i = wild.randi_range(0, 7)
		if t > (2600 if vale else 1500 if form else 900) and wild.randf() < 0.6:
			i = [4, 0, 3, 4][wild.randi_range(0, 3)]  # сперва большие, в промежутки малые
		var name = ("speak%d" if snowy(p) else "peak%d") % i
		var k = wild.randf_range(0.86, 1.08)
		var wide: float = D.land[name][2] * k
		var ok := true
		for q in rocks:
			if absf(q[0].x - p.x) < (q[1] + wide) * 0.36 and absf(q[0].y - p.y) < (q[1] + wide) * 0.19:
				ok = false
				break
		if not ok or not whole.call(name, p, k):
			continue
		rocks.append([p, wide])
		props.append([name, p.x, p.y, k])
		cover(name, p, k)
	for g in props.duplicate():
		var f = foot(g)
		for s in wild.randi_range(3, 7):  # камни скатились к подножию
			var a = wild.randf_range(-0.3, PI + 0.3)
			var q = f.get_center() + Vector2(cos(a), sin(a)) * f.size * 0.5 * wild.randf_range(1.0, 1.25)
			var name = "rock%d" % wild.randi_range(0, 4)
			if bare(name, q):
				props.append([name, q.x, q.y, 1.0])
	var hills := {}  # подножия гор по квадратам 128×128: дереву важны только соседние
	for q in props:
		if "peak" in q[0]:
			var f := foot(q)
			for gy in range(int(f.position.y) >> 7, (int(f.end.y) >> 7) + 1):
				for gx in range(int(f.position.x) >> 7, (int(f.end.x) >> 7) + 1):
					hills.get_or_add(Vector2i(gx, gy), []).append(f)
	var rocky = func(p: Vector2, k: float) -> bool:
		for f in hills.get(Vector2i(int(p.x) >> 7, int(p.y) >> 7), []):
			if ((p - f.get_center()) / (f.size * 0.5)).length_squared() < k:
				return true
		return false
	# чаща: деревья стоят плотно, пройти нельзя. Между чащами чистое поле с редкими деревьями
	var row := 0
	var y0 := 26.0
	while y0 < H + 90:
		var x0 = -12.0 + (row % 2) * 11
		while x0 < W + 14:
			var p = Vector2(x0 + wild.randf_range(-7.5, 7.5), y0 + wild.randf_range(-5.5, 5.5))
			x0 += 22
			var ld := land(p) if form else 99.0
			if form == 1 and ld < (-40.0 if vale else 16.0) or form > 1 and vale and ld < -40:
				continue
			var d = dense(p, n3)
			if form > 1 and not vale and ld < 6:  # край карты зарос сплошь
				d = 0.5
			if form:
				if lane_(p) == 2:
					d = 0.5
			var lone = d < 0
			if lone and wild.randf() > (0.030 if d > -0.12 else 0.013):
				continue
			if d >= 0 and d < 0.05 and wild.randf() < 0.35:  # опушка рваная
				continue
			if not clear.call(p, 13, 74) or at(p - Vector2(0, 20), 1) > 90 or at(p - Vector2(0, 38), 1) > 120 or at(p - Vector2(0, 52), 1) > 150:
				continue
			if rocky.call(p, 0.9):
				continue
			var sn = snowy(p)
			var burnt = p.distance_to(hot) < 250 + n1.get_noise_2d(p.x * 3, p.y * 3) * 90 or p.distance_to(rot + Vector2(0, -40)) < 215 + n1.get_noise_2d(p.x * 3, p.y * 3) * 90
			var leaf = n2.get_noise_2d(p.x + 500, p.y + 100) + wild.randf_range(-0.22, 0.22) > (0.30 if sn else 0.10)
			var c := wild.randf()
			var name := ""
			if c < (0.62 if burnt else 0.13 if vale else 0.03 if not lone else 0.16):
				name = ("sdead%d" if sn else "dead%d") % wild.randi_range(0, 3)
			elif leaf and not vale:
				name = ("sleaf%d" % wild.randi_range(0, 2)) if sn else ("fall%d" if autumn(p) > wild.randf_range(0.12, 0.7) else "leaf%d") % wild.randi_range(0, 5)
			else:
				name = ("spine%d" if sn else "pine%d") % wild.randi_range(0, 8)
			props.append([name, p.x, p.y, wild.randf_range(0.88, 1.12) if not lone else wild.randf_range(1.0, 1.2)])
			dab(p.x, p.y - 2, 22 if not lone else 15, 2, 235 if not lone else 120)
		y0 += 15.5
		row += 1
	# у воды: камыш купами, камни на берегу и на мели, кувшинки
	var put = func(name: String, p: Vector2, k := 1.0, wet := false) -> void:
		if bare(name, p, k, wet):
			props.append([name, p.x, p.y, k])
	var edge = func(p: Vector2, reeds: float) -> void:
		var w = at(p, 0)
		var sn = snowy(p)
		if w > 88 and w < 142 and wild.randf() < reeds and not sn:
			for z in wild.randi_range(2, 6):
				var q = p + Vector2(wild.randf_range(-13, 13), wild.randf_range(-6, 6))
				if at(q, 0) > 84 and at(q, 0) < 160:
					put.call("reed%d" % wild.randi_range(0, 3), q, wild.randf_range(0.9, 1.25), true)
		elif w > 70 and w < 112 and wild.randf() < 0.42:
			put.call("rock%d" % wild.randi_range(0, 3), p)
		elif w > 142 and w < 205 and wild.randf() < 0.13:
			put.call("shoal%d" % wild.randi_range(0, 2), p, 1.0, true)
		elif w > 180 and not sn and reeds > 0.4 and wild.randf() < 0.10:
			put.call("lily%d" % wild.randi_range(0, 1), p, 1.0, true)
	for l in lakes:
		for i in int(l[1] * 1.5):
			edge.call(l[0] + Vector2.from_angle(wild.randf() * TAU) * Vector2(l[1], l[1] * 0.8) * wild.randf_range(0.5, 1.35), 0.45)
	for i in 330:  # берега реки
		var x = wild.randf_range(0, W)
		edge.call(Vector2(x, ry_(x) + (1 if wild.randf() < 0.5 else -1) * wild.randf_range(14, 48)), 0.36)
	for t in 3400 * H / NORTH:
		var p = Vector2(wild.randf_range(0, W), wild.randf_range(0, H))
		if at(p, 2) > 110:
			continue
		var sn = snowy(p)
		var c = wild.randf()
		if c < 0.72:
			put.call(("stuft%d" if sn else "tuft%d") % wild.randi_range(0, 2), p)
		elif c < 0.82 and not sn:
			put.call("flower%d" % wild.randi_range(0, 3), p)
		elif c < 0.92:
			put.call("rock%d" % wild.randi_range(0, 2), p)
		elif not sn:
			put.call(("fbush%d" if autumn(p) > 0.4 else "bush%d") % wild.randi_range(0, 2), p)
	# указатели на развилках, пни, брёвна и грибы
	for n in nodes:
		if n.kind == "cross":
			for z in 14:
				var q: Vector2 = n.p + Vector2(wild.randf_range(26, 48) * (1 if wild.randf() < 0.5 else -1), wild.randf_range(-34, 10))
				if bare("sign", q, 1.25):
					props.append(["sign", q.x, q.y, 1.25])
					break
	for t in 300 * H / NORTH:
		var p = Vector2(wild.randf_range(20, W - 20), wild.randf_range(60, H - 20))
		if at(p, 2) > 110:
			continue
		var c = wild.randf()
		put.call("stump" if c < 0.4 else "log" if c < 0.7 else "rock3" if snowy(p) else "mush", p)
	props.sort_custom(func(a, b): return a[2] < b[2])

## занять под картинкой горы или дома клетки, на которые мелочь не ляжет
var busy := PackedByteArray()
var burn := {}  # клетки маски, где течёт лава: туда не ступить
static var hull := {}
func cover(name: String, p: Vector2, k: float) -> void:
	if not hull.has(name):
		return
	var a: Array = D.land[name]
	var l: Array = hull[name]
	for j in range(maxi(0, int((p.y - a[5] * k) / Q)), mini(mh, int((p.y + (a[3] - a[5]) * k) / Q) + 1)):
		var v = clampi(int(((j + 0.5) * Q - p.y + a[5] * k) / k / 4), 0, l.size() - 1)
		if l[v][1] < 0:
			continue
		var x = p.x - a[4] * k
		for i in range(maxi(0, int((x + l[v][0] * k) / Q)), mini(mw, int((x + l[v][1] * k) / Q) + 1)):
			busy[j * mw + i] = 1
## мелочь целиком лежит на чистой земле: ни горы, ни дома, ни воды, ни тропинки. wet: водяной, но не на тропинке и не под горой
func bare(name: String, p: Vector2, k := 1.0, wet := false) -> bool:
	var a: Array = D.land[name]
	var x0 = p.x - a[4] * k - 2
	var y0 = p.y - a[5] * k - 2
	if x0 < 0 or y0 < 0 or x0 + a[2] * k + 4 > W or y0 + a[3] * k + 4 > H:
		return false
	for j in range(maxi(0, int(y0 / Q)), mini(mh - 1, int((y0 + a[3] * k + 4) / Q)) + 1):
		for i in range(maxi(0, int(x0 / Q)), mini(mw - 1, int((x0 + a[2] * k + 4) / Q)) + 1):
			var c = j * mw + i
			if busy[c] or burn.has(c) or paths[c * 4] > 55 or not wet and buf[c * 4] > 100:
				return false
	return true

## густота леса: выше нуля чаща, ниже открытое место
func dense(p: Vector2, gap: FastNoiseLite) -> float:
	var v = n1.get_noise_2d(p.x, p.y) + n2.get_noise_2d(p.x, p.y) * 0.45 + 0.09
	v = minf(v, absf(gap.get_noise_2d(p.x, p.y)) * 3.2 - 0.13)  # прогалина
	var edge = minf(minf(p.x, W - p.x), minf(p.y + 20, H - p.y))
	return maxf(v, 0.32 - edge / 170) if edge < 80 else v

## что занимает на земле дерево, гора или камень: овал, вписанный в этот прямоугольник. Пусто — не мешает идти
func foot(q: Array) -> Rect2:
	var a: Array = D.land[q[0]]
	var k: float = q[3]
	var r = Vector2.ZERO
	if "peak" in q[0]:
		r = Vector2(a[2] * 0.46, (a[3] - a[5]) * 0.92) * k
	elif "pine" in q[0] or "leaf" in q[0] or "fall" in q[0] or "dead" in q[0]:
		r = Vector2(11, 8) * k
	return Rect2(q[1] - r.x, q[2] - r.y, r.x * 2, r.y * 2)

## кратчайший путь по тропинкам
func route(a: int, b: int, bad: Array = [], blocked: Array = []) -> Array:
	var d = {a: 0.0}
	var from := {}
	var open = [a]
	while open.size():
		open.sort_custom(func(x, y): return d[x] < d[y])
		var n: int = open.pop_front()
		if n == b:
			break
		for e in adj[n]:
			if e[0] != b and e[0] in blocked:
				continue
			var c: float = d[n] + edges[e[1]].len + (5000.0 if e[0] != b and e[0] in bad else 0.0)
			if not d.has(e[0]) or c < d[e[0]]:
				d[e[0]] = c
				from[e[0]] = n
				if not e[0] in open:
					open.append(e[0])
	var out = [b]
	while out[0] != a:
		if not from.has(out[0]):
			return []
		else:
			out.push_front(from[out[0]])
	return out

func INCOME_OF(k: String) -> bool: return k in ["castle", "mine", "mill", "field"]

## сколько переходов от родной деревни до каждого места
var hop: Array = []
func hops(i: int) -> int:
	if hop.is_empty():
		hop.resize(nodes.size())
		hop.fill(99)
		hop[start] = 0
		var q = [start]
		while q.size():
			var n: int = q.pop_front()
			for e in adj[n]:
				if hop[e[0]] > hop[n] + 1:
					hop[e[0]] = hop[n] + 1
					q.append(e[0])
		for k in nodes.size():
			if nodes[k].has("secret"):
				hop[k] = hop[nodes[k].by] + 1
	return hop[i]
## ближайшая к w точка на тропинках: {a, b, s, p, d}
func near_road(w: Vector2) -> Dictionary:
	var o = {d = INF}
	for e in edges:
		var pts: PackedVector2Array = e.pts
		for i in pts.size() - 1:
			var q = Geometry2D.get_closest_point_to_segment(w, pts[i], pts[i + 1])
			var d = q.distance_to(w)
			if d < o.d:
				var u = q.distance_to(pts[i]) / maxf(0.01, pts[i].distance_to(pts[i + 1]))
				o = {a = e.a, b = e.b, s = (i + u) / (pts.size() - 1) * e.len, p = q, d = d}
	return o
func edge(a: int, b: int) -> Dictionary:
	for e in adj[a]:
		if e[0] == b:
			return edges[e[1]]
	return {}

## точка на тропинке от a к b на расстоянии s
func along(a: int, b: int, s: float) -> Vector2:
	var e = edge(a, b)
	if e.is_empty():
		return nodes[a].p
	var pts: PackedVector2Array = e.pts
	var t: float = clampf(s / e.len, 0, 1)
	if e.a != a:
		t = 1 - t
	var x = t * (pts.size() - 1)
	var i = mini(int(x), pts.size() - 2)
	return pts[i].lerp(pts[i + 1], x - i)
