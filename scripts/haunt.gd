extends RefCounted
## Духи, которые берут чужое тело. Неупокоенный струйкой дыма залезает врагу в грудь и сидит там, потом вылетает обратно.
## Одержимый дух остаётся снаружи и весь срок играет с жертвой, как с куклой: своего хода у него нет.
## Кадры самого духа рисует art листов: у Неупокоенного на кадрах 4–5 голова тянется прочь, на 6–9 лежит пустой саван с дымком.
## Полёт струи к цели, свечение цели и дорога обратно здесь.

const INK := Color("120e1c")
const GOES := ["neupokoennyy"]  # уходит внутрь целиком
const PLAYS := ["oderzhimyy_dukh"]  # дёргает за нитки снаружи
const TINT := {neupokoennyy = ["8fd0ff", "e8faff", "3f6f9c"], oderzhimyy_dukh = ["c58cff", "f4e2ff", "6a3a9c"]}
const FRAME := 1000.0 / 9.0
const TEAR := FRAME * 5.7  # голова оторвалась от савана
const FLY := 400.0  # летит до груди
const RISE := FRAME * 5.0  # саван поднимается обратно
const HEAD := Rect2(14, -56, 48, 32)  # где голова на кадре 5, от ног
const WORDS := {neupokoennyy = "сидит в чужом теле", oderzhimyy_dukh = "дёргает за нитки"}

static func words(e) -> String:
	return WORDS.get(e.id, "держит врага")
static func takes(e, R: Dictionary) -> bool:  # берёт чужое тело: значок над целью не нужен, всё показывает анимация
	return WORDS.has(e.id) and R.get("st", []).any(func(s): return s[2].has("own"))
static func enters(e, R: Dictionary) -> bool:
	return e.id in GOES and R.get("st", []).any(func(s): return s[2].has("own"))
## чьё тело сейчас держит дух e
static func body(b, e):
	if e.id in GOES or e.id in PLAYS:
		for q in b.men:
			if q != e and q.st.any(func(s): return s.v.has("own") and s.by == e):
				return q
	return null
static func busy(b, e) -> bool:
	return body(b, e) != null
## кто сидит в бойце q
static func guest(q):
	for s in q.st:
		if s.v.has("own") and s.by and TINT.has(s.by.id):
			return s.by
	return null

## начало вселения: через сколько мс дух окажется внутри
static func enter(b, e, q, T0: float) -> float:
	if not b.fast:
		b.fx.append({kind = "haunt", e = e, q = q, into = true, t = T0 + TEAR, ms = FLY + 260.0})
		b._later(FRAME * 2, "sense*.7@.7")
		b._later(TEAR, "miss_whoosh@.6")
		_jerk(b, q, TEAR + FLY)
	return TEAR + FLY
static func _jerk(b, q, ms: float) -> void:
	await b.wait(ms)
	if not q.dead:
		b.play(q, "hurt")
		b.noise("sense*.8@1.4+frost_hit*.5" if D.sound.get("rec", {}).has("frost_hit") else "sense*.8@1.4")
## срок вышел или тело погибло: дух вылетает обратно
static func leave(b, q) -> void:
	var g = guest(q)
	if g and g.id in GOES and not g.dead and not b.fast:
		b.fx.append({kind = "haunt", e = g, q = q, into = false, at = b.pos_of(q), t = b.clk, ms = FLY + RISE})
		b.noise("sense*.6@1.1+miss_whoosh*.7@.8")

## пока дух внутри или летит домой, на его месте пустой саван: вместо обычного кадра. true — нарисовано
static func away(b, e, an: String, p: Vector2, k: float, col: Color) -> bool:
	if not e.id in GOES or e.dead:
		return false
	var i := 7 + int(b.clk / FRAME) % 3
	var out: Array = b.fx.filter(func(g): return g.kind == "haunt" and g.e == e and not g.into and b.clk < g.t + g.ms)
	if out.size():
		var u: float = (b.clk - out[-1].t - FLY) / RISE
		if u >= 0:
			i = clampi(5 - int(u * 6), 0, 5)
	elif body(b, e) == null or _busy_an(an):
		return false
	D.frame(b, e.id, "c_side", i, p, k, e.f < 0, col)
	return true
