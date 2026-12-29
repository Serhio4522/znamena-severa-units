class_name Grav
## Тяготение: маленькое тёмное ядро падает врагу под ноги, клетки вокруг проседают к нему, камешки, трава и пыль ползут по земле, за теми, кого тянет, остаются борозды.
## Те же формулы на странице «Тест способностей»: SAG в art/hero/powers_mag.js. Пол опускает shaders/heave.gdshader (высота меньше нуля)

const MS := 1950.0
const DIRT := {earth = ["5f4430", "7f5f40", "4f7450", "7c8296"], stone = ["565c6c", "7c8296", "3c4050", "9aa0ae"], snow = ["dfe9f2", "aebfd0", "8fa3b8", "ffffff"], ice = ["9fd0e4", "d8f0f8", "6fa4c0", "ffffff"], mud = ["4a4a22", "6a6a34", "3a3218", "7e8a3e"]}
const HOLE := Color("0a0712")
const RIM := Color("8a4fd0")
const LIT := Color("d2a4ff")

## насколько земля уже просела: быстро садится, вздрагивает в миг удара, в конце поднимается
static func push(g: Dictionary, t: float) -> float:
	if t <= 0 or t >= g.ms:
		return 0.0
	var u: float = minf(1.0, t / g.fall)
	var k := 1.0 - pow(1.0 - u, 3) + 0.10 * sin(u * PI)
	var d: float = t - g.hit
	return (k + (0.28 * (1 - d / 260.0) if d > 0 and d < 260 else 0.0)) * smoothstep(0.0, 1.0, (g.ms - t) / 420.0)
## глубина на расстоянии v от середины. R — сколько клеток вокруг задето
static func depth(g: Dictionary, v: Vector2) -> float:
	return g.h * pow(maxf(0.0, 1.0 - Vector2(v.x / 62.0, v.y / 54.0).length() / (g.R + 0.9)), 1.25)

static func start(b: Battle, c: Vector2i, T: float, o := {}) -> void:
	var g := {c = c, p = b.flat(c), R = o.get("R", 2), h = o.get("h", 20.0), t = T, ms = o.get("ms", MS), fall = o.get("fall", 420.0), hit = o.get("hit", 900.0)}
	g.l = b.ring(c, g.R).filter(func(q): return not b.pools.has(q) and not b.stones.has(q))  # вода не проседает, скала тоже
	b.sags.append(g)
	var dry := func(a: float, r: float) -> bool:  # эта точка земли проседает: не вода и не скала
		var v: Vector2 = g.p + Vector2(cos(a) * r * 62, sin(a) * r * 54)
		return g.l.any(func(q): return b.flat(q).distance_to(v) < 33)
	var far: float = g.R + 0.45
	g.rock = range(13 * g.R).map(func(i): return dry.call(i * 2.39996, 0.55 + (far - 0.55) * fposmod(i * 0.618, 1.0)))
	g.way = range(14 * g.R).map(func(i): return dry.call(i * 2.39996, far * 0.65))
	g.crack = []  # трещины: углы колен, обрываются у воды
	for i in 7:
		var l := []
		var a0: float = i * TAU / 7 + 0.35 + 0.2 * sin(i * 5.0 + g.p.x)
		for j in int((5 + i % 3) * g.R / 2.0):
			var a := a0 + sin(i * 7.0 + j * 4.1) * 0.20
			if not dry.call(a, 0.10 + (j + 1) * 0.26):
				break
			l.append(a)
		g.crack.append([a0, l])
	var z0 := b.xy(Vector2i.ZERO).y
	b.fx.append({kind = "grav", w = "land", g = g, cols = DIRT.get(Storm.soil(b, c), DIRT.earth).map(func(s): return Color(s)), wet = Storm.soil(b, c) in ["water", "lava"], c = Vector2i.ZERO, z = g.p.y - z0 - 54.0 * g.R - 40, t = T, ms = g.ms})
	b.fx.append({kind = "grav", w = "core", g = g, c = Vector2i.ZERO, z = g.p.y - z0 + 14, t = T, ms = g.ms - 250})
