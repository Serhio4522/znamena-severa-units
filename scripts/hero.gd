class_name Hero
extends RefCounted
## Способности главных героев: у каждого облика свои, поле pw в правиле говорит, что происходит.
## Правила и тексты приходят из ../znamena-severa-units (art/hero/rules.py), вид записан со страницы «Тест способностей» в data/herofx.bin (tools/herofx.py).

const Gods := preload("res://scripts/gods.gd")
const LINE := ["arrowline", "sunray", "firebird", "spikes", "wave"]
const VALE := ["flip", "gust", "snow", "encore"]  # способности великанов-шаманов и мамонтов
const SEE := ["oath", "stand", "rescue", "bond", "timeslow", "timestop", "gift", "stepback", "terror", "halo"]  # у каждого облика свой вид
const PICK := {blink = "Куда перенестись?", gates = "Где поставить первый портал?", wall = "Где поднять стену?", carry = "Куда поставить врага?", eagle = "Куда его унести?", weave = "С кем поменять?", snatch = "Куда его бросить?"}

static func boss(q: Battle.F) -> bool:
	return q.tint != Color.WHITE or q.man.get("hero", false)

# ================================================================ записанные эффекты
static var F_ := {}
static var cache := {}
static func rec(key: String) -> Dictionary:
	if F_.is_empty():
		F_ = D.js("herofx.json")
	if cache.has(key):
		return cache[key]
	if not F_.at.has(key):
		return {}
	var q: Array = F_.at[key]
	var f := FileAccess.open("res://data/herofx.bin", FileAccess.READ)
	f.seek(int(q[0]))
	var d: PackedFloat32Array = f.get_buffer(int(q[1])).decompress(int(q[2]), FileAccess.COMPRESSION_GZIP).to_float32_array()
	var r := {d = d, G = Vector2(d[1], d[2]), f = d[3], ev = q[3], E = []}
	var i := 4
	for k in int(d[0]):
		var n := int(d[i + 5])
		var e := {t = d[i], ms = d[i + 1], y = d[i + 2], k = int(d[i + 3]), m = d[i + 4], at = PackedInt32Array(), n = PackedInt32Array()}
		var p := i + 6 + n
		for j in n:
			e.at.append(p)
			e.n.append(int(d[i + 6 + j]))
			p += e.n[j]
		r.E.append(e)
		i = p
	if cache.size() > 24:
		cache.clear()
	cache[key] = r
	return r

## сыграть запись key: T — миг удара, to — куда направлено (от ног бойца)
static func play(b: Battle, key: String, e: Battle.F, to: Vector2, T: float, o := {}) -> void:
	if b.fast:
		return
	rec(key + "|0")
	var best := {}
	var m := 1.0
	var v := to
	var bs := 99.0
	for i in 3:
		if not F_.at.has("%s|%d" % [key, i]):
			break
		var r := rec("%s|%d" % [key, i])
		var m_: float = e.f * r.f
		var v_ := Vector2(to.x * m_, to.y)
		var a: float = absf(angle_difference(v_.angle(), r.G.angle())) if to != Vector2.ZERO else 0.0
		if a < bs - 0.01:
			bs = a
			best = r
			m = m_
			v = v_
	if best.is_empty():
		return
	if to == Vector2.ZERO:
		v = best.G
	var turn: float = angle_difference(best.G.angle(), v.angle())
	for i in best.E.size():
		var E: Dictionary = best.E[i]
		if o.has("only") and not E.k in o.only or not o.has("only") and E.k == 3:
			continue
		var s := Vector2.ZERO
		if E.k == 1 or E.k == 3:
			s = v - best.G
		elif E.k == 2:
			s = (v - best.G) * E.m
		elif E.k > 3:
			s = (best.G * E.m).rotated(turn) - best.G * E.m
		b.fx.append({kind = "rec", r = best, i = i, e = e, c = e.c, z = E.y + s.y, t = T + E.t, ms = E.ms, p = b.xy(e.c), m = m, s = s, v = v, turn = turn if E.k == 4 else 0.0})
	if not o.has("only"):
		for z in best.ev:
			if z[1] == "snd":
				b._later(maxf(0, T + z[0] - b.clk), z[2])
			elif z[1] == "quake":
				shake(b, e.c if int(z[3]) == 0 else cell_of(b, e.c, to), z[2], T + z[0])
			elif z[1] == "away" and int(z[4]) == 0 and z[2] < 3000 and not key.begins_with("Откат времени") and not key.begins_with("Шаг в прошлое"):
				e.h.away = Vector2(T + z[0], T + z[0] + z[2])

static func cell_of(_b: Battle, c: Vector2i, to: Vector2) -> Vector2i:
	return c + Vector2i(roundi(to.x / 31.0), roundi(to.y / 54.0))
static func shake(b: Battle, c: Vector2i, h: float, t: float) -> void:
	await b.until(t)
	b.quake(c, h, true)

static func draw(b: Battle, g: Dictionary) -> void:
	var t: float = b.clk - g.t
	if g.kind == "rec":
		if t < 0 or t > g.ms:
			return
		var E: Dictionary = g.r.E[g.i]
		var fi := mini(int(t / 33.0), E.at.size() - 1)
		var X := Transform2D(Vector2(g.m, 0), Vector2(0, 1), g.p.round())
		if g.turn:
			X = X * Transform2D(g.turn, Vector2(0, -26)) * Transform2D(0, Vector2(0, 26))
		elif E.k != 2:
			X = X * Transform2D(0, g.s)
		frame(b, g, X, E.at[fi], E.n[fi], E.k == 2)
	elif g.kind == "prop":  # картинка способности на поле
		var m: Dictionary = b.fxd[g.n]
		var u: float = t / g.ms
		var p: Vector2 = g.p
		if g.has("q"):  # держится за бойца
			p = b.pos_of(g.q) - Vector2(0, 26 + high(b, g.q))
			g.z = b.pos_of(g.q).y + g.d - b.xy(Vector2i.ZERO).y
		b.draw_set_transform(p.round(), g.get("rot", 0.0), Vector2(g.get("f", 1), 1) * g.get("k", 1.0))
		b.fx_at(b, g.n, int(g.i) if g.has("i") else int(t * m.fps / 1000.0) if g.get("loop", 0) else mini(int(t * m.fps / 1000.0), m.at.size() - 1), Vector2.ZERO, Color(1, 1, 1, clampf((1 - u) * (5 if not g.has("a") else 1), 0, 1) * g.get("a", 1.0)))
		b.draw_set_transform(Vector2.ZERO)
	elif g.kind == "sea":  # живая вода
		if is_instance_valid(g.s) and t >= 0:
			g.s.show_bar(g.i)
	elif g.kind == "snake":
		var u: float = clampf(t / g.go, 0, 1)
		var p: Vector2 = g.p0.lerp(g.p1, u)
		g.z = p.y + 6 - b.xy(Vector2i.ZERO).y
		b.draw_set_transform((p + Vector2(0, 2)).round(), 0, Vector2(1, 0.35))
		b.draw_circle(Vector2(-20 * g.f, 0), 15, Color(0.03, 0.05, 0.08, 0.3))
		b.draw_set_transform(p.round(), 0, Vector2(g.f, 1))
		if u < 1:
			b.fx_at(b, "snake", int(t / 62.0) % b.fxd.snake.at.size(), Vector2.ZERO, Color(1, 1, 1, minf(1, t / 70.0)))
		else:
			var n: float = (t - g.go) / 125.0
			b.fx_at(b, "snake_bite", 0 if n < 1 else 1 if n < 2 else 2 + int(n) % 2 if n < 4.4 else 4, Vector2.ZERO, Color(1, 1, 1, clampf((g.ms - t) / 170.0, 0, 1)))
		b.draw_set_transform(Vector2.ZERO)
	elif g.kind == "fly":  # картинка летит из p0 в p1
		var u: float = minf(1, t / g.ms)
		var p: Vector2 = g.p0.lerp(g.p1, u) - Vector2(0, 4 * u * (1 - u) * g.get("h", 0.0))
		var a: float = (g.p1 - g.p0).angle()
		var left: bool = g.p1.x < g.p0.x
		b.draw_set_transform(p.round(), u * 9.0 if g.get("spin", 0) else (a - PI if left else a), Vector2(-1 if left else 1, 1) * g.get("k", 1.0))
		if g.n == "":
			D.frame(b, g.e.id, "arrow", 0, Vector2.ZERO, 1.0)
		else:
			b.fx_at(b, g.n, int(t * b.fxd[g.n].fps / 1000.0), Vector2.ZERO)
		b.draw_set_transform(Vector2.ZERO)
	elif g.kind == "eagle":  # орёл: упал, схватил, перенёс и ушёл вверх
		var V := 520.0
		var H: float = 1200.0 if g.small else 0.0
		var hand := Vector2(0, -62)
		var p: Vector2
		var i := int(t / 75.0) % 6
		if t < V:
			p = (g.p0 + Vector2(-190 * g.f, -190)).lerp(g.p0 + hand, pow(t / V, 2))
			i = 6 if t > V * 0.55 else i
		elif t < V + H:
			var k: float = (t - V) / H
			p = (g.p0 + hand).lerp(g.p1 + hand, smoothstep(0.3, 0.75, k)) - Vector2(0, 74 * (smoothstep(0, 1, k / 0.3) if k < 0.3 else 1.0))
		else:
			var k: float = (t - V - H) / 500.0
			p = (g.p1 + Vector2(0, -136) if g.small else g.p0 + hand) + Vector2(150 * g.f, -170) * k
		b.draw_set_transform(p.round(), 0, Vector2(2.1 * g.f, 2.1))
		b.draw_texture_rect_region(birds(), Rect2(-32, -32, 64, 64), Rect2(i * 64, 64, 64, 64))
		b.draw_set_transform(Vector2.ZERO)

static func birds() -> Texture2D:
	if Crit.birds == null:
		Crit.birds = load("res://art/birds.png")
	return Crit.birds

const MIRE := ["hero_mag_voda", "hero_mag_prilivy", "hero_mag_okean"]  # чьи записи — вода
static func mudded(c: Color, bog: bool) -> Color:
	return c if not bog or c.r > c.b else Color("38391a").lerp(Color("c8ca86"), clampf(c.get_luminance() * 1.3 - 0.3, 0, 1))
## один кадр записи: список команд, см. tools/herofx.py
static func frame(b: Battle, g: Dictionary, X: Transform2D, i: int, n: int, warp: bool) -> void:
	var d: PackedFloat32Array = g.r.d
	var end := i + n
	var bog: bool = b.pit() == "bog" and g.e.id in MIRE
	var G: Vector2 = g.r.G
	var D_: Vector2 = g.v - G
	var g2: float = G.length_squared()
	var W := func(p: Vector2) -> Vector2: return p + D_ * clampf((p + Vector2(0, 26)).dot(G) / g2, 0, 1) if warp else p
	while i < end:
		match int(d[i]):
			1, 2:
				var name: String = F_.names[int(d[i + 1])]
				if bog:
					name = soil(b, name)
				var m: Dictionary = b.fxd[name]
				var q: Array = m.at[int(d[i + 2]) % m.at.size()]
				var p: Vector2 = W.call(Vector2(d[i + 7], d[i + 8])) if warp else Vector2(d[i + 7], d[i + 8])
				var src := Rect2(q[0], q[1], m.w, m.h)
				var o := Vector2(m.x, m.y)  # записана точка опоры
				var r := Rect2(-o, src.size)
				if d[i] == 2:
					var a := d[i + 3]
					var k := d[i + 6]
					if d[i + 4] == 0 and a != 0 and k != 0:
						var x0 := (d[i + 10] - d[i + 7]) / a
						var x1 := (d[i + 12] - d[i + 7]) / a
						r = r.intersection(Rect2(minf(x0, x1), (d[i + 11] - d[i + 8]) / k, absf(x1 - x0), (d[i + 13] - d[i + 11]) / k))
						src = Rect2(src.position + r.position + o, r.size)
				if r.size.x > 0 and r.size.y > 0:
					b.draw_set_transform_matrix(X * Transform2D(Vector2(d[i + 3], d[i + 4]), Vector2(d[i + 5], d[i + 6]), p))
					b.draw_texture_rect_region(sheet(m), r, src, Color(1, 1, 1, d[i + 9]))
				i += 10 if d[i] == 1 else 14
			3:
				b.draw_set_transform_matrix(X * Transform2D(Vector2(d[i + 3], d[i + 4]), Vector2(d[i + 5], d[i + 6]), W.call(Vector2(d[i + 7], d[i + 8]))))
				b.draw_rect(Rect2(d[i + 9], d[i + 10], d[i + 11], d[i + 12]), Color(mudded(Color.hex((int(d[i + 1]) << 8) | 255), bog), d[i + 2]))
				i += 13
			4, 5:
				var s := i + (5 if d[i] == 4 else 4)
				var k := int(d[s - 1])
				var l := PackedVector2Array()
				for j in k:
					var p := Vector2(d[s + j * 2], d[s + j * 2 + 1])
					p = W.call(p)
					if l.is_empty() or l[-1] != p:
						l.append(p)
				var col := Color(mudded(Color.hex((int(d[i + 1]) << 8) | 255), bog), d[i + 2])
				b.draw_set_transform_matrix(X)
				if d[i] == 4 and l.size() > 1:
					b.draw_polyline(l, col, d[i + 3])
				elif d[i] == 5:
					if l.size() > 3 and l[0] == l[-1]:
						l.remove_at(l.size() - 1)
					if l.size() > 2 and Geometry2D.triangulate_polygon(l).size():
						b.draw_colored_polygon(l, col)
				i = s + k * 2
			6:
				var id: String = F_.names[int(d[i + 1])] if d[i + 1] >= 0 else g.e.id if d[i + 1] == -1 else ""
				if D.units.has(id):
					var p: Vector2 = X * (W.call(Vector2(d[i + 4], d[i + 5])) as Vector2)
					var c := Color(1, 1, 1, d[i + 7])
					if d[i + 8] >= 0:
						c = Color(c.lerp(Color.hex((int(d[i + 8]) << 8) | 255), d[i + 9] * 0.6), d[i + 7])
					b.draw_set_transform(Vector2.ZERO)
					D.frame(b, id, F_.names[int(d[i + 2])], int(d[i + 3]), p.round(), absf(d[i + 6]), d[i + 6] * g.m < 0, c)
				i += 10
			7:
				b.draw_set_transform_matrix(X * Transform2D(Vector2(d[i + 3], d[i + 4]), Vector2(d[i + 5], d[i + 6]), W.call(Vector2(d[i + 7], d[i + 8]))))
				b.draw_texture_rect_region(birds(), Rect2(-32, -32, 64, 64), Rect2(d[i + 2] * 64, d[i + 1] * 64, 64, 64), Color(1, 1, 1, d[i + 9]))
				i += 10
			8:
				if g.e.u.sp.an.has("arrow"):
					b.draw_set_transform_matrix(X * Transform2D(Vector2(d[i + 1], d[i + 2]), Vector2(d[i + 3], d[i + 4]), W.call(Vector2(d[i + 5], d[i + 6]))))
					D.frame(b, g.e.id, "arrow", 0, Vector2.ZERO, 1.0, false, Color(1, 1, 1, d[i + 7]))
				i += 9
			_:
				break
	b.draw_set_transform(Vector2.ZERO)

