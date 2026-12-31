class_name Storm
## Гроза: разряд, туча, буря и ливень. И куски земли, которые вырывает маг пространства.
## Те же формулы на странице «Тест способностей»: art/hero/powers_storm.js и tear() в powers_mag.js

const VOLT := [Color("ffffff"), Color("c8f0ff"), Color("7cbcff"), Color("4a78ec")]
const ZAPS := {hero_mag_zemlya = 0.9, hero_mag_kamen = 1.05, hero_mag_zemletryaseniya = 1.3, hero_mag_golemy = 0.9, hero_mag_khran_gor = 1.15}  # чья обычная атака — молния
const TEARS := {hero_mag_prostranstvo = 1, hero_mag_zemlya_hoz = 1}  # чья обычная атака — ком земли из соседней клетки
## где бывает дождь: под открытым небом и не в замке. В горе, в зале, в логовах и на снегу его нет
const RAINY := ["village", "meadow", "farm", "camp", "forest", "glade", "autumn", "grave", "cliff", "swamp", "bridge", "vale", "vwood", "vcamp", "vquarry"]
const SOIL := {court = "stone", hall = "stone", scourt = "stone", siege = "stone", ssiege = "stone", crypt = "stone", cave = "stone", mine = "stone", cliff = "stone", grave = "earth", snow = "snow", icelair = "ice", lava = "stone", vyard = "stone", vice = "stone", vthrone = "stone", vforge = "stone", vcave = "stone", vquarry = "stone", varena = "stone", vgate = "snow", vsnow = "snow", mire = "mud"}

static func raining(b: Battle) -> bool:
	return b.ground_plan.get("rain", false)
## маг грозы на поле: под открытым небом в половине боёв идёт дождь. Решает зерно поля, поэтому повтор боя такой же
static func sky(b: Battle) -> void:
	if raining(b) or not b.ground_plan.get("kind", "") in RAINY or not b.men.any(func(e): return b.arr(e, "gale").size() > 0):
		return
	b.ground_plan.rain = absi(hash([b.ground_plan.get("seed", 0), "дождь"])) % 2 == 0
## Великая буря приносит дождь с собой
static func pourdown(b: Battle) -> void:
	if raining(b) or not b.ground_plan.get("kind", "") in RAINY:
		return
	b.ground_plan.rain = true
	var fld: Node = b.get_parent().get("fld") if b.is_inside_tree() else null
	if fld and not b.fast:
		fld.pour()
	b.say("Начался дождь")

# ================================================================ правила
## раз в три раунда в дождь молния бьёт возле врагов. Своих не трогает
static func new_round(b: Battle) -> void:
	if not raining(b):
		return
	for e in b.men.duplicate():
		var r := b.arr(e, "gale")
		if r.is_empty() or e.dead or e.gone or b.round_ % int(r[1]):
			continue
		var l := Hero.foes(b, e, e.c, 99)
		if l.is_empty():
			continue
		var c: Vector2i = b.ring(l.pick_random().c, 1).pick_random()
		bolt(b, b.xy(c), {x = 34.0, h = 330.0, k = 1.7})
		b.quake(c, 12, true)
		clap(b, 1.1)
		for q in Hero.foes(b, e, c, 1):
			b.hit_on(e, q, {x = r[2], area = 1})
			jolt(b, q)
## обычная атака перескакивает на соседей цели
static func forks(b: Battle, a: Battle.F, t: Battle.F) -> void:
	var r := b.arr(a, "fork")
	if r.is_empty() or a.dead:
		return
	var l := Hero.foes(b, a, t.c, 2).filter(func(q): return q != t)
	l.sort_custom(func(x, y): return b.dist(x.c, t.c) < b.dist(y.c, t.c))
	var i := 0
	for q in l.slice(0, int(r[0])):
		zap(b, Hero.mid(b, t), Hero.mid(b, q), 280.0, {k = 0.8, tw = 1, at = i * 35.0})
		Hero.prop(b, "mag_zaphit", Hero.mid(b, q), {k = 0.8, d = 40.0})
		i += 1
		b.hit_on(a, q, {x = r[1], area = 1})
static func jolt(b: Battle, q: Battle.F) -> void:
	if not q.dead:
		q.fling = {k = "shiver", t = b.clk, ms = 430.0, v = Vector2.ZERO}
static func clap(b: Battle, k := 1.0) -> void:
	b.noise("lightning_strike*%.2f+quake*%.2f" % [0.8 * k, 0.25 * k])