## способность: ядро летит из ладони и в миг T уходит в землю
static func cast(b: Battle, e: Battle.F, c: Vector2i, T: float) -> void:
	if b.fast:
		return
	start(b, c, T)
	b.fx.append({kind = "grav", w = "fly", A = b.pos_of(e) + Vector2(30 * e.f, -62), B = b.xy(c) + Vector2(0, 5), c = Vector2i.ZERO, z = maxf(b.xy(c).y, b.xy(e.c).y) - b.xy(Vector2i.ZERO).y + 40, t = T - 300, ms = 300.0})
	b._later(T - b.clk, "dark_magic@.6+whirlwind*.5@.7")
	Crit.after(b, T + 900, func():
		b.shake_t = b.clk
		b.noise("stone_hit*.6@.6"))
## крит: ядро падает сверху и вдавливает врага в землю
static func press(b: Battle, q: Battle.F, T: float) -> void:
	if b.fast:
		return
	start(b, q.c, T, {R = 1, h = 15.0, ms = 900.0, fall = 150.0, hit = 0.0})
	b.fx.append({kind = "grav", w = "fly", A = b.xy(q.c) - Vector2(0, 190), B = b.xy(q.c) + Vector2(0, 5), c = Vector2i.ZERO, z = b.xy(q.c).y - b.xy(Vector2i.ZERO).y + 40, t = T - 240, ms = 240.0})
## кого тянет, тот пашет землю ногами
static func drag(b: Battle, from: Vector2, to: Vector2, ms: float) -> void:
	if not b.fast:
		b.fx.append({kind = "grav", w = "drag", A = from, B = to, go = ms, c = Vector2i.ZERO, z = minf(from.y, to.y) - b.xy(Vector2i.ZERO).y - 60, t = b.clk, ms = ms + 1100})

## на сколько опущен боец, который стоит в точке p клетки c
static func low(b: Battle, c: Vector2i, p: Vector2) -> float:
	var h := 0.0
	for g in b.sags:
		if g.l.has(c):
			h = maxf(h, push(g, b.clk - g.t) * depth(g, p - g.p))
	return h
## просевшие клетки для шейдера пола: высота меньше нуля, w — наклон к середине
static func add_to(b: Battle, l: Array) -> Array:
	b.sags = b.sags.filter(func(g): return b.clk < g.t + g.ms)
	for g in b.sags:
		var k := push(g, b.clk - g.t)
		if k <= 0.02:
			continue
		for c in g.l:
			var p := b.flat(c)
			var h := k * depth(g, p - g.p)
			var i := l.find_custom(func(v): return v.x == p.x and v.y == p.y)
			if i < 0:
				l.append(Vector4(p.x, p.y, -h, -signf(p.x - g.p.x) * k * 0.05))
			elif l[i].z < 0:
				l[i].z = minf(l[i].z, -h)
	l.sort_custom(func(x, y): return x.y < y.y)
	return l.slice(0, 19)

static func dot(b: Battle, p: Vector2, s: Vector2, c: Color) -> void:
	b.draw_rect(Rect2(p.round(), s), c)
static func core(b: Battle, p: Vector2, r: float, t: float) -> void:
	p = p.round()
	b.draw_circle(p, r + 2, HOLE)
	b.draw_circle(p, r + 1, RIM)
	b.draw_circle(p, r - 0.5, HOLE)
	for i in 2:  # искры, которые падают в ядро
		var u := fposmod(t / 420.0 + i * 0.5, 1.0)
		dot(b, p + Vector2.from_angle(i * 2.6 + t * 0.006) * Vector2(1, 0.6) * (r + 11 * (1 - u)), Vector2(2, 2), LIT if u > 0.5 else RIM)