## занят другим кадром: само умение ещё играет, идёт или падает
static func _busy_an(an: String) -> bool:
	return an in ["walk", "death", "skill"] or an.begins_with("c") or an.begins_with("attack")
static func _bit(ci: CanvasItem, p: Vector2, r: float, c: Color) -> void:
	var z := maxf(1, roundf(r))
	ci.draw_rect(Rect2((p - Vector2(z, z)).round(), Vector2(z, z) * 2), c)

## круглый клуб из прямоугольников
static func _puff(ci: CanvasItem, p: Vector2, r: float, c: Color) -> void:
	var z := maxf(1, roundf(r))
	p = p.round()
	if z < 3:
		ci.draw_rect(Rect2(p - Vector2(z, z), Vector2(z, z) * 2), c)
		return
	ci.draw_rect(Rect2(p - Vector2(z, z - 2), Vector2(z * 2, z * 2 - 4)), c)
	ci.draw_rect(Rect2(p - Vector2(z - 1, z - 1), Vector2(z * 2 - 2, z * 2 - 2)), c)
	ci.draw_rect(Rect2(p - Vector2(z - 2, z), Vector2(z * 2 - 4, z * 2)), c)

## пока держит чужое тело, анимация не прекращается, лицом к жертве
static func toy(b, e, an: String, p: Vector2, k: float, col: Color) -> bool:
	if not e.id in PLAYS or e.dead or _busy_an(an):
		return false
	var q = body(b, e)
	if q == null:
		return false
	var i := int(b.clk / FRAME) % int(e.u.sp.an.skill.size())
	var dx: float = b.pos_of(q).x - p.x
	if absf(dx) > 4:
		e.f = 1 if dx > 0 else -1
	D.frame(b, e.id, "skill", i, p, k, e.f < 0, col)
	return true
## нитки от пальцев духа к жертве
static func strings(b) -> void:
	for e in b.men:
		if e.id in PLAYS and e.vis > 0.5:
			var q = body(b, e)
			if q:
				var a: Vector2 = b.pos_of(e) + Vector2(26 * e.f, -34)
				var z: Vector2 = b.pos_of(q)
				var c: Array = TINT[e.id]
				var t: float = b.clk
				for i in 4:
					var o: Vector2 = [Vector2(-11, -26), Vector2(11, -26), Vector2(-6, -44), Vector2(6, -44)][i]
					var sag := 5.0 + 5.0 * sin(t * 0.008 + i * 1.7)
					var from := a + Vector2(i * 2 - 3, i % 2 * 3)
					var n := maxi(3, int(from.distance_to(z + o) / 3.0))
					for j in n + 1:
						var u := j / float(n)
						var w := (from.lerp(z + o, u) + Vector2(0, sin(u * PI) * sag)).round()
						b.draw_rect(Rect2(w - Vector2(1, 1), Vector2(3, 3)), Color(INK, 0.55))
					for j in n + 1:
						var u := j / float(n)
						var w := (from.lerp(z + o, u) + Vector2(0, sin(u * PI) * sag)).round()
						b.draw_rect(Rect2(w, Vector2(1, 1)), Color(c[1]) if (j + int(t / 60)) % 9 < 2 else Color(c[0]))

## чужой внутри: контур светится, рисуется под самим бойцом
static func glow(b, q, an: String, i: int, p: Vector2, k: float) -> void:
	var g = guest(q)
	if g == null or g.id in GOES and b.fx.any(func(x): return x.kind == "haunt" and x.q == q and x.into and b.clk < x.t + FLY):
		return
	var c := Color(TINT[g.id][0])
	var u := 0.5 + 0.5 * sin(b.clk * 0.009)
	var l: Array = q.u.sp.an.get(an, q.u.sp.an.idle)
	if an == "idle":
		i = int((Time.get_ticks_msec() / 1000.0 + q.seed) * q.u.sp.anims.idle[0]) % l.size()
	var f: Array = q.u.sp.fr[l[clampi(i, 0, l.size() - 1)]]
	var s := silhouette(q.id, f)
	for r in ([2, 1] if u > 0.45 else [1]):
		for o in [Vector2(r, 0), Vector2(-r, 0), Vector2(0, -r), Vector2(0, r), Vector2(r, -r), Vector2(-r, -r)]:
			var x: float = (-(f[4] + f[2]) if q.f < 0 else f[4]) * k
			D.region(b, s, Rect2(p.x + x + o.x, p.y + f[5] * k + o.y, f[2] * k, f[3] * k), Rect2(0, 0, f[2], f[3]), Color(c, (0.95 if r == 1 else 0.4) * q.vis), q.f < 0)