## способность собирается: туча встаёт до удара. l — [[кто, доля, что ещё, через сколько мс]], T — миг удара
static func cast(b: Battle, e: Battle.F, R: Dictionary, t: Vector2i, l: Array, T: float) -> void:
	if b.fast:
		return
	var g := b.xy(t)
	var z0 := b.xy(Vector2i.ZERO).y
	match R.pw:
		"strike":
			b.fx.append({kind = "storm", w = "puff", p = g, c = Vector2i.ZERO, z = g.y - z0 + 60, t = b.clk, ms = T - b.clk + 560, up = maxf(160, (T - b.clk) * 0.7)})
			pour(b, g, 34, T - b.clk + 420, 104, b.clk)
			b.noise("whirlwind*.3@.7")
		"cloud":
			thunder(b, g, 88, 2300, l.map(func(z): return [z[3], (b.xy(z[0].c) - g) * Vector2(1, 1.9)]), T, 118)
			b._later(T - b.clk, "whirlwind*.5@.7")
		"tempest":
			if l.is_empty():
				return
			g = l.reduce(func(s, z): return s + b.xy(z[0].c), Vector2.ZERO) / l.size()
			var wide: float = clampf(l.reduce(func(m, z): return maxf(m, absf(b.xy(z[0].c).x - g.x) + 70), 0.0), 150, 215)
			var end: float = l[-1][3] + 420
			thunder(b, g, wide, end + 900, l.map(func(z): return [z[3], (b.xy(z[0].c) - g) * Vector2(1, 1.9)]) + [[end, Vector2.ZERO]], T, 150)
			b._later(T - b.clk, "whirlwind*.8@.5+ice_blizzard*.4@.6")
			var ps: Array = l.map(func(z): return b.xy(z[0].c))
			for i in ps.size():  # под конец все молнии разом
				var p: Vector2 = ps[i]
				zap(b, Vector2(g.x + (p.x - g.x) * 0.4, g.y - 150), p - Vector2(0, 8), 380.0, {at = T + end - b.clk + i * 20})
				b.fx.append({kind = "prop", n = "mag_zapfoot", p = p, c = Vector2i.ZERO, z = p.y - z0 - 10, d = -10.0, t = T + end + i * 20, ms = b.fxd.mag_zapfoot.at.size() * 1000.0 / b.fxd.mag_zapfoot.fps})
			b._later(T + end - b.clk, "lightning_strike+quake*.3")
			b.quake(e.c, 14, true, T + end - b.clk)
## молния способности попала
static func hit(b: Battle, R: Dictionary, q: Battle.F, at: Vector2) -> void:
	bolt(b, at, {strike = {h = 116.0, x = 6.0, k = 1.5}, cloud = {h = 112.0, x = 8.0}, tempest = {h = 150.0, x = 12.0 if randf() < 0.5 else -12.0}}[R.pw])
	clap(b, 1.0 if R.pw == "strike" else 0.75)
	jolt(b, q)

# ================================================================ что видно
static func zap(b: Battle, A: Vector2, B: Vector2, ms := 300.0, o := {}) -> void:
	if not b.fast:
		b.fx.append({kind = "storm", w = "zap", A = A, B = B, c = Vector2i.ZERO, z = maxf(A.y, B.y) - b.xy(Vector2i.ZERO).y + 44, t = b.clk + o.get("at", 0.0), ms = ms, k = o.get("k", 1.0), tw = o.get("tw", 2), s = randi() % 97})
static func bolt(b: Battle, g: Vector2, o := {}) -> void:
	if b.fast:
		return
	b.fx_load()
	zap(b, g + Vector2(o.get("x", 30.0), -o.get("h", 250.0)), g - Vector2(0, 2), 330.0, {k = o.get("k", 1.35)})
	Hero.prop(b, "mag_zapfoot", g + Vector2(0, 2), {d = -10.0, k = o.get("k", 1.35) * 0.85})
	Hero.prop(b, "mag_zaphit", g - Vector2(0, 24), {d = 46.0})
static func pour(b: Battle, g: Vector2, R: float, ms: float, H: float, t: float) -> void:
	var z0 := b.xy(Vector2i.ZERO).y
	b.fx.append({kind = "storm", w = "shade", p = g, R = R, c = Vector2i.ZERO, z = g.y - z0 - 60, t = t, ms = ms})
	b.fx.append({kind = "storm", w = "pour", p = g, R = R, H = H, c = Vector2i.ZERO, z = g.y - z0 + R * 0.6 + 30, t = t, ms = ms})
