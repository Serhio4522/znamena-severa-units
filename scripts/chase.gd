extends RefCounted
## Кто на карте за кем гонится. Слабые убегают от героя, сильные нападают, равные заняты своим делом.
## Ходят злодеи (S.g.foes) и шайки, которые снялись с развилки (S.g.packs). Все идут по клеткам ground.gd,
## поэтому сквозь деревья, горы и воду никто не ходит. Время идёт, только пока идёт или спит герой.

const DAY := 1500.0  # столько точек тропинки за день проходит обычный отряд
const HERO := 1.08  # при равных отрядах герой чуть быстрее всех
const HUNT := 1.35  # во столько раз надо быть сильнее героя, чтобы напасть
const FLEE := 0.6  # слабее этой доли убегают
const HOME := 350.0  # так близко к родной деревне никто не охотится
const LONG := 0.9  # дней погони, потом бросают
const WIND := 0.8  # дней бегства, потом выдыхаются и бегут медленнее
const BEASTS := ["volk", "kaban", "medved", "los", "sekach"]

var paths := {}  # кто -> точки впереди

func key(e: Dictionary) -> String:
	return "v%d" % e.k if e.has("k") else "p%d" % e.home
func beast(l: Array) -> bool:
	return D.units[l[0]].branch == "beast"

## быстрота отряда от средней инициативы: великаны около 0.8, обычные 1, конница около 1.4
static func pace(l: Array) -> float:
	if l.is_empty():
		return 1.0
	var s := 0.0
	for f in l:
		s += D.units[f.id if f is Dictionary else f].ini
	return clampf(1.0 + (s / l.size() - 6.3) * 0.15, 0.7, 1.55)
static func word(k: float) -> String:
	return "очень медленный" if k < 0.82 else "медленный" if k < 0.92 else "обычный" if k < 1.12 else "быстрый" if k < 1.3 else "очень быстрый"

## насколько далеко замечают героя
func eye() -> float:
	return 170.0 if S.night() else 260.0
## что сделает отряд, когда увидит героя
func want(l: Array, bar := HUNT, h: Array = []) -> String:
	var mine: float = S.power(S.alive())
	if mine <= 0:
		return ""
	var k: float = S.power(l, h) / mine
	return "hunt" if k >= bar else "flee" if k < FLEE else ""
func will(e: Dictionary) -> String:
	var m := want(e.army, 1.12 if e.has("k") else HUNT, S.hurt(e))  # злодей нападает, как только он сильнее
	if m == "flee" and (e.has("k") and (e.get("boss") or walls(e)) or beast(e.army)):
		return ""  # главный злодей, хозяин замка и звери у логова не бегают
	return m
func walls(e: Dictionary) -> bool:
	var i: int = S.foe_home(e)
	return i >= 0 and S.map.nodes[i].kind in S.TAKE
## пускают ли отряд в эту точку: у каждого свои края, а родная деревня в покое
func may(e: Dictionary, p: Vector2) -> bool:
	if p.distance_to(S.map.nodes[S.map.start].p) < HOME:
		return false
	if e.has("home"):
		return p.distance_to(S.map.nodes[e.home].p) < (200.0 if beast(e.army) else 560.0 if e.mode == "hunt" else 800.0)
	var y := 0.0
	var limit: int = S.patrol_row(e)
	for n in S.map.nodes:
		if n.r <= limit:
			y = maxf(y, n.p.y)
	return p.y < y + 90
## герой у своих: в деревне, городе, замке
func safe() -> bool:
	return not S.out() and S.map.nodes[S.g.node].kind != "cross" and not S.hostile(S.g.node)

func step(dt: float) -> void:
	_leave()
	while dt > 0.0001:
		var q := minf(dt, 0.01)
		for e in S.enemies():
			think(e)
			if e.at.size():
				move(e, q)
		dt -= q
	for e in S.g.packs.duplicate():  # злодей наехал на шайку по дороге: она уходит с ним
		for v in S.g.foes:
			if v.alive and S.foe_pos(v).distance_to(S.foe_pos(e)) < 40:
				_join(e, v)
				break

func _join(e: Dictionary, v: Dictionary) -> void:
	if S.sees(S.foe_pos(e)):
		S.say("%s ушла за отрядом: %s" % [S.title(e), S.title(v)])
	S.g.packs.erase(e)