## глаза горят и дымок поднимается с плеч, рисуется поверх
static func eyes(b, q, an: String, p: Vector2, k: float) -> void:
	var g = guest(q)
	if g == null or g.id in GOES and b.fx.any(func(x): return x.kind == "haunt" and x.q == q and x.into and b.clk < x.t + FLY):
		return
	var c: Array = TINT[g.id]
	var t: float = b.clk / 1000.0
	if an in ["idle", "walk", "hurt"]:
		for e in lids(q.id):
			var z := (p + Vector2(e.x * q.f, e.y) * k).round()
			b.draw_rect(Rect2(z - Vector2(2, 2), Vector2(4, 4)), Color(c[0]))
			b.draw_rect(Rect2(z - Vector2(1, 1), Vector2(2, 2)), Color(c[1]))
			for j in 3:  # огонёк тянется назад и вверх
				b.draw_rect(Rect2(z + Vector2(-q.f * (2 + j * 2) - 1, -2 - j * 2 - roundf(sin(t * 12 + j))), Vector2(2, 2)), Color(Color(c[0]), 0.8 - j * 0.24))
	for i in 7:
		var u := fposmod(t * 0.7 + i / 7.0, 1.0)
		var o := Vector2((i * 13 % 27) - 13 + sin(u * 8 + i) * 3, -20 - 36 * u) * k
		_bit(b, p + o, 2.4 - 1.6 * u, Color(Color(c[0] if i % 2 else c[2]), 0.85 * (1 - u)))

static var _sil := {}
## белый силуэт кадра: из него делается светящийся контур
static func silhouette(id: String, f: Array) -> Texture2D:
	var key := "%s|%d|%d" % [id, f[0], f[1]]
	if not _sil.has(key):
		if _sil.size() > 80:
			_sil.clear()
		var im := D.tex(id).get_image().get_region(Rect2i(int(f[0]), int(f[1]), int(f[2]), int(f[3])))
		if im.is_compressed():
			im.decompress()
		im.convert(Image.FORMAT_RGBA8)
		var a := im.get_data()
		for i in range(0, a.size(), 4):
			var on := 255 if a[i + 3] > 150 else 0
			a[i] = 255
			a[i + 1] = 255
			a[i + 2] = 255
			a[i + 3] = on
		_sil[key] = ImageTexture.create_from_image(Image.create_from_data(im.get_width(), im.get_height(), false, Image.FORMAT_RGBA8, a))
	return _sil[key]
static var _lids := {}
## где у бойца глаза: чем отличается кадр моргания от обычного
static func lids(id: String) -> Array:
	if _lids.has(id):
		return _lids[id]
	var r: Array = []
	var sp: Dictionary = D.units[id].sp
	if sp.an.has("blink"):
		var a: Array = sp.fr[sp.an.idle[0]]
		var z: Array = sp.fr[sp.an.blink[0]]
		var im := D.tex(id).get_image()
		if im.is_compressed():
			im.decompress()
		var l: Array = []
		for y in range(int(a[3])):
			for x in range(int(a[2])):
				var X: int = x + int(a[4]) - int(z[4])
				var Y: int = y + int(a[5]) - int(z[5])
				if X < 0 or Y < 0 or X >= z[2] or Y >= z[3]:
					continue
				var q := im.get_pixel(int(a[0]) + x, int(a[1]) + y)
				var w := im.get_pixel(int(z[0]) + X, int(z[1]) + Y)
				if absf(q.r - w.r) + absf(q.g - w.g) + absf(q.b - w.b) > 0.12:
					l.append(Vector2(x + a[4], y + a[5]))
		if l.size() and l.size() < 60:  # два пятна: левый и правый глаз
			var mid := 0.0
			for v in l:
				mid += v.x / l.size()
			for side in 2:
				var s := l.filter(func(v): return (v.x < mid) == (side == 0))
				if s.size():
					var m := Vector2.ZERO
					for v in s:
						m += v / s.size()
					r.append(m + Vector2(0.5, 0.5))
	_lids[id] = r
	return r