static var tex := {}
static func sheet(m: Dictionary) -> Texture2D:
	if not m.has("p"):
		return Battle.fxt
	if not tex.has(m.p):
		var path := "res://art/props/%s.png" % m.p
		tex[m.p] = ResourceLoader.load_threaded_get(path) if ResourceLoader.load_threaded_get_status(path) in [ResourceLoader.THREAD_LOAD_IN_PROGRESS, ResourceLoader.THREAD_LOAD_LOADED] else load(path)
	return tex[m.p]

## пока бой только начинается, прочитать в стороне листы эффектов и звуки героев: иначе первый удар дёргается
static func warm(b: Battle) -> void:
	if not b.men.any(func(e): return e.id.begins_with("hero_")):
		return
	b.fx_load()
	var ps := {}
	for n in b.fxd:
		if b.fxd[n].has("p") and not tex.has(b.fxd[n].p):
			ps[b.fxd[n].p] = 1
	for p in ps:
		ResourceLoader.load_threaded_request("res://art/props/%s.png" % p)
	var s := {}
	for e in b.men:
		if e.id.begins_with("hero_"):
			for A in b.acts(e):
				var r := rec(A.rk + ("@" + e.id if A.R.get("pw", "") in SEE else "") + "|0")
				for z in r.get("ev", []):
					if z[1] == "snd":
						s[z[2]] = 1
			if b.acts(e).any(func(A): return A.R.get("pw", "") in ["wave", "flood"]):
				s["quake+splash+blow_in+whirlwind"] = 1
	Snd.ready_for(s.keys())

## в топи вода магов — тина: у водяных картинок есть болотные двойники (../znamena-severa-units/art/hero/props_bog.py)
static func soil(b: Battle, n: String) -> String:
	return "bog_" + n if b.fxd.has("bog_" + n) and b.pit() == "bog" else n
static func prop(b: Battle, n: String, p: Vector2, o := {}) -> void:
	if not b.fast:
		b.fx_load()
		n = soil(b, n)
		b.fx.append({kind = "prop", n = n, p = p, c = Vector2i.ZERO, z = p.y - b.xy(Vector2i.ZERO).y + o.get("d", 8.0), t = b.clk, ms = o.get("ms", b.fxd[n].at.size() * 1000.0 / b.fxd[n].fps)}.merged(o))
static func fly(b: Battle, e: Battle.F, n: String, p0: Vector2, p1: Vector2, ms: float, o := {}) -> void:
	if not b.fast:
		b.fx_load()
		b.fx.append({kind = "fly", e = e, n = n, p0 = p0, p1 = p1, c = Vector2i.ZERO, z = maxf(p0.y, p1.y) + 40 - b.xy(Vector2i.ZERO).y, t = b.clk, ms = ms}.merged(o))
static func mid(b: Battle, q: Battle.F) -> Vector2:
	return b.xy(q.c) - Vector2(0, 26)

# ================================================================ кого заденет
static func foes(b: Battle, e: Battle.F, c: Vector2i, r: int) -> Array:
	return b.men.filter(func(q): return b.foe(q, e) and not b.hidden(q, e) and b.dist(q.c, c) <= r)
static func mates(b: Battle, e: Battle.F, c: Vector2i, r: int) -> Array:
	return b.men.filter(func(q): return not b.foe(q, e) and not q.ill and b.dist(q.c, c) <= r)
## клетки по прямой от p через t: [[клетка, как далеко]]
static func row(b: Battle, p: Vector2i, t: Vector2i, n: int, wide := false) -> Array:
	var v := (b.flat(t) - b.flat(p)).normalized()
	var l: Array = []
	for c in b.ring(p, mini(16, n)):
		var w := b.flat(c) - b.flat(p)
		if w.dot(v) > 20 and absf(w.cross(v)) < (68 if wide else 22):
			l.append([c, w.dot(v)])
	l.sort_custom(func(x, y): return x[1] < y[1])
	return l

## где остановится всадник: один враг — перед ним, несколько — на первой свободной клетке за последним задетым
static func finish(b: Battle, e: Battle.F, R: Dictionary, t: Vector2i, l: Array) -> Vector2i:
	var before := e.c
	var after := Vector2i(-1, -1)
	var last: Battle.F = l[-1][0] if l.size() else null
	var met := false
	var gone := false
	for w in row(b, e.c, t, int(R.len) + 2):
		var q := b.who(w[0])
		if q and q != e:
			met = true
			gone = gone or q == last
			if not b.foe(q, e):
				break
		elif not b.vacant(w[0]):
			break
		elif b.pools.has(w[0]):  # топь проскакивает, но не встаёт в неё
			continue
		elif not met:
			before = w[0]
		elif gone:
			after = w[0]
			break
	return after if int(R.n) > 1 and after.x >= 0 else before

## удары способности A с места p по t: [[кто, доля урона, что ещё, через сколько мс]]
static func hits(b: Battle, e: Battle.F, A: Dictionary, p: Vector2i, q: Battle.F, t: Vector2i) -> Array:
	var R: Dictionary = A.R
	var l: Array = []
	var o := {pierce = R.prc} if R.has("prc") else {}
	var x: float = R.get("x", 0.0)
	var near := func(c: Vector2i, r: int) -> Array: return foes(b, e, c, r)
	if R.pw in Gods.PW:
		return Gods.hits(b, e, A, p, q, t)
	match R.pw:
		"hay":
			l.append([q, x, o, 0.0])
		"tear":
			var at: float = 480.0 if R.has("big") else 430.0
			l.append([q, R.get("x", 1.0), {flat = R.flat} if R.has("flat") else {}, at])
			if R.has("side"):
				for z in near.call(t, 1):
					if z != q:
						l.append([z, R.side, {}, at])
		"stones", "volley", "skulls":
			var z: Array = near.call(p, int(A.r)).filter(func(w): return w != q)
			z.sort_custom(func(u, w): return b.dist(u.c, t) < b.dist(w.c, t))
			z.push_front(q)
			z = z.slice(0, int(R.n))
			if R.pw != "stones":  # не хватило врагов — остальные летят в тех же
				while z.size() < int(R.n):
					z.append(z[z.size() % maxi(1, mini(z.size(), 1 + near.call(p, int(A.r)).size()))] if z.size() > 1 else q)
			for i in z.size():
				l.append([z[i], x, o, {stones = 400.0 + i * 130, volley = 230.0 + i * 130, skulls = 380.0 + i * 150}[R.pw]])
		"mountain", "gravity", "pillar", "arrowrain", "winter":
			for z in near.call(t, int(R.area)):
				l.append([z, x, o, {mountain = 760.0, gravity = 900.0, pillar = 330.0, arrowrain = 720.0, winter = 200.0}[R.pw]])
		"icebolt", "deal", "pinshadow":
			l.append([q, x * (1.3 if R.pw == "icebolt" and b.sum(q, "wet") else 1.0), o, {icebolt = 300.0, deal = 330.0, pinshadow = 240.0}[R.pw]])
		"wave", "sunray", "arrowline", "firebird", "spikes":
			var wl: float = tide_len(b, e, t, R) if R.pw == "wave" else 1.0
			for z in row(b, p, t, int(R.len), R.has("wide")):
				var w := b.who(z[0])
				if w and b.foe(w, e) and not b.hidden(w, e):
					l.append([w, x, o, {wave = Sea.reach(wl, 1.5 if R.has("wide") else 0.7, z[1] + BACK[R.has("wide")] - 16), sunray = 60 + z[1] * 0.5, arrowline = z[1] / 0.75, firebird = z[1] / 0.42, spikes = 90 + z[1] * 1.8}[R.pw]])
		"flood":
			for z in near.call(p, 99):
				if z.c in A.get("wet", flood_cells(b, e)):
					l.append([z, x, {flood = 1}, 420.0])
		"soulburst":
			for z in near.call(t, int(R.area)):
				l.append([z, x * e.souls, {pierce = 1}, 620.0])
		"strike":
			l.append([q, x * (1.3 if b.sum(q, "wet") else 1.0), o, 0.0])
		"cloud":
			for z in near.call(t, int(R.area)):
				l.append([z, x, o, 560.0 + l.size() * 170])
		"tempest":
			var all: Array = near.call(p, 99)
			for z in all:
				l.append([z, x, o, 760.0 + l.size() * minf(170, 900.0 / all.size())])
		"blow":
			l.append([q, x, o, 0.0])
		"sweep":
			for z in near.call(p, 1):
				if z == q or b.dist(z.c, t) <= 1:
					l.append([z, x, o, l.size() * 80.0])
		"whirl", "flash":
			for z in near.call(p, 1):
				l.append([z, x, o, l.size() * 70.0 if R.pw == "whirl" else 0.0])
		"shed":
			for z in near.call(p, int(R.area)):
				l.append([z, 0.08 * e.h.get("bones", 0), o, 260.0])
		"earthquake":
			for z in near.call(p, 99):
				l.append([z, x, o, b.dist(z.c, p) * 60.0])
		"flip":  # поднять и бросить: великана только ранит, а остальных у места падения считает throw
			l.append([q, 1.0, {flat = R.flat}, 0.0])
			var c := toss_to(b, e, p, q, R)
			if R.has("crowd") and c.x >= 0:
				for z in near.call(c, 1):
					if z != q:
						l.append([z, 1.0, {flat = R.crowd, late = 1}, 0.0])
		"gust":
			for z in near.call(p, 1):
				if z == q or b.dist(z.c, t) <= 1:
					l.append([z, 1.0, {flat = R.flat}, l.size() * 60.0])
		"charge":
			if R.has("flat"):
				o.flat = R.flat
			var n := b.dist(p, t)
			for z in row(b, p, t, int(R.len) + 1):
				var w := b.who(z[0])
				if w and w != e and b.foe(w, e) and l.size() < int(R.n):
					l.append([w, x + R.step * maxi(e.line, n - 1), o, l.size() * 110.0])
				elif w and w != e or b.iced(z[0]):
					break
		"runearrow":
			l.append([q, x, o, 250.0])
			for z in near.call(t, int(R.get("area", 0))):
				if z != q:
					l.append([z, x, {}, 250.0])
		"starfall":
			var z: Array = near.call(t, 2).filter(func(w): return w != q)
			z.push_front(q)
			for w in z.slice(0, int(R.n)):
				l.append([w, x, o, 720.0 + l.size() * 190])
		"eagle":
			l.append([q, x, o, 1700.0 if small(b, q) else 520.0])
	return l
## куда упадёт тот, кого подняли на бивни: за спину, на R.back клеток, или ближе, или наискосок. Великанов и боссов не поднять
static func toss_to(b: Battle, e: Battle.F, p: Vector2i, q: Battle.F, R: Dictionary) -> Vector2i:
	if q == null or boss(q) or q.u.branch in D.GIANTS or b.has(q, "solid"):
		return Vector2i(-1, -1)
	var d: Vector2 = (b.xy(p) - b.xy(q.c)).normalized()
	for r in range(int(R.back), 0, -1):
		var l: Array = b.ring(p, r).filter(func(c): return b.dist(c, p) == r and (b.vacant(c) or c == e.c and p != e.c) and not b.pools.has(c) and (b.xy(c) - b.xy(p)).normalized().dot(d) > 0.4)
		l.sort_custom(func(x, y): return (b.xy(x) - b.xy(p)).normalized().dot(d) > (b.xy(y) - b.xy(p)).normalized().dot(d))
		if l.size():
			return l[0]
	return Vector2i(-1, -1)
static func small(b: Battle, q: Battle.F) -> bool:
	return b.light(q) and not boss(q) and D.bulk(q.u.sp) <= 1.2 and not b.has(q, "solid")