static func draw(b: Battle, f: Dictionary) -> void:
	var t: float = b.clk - f.t
	if t < 0 or t > f.ms:
		return
	b.draw_set_transform(Vector2.ZERO)
	match f.w:
		"fly":
			var u: float = t / f.ms
			for i in 5:
				var w := maxf(0, u - i * 0.07)
				dot(b, f.A.lerp(f.B, w * w) + Vector2(sin(i * 3.0) * 3, 0), Vector2(3, 3), RIM if i % 2 else HOLE)
			core(b, f.A.lerp(f.B, u * u), 6, t)
		"core":
			var g: Dictionary = f.g
			var out: float = clampf((f.ms - t) / 200.0, 0, 1)
			core(b, g.p + Vector2(0, 7 + push(g, t) * g.h), roundf(6 * out) + (1 if t > g.hit and t < g.hit + 120 else 0), t)
		"drag":
			var k: float = clampf(t / f.go, 0, 1)
			var n: int = maxi(1, int(f.A.distance_to(f.B) / 3))
			var a: float = clampf((f.ms - t) / 500.0, 0, 1)
			for i in n:
				var u := i / float(n)
				if u > k:
					break
				var p: Vector2 = f.A.lerp(f.B, u)
				for s in [-7, 6]:
					dot(b, p + Vector2(s, 1 + i % 2), Vector2(4, 3), Color(HOLE, 0.62 * a))
					dot(b, p + Vector2(s, 4 + i % 2), Vector2(3, 1), Color(0.75, 0.66, 0.55, 0.35 * a))
		"land":
			land(b, f, t)
	b.draw_set_transform(Vector2.ZERO)

## трещины, пыль, трава и камешки: всё считается от времени, ни одной картинки
static func land(b: Battle, f: Dictionary, t: float) -> void:
	var g: Dictionary = f.g
	var k := push(g, t)
	var al := clampf(k * 1.4, 0, 1)
	var far: float = g.R + 0.45
	var at := func(a: float, r: float) -> Vector2:  # точка на просевшей земле: r в клетках
		var v := Vector2(cos(a) * r * 62, sin(a) * r * 54)
		return g.p + v + Vector2(0, k * depth(g, v))
	if not f.wet:
		for i in 7:  # трещины бегут от ядра
			var l: Array = g.crack[i][1]
			var n := mini(l.size(), int(clampf(t / 300.0, 0, 1) * (5 + i % 3) * g.R / 2.0))
			var p: Vector2 = at.call(g.crack[i][0], 0.10)
			for j in n:
				var q: Vector2 = at.call(l[j], 0.10 + (j + 1) * 0.26)
				var w := 3.4 - j * 0.4
				b.draw_line(p, q, Color(HOLE, 0.85 * al), maxf(2, w))
				if j < 2:
					b.draw_line(p, q, Color(RIM, 0.75 * al), 1.0)
				p = q
	for i in 14 * g.R:  # пыль тянется чёрточками к середине
		if not g.way[i]:
			continue
		var u := fposmod(t / 1150.0 + i * 0.618, 1.0)
		var a: float = i * 2.39996
		var r: float = far * (1 - u * u)
		var p: Vector2 = at.call(a, r)
		var q: Vector2 = at.call(a, r + 0.12 + 0.34 * u)
		b.draw_line(p.round(), q.round(), Color(0.80, 0.72, 0.62, 0.62 * al * sin(PI * u)), 2.0 if i % 3 else 3.0)
	for i in 13 * g.R:  # камешки и травинки ползут рывками
		if not g.rock[i]:
			continue
		var u: float = clampf(t / (g.hit + 500.0) * (0.75 + 0.5 * fposmod(i * 0.377, 1.0)), 0, 1)
		var r: float = lerpf(0.55 + (far - 0.55) * fposmod(i * 0.618, 1.0), 0.16, u * u)
		var a: float = i * 2.39996 + 0.5 * u * u
		var p: Vector2 = at.call(a, r) - Vector2(0, absf(sin(t * 0.017 + i)) * 3 * (1 - u) * minf(1, k))
		var c: Color = f.cols[i % 4]
		if i % 4 == 2 and not f.wet:  # травинка легла к ядру
			var v: Vector2 = (g.p - p).normalized() * 6
			b.draw_line(p.round(), (p + v + Vector2(0, -2)).round(), Color(c, al), 2.0)
		else:
			var s: int = 4 + i % 3
			dot(b, p - Vector2(1, 1), Vector2(s + 2, s + 1), Color(HOLE, al))
			dot(b, p, Vector2(s, s - 1), Color(c, al))
			dot(b, p, Vector2(s - 1, 1), Color(c.lightened(0.3), al))