static func thunder(b: Battle, g: Vector2, R: float, ms: float, hot: Array, t: float, H: float) -> void:
	b.fx_load()
	b.fx.append({kind = "storm", w = "gale", p = g - Vector2(0, H), R = R, hot = hot, seed = randf() * 40, c = Vector2i.ZERO, z = g.y - b.xy(Vector2i.ZERO).y + R * 0.6 + 36, t = t, ms = ms})
	pour(b, g, R, ms, H - 8, t)

## ломаная молнии: середина каждого куска уходит вбок, чем мельче кусок, тем меньше
static func jag(A: Vector2, B: Vector2, s: int) -> PackedVector2Array:
	var P: Array = [A, B]
	var L := A.distance_to(B)
	var w := minf(46, L * 0.24)
	var n := 1
	while L / (P.size() - 1) > 13:
		var Q: Array = [P[0]]
		for i in range(1, P.size()):
			var a: Vector2 = P[i - 1]
			var c: Vector2 = P[i]
			var r := sin(n * 12.9898 + s * 78.233) * 43758.5453
			n += 1
			Q.append((a + c) / 2 + (c - a).normalized().orthogonal() * -(r - floorf(r) - 0.5) * w)
			Q.append(c)
		P = Q
		w *= 0.56
	return PackedVector2Array(P.map(func(p): return p.round()))
static func spark(b: Battle, P: PackedVector2Array, k: float, a := 1.0) -> void:
	if P.size() < 2:
		return
	b.draw_polyline(P, Color(VOLT[3], 0.28 * a), 8 * k)
	b.draw_polyline(P, Color(VOLT[2], 0.9 * a), maxf(1, 4.4 * k))
	b.draw_polyline(P, Color(VOLT[0], a), maxf(1, 1.8 * k))

static func draw(b: Battle, g: Dictionary) -> void:
	var t: float = b.clk - g.t
	if t < 0 or t > g.ms:
		return
	b.draw_set_transform(Vector2.ZERO)
	match g.w:
		"zap":  # три раза перескакивает на новый путь, от ствола отходят ветки
			var f := int(t / 75.0)
			var u: float = t / g.ms
			var al := 0.35 if u > 0.55 and f % 2 else 1.0
			if g.get("f", -1) != f:
				g.f = f
				g.P = jag(g.A, g.B, g.s + f * 5)
				g.tws = []
				for j in g.tw:
					var i := int(g.P.size() * (0.3 + 0.27 * j))
					var p: Vector2 = g.P[i]
					var q: Vector2 = g.P[mini(i + 1, g.P.size() - 1)]
					var way := (q - p).angle() + (0.75 if j % 2 else -0.75)
					g.tws.append(jag(p, p + Vector2.from_angle(way) * (26 + 9 * j) * g.k, g.s + f + j))
			for P in g.tws:
				spark(b, P, g.k * 0.5, al)
			spark(b, g.P, g.k * (1 - 0.45 * u), al)
		"puff":  # маленькая туча над одной целью
			var k: float = smoothstep(0.0, 1.0, t / g.up) * smoothstep(0.0, 1.0, (g.ms - t) / 220.0)
			b.fx_at(b, "mag_cloud", int(t / 105.0), g.p - Vector2(0, 122 + 12 * (1 - k)), Color(1, 1, 1, k))
		"shade":
			var a: float = clampf(t / 350.0, 0, 1) * clampf((g.ms - t) / 350.0, 0, 1)
			b.draw_set_transform(g.p, 0, Vector2(1.02, 0.56))
			b.draw_circle(Vector2.ZERO, g.R, Color(0.043, 0.055, 0.118, 0.34 * a))
			b.draw_set_transform(Vector2.ZERO)
		"pour":
			var a: float = clampf(t / 350.0, 0, 1) * clampf((g.ms - t) / 350.0, 0, 1)
			for i in roundi(g.R * 0.42):
				var q := fposmod(i * 0.618, 1.0) * TAU
				var r: float = sqrt(fposmod(i * 0.377 + 0.03, 1.0)) * g.R * 0.94
				var x: float = g.p.x + cos(q) * r
				var y: float = g.p.y + sin(q) * r * 0.54
				var u := fposmod(t * 0.0031 + i * 0.29, 1.0)
				var c := Color(Color("7ca4d8"), 0.6 * a) if i % 3 else Color(Color("c8e4ff"), 0.85 * a)
				var p := Vector2(x + (1 - u) * 13, y - g.H * (1 - u)).round()
				b.draw_line(p, p + Vector2(-4, 16), c, 1.0)
				if u < 0.3:
					var s := u / 0.3
					b.draw_rect(Rect2(roundf(x - 1 - 4 * s), roundf(y), roundf(2 + 8 * s), 1), Color(c, a * (1 - s) * 0.8))
		"gale":
			gale(b, g, t)
		"lump":
			lump(b, g, t)
	b.draw_set_transform(Vector2.ZERO)