## какие клетки можно показать на выбор
static func cells(b: Battle, e: Battle.F, A: Dictionary, q: Battle.F = null, first := Vector2i(-1, -1)) -> Array:
	var R: Dictionary = A.R
	if R.has("cell") and R.cell is String:
		return mates(b, e, e.c, int(A.r)).filter(func(z): return z != e or not R.has("only")).map(func(z): return z.c)
	if R.pw in ["weave", "snatch"]:
		return Gods.cells(b, e, A, q)
	if R.pw in ["carry", "eagle"]:
		return b.ring(q.c, 3 if R.pw == "carry" else 4).filter(func(c): return b.vacant(c) and not b.pools.has(c))
	if R.has("mass"):  # можно прыгнуть и на врагов: их растолкает
		return b.ring(e.c, 20).filter(func(c): return not b.iced(c) and not b.pools.has(c) and c != e.c and (b.who(c) == null or b.foe(b.who(c), e) and not b.hidden(b.who(c), e)))
	if R.has("cell"):
		var l: Array = b.ring(e.c, mini(20, int(R.cell))).filter(func(c): return b.vacant(c) and not b.pools.has(c) and c != first)
		if R.pw == "wall" and R.get("look", "") == "stonewall":
			l.append_array(b.walls.map(func(w): return w.c).filter(func(c): return b.dist(c, e.c) <= R.cell))
		return l
	return []
static func ask(A: Dictionary) -> String:
	return PICK.get(A.R.pw, "Кому?") + " Нажмите на жёлтую клетку"
static func wants(A: Dictionary) -> bool:
	return A.R.has("cell") or A.R.get("pw", "") in ["carry", "eagle", "weave", "snatch"] and A.has("aim")

static func blocked(b: Battle, e: Battle.F, A: Dictionary, q: Battle.F = null) -> String:
	if A.R.pw in Gods.PW:
		return Gods.blocked(b, e, A, q)
	match A.R.pw:
		"soulburst":
			return "" if e.souls else "Нет собранных душ"
		"shed":
			return "" if e.h.get("bones", 0) else "Броня ещё не собрана"
		"ghost", "raise", "raiseally":
			return "" if dead(b, e, A).size() else "Нет павших"
		"golem":
			return "" if not A.R.has("merge") or pets(b, e).size() >= 2 else "Нужны два поднятых скелета"
		"oath", "rescue":
			return "" if cells(b, e, A).size() else "Рядом нет союзника"
		"stepback":
			return "" if e.h.has("past") else "Ещё некуда возвращаться"
		"rewind":
			return "" if stale(b, e) else "Ещё ничего не произошло"
	return ""
static func pets(b: Battle, e: Battle.F) -> Array:
	return b.men.filter(func(q): return q.by == e and q.id == "skelet")
static func dead(b: Battle, e: Battle.F, A: Dictionary) -> Array:
	return b.fallen.filter(func(q): return q.rise.is_empty() and (A.R.pw == "raise" or A.R.has("any") or not b.foe(q, e)) and not q.h.has("raised"))

