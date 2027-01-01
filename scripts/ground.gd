extends RefCounted
## Где на карте можно ходить и как пройти. Клетки по 10 точек: закрыто, земля, тропинка.
## Закрыты вода, деревья, горы и дома, всё берётся из готовой карты. Тропинка открыта всегда, мосты тоже.

const C := 10
const SLOW := 0.62  # по траве медленнее, чем по тропинке
const TINY := ["sign", "reed", "lily", "tuft", "stuft", "flower", "rock", "bush", "fbush", "stump", "log", "mush", "shoal"]  # через это переступают

var w := MapGen.OLD_W / C
var W := MapGen.OLD_W
var h := MapGen.NORTH / C
var cell := PackedByteArray()  # 0 закрыто, 1 земля, 2 тропинка
var star := AStarGrid2D.new()
# что мешает смотреть, клетками по V точек: 0 трава, 1 тропинка, 2 деревья, 3 гора
const V := 15
var VW := MapGen.OLD_W / V
var VH := MapGen.NORTH / V
var H := MapGen.NORTH
const THICK := [1.0, 0.72, 2.9, 7.0]      # во столько раз быстрее кончается взгляд. По тропинке видно дальше, сквозь лес хуже, гора закрывает всё за собой
const THICK_TOP := [1.0, 0.95, 1.35, 2.6]  # то же с вершины башни
var veil := PackedByteArray()

## gate — открыт ли проход к другой половине мира
func _init(m: MapGen, gate := true) -> void:
	H = m.H
	W = m.W
	w = W / C
	VW = W / V
	h = H / C
	VH = H / V
	veil.resize(VW * VH)
	cell.resize(w * h)
	cell.fill(1)
	for j in h:
		for i in w:
			var p = mid(i, j)
			if p.x < 16 or p.y < 50 or p.x > W - 16 or p.y > H - 16 or m.at(p, 0) > 92:  # 128 сам берег, 4 деления на точку
				cell[j * w + i] = 0
			elif m.form and m.vale and (p.x < 560 or p.x > W - 560) and m.land(p) < -6:  # за краем долины горы
				cell[j * w + i] = 0
			elif m.form > 1 and not m.vale and m.land(p) < -14:  # за краем Севера глухой лес
				cell[j * w + i] = 0
	for q in m.props:
		_prop(q[0], Vector2(q[1], q[2]), q[3])
	for i in m.nodes.size():
		if m.nodes[i].kind != "cross" and not m.nodes[i].has("hollow"):
			_box(m.look(i, 0), m.nodes[i].p + Vector2(0, 18), 1.0, 0.42, 0.62, 8)
	for q in m.extra:
		_box(q[0], Vector2(q[1], q[2] + 18), 1.0, 0.42, 0.62, 8)
	for k in m.burn:
		var p := Vector2(k % m.mw + 0.5, k / m.mw + 0.5) * MapGen.Q
		cell[mini(h - 1, int(p.y / C)) * w + mini(w - 1, int(p.x / C))] = 0
	for e in m.edges:
		for p in e.pts:
			_dot(p, 18 if m.vale and m.form > 2 else 13)
			_veil(p.x - 12, p.x + 12, p.y - 12, p.y + 12, 1)
	for l in m.lanes:  # лаз к потайному месту: открыт, но это не тропинка
		for p in l:
			_dot(p, 12, 1)
			_veil(p.x - 9, p.x + 9, p.y - 9, p.y + 9, 1)
	for p in m.spur:  # заросшая тропка к топи
		_dot(p, 13)
	if m.vale:  # стена гор: сквозь неё ведут только врата
		for j in range(int((H - 140.0) / C), h):
			for i in w:
				if m.cold.x >= 0 or absf(mid(i, j).x - m.door[0].x) > 16:
					cell[j * w + i] = 0
		_ridge(m)
		_tunnel(m)
	for n in m.nodes:
		_dot(n.p, 26 if not m.vale or n.kind != "gates" else 14)
	if gate:
		_pass(m)
	_join(m.nodes[m.start].p)
	if m.vale:  # пока Вожак жив, прохода за троном нет
		_ridge(m)
	star.region = Rect2i(0, 0, w, h)
	star.cell_size = Vector2(C, C)
	star.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	star.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	star.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	star.update()
	for j in h:
		for i in w:
			var v = cell[j * w + i]
			if v == 0:
				star.set_point_solid(Vector2i(i, j))
			elif v == 1:
				star.set_point_weight_scale(Vector2i(i, j), 1.0 / SLOW)

## проход открыт: клетки от врат до самого края
func _pass(m: MapGen) -> void:
	if m.door.is_empty():
		return
	pass_ = m.exit == 0 or m.form > 1
	lip = m.door[2] if m.cold.x >= 0 else Vector2.INF
	for k in m.door.size() - 1:
		for u in 9:
			_dot(m.door[k].lerp(m.door[k + 1], u / 8.0), 12)