## шайка на развилке увидела героя и снялась с места
func _leave() -> void:
	var h: Vector2 = S.hero_pos()
	for i in S.map.nodes.size():
		if S.map.nodes[i].kind != "cross" or not S.hostile(i) or S.map.nodes[i].p.distance_to(h) > eye():
			continue
		var e := {home = i, army = S.g.places[i].guard, at = [S.map.nodes[i].p.x, S.map.nodes[i].p.y], mode = "", rest = 0.0}
		e.mode = will(e)
		if e.mode == "" or e.mode == "hunt" and (safe() or S.time() < S.g.calm or not may(e, h)):
			continue
		e.since = S.time()
		if S.hurt(S.g.places[i]).size():
			e.hurt = S.g.places[i].hurt
		S.g.places[i].guard = []
		S.g.packs.append(e)
		paths.erase(key(e))  # тут могла жить другая шайка со своей дорогой
		_tell(e)

func _tell(e: Dictionary) -> void:
	if not S.sees(S.foe_pos(e)):
		return
	if e.mode == "hunt":
		S.say(S.title(e) + ": погоня за вами!")
		Snd.ui("village_gate", 0.5)
	else:
		S.say(S.title(e) + (" убегает от вас" if not e.has("k") else ": бегство от вас"))

func calm(e: Dictionary, rest: float) -> void:
	e.ended = S.time()
	e.mode = ""
	e.rest = S.time() + rest
	paths.erase(key(e))
func think(e: Dictionary) -> void:
	if e.get("siege"):  # осаждает замок: ему не до погони
		return
	var p: Vector2 = S.foe_pos(e)
	var h: Vector2 = S.hero_pos()
	var d := p.distance_to(h)
	var t: float = S.time()
	if e.mode == "hunt":
		if safe() or d > eye() * 1.6 or t > e.since + LONG or t < S.g.calm or not may(e, h) or will(e) != "hunt":
			calm(e, 0.5)
			if d < 500 and S.sees(p):
				S.say(S.title(e) + ": погоня окончена")
	elif e.mode == "flee":
		if d > eye() * 1.7 or will(e) != "flee":
			calm(e, 0.0)
	elif d < eye() and t >= e.get("rest", 0.0) and not S.escaped(e) and S.ground.gaze(p, h, eye()) < INF:
		var m := will(e)
		if m == "flee" or m == "hunt" and not safe() and t >= S.g.calm and may(e, h):
			if e.at.is_empty():  # злодей сошёл с дороги
				e.at = [p.x, p.y]
				if e.next >= 0 and S.map.nodes[e.next].p.distance_to(p) < S.map.nodes[e.node].p.distance_to(p):
					e.node = e.next
				e.next = -1
				e.pos = 0.0
			e.mode = m
			if m == "hunt" or t > e.get("ended", -9.0) + 1.0:  # силы возвращаются за день, а не за минуту
				e.since = t
			paths.erase(key(e))
			_tell(e)

func move(e: Dictionary, dt: float) -> void:
	var p: Vector2 = S.foe_pos(e)
	var k := key(e)
	var l: PackedVector2Array = paths.get(k, PackedVector2Array())
	var h: Vector2 = S.hero_pos()
	e.going = false
	match e.mode:
		"hunt":
			if p.distance_to(h) < 34:
				return
			if S.ground._line(p, h) < INF:
				l = PackedVector2Array([h])
			elif l.is_empty() or l[-1].distance_to(h) > 60:
				l = S.ground.path(p, h).slice(1)
		"flee":
			if l.is_empty():
				l = _away(e, p, h)
		_:
			if l.is_empty():
				l = _back(e, p)
	if l.is_empty():
		return
	var v := DAY * pace(e.army) * S.ground.pace(p) * dt
	if e.mode == "":
		v *= 0.45  # по своим делам не торопятся
	elif e.mode == "flee" and S.time() > e.since + WIND:
		v *= 0.75 if S.time() < e.since + WIND * 2 else 0.5
	var q := p
	while v > 0 and l.size():
		var L := q.distance_to(l[0])
		q = q.move_toward(l[0], v)
		v -= L
		if v >= 0:
			l.remove_at(0)
	for o in S.enemies():  # друг на друга не наступают: злодей забирает шайку себе, шайки ждут
		if not is_same(o, e):
			var z: Vector2 = S.foe_pos(o)
			if z.distance_to(q) < 46 and z.distance_to(q) <= z.distance_to(p):
				if e.has("k") and o.has("home"):
					_join(o, e)
				elif e.has("home") and o.has("k"):
					_join(e, o)
					return
				else:
					paths.erase(k)
					return
	for i in S.map.nodes.size():
		if S.map.nodes[i].kind == "cross" and S.hostile(i) and S.map.nodes[i].p.distance_to(q) < 46 and S.map.nodes[i].p.distance_to(q) <= S.map.nodes[i].p.distance_to(p):
			if e.has("k"):
				S.g.places[i].guard = []
			else:
				paths.erase(k)
				return
	paths[k] = l
	if absf(q.x - p.x) > 0.01:
		e.face = 1 if q.x > p.x else -1
	e.going = true
	e.at = [q.x, q.y]
	if e.mode == "" and l.is_empty():
		_home(e, q)