# ================================================================ способность в деле
static func go(b: Battle, e: Battle.F, A: Dictionary, q: Battle.F, t: Vector2i, pick := {}) -> void:
	var R: Dictionary = A.R
	var pw: String = R.pw
	if pw == "hay":
		await Hay.throw(b, e, A, q)
		return
	var cell: Vector2i = pick.get("cell", Vector2i(-1, -1))
	if cell.x < 0 and wants(A):  # клетку не назвали: первая подходящая
		var free_ := cells(b, e, A, q)
		if free_.size():
			cell = free_[0]
		elif not pw in ["eagle", "skin", "mend", "snatch", "weave"]:
			return
	var mate: Battle.F = b.who(cell) if R.has("cell") and R.cell is String else null
	if R.has("cell") and R.cell is String and mate == null:
		mate = e
	var aim: Vector2i = mate.c if mate else cell if cell.x >= 0 and q == null else t
	if pw in ["raise", "ghost", "raiseally"]:
		aim = b.closest(dead(b, e, A)[-1].c, 5)
	elif pw in ["golem", "banner"]:
		aim = b.closest(e.c + Vector2i(2 * e.f, 0), 4)
	elif pw == "stepback":
		aim = e.h.past.c
	await b.face(e, signi(aim.x - e.c.x))
	b.look = {e = e, l = [e.c, aim]}
	var sp: Dictionary = e.u.sp
	var an: String = "skill"
	if pw == "charge" and sp.an.has("rush"):
		an = "rush"
	elif pw in VALE and sp.an.has("c_side"):  # великан-шаман и мамонт: движение со своими чарами
		an = "c_" + b.pick_way(e, b.xy(t), ["side", "up", "down"].filter(func(w): return sp.an.has("c_" + w)))
	elif R.get("pose", "") == "crit":
		an = crit_way(b, e, aim)
	elif sp.an.has(R.get("pose", "")):
		an = R.pose
	elif e.u.kind == "arrow" and A.aim == "shot":
		an = "attack_" + b.pick_way(e, b.xy(t), b.AIM.keys().filter(func(w): return sp.an.has("attack_" + w)))
	var k: float = 1000.0 / b.fps_of(e, an)
	var hm: float = (sp.anims[an][2] + (1.0 if e.u.kind == "arrow" and an.begins_with("attack") else 0.3)) * k if not an in ["skill", "c_side", "c_up", "c_down"] else (5.0 if pw in ["flip", "gust"] else 4.0) * k
	if an == "rush":
		hm = 300.0
		e.h.rush = Vector2(hm, 0)
	b.play(e, an)
	var T := e.t0 + hm
	var end := e.t0 + b.ms_of(e, an)
	var key: String = A.rk + ("@" + e.id if pw in SEE else "")
	b.fx_load()
	var l := hits(b, e, A, e.c, q, t)
	if pw in ["volley", "skulls", "stones"]:
		for i in l.size():
			play(b, A.rk, e, b.xy(l[i][0].c) - b.xy(e.c), T + (i * (150 if pw == "skulls" else 130) if pw != "stones" else 0.0), {only = [0, 1, 2, 3]} if i else {})
			if pw == "stones" and i == 0:
				break
	elif pw == "chains":
		pass
	elif pw == "tear":
		Storm.tear(b, e, t, T, {big = 1, huge = 1, up = 96.0, ms = 480.0} if R.has("big") else {big = 1})
		b.noise("stone_hit*.8@.7+rolling*.7@.8+dark_magic*.4")
	elif pw in ["strike", "cloud", "tempest"]:
		Storm.cast(b, e, R, t, l, T)
	elif pw == "gravity":
		Grav.cast(b, e, t, T)
	elif not pw in ["carry", "eagle", "gates", "charge"] and not pw in VALE and not pw in Gods.PW:
		play(b, key, e, b.xy(aim) - b.xy(e.c) if aim.x >= 0 and aim != e.c else Vector2.ZERO, T)
	var goal := e.c
	var past := finish(b, e, R, t, l) if pw == "charge" else e.c  # где встанет, пробежав насквозь
	if an == "rush":  # куда доскачет и когда поравняется с каждым
		goal = past
		var road: float = b.xy(goal).distance_to(b.xy(e.c))
		e.h.rush.y = maxf(260.0, road / 0.42)
		end = T + e.h.rush.y + 240
		for z in l:
			z[3] = clampf((b.xy(z[0].c).distance_to(b.xy(e.c)) - 46.0) / 0.42, 0.0, e.h.rush.y)
	if not an in ["skill", "c_side", "c_up", "c_down"] and A.aim == "blow" and b.dist(e.c, t) == 1 and goal == e.c:
		e.push = (b.xy(t) - b.xy(e.c)).normalized() * 12.0
		e.pt = e.t0
		e.pms = hm
	var drop_ := toss_to(b, e, e.c, q, R) if pw == "flip" else Vector2i(-1, -1)
	if pw in VALE and not b.fast:
		for z in (e.u.snd[2] if A.get("own", 0) else D.units[A.src].snd[2]):
			b._later(z[0] * k, z[1])
	if pw == "demon" and not b.fast:
		prop(b, "mag_pent", b.xy(e.c) + Vector2(0, 2), {ms = T - b.clk + 1400, d = -40.0, loop = 1})
		b.noise("fire_hit+roar_bear@.7")
	elif pw == "wave":
		billow(b, e, t, R, T)
	elif pw == "flood":
		prop(b, "mag_ring", b.xy(e.c), {ms = T - b.clk + 300, d = -30.0, loop = 1})
		b.noise("splash@.7+blow_in*.6")
	elif pw == "mend" and R.get("look", "") == "aqua" and not b.fast:
		var mp := b.xy(mate.c)
		prop(b, "mag_geyser", mp + Vector2(34 if mp.x < b.xy(e.c).x else -34, 2), {ms = 760.0, loop = 1})
		b.fx.append({kind = "prop", n = soil(b, "mag_pour"), p = mp + Vector2(0, 2), c = Vector2i.ZERO, z = mp.y - b.xy(Vector2i.ZERO).y + 12, d = 12.0, loop = 1, t = T, ms = 1100.0})
		b.fx.append({kind = "prop", n = soil(b, "mag_spray"), p = mp - Vector2(0, 60), c = Vector2i.ZERO, z = mp.y - b.xy(Vector2i.ZERO).y + 14, d = 14.0, t = T, ms = 384.0})
		b.noise("heal+splash*.5+glide*.5")
	if pw == "deal":
		b.hurt(e, mini(e.hp - 1, int(R.cost_hp)), null, "сделка")
	if pw in Gods.PW:
		await Gods.start(b, e, A, q, t, T)
	await b.until(T)
	if e.dead:
		return
	if pw in Gods.PW:
		l.append_array(await Gods.act(b, e, A, q, t, cell))
	match pw:
		"carry":
			lift(b, q, cell, 62.0, 1300.0)
			for n in ["mag_handb", "mag_handf"]:
				prop(b, n, b.xy(q.c) - Vector2(0, 40), {ms = 1300.0, d = -3.0 if n == "mag_handb" else 3.0, q = q, loop = 1})
			b.noise("dark_magic@1.2+whirlwind*.4")
			await b.wait(1300)
			b.quake(q.c, 8, true)
			b.noise("stone_hit*.6")
			b.snare(q)
		"eagle":
			var s := small(b, q)
			if not b.fast:
				b.fx.append({kind = "eagle", c = Vector2i.ZERO, z = 9000.0, p0 = b.xy(q.c), p1 = b.xy(cell) if s and cell.x >= 0 else b.xy(q.c), small = s and cell.x >= 0, f = e.f, t = b.clk, ms = 2220.0 if s else 1020.0})
			b.noise("hawk@.7+wings")
			await b.wait(520)
			b.noise("claw_hit+wings")
			prop(b, "claws_gold", mid(b, q))
			if s and cell.x >= 0:
				lift(b, q, cell, 74.0, 1200.0)
		"gates":
			b.zones = b.zones.filter(func(z): return z.kind != "gate" or z.by != e)
			var two: Vector2i = pick.get("cell2", b.closest(e.c + Vector2i(-2 * e.f, 0), 4))
			for c in [[cell, two], [two, cell]]:
				zone(b, e, {kind = "gate", c = c[0], to = c[1], n = 3, r = 0})
			b.noise("dark_magic+bell_dark*.4")
		"gravity":
			await b.wait(400)
			var z := foes(b, e, t, 2)
			z.sort_custom(func(x, y): return b.dist(x.c, t) < b.dist(y.c, t))
			for w in z:
				var go_: Array = b.ring(w.c, 1).filter(func(c): return b.vacant(c) and b.dist(c, t) < b.dist(w.c, t))
				if go_.size() and not b.has(w, "solid"):
					go_.sort_custom(func(x, y): return b.dist(x, t) < b.dist(y, t))
					Grav.drag(b, b.pos_of(w), b.xy(go_[0]), 420.0)
					b.slide(w, go_[0], 420.0, e)
				elif not b.fast:
					w.fling = {k = "shiver", t = b.clk, ms = 500.0, v = Vector2.ZERO}
			l = foes(b, e, t, 2).map(func(w): return [w, R.x, {}, 900.0])
		"golem", "raise", "ghost", "raiseally":
			await b.wait({golem = 560.0, raise = 780.0, ghost = 700.0, raiseally = 620.0}[pw])
			summon(b, e, A, aim)
		"banner":
			b.zones = b.zones.filter(func(z): return z.kind != "banner" or z.by != e)
			zone(b, e, {kind = "banner", c = aim, r = R.area, n = R.n, look = "pal_znamya" if R.look == "flagbig" else "pal_styag", st = R.st})
			for w in mates(b, e, aim, int(R.area)):
				b.add_st(w, R.st, e)
		"winter":
			zone(b, e, {kind = "winter", c = t, r = 3, n = R.n, x = R.x, st = R.st})
		"snow":  # снежная буря великана-шамана: та же метель, но поменьше и урон в очках
			b.zones = b.zones.filter(func(z): return z.kind != "winter" or z.by != e)
			zone(b, e, {kind = "winter", c = t, r = int(A.area), n = R.n, x = 1.0, flat = R.flat, ice = R.has("ice"), cold = [], st = []})
			b.noise("ice_blizzard+blow_in*.6@.7")
			b.fx.append({kind = "sign", c = t, icon = "blizzard", t = b.clk, ms = 800})
			await b.wait(500)
		"encore":
			b.noise("drum+drum*.6@1.3")
			b.pop(q.c, "encore", D.GOLD)
			q.done = false
			q.started = false
			q.qi = 50
			b.float_(q, "ходит ещё раз", D.GOLD)
			if not b.fast:
				q.fling = {k = "hop", t = b.clk, ms = 340.0, v = Vector2.ZERO}
		"gust":
			b.noise("whirlwind*.8+blow_in")
		"cloud":
			zone(b, e, {kind = "cloud", c = t, r = 1, n = R.n, dmg = R.dmg})
		"tempest":
			zone(b, e, {kind = "cloud", c = e.c, r = 99, n = R.n, dmg = R.dmg})
		"tear":
			b.noise("miss_whoosh@.7")
		"moonweb":
			await b.wait(320)
			zone(b, e, {kind = "web", c = t, r = 1, n = R.n, st = R.st, hl = R.hl})
			for w in foes(b, e, t, 1):
				b.add_st(w, R.st, e)
			for w in mates(b, e, t, 1):
				b.heal(w, R.hl)
		"smoke":
			await b.wait(300)
			var z := zone(b, e, {kind = "smoke", c = t, r = R.area, n = R.n, bad = R.has("foul"), flat = R.get("flat", 0), big = R.has("big")})
			if z.bad:
				for w in foes(b, e, t, int(R.area)):
					b.add_st(w, [["down", 1, {blind = 0.5}]], e)
			if z.big:
				for w in mates(b, e, t, int(R.area)):
					b.add_st(w, [["hide", 1, {hide = 1}]], e)
		"wall":
			var old: Array = b.walls.filter(func(w): return w.c == cell)
			if old.size():
				b.walls.erase(old[0])
				prop(b, "shards_stone", b.xy(cell) - Vector2(0, 24))
				b.noise("stone_hit@.7")
			else:
				var a: Vector2i = cell - e.c
				var d := Vector2(b.flat(cell) - b.flat(e.c)).orthogonal().normalized()
				var side: Array = b.WAYS.map(func(w): return cell + w).filter(func(c): return b.vacant(c) and c != e.c)
				side.sort_custom(func(x, y): return absf((b.flat(x) - b.flat(cell)).dot(d)) > absf((b.flat(y) - b.flat(cell)).dot(d)))
				var got := [cell]
				for c in side:
					if got.size() < 3 and (got.size() < 2 or b.dist(c, got[1]) == 2):
						got.append(c)
				for c in got:
					wall(b, c, R.look, int(R.n))
				if a == Vector2i.ZERO:
					pass
		"fort":
			for c in b.ring(mate.c, 1):
				if c != mate.c and b.vacant(c):
					wall(b, c, "bonewall", int(R.n), e.ally)
		"flood":
			var wet := flood_cells(b, e)
			var Z := zone(b, e, {kind = "flood", c = e.c, l = wet, r = 0, n = int(R.n) - 1, dmg = R.dmg, st = R.st})
			lake(b, Z)
			douse(b, wet)
			b.quake(e.c, 12, true)
			b.noise("splash*1.4@.55+whirlwind*.5@.6+quake*.5")
		"wave":
			b.noise("splash*1.3@.6+quake*.6+whirlwind*.5@.6")
			if R.has("hl"):
				for z in row(b, e.c, t, int(R.len), R.has("wide")):
					var w := b.who(z[0])
					if w and w != e and not b.foe(w, e) and not w.ill and w.hp < w.mx:
						b.heal(w, R.hl)
						prop(b, "mag_stream", b.xy(w.c), {ms = 700.0, d = -20.0, loop = 1})
		"demon":
			prop(b, "mag_devil", b.xy(e.c) - Vector2(0, 12), {ms = 1150.0, d = -16.0, loop = 1})
			b.quake(e.c, 14, true)
			b.noise("explosion_big+roar_hydra*.7")
			hell(b, e, R)
			b.play(e, "skill")
			await b.wait(700)
		"blink" when R.has("mass"):
			await mass_jump(b, e, cell, float(R.mass))
		"blink":
			var pals: Array = mates(b, e, e.c, 1).filter(func(w): return w != e).slice(0, int(R.get("team", 0)))
			await b.wait(300)
			jump(b, e, cell)
			for w in pals:
				var c := b.closest(cell, 3)
				if c.x >= 0:
					jump(b, w, c)
			await b.wait(260)
		"mend":
			await b.wait(300)
			b.heal(mate, R.hl)
			if R.has("clean"):
				mate.st = mate.st.filter(func(s): return not (s.v.has("burn") or s.v.has("pct") or s.v.has("flat") or R.clean > 1 and not s.i in b.GOOD))
				b.float_(mate, "очищен", D.BLUE)
		"skin":
			await b.wait(420)
			mate.h.soak = maxi(mate.h.get("soak", 0), int(R.soak))
			b.add_st(mate, [["shield", 2, {soak = 1}]], e)
			b.float_(mate, "камень примет %d урона" % R.soak, Color("dfe4ec"))
		"oath":
			for w in b.men:
				w.st = w.st.filter(func(s): return not (s.v.has("share") and s.by == e))
			b.add_st(mate, [["shield", 0, {share = 0.3}]], e)
			b.float_(mate, "30% урона берёт паладин", D.GOLD)
		"rescue":
			var z: Array = b.ring(mate.c, 1).filter(func(c): return b.vacant(c) and not b.pools.has(c))
			z.sort_custom(func(x, y): return b.dist(x, e.c) < b.dist(y, e.c))
			if b.dist(e.c, mate.c) > 1 and z.size():
				b.slide(e, z[0], 220.0)
			b.add_st(mate, [["shield", 1, {cover = 1}]], e)
			b.float_(mate, "под защитой", D.BLUE)
		"stand":
			b.add_st(e, R.self, e)
			for w in foes(b, e, e.c, 1):
				b.add_st(w, [["taunt", 1, {taunt = 1}]], e)
		"vanish":
			b.add_st(e, R.self, e)
			e.out = 0
		"gift":
			for c in mate.cd.keys():
				mate.cd[c] -= 1
				if mate.cd[c] <= 0:
					mate.cd.erase(c)
			if not mate.done and mate != e:
				mate.qi = 50
			b.float_(mate, "ходит следующим", D.GOLD)
		"stepback":
			var z: Dictionary = e.h.past
			var to: Vector2i = z.c if b.vacant(z.c) or z.c == e.c else b.closest(z.c, 4)
			if b.rew and to.x >= 0:
				await b.rew.back(z.t, e, {e: b.xy(to)})
			else:
				await b.wait(400)
			jump(b, e, to)
			if z.hp > e.hp:
				b.heal(e, z.hp - e.hp)
		"rewind":
			await rewind(b, e)
		"timeslow", "prey", "stare", "hexmark":
			await b.wait(320)
			b.add_st(q, R.st.map(func(s): return [s[0], s[1], s[2].merged({far = 1})]) if R.has("far") else R.st if pw != "stare" or not boss(q) else [[R.st[0][0], 1, R.st[0][2]]], e)
			if pw == "stare":
				q.h.stony = b.clk + 1800
			if R.has("rob"):
				b.add_st(e, [["up", 2, {out = R.rob}]], e)
		"timestop":
			await b.wait(500)
			for w in foes(b, e, t, 1):
				b.add_st(w, [["slow", 1, {move = -2}]] if boss(w) else R.st, e)
		"duel":
			await b.wait(320)
			b.add_st(q, [["taunt", 2, {only = 1, taunt = 1, vs = R.st[0][2].get("vs", 0.3)}]], e)
		"chains":
			var z := foes(b, e, e.c, int(A.r)).filter(func(w): return w != q)
			z.sort_custom(func(x, y): return b.dist(x.c, t) < b.dist(y.c, t))
			z.push_front(q)
			for i in mini(z.size(), int(R.n)):
				play(b, A.rk, e, b.xy(z[i].c) - b.xy(e.c), b.clk + i * 130, {only = [0, 1, 2]} if i else {})
			await b.wait(300)
			for w in z.slice(0, int(R.n)):
				b.add_st(w, R.st.map(func(s): return [s[0], s[1], s[2].merged({link = 0.25} if R.n > 1 else {})]), e)
		"howl":
			await b.wait(560)
			for w in foes(b, e, e.c, int(R.area)):
				if boss(w) or b.brave(w):
					continue
				var c: Array = b.ring(w.c, maxi(1, b.moves(w))).filter(func(c): return b.vacant(c) and not b.pools.has(c))
				c.sort_custom(func(x, y): return b.dist(x, e.c) > b.dist(y, e.c))
				b.add_st(w, R.st, e)
				if c.size() and b.dist(c[0], e.c) > b.dist(w.c, e.c):
					b.slide(w, c[0], 520.0, e)
		"charge":
			if an == "rush":
				b.noise("step_heavy+step_heavy@1.2+flap*.4")
				var a0 := b.xy(e.c)
				for i in 7:  # пыль из-под копыт остаётся там, где он проскакал
					b.fx.append({kind = "prop", n = "wave_dust" if i == 0 else "puff", p = a0.lerp(b.xy(goal), i / 6.0) + Vector2(-10 * e.f, 4), c = Vector2i.ZERO, z = a0.lerp(b.xy(goal), i / 6.0).y - b.xy(Vector2i.ZERO).y - 6, d = -6.0, t = T + i / 6.0 * e.h.rush.y, ms = 420.0, k = 0.8})
				if goal != e.c:
					b.slide(e, goal, e.h.rush.y)
			else:
				b.quake(t, 9, true)
	# удары
	l.sort_custom(func(x, y): return x[3] < y[3])
	if pw == "flip":  # сначала поднятый, потом те, на кого он упал
		var late: Array = l.filter(func(z): return z[2].has("late"))
		l = []
		strike(b, e, A, [q, 1.0, {flat = R.flat}, 0.0], t)
		b.quake(t, 6, true)
		if drop_.x >= 0 and not q.dead and b.vacant(drop_):
			lift(b, q, drop_, 76.0, 760.0)
			await b.wait(740)
			b.quake(drop_, 14, true)
			b.noise("blunt_hit@.7+step_heavy")
			prop(b, "wave_dust", b.xy(drop_), {d = -6.0})
			if not q.dead:
				b.snare(q)
		for z in late:
			strike(b, e, A, z, t)
	for z in l:
		await b.until(T + z[3])
		if e.dead:
			break
		strike(b, e, A, z, t)
	if pw == "firebird" and R.has("ret") and not e.dead:  # возвращается тем же путём
		var far: float = row(b, e.c, t, int(R.len))[-1][1]
		var way: Array = row(b, e.c, t, int(R.len))
		way.reverse()
		for w in way:  # назад летит в два с половиной раза быстрее и задевает сначала дальних
			var z := b.who(w[0])
			if z and z != e:
				await b.until(T + far / 0.42 + 20 + (far - w[1]) / 1.05)
				if b.foe(z, e):
					strike(b, e, A, [z, R.x, {}, 0.0], t)
				else:
					b.heal(z, R.hl)
	if pw == "tear" and R.has("stay"):
		var c := b.closest(t, 1)
		if c.x >= 0:
			wall(b, c, "boulder", int(R.stay))
	if pw == "mountain" and not q.dead:
		b.add_st(q, [["stun", 1, {stun = 1}]], e)
	if pw == "tempest":
		Storm.pourdown(b)
	if pw == "soulburst":
		e.atk_up = maxf(0, e.atk_up - 0.05 * e.souls)
		e.souls = 0
		b.drop(e, "soul")
	if pw == "shed":
		e.h.bones = 0
	if pw == "charge" and an != "rush" and R.n > 1 and not e.dead:  # пробежал насквозь
		if past != e.c and b.vacant(past):
			b.slide(e, past, 260.0)
	await b.until(maxf(end - 120, b.clk + 260))
	if not e.dead:
		b.play(e, "idle")
	b.look = {}
	b.settle()

static func crit_way(b: Battle, e: Battle.F, t: Vector2i) -> String:
	var w := b.pick_way(e, b.xy(t), ["side", "up", "down"])
	return "crit_" + w if w != "side" and e.u.sp.an.has("crit_" + w) else "crit" if e.u.sp.an.has("crit") else "attack_side"