## второй хребет долины: за троном
func _ridge(m: MapGen) -> void:
	var t: float = m.nodes[m.boss].p.y
	for j in range(int((t + m.Vale.RIDGE.x) / C), int((t + m.Vale.RIDGE.y) / C)):
		for i in w:
			cell[j * w + i] = 0
func _tunnel(m: MapGen) -> void:
	for k in m.door2.size() - 1:
		for u in 17:
			_dot(m.door2[k].lerp(m.door2[k + 1], u / 16.0), 12)
## босс пал: проход открывается на уже готовой карте. На Севере это врата, в долине гора за троном
func unlock(m: MapGen) -> void:
	var from := 0
	var to := 8
	if m.vale:
		_tunnel(m)
		from = int(m.door2[-1].y / C) - 2
		to = int(m.door2[0].y / C) + 3
	else:
		_pass(m)
		from = maxi(0, int((m.door[0].y - 80) / C))
		to = mini(h, int((m.door[0].y + 40) / C))
	for j in range(from, to):
		for i in w:
			var c := Vector2i(i, j)
			star.set_point_solid(c, cell[j * w + i] == 0)
			if cell[j * w + i]:
				star.set_point_weight_scale(c, 1.0 if cell[j * w + i] == 2 else 1.0 / SLOW)
func mid(i: int, j: int) -> Vector2:
	return Vector2((i + 0.5) * C, (j + 0.5) * C)
func _prop(name: String, p: Vector2, k: float) -> void:
	if name.rstrip("0123456789") in TINY or not D.land.has(name):
		return
	var a: Array = D.land[name]
	if a[2] * k > 62 or "peak" in name:  # гора: внизу широкая, кверху уже
		_box(name, p, k, 0.5, 0.75, 6, 0.35)
		_veil(p.x - a[2] * k * 0.34, p.x + a[2] * k * 0.34, p.y - a[3] * k * 0.55, p.y + 4, 3)
	else:  # дерево: ствол и низ кроны
		var r = clampf(a[2] * k * 0.3, 12, 16)
		_rect(p.x - r, p.x + r, p.y - a[3] * k * 0.34, p.y + 10)
		_veil(p.x - a[2] * k * 0.42, p.x + a[2] * k * 0.42, p.y - a[3] * k * 0.6, p.y + 6, 2)
func _veil(x0: float, x1: float, y0: float, y1: float, n: int) -> void:
	for j in range(maxi(0, ceili(y0 / V - 0.5)), mini(VH - 1, floori(y1 / V - 0.5)) + 1):
		for i in range(maxi(0, ceili(x0 / V - 0.5)), mini(VW - 1, floori(x1 / V - 0.5)) + 1):
			if n == 1 or veil[j * VW + i] < n:
				veil[j * VW + i] = n
## сколько взгляда уйдёт от a до b. Больше limit не считает
func gaze(a: Vector2, b: Vector2, limit: float, tall := false) -> float:
	var d := a.distance_to(b)
	var n := maxi(1, ceili(d / V))
	var q := (b - a) / n / V
	var step := d / n
	var p := a / V + q * 0.5
	var T: Array = THICK_TOP if tall else THICK
	var s := 0.0
	for i in n:
		var x := clampi(int(p.x), 0, VW - 1)
		var y := clampi(int(p.y), 0, VH - 1)
		s += step * (T[veil[y * VW + x]] if i > 1 else 1.0)
		if s > limit:
			return INF
		p += q
	return s
## низ картинки: half — доля ширины в сторону, up — доля высоты, top — насколько узко сверху
func _box(name: String, p: Vector2, k: float, half: float, up: float, low: float, top := 1.0) -> void:
	var a: Array = D.land[name]
	var cx = p.x + (a[2] * 0.5 - a[4]) * k
	var y1 = p.y + (a[3] - a[5]) * k
	var y0 = y1 - a[3] * k * up
	var y = y0
	while y < y1 + low:
		var u = lerpf(top, 1.0, clampf((y - y0) / maxf(1, y1 - y0), 0, 1)) * a[2] * k * half
		_rect(cx - u, cx + u, y, y + C)
		y += C
func _rect(x0: float, x1: float, y0: float, y1: float) -> void:
	for j in range(maxi(0, ceili(y0 / C - 0.5)), mini(h - 1, floori(y1 / C - 0.5)) + 1):
		for i in range(maxi(0, ceili(x0 / C - 0.5)), mini(w - 1, floori(x1 / C - 0.5)) + 1):
			cell[j * w + i] = 0
func _dot(p: Vector2, r: float, v := 2) -> void:
	for j in range(maxi(0, int((p.y - r) / C)), mini(h - 1, int((p.y + r) / C)) + 1):
		for i in range(maxi(0, int((p.x - r) / C)), mini(w - 1, int((p.x + r) / C)) + 1):
			if mid(i, j).distance_squared_to(p) < r * r:
				cell[j * w + i] = maxi(v, cell[j * w + i])
