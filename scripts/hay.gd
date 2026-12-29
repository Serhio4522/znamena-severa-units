class_name Hay
## Крестьянин и стог сена на поле: стоя рядом, цепляет охапку вилами и кидает врагу в глаза («Сеном в глаза»), без дела ворошит стог сам.
## Движения hay и rake: art/folk/hay.py, картинка стога: haystack в art/hero/props_folk.py. Те же формулы на странице: art/hero/powers_hay.js

const N := 3  # сколько охапок в одном стоге
const TURN := 4  # с этого кадра он повёрнут к врагу
const STRAW := [Color("745022"), Color("a47c36"), Color("cba655"), Color("ead28c")]
const INK := Color("2a1c10")

## сколько охапок осталось; -1 — тут не стог
static func left(b: Battle, c: Vector2i) -> int:
	return b.hay.get(c, N) if b.stones.get(c, "") == "hay" else -1
## стог рядом с клеткой, из которого ещё можно взять
static func by(b: Battle, c: Vector2i) -> Vector2i:
	for q in b.stones:
		if b.dist(q, c) == 1 and left(b, q) > 0:
			return q
	return Vector2i(-1, -1)
## показывать ли кнопку. Игроку — только когда стог рядом; компьютер может к нему и подойти
static func near(b: Battle, e: Battle.F) -> bool:
	if e.ally and not b.auto:
		return by(b, e.c).x >= 0
	for q in b.stones:
		if b.dist(q, e.c) <= e.mv + 1 and left(b, q) > 0:
			return true
	return false
static func side(b: Battle, e: Battle.F, c: Vector2i) -> int:
	return 1 if b.flat(c).x > b.flat(e.c).x else -1

static func throw(b: Battle, e: Battle.F, A: Dictionary, q: Battle.F) -> void:
	var c := by(b, e.c)
	if c.x < 0:
		return
	b.look = {e = e, l = [e.c, q.c]}
	await b.face(e, side(b, e, c))
	var an := "hay" if e.u.sp.an.has("hay") else "skill"
	b.play(e, an)
	var k: float = 1000.0 / b.fps_of(e, an)
	var t0: float = e.t0
	var end: float = t0 + b.ms_of(e, an)
	await b.until(t0 + 2 * k)  # вилы вошли в стог
	b.hay[c] = left(b, c) - 1
	b.noise("straw+step_grass*.7")
	burst(b, b.flat(c) + Vector2(-8 * side(b, e, c), 6), 9, 900.0, 22.0, 0.5)
	await b.until(t0 + TURN * k)
	var f := signi(q.c.x - e.c.x)
	e.f = f if f else e.f
	await b.until(t0 + (e.u.sp.anims[an][2] + 0.3) * k)
	if e.dead:
		b.look = {}
		return
	var p0 := b.pos_of(e) + Vector2(36 * e.f, -46)
	var p1 := b.xy(q.c) - Vector2(0, 32)
	var ms := 170.0 + p0.distance_to(p1) * 0.9
	b.noise("miss_whoosh*.6@.8")
	if not b.fast:
		b.fx.append({kind = "hay", w = "fly", A = p0, B = p1, c = Vector2i.ZERO, z = maxf(p0.y, p1.y) + 40 - b.xy(Vector2i.ZERO).y, t = b.clk, ms = ms * 1.3, fly = ms})
	await b.wait(ms)
	if not q.dead and q in b.men:
		var g := b.xy(q.c)
		burst(b, g, 26, 1500.0, 34.0, 1.0)
		b.noise("straw*1.2@.9+step_grass")
		if b.hit_on(e, q, {x = A.R.x}) > 0 and not q.dead:
			b.add_st(q, A.R.st, e)
			q.fling = {k = "nudge", t = b.clk, ms = 340.0, v = Vector2(-e.f, 0)}
	await b.until(maxf(end - 120, b.clk + 260))
	if not e.dead:
		b.play(e, "idle")
	b.look = {}
	b.settle()

## солома брызжет и ложится на землю
static func burst(b: Battle, p: Vector2, n: int, ms: float, h: float, k: float) -> void:
	if not b.fast:
		b.fx.append({kind = "hay", w = "burst", p = p, n = n, h = h, k = k, c = Vector2i.ZERO, z = p.y + 14 - b.xy(Vector2i.ZERO).y, t = b.clk, ms = ms})