## буря из клубов: каждый сам клубится, все идут вихрем к глазу, у края рождаются новые. Возле вспышки клуб загорается
static func gale(b: Battle, g: Dictionary, t: float) -> void:
	var hot := 0.0
	var core := Vector2.ZERO
	for h in g.hot:
		var d: float = t - h[0]
		if d > -60 and d < 260:
			var z := 1 + d / 60 if d < 0 else 1 - d / 260
			if z > hot:
				hot = z
				core = h[1]
	if hot == 0:
		var f := int(t / 90.0)
		if f * 7 % 11 < 2:
			hot = 0.45
			core = Vector2(sin(f * 2.3), cos(f * 1.7)) * g.R * 0.6
	var gr: float = smoothstep(0.0, 1.0, t / 620.0) * smoothstep(0.0, 1.0, (g.ms - t) / 420.0)
	var al := clampf(gr * 1.6, 0, 1)
	var tick := int(t / 50.0)
	var R: float = g.R
	if g.get("tick", -1) != tick:  # клубы переставляются двадцать раз в секунду: глазу хватает, а телефону легче
		g.tick = tick
		var tt := tick * 0.05
		var l: Array = []
		var n := roundi(R * 0.2) + 30
		for i in n:
			var h := fposmod(i * 0.618 + 0.13 * g.seed, 1.0)
			var u := fposmod(tt * (0.10 + 0.05 * h) + i / float(n), 1.0)
			var r: float = (1.06 - 0.86 * u) * R * (0.35 + 0.65 * gr)
			var a := i * 2.39996 + tt * (0.5 + 1.5 * u * u) + (2.2 if R > 120 else 0.6) * u
			var k := smoothstep(0.0, 1.0, u * 6) * smoothstep(0.0, 1.0, (1 - u) * 5)
			if k > 0.05:
				l.append([Vector2(cos(a) * r, sin(a) * r * 0.46 - (1 - u) * R * 0.02 + u * R * 0.10), k, i])
		l.sort_custom(func(x, y): return x[0].y < y[0].y)
		g.l = l
	var o: Vector2 = (g.p - Vector2(0, 14 * (1 - gr))).round()
	b.draw_set_transform(o + Vector2(0, R * 0.07), 0, Vector2(1, 0.45))
	b.draw_circle(Vector2.ZERO, R * 0.62 * gr, Color(0.047, 0.063, 0.125, 0.96 * al))
	b.draw_set_transform(o)
	for q in g.l:
		var p: Vector2 = q[0]
		var d: float = pow(p.x - core.x, 2) + pow((p.y - core.y * 0.5) * 2, 2)
		var lit: bool = hot > 0.25 and d < pow(R * 0.62 * hot, 2)
		var size: String = ("l" if q[2] % 3 else "m") if R > 120 else ("m" if q[2] % 3 else "s")
		b.fx_at(b, "mag_puff_" + size + ("z" if lit else "d" if p.y > R * 0.16 else ""), int(tick * 0.35 + q[2] * 1.7), p, Color(1, 1, 1, minf(1, q[1] * 1.5) * al))

# ================================================================ маг пространства
## из какой клетки вырвать кусок: свободная, рядом с магом и по пути к врагу. Из-под себя никогда
static func dig(b: Battle, e: Battle.F, t: Vector2i, skip := []) -> Vector2i:
	var v := (b.flat(t) - b.flat(e.c)).normalized()
	for r in range(1, 4):
		var l: Array = b.ring(e.c, r).filter(func(c): return b.dist(c, e.c) == r and b.who(c) == null and c != t and not c in skip and not b.stones.has(c) and not b.walls.any(func(w): return w.c == c))
		if l.size():
			l.sort_custom(func(x, y): return (b.flat(x) - b.flat(e.c)).normalized().dot(v) > (b.flat(y) - b.flat(e.c)).normalized().dot(v))
			return l[0]
	return t
## из чего эта клетка: вода остаётся водой, лава лавой, снег снегом
static func soil(b: Battle, c: Vector2i) -> String:
	if Hero.flooded(b, c):
		return "water"
	if b.pools.has(c):
		return {bog = "mud", lava = "lava"}.get(b.pit(), "water")
	return SOIL.get(b.ground_plan.get("kind", ""), "earth")