## полянки, куда ниоткуда не попасть, закрываем: поиск пути никогда не зайдёт в тупик
func _join(from: Vector2) -> void:
	var seen = PackedByteArray()
	seen.resize(w * h)
	var q = PackedInt32Array([int(from.y / C) * w + int(from.x / C)])
	seen[q[0]] = 1
	while q.size():
		var n = q[q.size() - 1]
		q.remove_at(q.size() - 1)
		var x = n % w
		for t in [n - 1 if x > 0 else -1, n + 1 if x < w - 1 else -1, n - w, n + w]:
			if t >= 0 and t < seen.size() and seen[t] == 0 and cell[t]:
				seen[t] = 1
				q.append(t)
	for n in cell.size():
		if not seen[n]:
			cell[n] = 0

func at(p: Vector2) -> int:
	var i = floori(p.x / C)
	var j = floori(p.y / C)
	return cell[j * w + i] if i >= 0 and j >= 0 and i < w and j < h else 0
func open(p: Vector2) -> bool:
	return at(p) > 0 or _beyond(p)
func road(p: Vector2) -> bool:
	return at(p) == 2
## за краем карты открыта только дорога сквозь врата
var pass_ := false
var lip := Vector2.INF  # порог боковых врат
func _beyond(p: Vector2) -> bool:
	if lip != Vector2.INF:
		return pass_ and absf(p.y - lip.y) < 14 and (p.x < 0 if lip.x < W / 2.0 else p.x >= W)
	return pass_ and absf(p.x - W / 2.0) < 14 and (p.y < 0 or p.y >= H)
func pace(p: Vector2) -> float:
	return 1.0 if at(p) == 2 or _beyond(p) else SLOW

## ближайшее к p место, где можно стоять. INF — рядом такого нет
func near(p: Vector2, r := 60.0) -> Vector2:
	if open(p):
		return p
	var b = Vector2.INF
	var bd = r * r
	for j in range(maxi(0, int((p.y - r) / C)), mini(h - 1, int((p.y + r) / C)) + 1):
		for i in range(maxi(0, int((p.x - r) / C)), mini(w - 1, int((p.x + r) / C)) + 1):
			if cell[j * w + i]:
				var d = mid(i, j).distance_squared_to(p)
				if d < bd:
					bd = d
					b = mid(i, j)
	return b

## цена прямой: длина на вес клеток. INF — на пути преграда
func _line(a: Vector2, b: Vector2) -> float:
	var n = maxi(1, ceili(a.distance_to(b) / 4.0))
	var s := 0.0
	for k in n + 1:
		var c = Vector2i((a.lerp(b, float(k) / n) / C).floor())
		if cell[c.y * w + c.x] == 0:
			return INF
		s += star.get_point_weight_scale(c)
	return s / (n + 1) * a.distance_to(b)

## дорога от a до b. zones: [[центр, радиус, во сколько раз туда не хочется]]
func path(a: Vector2, b: Vector2, zones: Array = []) -> PackedVector2Array:
	var s = near(a, 90)
	var e = near(b, 90)
	if s == Vector2.INF or e == Vector2.INF:
		return PackedVector2Array()
	var was := {}
	for z in zones:
		var r: float = z[1]
		for j in range(maxi(0, int((z[0].y - r) / C)), mini(h - 1, int((z[0].y + r) / C)) + 1):
			for i in range(maxi(0, int((z[0].x - r) / C)), mini(w - 1, int((z[0].x + r) / C)) + 1):
				if cell[j * w + i] and mid(i, j).distance_squared_to(z[0]) < r * r:
					var c = Vector2i(i, j)
					var k = star.get_point_weight_scale(c)
					if not was.has(c):
						was[c] = k
					star.set_point_weight_scale(c, maxf(k, was[c] * z[2]))
	var ids = star.get_id_path(Vector2i((s / C).floor()), Vector2i((e / C).floor()))
	var raw = PackedVector2Array([a])
	for k in range(1, ids.size() - 1):
		raw.append(mid(ids[k].x, ids[k].y))
	raw.append(e)
	# лесенку из клеток выпрямляем, но не срезаем с тропинки и не лезем к врагам
	var sum = PackedFloat32Array([0.0])
	for k in range(1, raw.size()):
		var c = _line(raw[k - 1], raw[k])
		sum.append(sum[k - 1] + (c if c < INF else raw[k - 1].distance_to(raw[k]) * 2))
	var out = PackedVector2Array([a])
	var i := 0
	while i < raw.size() - 1:
		var t := 1
		for q in [40, 28, 20, 14, 10, 7, 5, 3, 2]:
			if i + q < raw.size() and _line(raw[i], raw[i + q]) <= (sum[i + q] - sum[i]) * 1.03:
				t = q
				break
		i += t
		out.append(raw[i])
	for c in was:
		star.set_point_weight_scale(c, was[c])
	return out if ids.size() else PackedVector2Array()

## сколько идти по этим точкам, в точках тропинки: по траве дольше
func cost(l: PackedVector2Array) -> float:
	var s := 0.0
	for k in range(1, l.size()):
		var n = maxi(1, ceili(l[k - 1].distance_to(l[k]) / 8.0))
		for q in n:
			s += l[k - 1].distance_to(l[k]) / n / pace(l[k - 1].lerp(l[k], (q + 0.5) / n))
	return s