const SPARK := {flip = "pal_hit_steel", gust = "shards_ice", tear = "shards_stone", stones = "shards_stone", mountain = "shards_stone", icebolt = "shards_ice", winter = "shards_ice", deal = "mag_bhit", sunray = "pal_hit_dawn", pillar = "pal_hit_gold", flash = "pal_hit_gold", blow = "pal_hit_red", sweep = "pal_hit_red", charge = "pal_hit_steel", arrowline = "arc_hit_steel", volley = "arc_hit_gold", arrowrain = "arc_hit_steel", firebird = "arc_hit_fire", starfall = "arc_starhit", shed = "ske_hit_bone", skulls = "ske_hit_bone", pinshadow = "arc_hit_viol"}
static func strike(b: Battle, e: Battle.F, A: Dictionary, z: Array, t: Vector2i) -> void:
	var R: Dictionary = A.R
	var q: Battle.F = z[0]
	if q.dead or not q in b.men:
		return
	var was := q.c
	var wet: bool = b.sum(q, "wet") > 0
	if R.has("freeze") and R.has("burst"):
		q.h.brittle = e
	var n: int = maxi(0, b.hit_on(e, q, {x = z[1], area = 1}.merged(z[2])))
	var n_: String = "pal_hit_steel" if R.get("look", "") == "steel" else {fire = "arc_hit_fire", ice = "arc_hit_ice", moon = "arc_hit_moon", boom = "arc_hit_fire"}.get(R.get("look", ""), SPARK.get(R.pw, "pal_hit_red"))
	if R.pw in ["strike", "cloud", "tempest"]:
		Storm.hit(b, R, q, b.xy(was))
	elif b.fxd.has(n_):
		prop(b, n_, b.xy(was) - Vector2(0, 26), {k = 0.8})
	if not R.pw in ["strike", "cloud", "tempest"]:
		b.noise("ice_hit*.5" if R.has("freeze") or R.pw == "icebolt" else "flesh_hit*.4", 0.7)
	if R.has("leechup"):
		b.heal(e, n * R.leechup)
	if R.pw == "whirl" and R.has("hl"):
		b.heal(e, R.hl)
	if R.has("ret") and R.pw == "deal" and q.dead:
		b.heal(e, R.ret)
	if q.dead:
		return
	if R.has("reaper") and q.hp < q.mx * R.reaper and not boss(q):
		b.hurt(q, q.hp, e, "казнь")
		return
	if R.has("freeze"):
		q.h.icy = b.clk + 1500
	var v := (b.xy(was) - b.xy(e.c)).normalized()
	if not R.pw in ["strike", "cloud", "tempest"]:
		q.fling = {k = "hop" if R.pw in ["spikes", "earthquake"] else "nudge", t = b.clk, ms = 340.0, v = -v}
	if R.pw == "icebolt":
		b.add_st(q, [["frost", 1, {stun = 1}]] if wet else R.st, e)
	elif R.pw == "earthquake":
		b.add_st(q, [["slow", 1, {move = -2}]] + ([["stun", 1, {stun = 1}]] if b.dist(q.c, e.c) < 3 else []), e)
	elif R.pw == "winter":
		b.add_st(q, [["frost", 1, {stun = 1}]] if wet else R.st, e)
	elif R.has("st") and not z[2].has("late") and not (R.pw == "flip" and toss_to(b, e, e.c, q, R).x < 0):
		b.add_st(q, R.st, e)
	if R.has("trip") and q.u.agi < int(R.trip):  # неповоротливых сбивает с ног
		b.add_st(q, [["stun", 1, {stun = 1}]], e)
	if R.has("aside") and not b.has(q, "solid") and not q.u.branch in D.GIANTS and q.u.move:  # отлетает в сторону с дороги
		var side: Array = b.ring(q.c, 1).filter(func(c): return b.vacant(c) and absf((b.xy(c) - b.xy(q.c)).normalized().dot(v)) < 0.75)
		if side.size():
			b.slide(q, side.pick_random(), 260.0, e)
			q.fling = {k = "hop", t = b.clk, ms = 340.0, v = v}
	if R.has("spreadfire"):
		for w in foes(b, e, q.c, 1):
			if w != q:
				b.add_st(w, R.st, e)
				break
	if R.has("first") and q.c == t:
		b.add_st(q, R.first, e)
	for i in int(R.get("push", 0)):
		if q.dead or not b.shove(q, e.c, e):
			break

static func lift(b: Battle, q: Battle.F, c: Vector2i, h: float, ms: float) -> void:
	q.h.air = [b.clk, ms, h]
	q.from = b.pos_of(q)
	q.c = c
	q.at = b.xy(c)
	q.mt = b.clk + ms * 0.3
	q.mms = ms * 0.45
# ================================================================ вода и демоны
const LASH := {hero_mag_prilivy = 0.85, hero_mag_okean = 1.1}  # у кого водяной хлыст и какой он величины
const LASH2 := ["hero_mag_okean"]  # хлыст второй атакой, первая — капля
const HELL := {hero_mag_sosud_demona = "hero_mag_voploshchenie", hero_mag_voploshchenie = "hero_mag_istinnyy"}  # кем становятся

## вода ли тут: река, болото или разлив (лава не в счёт)
static func watery(b: Battle, c: Vector2i) -> bool:
	return b.pools.has(c) and b.pit() != "lava" or flooded(b, c)
## age: сколько мс вода уже должна простоять, чтобы дойти до ног
static func flooded(b: Battle, c: Vector2i, age := 0.0) -> bool:
	return b.zones.any(func(z): return z.kind == "flood" and c in z.l and b.clk - z.get("t", -9999.0) >= age)
## сила прилива: что даёт вода на поле. Рядом с водой больше
static func sea(b: Battle, e: Battle.F) -> Dictionary:
	var R: Variant = b.has(e, "sea")
	if not R is Dictionary or not (b.pools.size() and b.pit() != "lava" or b.zones.any(func(z): return z.kind == "flood")):
		return {}
	var by: bool = b.ring(e.c, 2).any(func(c): return watery(b, c))
	return {out = R.near if by else R.out, df = R.ndf if by else R.df, inn = R.get("inn", 0.0), regen = R.get("regen", 0.0), fast = R.get("fast", 0)}

## какие клетки зальёт: на 2 от воды и ближе к врагам, чем к своим. Воды рядом с врагами нет — родник вокруг ближнего
static func flood_cells(b: Battle, e: Battle.F) -> Array:
	var en := foes(b, e, e.c, 99)
	var fr := mates(b, e, e.c, 99)
	var close := func(l: Array, c: Vector2i) -> int: return l.reduce(func(m, q): return mini(m, b.dist(q.c, c)), 99)
	var deck: Rect2 = b.ground_plan.get("deck", Rect2())
	var l: Array = []
	if b.pools.size() and b.pit() != "lava":
		for y in Battle.ROWS:
			for x in Battle.COLS * 2:
				var c := Vector2i(x, y)
				if not Battle.inside(c) or b.pools.has(c) or b.stones.has(c) or deck.has_area() and b.xy(c).y > deck.position.y + 20 and b.xy(c).y < deck.end.y - 20:
					continue
				if b.ring(c, 2).any(func(q): return b.pools.has(q)) and close.call(en, c) < close.call(fr, c):
					l.append(c)
		if en.any(func(q): return q.c in l):
			return l
	en.sort_custom(func(x, y): return b.dist(x.c, e.c) < b.dist(y.c, e.c))
	var o: Vector2i = en[0].c if en.size() else e.c + Vector2i(4 * e.f, 0)
	return b.ring(o, 1).filter(func(c): return c != e.c and not b.stones.has(c) and not b.pools.has(c))

## вода заливает огонь на клетках: вместо пламени пар
static func douse(b: Battle, l: Array) -> void:
	for f in b.fires.duplicate():
		if f.c in l:
			b.fires.erase(f)
			b.spark("smoke", f.c, Vector2(0, -6))
			b.noise("splash@.7")
## слой воды под бойцами: карта путей воды считается один раз, дальше только поднимается уровень
static func lake(b: Battle, z: Dictionary) -> void:
	var fld: Node = b.get_parent().get("fld") if b.is_inside_tree() else null
	if b.fast or fld == null:
		return
	var S := 9.0
	var r := Rect2(b.flat(z.l[0]), Vector2.ZERO)
	for c in z.l:
		r = r.expand(b.flat(c))
	r = r.grow(74)
	var w := int(r.size.x / S) + 1
	var h := int(r.size.y / S) + 1
	var spring: bool = not z.l.any(func(c): return b.ring(c, 2).any(func(q): return watery(b, q) and not q in z.l))
	var mid_: Vector2 = z.l.reduce(func(a, c): return a + b.flat(c), Vector2.ZERO) / z.l.size()
	var N := PackedFloat32Array()
	var K := PackedFloat32Array()
	var G := PackedByteArray()
	N.resize(w * h)
	K.resize(w * h)
	G.resize(w * h)
	var kind := {}
	for y in h:
		for x in w:
			var p := r.position + Vector2(x + 0.5, y + 0.5) * S
			var i := y * w + x
			var c := hex(p)
			if not kind.has(c):
				var pool: bool = b.pools.has(c) and not spring
				kind[c] = [0 if pool else 1 if c in z.l else 2, c in z.l or b.ring(c, 1).any(func(q): return q in z.l)]
			var k: Array = kind[c]
			G[i] = 255 if k[1] else 0
			K[i] = [1.0, 1.0, 2.6][k[0]]
			N[i] = mid_.distance_to(p) if spring else 0.0 if k[0] == 0 else 900.0
	if not spring:
		for n in 2:
			for y in range(1, h):
				for x in range(1, w - 1):
					var i := y * w + x
					var s := K[i] * S
					N[i] = minf(N[i], minf(minf(N[i - 1], N[i - w]) + s, minf(N[i - w - 1], N[i - w + 1]) + s * 1.41))
			for y in range(h - 2, -1, -1):
				for x in range(w - 2, 0, -1):
					var i := y * w + x
					var s := K[i] * S
					N[i] = minf(N[i], minf(minf(N[i + 1], N[i + w]) + s, minf(N[i + w - 1], N[i + w + 1]) + s * 1.41))
	var buf := PackedByteArray()
	buf.resize(w * h * 2)
	for i in w * h:
		buf[i * 2] = clampi(int(N[i] / 1.2), 0, 255)
		buf[i * 2 + 1] = G[i]
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/flood.gdshader")
	m.set_shader_parameter("noise", load("res://art/noise.png"))
	m.set_shader_parameter("high", ImageTexture.create_from_image(Image.create_from_data(w, h, false, Image.FORMAT_RG8, buf)))
	m.set_shader_parameter("at", r.position)
	m.set_shader_parameter("span", Vector2(w, h) * S)
	m.set_shader_parameter("bed", fld.bake.get_texture())
	for k in ["org", "size", "shift", "mask", "river", "frost", "murk"]:
		var v: Variant = fld.pm.get_shader_parameter(k)
		if v != null:
			m.set_shader_parameter(k, v)
	var n := Node2D.new()
	n.material = m
	n.draw.connect(func(): n.draw_rect(Rect2(r.position, Vector2(w, h) * S), Color.WHITE))
	fld.add_child(n)
	fld.move_child(n, fld.heave.get_index() + 1)
	b.tree_exited.connect(n.queue_free)
	z.node = n
	z.top = 96.0 if spring else 112.0
static func hex(p: Vector2) -> Vector2i:
	var best := Vector2i.ZERO
	var m := 1e9
	var r := roundi((p.y - 40) / 54.0)
	for j in range(r - 1, r + 2):
		var i := roundi((p.x - 31) / 31.0)
		if (i + j) & 1:
			i += 1 if (p.x - 31) / 31.0 > i else -1
		var d := p.distance_squared_to(Vector2(i * 31 + 31, j * 54 + 40))
		if d < m:
			m = d
			best = Vector2i(i, j)
	return best
static func tide(b: Battle, z: Dictionary) -> void:  # вода прибывает
	var n: Node2D = z.get("node")
	if n == null or not is_instance_valid(n):
		return
	var u := clampf((b.clk - z.t) / 1150.0, 0, 1)
	n.material.set_shader_parameter("lv", z.top * (1.0 - pow(1.0 - u, 2.2)))
	n.material.set_shader_parameter("run", 1.0 - u * u if u < 1 else 0.0)
	n.material.set_shader_parameter("clock", fmod(Time.get_ticks_msec() / 1000.0, 3600.0))
static func ebb(z: Dictionary) -> void:  # и уходит
	var n: Node2D = z.get("node")
	if n == null or not is_instance_valid(n) or not n.is_inside_tree():
		return
	n.create_tween().tween_method(func(v): n.material.set_shader_parameter("lv", v), float(z.top), -14.0, 1.1).finished.connect(n.queue_free)

## Гадюка спускает змею на землю: та ползёт к врагу, поднимается, кусает и уходит в траву. ms — когда укус
static func snake(b: Battle, f: int, p0: Vector2, p1: Vector2, ms: float) -> void:
	if b.fast:
		return
	b.fx_load()
	var g: int = signi(int(p1.x - p0.x)) if absf(p1.x - p0.x) > 14 else f
	b.fx.append({kind = "snake", f = g, p0 = p0, p1 = p1, go = ms - 140.0, c = Vector2i.ZERO, z = maxf(p0.y, p1.y) + 8 - b.xy(Vector2i.ZERO).y, t = b.clk, ms = ms + 620.0})

## водяной хлыст встаёт из воды на поле, а где её рядом нет — из озерца. Сам рисунок в whip.gd. H — через сколько мс удар
static func lash(b: Battle, e: Battle.F, t: Vector2i, H: float) -> void:
	if b.fast:
		return
	var g := b.xy(t)
	var o := b.xy(e.c)
	var S := Vector2.INF
	var best := 120.0
	var deck: Rect2 = b.ground_plan.get("deck", Rect2())
	for c in b.ring(t, 5):
		var p := b.xy(c)
		if c == t or not watery(b, c) or deck.has_area() and deck.grow(14).has_point(p):  # под настилом моста воды не видно
			continue
		var dx := absf(p.x - g.x)
		var k := absf(p.distance_to(g) - 125) + maxf(0, 56 - dx) * 1.4 + maxf(0, p.y - g.y - 30) * 0.5 + (60.0 if b.who(c) else 0.0) + (18.0 if (g.x - p.x) * e.f < 0 else 0.0)
		if k < best:
			best = k
			S = p
	var K: float = LASH[e.id]
	var pond := S == Vector2.INF
	if pond:
		var far := o.distance_to(g) > 150
		S = g + Vector2((-88 if far else 88) * e.f, 10 if far else -12)
		S.x = clampf(S.x, 20, Battle.COLS * 62.0 - 20)
		if absf(S.x - g.x) < 50:
			S.x = g.x + 88.0 * (1 if g.x < 200 else -1)
	Whip.strike(b, S, g, K, e.f, H, pond)
	b._later(60, "splash*.8@.8+glide*.5")
	b._later(H - 60, "splash*%s+whirlwind*.4" % ("1.2@.7" if K > 1 else "@1.0"))
	await b.until(b.clk + H)
	for q in [[0, -20], [0, -4]] + ([[-20, -6], [20, -6]] if K > 1 else []):
		prop(b, "mag_spray", g + Vector2(q[0], q[1]), {d = 16.0})
	if K > 1:
		b.quake(t, 8, true)

## волна живой воды: у Хозяина океана встаёт за спиной и идёт через всё поле, у прочих магов воды — от ног на 4 клетки
const BACK := {true: 40.0, false: -16.0}
static func tide_len(b: Battle, e: Battle.F, t: Vector2i, R: Dictionary) -> float:
	var far_ := 60.0
	for z in row(b, e.c, t, int(R.len), R.has("wide")):
		far_ = maxf(far_, z[1])
	return minf(700.0, far_ + 14) + BACK[R.has("wide")] + (16.0 if R.has("wide") else 0.0)