## голова и дым летят: g.into — в грудь цели, иначе из неё домой
static func draw(b, g: Dictionary, t: float) -> void:
	var e = g.e
	var c: Array = TINT[e.id]
	var neck: Vector2 = b.pos_of(e) + Vector2(45 * e.f, -38)
	var chest: Vector2 = (g.at if not g.into and g.q.dead else b.pos_of(g.q)) - Vector2(0, 25 * D.bulk(g.q.u.sp))
	var u := clampf(t / FLY, 0, 1)
	if not g.into:
		u = 1 - u
	u = u * u * (3 - 2 * u)
	var bend := func(v: float) -> Vector2: return neck.lerp(chest, v) + Vector2(sin(v * 8 + b.clk * 0.012) * 4, -26 * sin(v * PI) + cos(v * 7) * 3) * sin(v * PI)
	if t < FLY:
		var tail: Array = []  # хвост дыма за головой, тоньше к концу
		for i in range(27, -1, -1):
			var v: float = u - i * 0.03 if g.into else u + i * 0.03
			if v >= 0 and v <= 1:
				tail.append([bend.call(v) + Vector2(0, sin(i * 0.6 + b.clk * 0.02) * 2), 5.0 * (1 - i / 28.0) * (1.0 if v < 0.75 else 1 - (v - 0.75) * 2.4) + 1, i])
		for q in tail:  # сперва кромка целиком, потом тело и светлая жила: одна струя, а не стопка кубиков
			_puff(b, q[0], q[1] + 1, INK)
		for q in tail:
			_puff(b, q[0], q[1], Color(c[2]))
		for q in tail:
			if q[1] > 2:
				_puff(b, q[0] - Vector2(0, 1), q[1] - 1.6, Color(c[0]))
		for q in tail:
			if q[1] > 3.4 and q[2] % 9 < 5:
				_puff(b, q[0] - Vector2(0, 2), 1, Color(c[1]))
		for i in 5:  # клочки отлетают
			var q: Array = tail[(i * 6 + 2) % tail.size()] if tail.size() else []
			if q:
				_bit(b, q[0] + Vector2(sin(i * 4.0) * 5, -6 - fposmod(b.clk * 0.03 + i * 5, 9)), 1, Color(Color(c[0]), 0.8))
		var sp: Dictionary = e.u.sp
		var f: Array = sp.fr[sp.an.c_side[5]]
		var src := Rect2(HEAD.position.x - f[4] + f[0], HEAD.position.y - f[5] + f[1], HEAD.size.x, HEAD.size.y).intersection(Rect2(f[0], f[1], f[2], f[3]))
		var at: Vector2 = bend.call(u)
		var z := 1.0 if u < 0.6 else 1 - (u - 0.6) * 1.9  # втягивается в грудь
		var flip: bool = (chest.x < neck.x) if absf(chest.x - neck.x) > 8 else e.f < 0
		if not g.into:
			flip = not flip
		D.region(b, D.tex(e.id), Rect2((at - src.size * z * Vector2(0.66, 0.5) * (Vector2(1, 1) if not flip else Vector2(0.5, 1))).round(), (src.size * z).round()), src, Color.WHITE, flip)
	var hit: float = (t - FLY * 0.85) / 300.0 if g.into else t / 300.0
	if hit > 0 and hit < 1:  # входит и выходит: крупные точки у груди
		for i in 12:
			var v := Vector2.from_angle(i * TAU / 12 + 0.26) * (5 + 20 * (1 - hit if g.into else hit))
			_bit(b, chest + v, 2.0, Color(Color(c[1] if i % 2 else c[0]), 1 - hit * 0.7))