## куда бежать: подальше от героя, на простор, а не в тупик
func _away(e: Dictionary, p: Vector2, h: Vector2) -> PackedVector2Array:
	var l: Array = []
	for r in [230.0, 130.0]:
		for k in 16:
			var q: Vector2 = S.ground.near(p + Vector2.from_angle(k * TAU / 16) * r, 30)
			if q == Vector2.INF or q.distance_to(p) < 60 or not may(e, q) and q.distance_to(h) < 420:
				continue
			if S.enemies().any(func(o): return not is_same(o, e) and S.foe_pos(o).distance_to(q) < 80):
				continue
			var room := 0
			for j in 8:
				room += int(S.ground.open(q + Vector2.from_angle(j * TAU / 8) * 45)) + int(S.ground.open(q + Vector2.from_angle(j * TAU / 8) * 90))
			l.append([q.distance_to(h) + room * 9.0 + (30.0 if S.ground.road(q) else 0.0), q])
	l.sort_custom(func(a, b): return a[0] > b[0])
	var d := p.distance_to(h)
	for q in l.slice(0, 7):
		var w: PackedVector2Array = S.ground.path(p, q[1], [[h, 110.0, 12.0]])
		if w.size() < 2 or S.ground.cost(w) > 620:
			continue
		var ok := true
		for j in range(1, w.size()):
			if Geometry2D.get_closest_point_to_segment(h, w[j - 1], w[j]).distance_to(h) < minf(d * 0.8, 90):
				ok = false
		if ok:
			return w.slice(1)
	return PackedVector2Array()

## успокоились: шайка идёт на свою развилку, злодей к ближайшему месту на дороге
func _back(e: Dictionary, p: Vector2) -> PackedVector2Array:
	if S.time() < e.get("look", 0.0):
		return PackedVector2Array()
	e.look = S.time() + 0.05  # не искать путь на каждом шагу
	var to := -1
	if e.has("home"):
		var c: Vector2 = S.map.nodes[e.home].p
		if not S.quiet(e.home) and c.distance_to(S.hero_pos()) > eye() + 40 and not S.g.foes.any(func(v): return v.alive and v.node == e.home):
			to = e.home
	else:
		var b := INF
		for i in S.map.nodes.size():
			var n: Dictionary = S.map.nodes[i]
			if n.p.distance_to(p) < b and i != S.map.start and not n.has("secret") and not n.kind in ["dragon", "hydra", "gates", "throne"] and n.r <= S.patrol_row(e) and not S.quiet(i) and not S.g.foes.any(func(v): return not is_same(v, e) and v.alive and (v.node == i or v.next == i)):
				b = n.p.distance_to(p)
				to = i
	if to < 0:
		return PackedVector2Array()
	e.to = to
	var w: PackedVector2Array = S.ground.path(p, S.map.nodes[to].p)
	return w.slice(1)
func _home(e: Dictionary, q: Vector2) -> void:
	paths.erase(key(e))
	var to: int = e.get("to", -1)
	if to < 0 or S.map.nodes[to].p.distance_to(q) > 14:
		return
	if e.has("home"):
		S.g.packs.erase(e)
		S.g.places[to].guard = e.army
		if e.get("hurt", []).size():
			S.g.places[to].hurt = e.hurt
			S.g.places[to].was = e.army.duplicate()
	elif S.g.foes.any(func(v): return not is_same(v, e) and v.alive and (v.node == to or v.next == to)):
		return  # пока шёл, место занял другой злодей
	else:
		e.node = to
		e.at = []
		e.next = -1
		S.foe_comes(e)