static func billow(b: Battle, e: Battle.F, t: Vector2i, R: Dictionary, T: float) -> void:
	if b.fast:
		return
	var o := b.xy(e.c)
	var n := (b.xy(t) - o).normalized()
	var big: bool = R.has("wide")
	var up: float = T - b.clk
	Sea.wave(b, o - n * BACK[big], n, tide_len(b, e, t, R), {hold = up / 1000.0, go = 1.5} if big else {hold = 0.3, go = 0.7, wide = 30.0, tall = 29.0, late = up - 300.0})
	b.noise("quake*.4+splash@.7+blow_in*.7" if big else "splash+blow_in*.6")

## в облике демона: другой рисунок, ближний бой, и собой не владеет
static func hell(b: Battle, e: Battle.F, R: Dictionary) -> void:
	var id: String = HELL.get(e.id, "")
	if id == "" or not D.units.has(id):
		return
	e.h.form = {u = e.u, id = e.id}
	var u: Dictionary = e.u.duplicate()
	u.sp = D.units[id].sp
	u.range = 1
	u.move = int(R.form.mv)
	e.u = u
	e.id = id
	b.add_st(e, [["horns", int(R.n), {out = R.form.out, def = R.form.df, inn = R.form.inn, wild = 1}]], e)
	e.h.killheal = int(R.get("killheal", 0))
	e.born = b.clk
	e.mv = 0
static func unhell(b: Battle, e: Battle.F) -> void:
	if not e.h.has("form") or b.sum(e, "wild"):
		return
	e.u = e.h.form.u
	e.id = e.h.form.id
	e.h.erase("form")
	e.h.erase("killheal")
	prop(b, "puff", b.xy(e.c))
	b.play(e, "idle")
## демон сам идёт к ближайшему, свой он или чужой
static func rage(b: Battle, e: Battle.F) -> Battle.F:
	var l := b.men.filter(func(q): return q != e and not q.dead and not q.gone and not q.ill and not (b.foe(q, e) and b.hidden(q, e)))
	var n: int = l.reduce(func(m, q): return mini(m, b.dist(q.c, e.c)), 99)
	l = l.filter(func(q): return b.dist(q.c, e.c) == n)  # одинаково близких выбирает случай
	return l.pick_random() if l.size() else null

## массовый скачок: герой и свои вокруг него встают на новом месте тем же строем, врагов оттуда расталкивает
static func landing(b: Battle, e: Battle.F, to: Vector2i) -> Dictionary:
	var team: Array = mates(b, e, e.c, 1).filter(func(w): return w != e and not w.dead and not w.gone)
	var used: Array = [to]
	var ok := func(c: Vector2i) -> bool:
		if not Battle.inside(c) or b.iced(c) or b.pools.has(c) or c in used:
			return false
		var w: Battle.F = b.who(c)
		return w == null or w in team or w == e or b.foe(w, e)
	var go := {}
	for w in team:
		var c: Vector2i = to + w.c - e.c
		if not ok.call(c):
			var l: Array = b.ring(to, 3).filter(ok)
			l.sort_custom(func(x, y): return Battle.dist(x, to) < Battle.dist(y, to))
			c = l[0] if l.size() else w.c
		used.append(c)
		go[w] = c
	return {go = go, used = used}
static func mass_jump(b: Battle, e: Battle.F, to: Vector2i, x: float) -> void:
	var L := landing(b, e, to)
	for c in L.used:
		prop(b, "puff", b.xy(c))
	await b.wait(300)
	for q in b.men.filter(func(w): return b.foe(w, e) and not w.dead and not w.gone and w.c in L.used):
		var l: Array = b.ring(q.c, 3).filter(func(c): return b.vacant(c) and not b.pools.has(c) and not c in L.used)
		l.sort_custom(func(a, z): return Battle.dist(a, q.c) * 10 - Battle.dist(a, to) < Battle.dist(z, q.c) * 10 - Battle.dist(z, to))  # от середины прочь
		if l.size():
			b.slide(q, l[0], 220.0)
		b.hit_on(e, q, {x = x, area = 1})
	jump(b, e, to)
	for w in L.go:
		jump(b, w, L.go[w])
	await b.wait(260)
static func jump(b: Battle, e: Battle.F, c: Vector2i) -> void:
	if c.x < 0:
		return
	prop(b, "puff", b.xy(e.c))
	e.c = c
	e.at = b.xy(c)
	e.mt = -1
	e.born = b.clk
	prop(b, "puff", b.xy(c))
	b.settle()
static func wall(b: Battle, c: Vector2i, look: String, n: int, side: Variant = null) -> void:
	b.walls.append({c = c, n = n + 1, id = "", t = b.clk, key = "", look = look, side = side})
static func zone(b: Battle, e: Battle.F, z: Dictionary) -> Dictionary:
	z.merge({by = e, ally = e.ally, t = b.clk})
	z.n = int(z.n) + 1
	b.zones.append(z)
	return z

static func summon(b: Battle, e: Battle.F, A: Dictionary, c: Vector2i) -> void:
	var R: Dictionary = A.R
	if R.pw == "raiseally":
		b.revive(dead(b, e, A)[-1], R.part)
		return
	if R.pw == "golem":
		if R.has("merge"):
			for q in pets(b, e).slice(0, 2):
				b.men.erase(q)
				b.pop(q.c, "skull", D.GREEN)
		if R.has("taunt"):
			for q in b.men.filter(func(q): return q.by == e and q.id == R.unit):
				b.men.erase(q)
		var q := b.spawn(R.unit if D.units.has(R.unit) else "ledyanoy_drakon", c, e.ally, int(R.life), e)
		if q:
			q.mx = roundi(e.mx * R.hp)
			q.hp = q.mx
			q.atk_up = b.attack(e) * R.atk / q.u.atk - 1.0
			q.name = A.n
			if R.unit == "sum_drakon":  # спрыгнул со спины: проявляться из воздуха ему незачем
				q.born = -1000.0
			if R.has("taunt"):
				q.h.taunt = 1
				for w in foes(b, e, q.c, 1):
					b.add_st(w, [["taunt", 1, {taunt = 1}]], q)
		return
	var t: Battle.F = dead(b, e, A)[-1]
	b.fallen.erase(t)
	if R.pw == "raise":
		var l := pets(b, e)
		if R.has("most") and l.size() >= R.most:
			b.men.erase(l[0])
			b.pop(l[0].c, "skull", D.GREEN)
		b.spawn("skelet", c, e.ally, int(R.life), e)
	else:
		var q := b.spawn(t.id, c, e.ally, int(R.life), e)
		if q:
			q.tint = Color(0.7, 1.0, 0.85, 0.8)
			q.h.raised = 1
			q.done = false
			q.atk_up = 0.0 if R.has("any") else -0.5

## каким был бой: запоминается перед началом боя и в начале каждого хода того, кто умеет его откатить
static func mark(b: Battle, e: Battle.F = null) -> void:
	for q in [e] if e else b.men:
		if Rewind.wish(b, q, ["rewind"]):
			var Z := {}
			for m in b.men:
				Z[m] = {c = m.c, hp = m.hp, st = m.st.map(func(s): return s.merged({v = s.v.duplicate(true)}, true))}
			b.snaps.get_or_add(q, []).append({t = b.clk, z = Z, hay = b.hay.duplicate()})
			if b.snaps[q].size() > 3:  # два хода назад и начало этого
				b.snaps[q].pop_front()
	if not b.fast:
		Rewind.need(b)
		if e == null:
			warm(b)
		if e == null and b.men.any(func(q): return q.id == "hero_mag_okean" or b.acts(q).any(func(A): return A.R.get("pw", "") == "wave")):
			Sea.warm(b)
		if e and b.rew and e in b.rew.who:  # старше двух его ходов помнить незачем
			b.rew.trim(b.snaps[e][0].t if b.snaps.has(e) else e.h.get("past", e.h.now).t)
## изменилось ли что-нибудь с того мига, куда вернёт откат
static func stale(b: Battle, e: Battle.F) -> bool:
	var l: Array = b.snaps.get(e, [])
	return l.size() > 0 and b.men.any(func(q): return l[0].z.has(q) and (l[0].z[q].c != q.c or l[0].z[q].hp != q.hp))
## Откат времени: все живые идут назад туда, где были два хода назад, с прежними ОЗ и состояниями. Погибшие остаются погибшими
static func rewind(b: Battle, e: Battle.F) -> void:
	var S: Dictionary = b.snaps[e][0]
	b.hay = S.get("hay", b.hay).duplicate()  # охапки возвращаются в стог
	var Z: Dictionary = S.z
	var l: Array = b.men.filter(func(q): return Z.has(q))
	var was := {}
	for q in l:
		was[q] = q.c
		q.c = Vector2i(-99, -99)
	var to := {}
	for q in l:
		var c: Vector2i = Z[q].c
		if b.who(c) != null or b.iced(c):
			c = b.closest(c, 9)
		if c.x < 0:
			c = was[q]
		q.c = c
		to[q] = b.xy(c)
	if b.rew:
		await b.rew.back(S.t, null, to)
	for q in l:
		if q.dead:
			continue
		var z: Dictionary = Z[q]
		q.at = to[q]
		q.mt = -1
		q.hp = clampi(z.hp, 1, q.mx)
		q.st = z.st.map(func(s): return s.merged({v = s.v.duplicate(true)}, true))
		q.windup = {}
		q.leap = {}
		q.tow = null
	b.settle()
	for q in b.men:
		if not b.foe(q, e):
			b.add_st(q, [["up", 2, {out = 0.2}]], e)
	await b.wait(500)

# ================================================================ что меняют правила героев в расчёте боя
static func out(b: Battle, a: Battle.F, t: Battle.F, o: Dictionary) -> float:
	var x := 1.0
	if o.get("strike", 0) and a.amb and not b.sum(a, "hide") and a.id.begins_with("hero_luchnik"):  # выстрел из невидимости
		x *= 1.3
	x *= 1.0 + (b.has(a, "sea").near if o.has("flood") and b.has(a, "sea") is Dictionary else sea(b, a).get("out", 0.0))  # разлив сам и есть вода
	if o.get("strike", 0) and b.has(a, "steady") and not a.ran:
		x *= 1.0 + b.has(a, "steady")
	if Storm.raining(b) and b.arr(a, "gale").size():  # маг грозы в дождь сильнее
		x *= 1.0 + b.arr(a, "gale")[0]
	x *= 1.0 + a.h.get("pay", 0.0)
	var D_ := b.arr(a, "doomed")
	if D_.size() and t.hp < t.mx * D_[0]:
		x *= D_[1]
	for s in t.st:
		if s.v.has("vs") and s.by == a:
			x *= 1.0 + s.v.vs
	if b.has(a, "coldup") and t.st.any(func(s): return s.v.get("move", 0) < 0):
		x *= 1.0 + b.has(a, "coldup")
	var mag := 0.0
	var bone := 0.0
	var pack := 0.0
	for q in b.men:
		if not b.foe(q, a):
			mag = maxf(mag, b.has(q, "magup"))
			pack = maxf(pack, b.has(q, "packup"))
			if q != a:
				bone = maxf(bone, b.has(q, "boneup"))
	if a.u.kind == "magic":
		x *= 1.0 + mag
	if a.u.branch == "skeleton" or a.id.begins_with("hero_skelet"):
		x *= 1.0 + bone
	if pack and (a.h.has("pet") or b.has(a, "packup")) and t.h.get("bit", [-1, 0])[0] == b.round_ and t.h.bit[1] != a.uid:
		x *= 1.0 + pack
	return x

## урон n по t: щиты, клятвы и последний рубеж. Что осталось, то и снимается
static func soak(b: Battle, t: Battle.F, n: int, src: Battle.F, why: String) -> int:
	if why in ["клятва", "оковы", "сделка"]:
		return mini(n, t.hp - 1) if why == "сделка" else n
	if t.h.get("safe", -1) == b.round_:
		b.float_(t, "неуязвим", D.GOLD)
		return 0
	var S: Dictionary = {}
	var link := false
	for s in t.st:
		if (s.v.has("share") and b.dist(s.by.c, t.c) == 1 or s.v.has("cover")) and s.by and s.by != t and not s.by.dead:
			S = s
		link = link or s.v.has("link")
	if S.size():
		var m := roundi(n * (1.0 if S.v.has("cover") else S.v.share))
		b.hurt(S.by, m, src, "клятва")
		n -= m
	else:
		for B in b.men.duplicate():
			var r := b.arr(B, "bond")
			if r.size() and not b.foe(B, t) and b.dist(B.c, t.c) <= r[0]:
				var l := mates(b, B, B.c, int(r[0]))
				if l.size() > 1:
					n = maxi(1, roundi(n * (1.0 - r[1]) / l.size()))
					for q in l:
						if q != t:
							b.hurt(q, n, src, "клятва")
				break
	if link and src:
		for q in b.men.duplicate():
			if q != t and not b.foe(q, t) and q.st.any(func(s): return s.v.has("link")):
				b.hurt(q, maxf(1, n * 0.25), src, "оковы")
	var s: int = t.h.get("soak", 0)
	if s > 0:
		var m := mini(s, n)
		t.h.soak = s - m
		n -= m
		b.float_(t, "щит −%d" % m, Color("dfe4ec"))
		if t.h.soak <= 0:
			t.st = t.st.filter(func(z): return not z.v.has("soak"))
	if n > 0:
		for q in b.men:
			var p := b.arr(q, "payback")
			if p.size() and q != t and not b.foe(q, t) and b.dist(q.c, t.c) == 1 and q.h.get("pay", 0.0) < p[1] - 0.001:
				q.h.pay = q.h.get("pay", 0.0) + p[0]
				b.float_(q, "+%d%% к удару" % roundi(q.h.pay * 100), D.GOLD)
	if n >= t.hp and b.has(t, "last") and not t.used.has("last"):
		t.used.last = 1
		t.h.safe = b.round_
		n = t.hp - 1
		play(b, "Последний рубеж", t, Vector2.ZERO, b.clk - 400)
	if src:
		t.h.bit = [b.round_, src.uid]
	return n