static func stalk(b: Battle, p: Vector2, a: float, L: float, col: Color, al := 1.0) -> void:
	var d := Vector2(cos(a), sin(a)) * L / 2
	p = p.round()
	b.draw_line(p - d, p + d, Color(INK, al), 3)
	b.draw_line(p - d, p + d, Color(col, al), 1.5)

static func draw(b: Battle, g: Dictionary) -> void:
	var t: float = b.clk - g.t
	if t < 0 or t > g.ms:
		return
	if g.w == "fly":  # охапка летит и сыплется: каждая соломина чуть отстаёт и крутится сама
		for i in 34:
			var lag: float = fposmod(i * 0.618, 1.0)
			var u: float = t / g.fly - lag * 0.3
			if u < 0 or u > 1:
				continue
			var r: float = (3 + 8 * lag) * (0.8 + 0.7 * u)
			var q: float = i * 2.4 + t * 0.004
			var p: Vector2 = (g.A as Vector2).lerp(g.B, u) + Vector2(cos(q) * r, sin(q) * r * 0.7 - 120 * u * (1 - u) + (60 * u * u if i % 5 == 4 else 0.0))
			stalk(b, p, i * 1.9 + t * (0.013 if i % 2 else -0.011), 6 + i % 4, STRAW[i % 4])
		return
	var T := t / 1000.0
	for i in int(g.n):
		var a := i * 2.4
		var s: float = (0.35 + 0.65 * fposmod(i * 0.618, 1.0)) * g.k
		var land: float = g.p.y + fposmod(i * 0.377, 1.0) * 12 - 4
		var y: float = g.p.y - g.h - 48 * s * T * (i % 3 + 1) + 230 * T * T * (0.7 + 0.3 * s)
		var x: float = g.p.x + cos(a) * 46 * s * minf(1, T * 2.2)
		var down := y >= land
		stalk(b, Vector2(x, land if down else y), fposmod(i * 0.9, 0.7) - 0.35 if down else a + T * (9 if i % 2 else -9), 6 + i % 3, STRAW[i % 4], clampf((g.ms - t) / 300.0, 0, 1))

## стог на поле; после броска он ниже и растрёпан
static func stack(b: Battle, c: Vector2i, p: Vector2, see: float) -> bool:
	if left(b, c) >= N or left(b, c) < 0:
		return false
	var m: Dictionary = b.fxd.haystack
	var q: Array = m.at[N - left(b, c)]
	b.draw_set_transform(p + Vector2(4, 3), 0, Vector2(1, 0.25))
	b.draw_circle(Vector2.ZERO, 32, Color(0.02, 0.05, 0.09, 0.45 * see))
	b.draw_set_transform(Vector2.ZERO)
	p.y += 2
	b.draw_texture_rect_region(Hero.sheet(m), Rect2(p - Vector2(m.x, m.y), Vector2(m.w, m.h)), Rect2(q[0], q[1], m.w, m.h), Color(1, 1, 1, see))
	return true

## без дела, раз в 9–13 секунд, два раза ворошит стог. Возвращает [кадр, куда смотрит] или []
static func idle(b: Battle, e: Battle.F) -> Array:
	if not e.u.sp.an.has("rake") or e.dead or b.stun(e):
		return []
	var c := by(b, e.c)
	if c.x < 0:
		return []
	var n: int = e.u.sp.an.rake.size()
	var u := fposmod(b.clk / 1000.0 + e.seed * 3.7, 9.0 + fposmod(e.seed, 4.0)) * float(e.u.sp.anims.rake[0])
	if u >= n * 2:
		return []
	var i := int(u) % n
	if i == 4 and b.clk - e.h.get("rake", -9999.0) > 700:
		e.h.rake = b.clk
		burst(b, b.pos_of(e) + Vector2(34 * side(b, e, c), 2), 7, 1000.0, 36.0, 0.45)
	return [i, side(b, e, c)]

## лист картинок читается до боя, а не в миг броска
static func setup(b: Battle) -> void:
	if not b.fast and b.stones.values().has("hay") and b.men.any(func(e): return e.u.ab.any(func(A): return A.R.get("pw", "") == "hay")):
		b.fx_load()
		Hero.sheet(b.fxd.haystack)