## кусок поднимается из клетки src и в миг T летит в q. big — целый гекс
static func tear(b: Battle, e: Battle.F, to: Vector2i, T: float, o := {}) -> void:
	if b.fast:
		return
	b.fx_load()
	var src: Vector2i = o.get("src", dig(b, e, to))
	var p := b.xy(src)
	var m := soil(b, src)
	var big: bool = o.has("big")
	var fl: float = o.get("ms", 430.0)
	var z0 := b.xy(Vector2i.ZERO).y
	if m in ["water", "lava"]:
		Hero.prop(b, "mag_spray" if m == "water" else "shards_stone", p, {d = 6.0})
	else:
		b.fx.append({kind = "prop", n = "pit" if big else "pit_s", p = p - Vector2(0, 8), c = Vector2i.ZERO, z = p.y - z0 - 62, d = -62.0, i = 0, t = b.clk + 60, ms = T - b.clk + fl + (2300.0 if big else 1100.0)})
	b.fx.append({kind = "storm", w = "lump", n = o.get("n", ("mag_chunk_" if big else "mag_lump_") + m), p = p, to = b.xy(to) - Vector2(0, 12), up = o.get("up", 78.0), T0 = maxf(60, T - b.clk - 60), fl = fl, f = e.f, big = big, huge = o.has("huge"), col = {water = Color("54c4dc"), lava = Color("ff9040"), snow = Color("dcecf8"), ice = Color("a8dcf4"), stone = Color("8a8a94")}.get(m, Color("7f5f40")), c = Vector2i.ZERO, z = maxf(p.y, b.xy(to).y) - z0 + 40, t = b.clk + 60, ms = maxf(60, T - b.clk - 60) + fl})
static func lump(b: Battle, g: Dictionary, t: float) -> void:
	var p: Vector2 = g.p
	var r := 0.0
	var w := 1.0 if g.big else 0.75
	var h := 28.0 if g.big else 16.0
	if t < g.T0:
		var k := smoothstep(0.0, 1.0, t / g.T0)
		b.draw_set_transform(p + Vector2(0, 2), 0, Vector2(1, 0.4))
		b.draw_circle(Vector2.ZERO, 26 * (1 - 0.4 * k) * w, Color(0.03, 0.05, 0.08, 0.3))
		b.draw_set_transform(Vector2.ZERO)
		for i in 7:  # осыпается
			b.draw_rect(Rect2((p + Vector2(sin(i * 4) * 18 * w, (fposmod(t * 0.0016 + i / 7.0, 1.0) - 1) * g.up * k)).round(), Vector2(3, 3)), g.col)
		p += Vector2(sin(t * 0.05) * 2 * (1 - k), -g.up * k)
		r = sin(t * 0.012) * 0.12 * k
	else:
		var k: float = (t - g.T0) / g.fl
		var q := p - Vector2(0, g.up)
		b.draw_set_transform(Vector2(lerpf(p.x, g.to.x, k), lerpf(p.y, g.to.y + 12, k)), 0, Vector2(1, 0.4))
		b.draw_circle(Vector2.ZERO, 14 + 10 * k, Color(0.03, 0.05, 0.08, 0.3))
		p = Vector2(lerpf(q.x, g.to.x, k), lerpf(q.y, g.to.y, k * k))
		r = k * 2.6 * g.f
	b.draw_set_transform((p - Vector2(0, h)).round(), r, Vector2.ONE * (1.25 if g.huge else 1.0))
	b.fx_at(b, g.n, int(t / 120.0), Vector2(0, h))
## крит мага пространства: три кома из трёх разных клеток
static func three(b: Battle, e: Battle.F, q: Battle.F, T: float) -> void:
	var used: Array = []
	for i in 3:
		var c := dig(b, e, q.c, used)
		used.append(c)
		tear(b, e, q.c, maxf(b.clk + 200, T - 300 + i * 130), {src = c, ms = 300.0, up = 74.0 + i * 14})
		Crit.after(b, T + i * 130, func():
			Hero.prop(b, "shards_stone", Hero.mid(b, q), {k = 0.9 + 0.2 * i, d = 40.0})
			b.quake(q.c, 8 + 4 * i, true)
			b.noise("stone_hit@%.1f" % (1.1 - 0.1 * i)))
	Crit.after(b, T + 260, func(): Hero.prop(b, "wave_dust", b.xy(q.c), {d = -16.0}))