## после удара a по t на n урона
static func after(b: Battle, a: Battle.F, t: Battle.F, n: int, o: Dictionary) -> void:
	a.h.erase("pay")
	if n and o.get("strike", 0) and not o.get("area", 0):
		Storm.forks(b, a, t)
	if n and o.get("strike", 0) and b.arr(a, "bladeheal").size():
		var r := b.arr(a, "bladeheal")
		var l := mates(b, a, a.c, int(r[0])).filter(func(q): return q.hp < q.mx)
		l.sort_custom(func(x, y): return float(x.hp) / x.mx < float(y.hp) / y.mx)
		if l.size():
			b.heal(l[0], n * r[1])
			fly(b, a, "pal_lifemote", mid(b, t), mid(b, l[0]), 320.0, {h = 20})
	if n and b.dist(a.c, t.c) == 1 and b.sum(t, "thorns") and not a.dead:
		b.hurt(a, maxf(1, n * b.sum(t, "thorns")), t, "щитом")
	if not t.dead:
		var st := t.st.filter(func(s): return s.i == "stone" and s.v.has("inn"))
		for s in st:  # окаменевшему больно только от первого удара
			if not s.v.has("keep"):
				s.v.erase("inn")

static func heal(b: Battle, e: Battle.F, n: float) -> float:
	for s in e.st:
		if s.v.get("ini", 0) == -2 and s.by and b.has(s.by, "coldup"):
			n *= 0.5
			break
	var ov: float = b.has(e, "overheal")
	if ov and e.hp + n > e.mx:
		var m := mini(int(ov), e.h.get("soak", 0) + roundi(e.hp + n - e.mx))
		if m > e.h.get("soak", 0):
			e.h.soak = m
			b.add_st(e, [["shield", 0, {soak = 1}]], e)
			b.float_(e, "щит %d" % m, Color("ff7c78"))
	return n

static func died(b: Battle, t: Battle.F, src: Battle.F) -> void:
	if src and src != t and not src.dead and src.h.get("killheal", 0):
		b.heal(src, src.h.killheal)
	for e in b.men.duplicate():
		var m := b.arr(e, "bonemail")
		if m.size() and b.dist(e.c, t.c) <= m[0] and e.h.get("bones", 0) < m[2]:
			e.h.bones = e.h.get("bones", 0) + int(m[1])
			b.float_(e, "+%d брони" % m[1], Color("dfe4ec"))
			fly(b, e, "ske_bone1", mid(b, t), mid(b, e), 420.0, {h = 40, spin = 1})
		if b.has(e, "flat_heal") and b.arr(e, "reap").size() and b.dist(e.c, t.c) <= b.arr(e, "reap")[0]:
			b.heal(e, b.has(e, "flat_heal"))
		var a := b.arr(e, "avenge")
		if a.size() and src and not src.dead and not b.foe(e, t) and b.foe(e, src) and b.dist(e.c, src.c) <= a[0] and not b.stun(e):
			avenge(b, e, src, a[1])
		if b.has(e, "bonerise") and not b.foe(e, t) and t.u.branch == "skeleton" and not t.used.has("bone") and t.rise.is_empty():
			t.used.bone = 1
			t.rise = {n = 1, hp = b.has(e, "bonerise"), need = false}
	if src and src != t and b.foe(src, t):
		if b.has(src, "traceless"):
			src.out = 0
			b.add_st(src, [["hide", 2, {hide = 1}]], src)
		var g := b.arr(src, "glory")
		if g.size() and src.h.get("wins", 0) < g[2] and t.h.get("vs") == src:
			src.h.wins = src.h.get("wins", 0) + 1
			src.atk_up += g[0]
			src.h.bones = src.h.get("bones", 0) + int(g[1])
			b.float_(src, "+10% атаки, +2 брони", D.GOLD)
		if b.has(src, "onemore") and src == b.cur and src.h.get("more", -1) != b.round_:
			src.h.more = b.round_
			src.again = true
	if t.h.get("brittle") and src:
		prop(b, "shards_ice", mid(b, t), {k = 1.6})
		for q in foes(b, src, t.c, 1):
			if q != t:
				b.hit_on(src, q, {x = 0.5, area = 1})
static func avenge(b: Battle, e: Battle.F, src: Battle.F, x: float) -> void:
	await b.wait(300)
	if src.dead or e.dead or not src in b.men:
		return
	if b.dist(e.c, src.c) > 1:
		var l: Array = b.ring(src.c, 1).filter(func(c): return b.vacant(c) and not b.pools.has(c))
		if l.is_empty():
			return
		l.sort_custom(func(p, q): return b.dist(p, e.c) < b.dist(q, e.c))
		b.slide(e, l[0], 180.0)
	prop(b, "slash_red", mid(b, src), {f = e.f, k = 1.2})
	b.noise("sword_clash@.8+armor_break*.6")
	b.hit_on(e, src, {x = x, area = 1})

## начало хода бойца: поля, свет, холод и сокол
static func begin(b: Battle, e: Battle.F) -> bool:
	if e.h.has("now"):
		e.h.past = e.h.now
	e.h.now = {c = e.c, hp = e.hp, t = b.clk}
	if b.fast or b.acts(e).any(func(A): return A.R.get("pw", "") in ["rewind", "stepback"]):
		mark(b, e)
	unhell(b, e)
	var rg: float = sea(b, e).get("regen", 0.0)
	if rg and e.hp < e.mx:
		b.heal(e, e.mx * rg)
	for z in b.zones:
		if z.kind == "flood":
			if e.c in z.l and not b.ours(z, e):
				e.mv = maxi(0, e.mv - 2)
				b.add_st(e, z.st, z.by)
				var r := b.calc(z.by, e, {x = z.dmg, area = 1})
				b.hurt(e, (r[0] + r[1]) / 2.0, z.by, "вода")
				if e.dead:
					return true
			continue
		if b.dist(z.c, e.c) > z.r or z.kind == "gate":
			continue
		var bad: bool = not b.ours(z, e)
		match z.kind:
			"banner":
				if not bad:
					b.add_st(e, z.st, z.by)
			"winter":
				if bad:
					e.mv = maxi(0, e.mv - 2)
					var r := b.calc(z.by, e, {x = z.x, area = 1}.merged({flat = z.flat} if z.has("flat") else {}))
					var wet: bool = b.sum(e, "wet") > 0
					b.hurt(e, (r[0] + r[1]) / 2.0, z.by, "метель")
					e.h.icy = b.clk + 900
					if wet and not e.dead:
						b.add_st(e, [["frost", 1, {stun = 1}]], z.by)
					elif z.get("ice", false) and not e.dead and not e.uid in z.cold:  # простоял здесь прошлый ход: замёрз, но не больше раза за бурю
						if e.h.get("snowed", -9) == b.round_ - 1:
							z.cold.append(e.uid)
							b.add_st(e, [["frost", 1, {stun = 1}]], z.by)
							b.float_(e, "замёрз", D.BLUE)
						e.h.snowed = b.round_
			"cloud":
				if bad:
					var r := b.calc(z.by, e, {x = z.dmg, area = 1})
					Storm.bolt(b, b.xy(e.c), {h = 140.0})
					Storm.clap(b, 0.8)
					Storm.jolt(b, e)
					b.hurt(e, (r[0] + r[1]) / 2.0, z.by, "гроза")
			"smoke":
				if bad and z.bad:
					b.hurt(e, z.flat, z.by, "едкий дым")
					if not e.dead:
						b.add_st(e, [["down", 1, {blind = 0.5}]], z.by)
				elif not bad and z.big:
					b.add_st(e, [["hide", 1, {hide = 1}]], z.by)
			"web":
				if bad:
					b.add_st(e, z.st, z.by)
					e.mv = 0
				else:
					b.heal(e, z.hl)
		if e.dead:
			return true
	for a in b.men.duplicate():
		var w := b.arr(a, "warm")
		if w.size() and not b.foe(a, e) and b.dist(a.c, e.c) <= w[0]:
			b.heal(e, w[1])
		var t := b.arr(a, "tomb")
		if t.size() and b.foe(a, e) and b.dist(a.c, e.c) <= t[0]:
			e.mv = maxi(0, e.mv - int(t[1]))
			b.float_(e, "−%d хода" % t[1], D.BLUE)
			if t[2]:
				b.hurt(e, t[2], a, "холод")
		if e.dead:
			return true
	var fa := b.arr(e, "falcon")
	if fa.size():
		var l := foes(b, e, e.c, int(fa[0]))
		l.sort_custom(func(x, y): return x.hp < y.hp)
		if l.size():
			falcon(b, e, l[0], fa[1])
	if e.h.has("taunt"):
		for w in foes(b, e, e.c, 1):
			b.add_st(w, [["taunt", 1, {taunt = 1}]], e)
	return false
static func falcon(b: Battle, e: Battle.F, q: Battle.F, x: float) -> void:
	if not b.fast:
		b.fx.append({kind = "bird", row = 0, side = 1 if q.c.x > e.c.x else -1, c = q.c, z = 40.0, p0 = b.pos_of(e) + Vector2(-14 * e.f, -44), p1 = mid(b, q), t = b.clk, hit = 460.0, ms = 980.0})
		b.noise("wings*.8@1.2+hawk")
	await b.wait(460)
	if q.dead or not q in b.men or e.dead:
		return
	b.hit_on(e, q, {x = x, area = 1})
	prop(b, "claws_bone", mid(b, q))
	if not q.dead and b.has(e, "blindhit"):
		b.add_st(q, [["down", 1, {blind = 0.5}]], e)

## враг e сделал шаг: стерегущие лучники стреляют. true — остановлен
static func passed(b: Battle, e: Battle.F) -> bool:
	var stop := false
	for q in b.men.duplicate():
		var w := b.arr(q, "watch")
		if w.is_empty() or not b.foe(q, e) or b.hidden(e, q) or b.dist(q.c, e.c) > w[0] or b.stun(q) or e.dead or b.screened(q.c, e.c):
			continue
		if q.h.get("wr", -1) != b.round_:
			q.h.wr = b.round_
			q.h.wn = 0
		if q.h.wn >= w[2]:
			continue
		q.h.wn += 1
		b.noise("bow_release")
		fly(b, q, "", mid(b, q), mid(b, e), 160.0)
		await b.wait(160)
		b.hit_on(q, e, {x = w[1], area = 1})
		b.noise("arrow_impact")
		if b.has(q, "halt") and not e.dead:
			stop = true
	for z in b.zones:
		if z.kind == "web" and not b.ours(z, e) and b.dist(z.c, e.c) <= z.r and not e.dead:
			b.add_st(e, z.st, z.by)
			stop = true
	return stop
static func own_wall(b: Battle, e: Battle.F, c: Vector2i) -> bool:
	return b.walls.any(func(w): return w.c == c and w.get("side") is bool and w.side == e.ally)
static func gate(b: Battle, e: Battle.F, c: Vector2i) -> Vector2i:
	for z in b.zones:
		if z.kind == "gate" and b.ours(z, e) and z.c == c:
			return z.to
	return Vector2i(-1, -1)
## дым: снаружи внутрь издалека не видно
static func smoked(b: Battle, p: Vector2i, c: Vector2i) -> bool:
	return b.dist(p, c) > 1 and b.zones.any(func(z): return z.kind == "smoke" and not z.bad and b.dist(z.c, c) <= z.r)

static func setup(b: Battle) -> void:
	for e in b.men.duplicate():
		var l := b.arr(e, "wolves")
		for i in l.size():
			var q := b.spawn(l[i], e.c + Vector2i(1 if i else -1, 1 if e.ally else -1), e.ally, 0, e)
			if q:
				q.mx = roundi(e.mx * 0.5)
				q.hp = q.mx
				q.atk_up = e.u.atk * 0.5 / q.u.atk - 1.0
				q.h.pet = 1
				q.done = false
static func new_round(b: Battle) -> void:
	Storm.new_round(b)
	for z in b.zones.duplicate():
		z.n -= 1
		if z.n <= 0 or z.by.dead and z.kind == "banner" and z.n > 50:
			ebb(z)
			b.zones.erase(z)

# ================================================================ поля на земле
## круг под бойцом, у которого способность работает всегда и на всех рядом: видно, докуда она достаёт и что делает.
## Рисунки — art/hero/props_aura.py: aura_<вид> на земле, aup_<вид> летит над ней. Вид выбирается по правилу, а не по герою
const AURA := {warm = "warm", tomb = "cold", chill = "cold", bond = "bond", guard = "guard", dread = "fear", pack = "pack", antidote = "clean", scope = "sight"}
static func halo_of(e: Battle.F) -> Array:
	var best := []
	for r in e.rules:
		for k in AURA:
			if r.has(k) and r[k] is Array and r[k].size() and int(r[k][0]) > 0 and (best.is_empty() or int(r[k][0]) > best[0]):
				best = [int(r[k][0]), AURA[k]]
		if r.has("aura") and (best.is_empty() or int(r.aura.r) > best[0]):
			var l := []  # знаки всплывают все, что даёт аура, а круг под ногами один: у знаменосца и княжего он одинаковый
			for z in [["regen", "warm"], ["mag", "ward"], ["def", "guard"], ["out", "war"]]:
				if r.aura.has(z[0]):
					l.append(z[1])
			best = [int(r.aura.r), l[0] if l.size() else "guard", l]
		if r.has("warden") and best.is_empty():
			best = [1, "guard"]
		if r.has("boneup") and best.is_empty():
			best = [0, "bone"]
	return best
static func halos(b: Battle) -> void:
	for e in b.men:
		if e.dead or e.gone or e.ill or b.unseen(e):
			continue
		if not e.h.has("halo"):
			e.h.halo = halo_of(e)
		if e.h.halo.is_empty():
			continue
		b.fx_load()
		var a: int = e.h.halo[0]
		var n: String = e.h.halo[1]
		var o := b.pos_of(e)
		var r := Vector2(31 * (a + 1), 27 * a + 24) if a else Vector2(50, 40)
		var k := r.x / 75.0
		var on := minf(1.0, (b.clk - e.born) / 500.0)
		b.draw_set_transform((o - Vector2(0, 4)).round(), 0, Vector2(k, r.y / 67.0))
		b.fx_at(b, "aura_" + n, 0, Vector2(0, 28), Color(1, 1, 1, (0.4 + 0.05 * sin(b.clk / 900.0 + e.uid)) * on))
		b.draw_set_transform(Vector2.ZERO)
		var L: Array = e.h.halo[2] if e.h.halo.size() > 2 and e.h.halo[2].size() else [n]
		for i in 4 + 2 * a:  # круг на земле не крутится, а знаки всплывают и показывают, что даёт аура
			var s: String = L[i % L.size()]
			var q: float = b.clk / (3000.0 if s == "cold" else 2400.0) + i * 0.37 + e.uid * 0.11
			var w := fposmod(q, 1.0)
			var g := i * 2.4 + floorf(q) * 1.7
			var d := 0.3 + 0.6 * fposmod(g * 0.61, 1.0)
			var x := sin(b.clk / 500.0 + i) * (7.0 if s in ["cold", "fear", "clean"] else 2.0)
			b.fx_at(b, "aup_" + s, 0, o + Vector2(cos(g) * r.x * d + x, sin(g) * r.y * d - (58.0 * (1.0 - w) if s == "cold" else 36.0 * w)), Color(1, 1, 1, 0.8 * sin(w * PI) * on))
static func zones(b: Battle, L: Array) -> void:
	for z in b.zones:
		if z.kind == "banner":
			L.append([b.xy(z.c).y + 1, "zone", [z, z.c, 0]])
			for c in b.ring(z.c, int(z.r)):
				var d: Vector2i = (c - z.c).abs()
				if b.dist(c, z.c) == z.r and (d.y == 0 or d.y == z.r and d.x == z.r):
					L.append([b.xy(c).y - 16, "zone", [z, c, 1]])
		elif z.kind == "gate":
			L.append([b.xy(z.c).y + 1, "zone", [z, z.c, 0]])
		elif z.kind == "flood":
			tide(b, z)
		elif z.kind == "cloud":
			if z.r < 9 and b.clk - z.t > 2300:
				L.append([b.xy(z.c).y + 60, "zone", [z, z.c, 0]])
		else:
			for c in b.ring(z.c, int(z.r)):
				L.append([b.xy(c).y - (30 if z.kind != "smoke" else 7), "zone", [z, c, 0]])
				if z.kind == "smoke":
					L.append([b.xy(c).y + 17, "zone", [z, c, 1]])
static func paint(b: Battle, q: Array) -> void:
	var z: Dictionary = q[0]
	var p := b.xy(q[1])
	var u: float = b.clk - z.t
	var h: int = q[1].x * 3 + q[1].y * 7
	var a := smoothstep(0.0, 1.0, u / 300.0)
	match z.kind:
		"banner":
			if q[2]:
				b.fx_at(b, "pal_pennon", int(b.clk / 160.0) + h, p + Vector2(-4, 12), Color(1, 1, 1, a))
			else:
				b.fx_at(b, z.look, int(b.clk / 140.0), p + Vector2(-8, 8))
		"gate":
			b.fx_at(b, "mag_gate", int(b.clk / 110.0), p + Vector2(0, 8), Color(1, 1, 1, a))
		"cloud":
			a = 0.9 * smoothstep(0.0, 1.0, (u - 2300) / 400.0)
			b.fx_at(b, "mag_cloud", int(b.clk / 105.0), p + Vector2(-34, -112), Color(1, 1, 1, a))
			b.fx_at(b, "mag_cloud", int(b.clk / 115.0) + 3, p + Vector2(30, -106), Color(1, 1, 1, a))
		"web":
			b.fx_at(b, "web", int(b.clk / 160.0) + h, p, Color(1, 1, 1, 0.85 * a))
		"winter":
			if h % 3 == 0:
				b.fx_at(b, "mag_frost", 99, p, Color(1, 1, 1, 0.5 * a))
			for i in 4:
				var w := fposmod(b.clk * 0.0006 + i * 0.27 + h * 0.13, 1.0)
				b.fx_at(b, "mag_flake", 0, p + Vector2(sin(b.clk * 0.002 + i + h) * 24, -70 + 90 * w), Color(1, 1, 1, a * minf(1, 4 * (1 - w))))
		"smoke":
			var n: String = "arc_smoke_" + ("fog" if z.big else "acid" if z.bad else "grey")
			var k: float = (0.8 if z.big else 0.95) * (0.75 if q[2] else 1.0)
			b.draw_set_transform((p + (Vector2(sin(b.clk / 700.0 + h) * 5, 13) if q[2] else Vector2(sin(b.clk / 900.0 + h) * 4, -18))).round(), 0, Vector2(-k if h & 1 else k, k))
			b.fx_at(b, n, int(b.clk / 210.0) + absi(h), Vector2.ZERO, Color(1, 1, 1, 0.9 * a))
			b.draw_set_transform(Vector2.ZERO)
static func block(b: Battle, w: Dictionary) -> void:
	var p := b.xy(w.c)
	if w.look in ["gora", "zaval"]:  # растёт из земли на своём месте
		var g := clampf((b.clk - w.t) / 300.0, 0.05, 1)
		b.draw_set_transform(p + Vector2(0, 10), 0, Vector2(0.75 + 0.25 * g, 1.0 - pow(1.0 - g, 3) + 0.12 * sin(g * PI)))
		b.fx_at(b, w.look, 0, Vector2.ZERO)
		b.draw_set_transform(Vector2.ZERO)
		return
	var up: float = 60.0 * (1.0 - smoothstep(0.0, 1.0, (b.clk - w.t) / 260.0))
	b.fx_at(b, w.look, 0, p + Vector2(0, 10 + up * 0.3), Color(1, 1, 1, 1.0 - up / 60.0))
## звери рядом с хозяином, пока они только нарисованы, и поднятый в воздух боец
static func high(b: Battle, e: Battle.F) -> float:
	if not e.h.has("air"):
		return 0.0
	var u: float = (b.clk - e.h.air[0]) / e.h.air[1]
	if u >= 1:
		e.h.erase("air")
		return 0.0
	return e.h.air[2] * (smoothstep(0.0, 1.0, u / 0.3) if u < 0.3 else 1.0 if u < 0.8 else 1.0 - pow((u - 0.8) / 0.2, 2))

# ================================================================ за соперника и автобой
static func plan(b: Battle, e: Battle.F, A: Dictionary, w: Dictionary) -> Dictionary:
	var R: Dictionary = A.R
	if b.blocked(e, A) != "":
		return {}
	var best := {}
	var near := b.min_foe(e.c, e)
	var worth := func(p: Vector2i, q: Battle.F, t: Vector2i) -> float:
		var s := 0.0
		for z in hits(b, e, A, p, q, t):
			s += b.worth(e, z[0], {x = z[1], area = 1}.merged(z[2]))
		return s
	if A.aim != "self":
		for q in b.pool(e, A):
			if b.blocked(e, A, q) != "":
				continue
			var c: Variant = b.spot(e, A, q.c, w)
			if c == null:
				continue
			var s: float = worth.call(c, q, q.c)
			var o := {}
			if R.has("st"):
				for z in R.st:
					if not q.st.any(func(y): return y.i == z[0]):
						s += 0.4 if z[2].has("stun") else 0.2
			match R.pw:
				"cloud":
					if b.zones.any(func(z): return z.kind == "cloud" and z.by == e):
						continue
					s += 0.12 * foes(b, e, q.c, 1).size()
				"timestop", "smoke", "moonweb", "gravity", "winter", "snow":
					if R.pw == "snow" and b.zones.any(func(z): return z.kind == "winter" and z.by == e):
						continue
					s += 0.18 * foes(b, e, q.c, int(A.get("area", R.get("area", 3)))).size()
				"glare", "knell", "weave", "snatch", "squall":
					var z := Gods.worth(b, e, A, q, c)
					s += z.s
					if z.has("cell"):
						o = {cell = z.cell}
				"duel":
					s += 0.15
				"gust":
					s += 0.08 * hits(b, e, A, c, q, q.c).size()
				"encore":
					s = 0.35 + 0.004 * b.attack(q) if b.min_foe(q.c, q) <= q.u.range + 1 else 0.0
				"carry", "eagle":
					var l := cells(b, e, A, q)
					if l.is_empty():
						continue
					l.sort_custom(func(x, y): return b.dist(x, e.c) > b.dist(y, e.c))
					o = {cell = l[0]}
					s += 0.12 if R.pw == "carry" and b.dist(q.c, e.c) <= 2 else 0.0
			if s > best.get("s", 0.05):
				best = {t = "use", A = A, q = q, c = c, s = s}.merged(o)
		return best
	var s := 0.0
	var o := {}
	match R.pw:
		"whirl", "flash":  # сначала подходит туда, где заденет больше врагов
			var c: Variant = b.crowd(e, w, func(z): return hits(b, e, A, z, null, z).size())
			if c != null:
				s = worth.call(c, null, c)
				o = {c = c}
		"shed", "earthquake", "tempest":
			s = worth.call(e.c, null, e.c)
			if R.pw == "tempest" and b.zones.any(func(z): return z.kind == "cloud" and z.by == e):
				s = 0.0
		"mend":
			for q in mates(b, e, e.c, int(A.r)):
				var v: float = minf(R.hl, q.mx - q.hp) / q.mx * 1.6
				if v > s and v > 0.2:
					s = v
					o = {cell = q.c}
		"skin", "oath", "rescue", "fort", "gift":
			for q in mates(b, e, e.c, int(A.r)):
				if q == e and R.pw != "skin" or q.st.any(func(z): return z.v.has("soak") or z.v.has("share") or z.v.has("cover")):
					continue
				var v: float = 0.34 - 0.04 * b.min_foe(q.c, q) + 0.2 * (1.0 - float(q.hp) / q.mx) if R.pw != "gift" else 0.25 if not q.done and q.cd.size() else 0.0
				if v > s:
					s = v
					o = {cell = q.c}
		"banner", "stand":
			s = 0.35 if near <= 3 and not b.zones.any(func(z): return z.kind == "banner" and z.by == e) else 0.0
		"golem", "raise", "ghost", "raiseally":
			s = 0.75
		"howl":
			s = 0.4 * foes(b, e, e.c, int(R.area)).size()
		"vanish":
			s = 0.3 if near <= 3 else 0.0
		"rewind":  # своим вернёт больше, чем врагам
			if stale(b, e):
				for q in b.snaps[e][0].z:
					if not q.dead:
						s += float(b.snaps[e][0].z[q].hp - q.hp) / q.mx * (-0.7 if b.foe(q, e) else 0.7)
				s = 0.0 if s < 0.35 else s
		"stepback":
			s = 0.5 if e.h.has("past") and e.h.past.hp - e.hp > e.mx * 0.3 else 0.0
		"wall":
			var l := cells(b, e, A).filter(func(c): return b.min_foe(c, e) == 1 and b.dist(c, e.c) >= 1)
			if near in [2, 3, 4] and e.u.range > 1 and l.size():
				s = 0.25
				o = {cell = l.pick_random()}
		"flood":
			for z in hits(b, e, A, e.c, null, e.c):
				s += b.worth(e, z[0], {x = z[1] + 0.3, area = 1})
			if b.zones.any(func(z): return z.kind == "flood" and z.ally == e.ally):
				s = 0.0
		"demon":  # своих рядом нет, враг близко: терять нечего
			var pal: int = mates(b, e, e.c, 99).filter(func(q): return q != e).reduce(func(m, q): return mini(m, b.dist(q.c, e.c)), 99)
			s = 0.0 if near > 6 else 0.9 if pal > near + 2 else 0.5 if e.hp < e.mx * 0.4 and pal > near else 0.0
		"blink" when R.has("mass"):  # злодей прыгает в гущу врагов или спасается, когда его зажали
			for c in cells(b, e, A):
				var n: int = foes(b, e, c, 1).size()
				var v: float = 0.14 * n - 0.1 if near > 2 else 0.35 if near <= 1 and b.min_foe(c, e) >= 3 else 0.0
				if v > s:
					s = v
					o = {cell = c}
		"blink":
			if e.u.range > 1 and near <= 1 and e.fought == false:
				var l := cells(b, e, A).filter(func(c): return b.min_foe(c, e) >= 3 and b.min_foe(c, e) <= 5)
				if l.size():
					s = 0.3
					o = {cell = l.pick_random()}
	return {t = "use", A = A, c = e.c, s = s}.merged(o, true) if s > 0 else {}
