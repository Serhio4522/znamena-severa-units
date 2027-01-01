## Слуги богов (ветка «Боги», просьба автора 02.01.2027): правила и вид их способностей. Цифры — в art/folk/oldrules.py (X), движения — строки листа с именем R.pose.
## Общие способности (щит, закалка, латы) идут обычным путём battle.perform, здесь только те, что двигают бойцов или видны по-своему
const PW := ["hurl", "skyfall", "weave", "knell", "snip", "pounce", "snatch", "squall", "smash", "melt", "glare", "nags"]
const INK := Color("120e1c")
const THR := Color("fff0b0")
const DOOM := Color("d84a78")

static func heavy(b, q) -> bool:
	return q.u.branch in D.GIANTS or b.Bosses.on(q) or b.has(q, "solid")
static func stoned(q) -> bool:
	return q.st.any(func(s): return s.i == "stone")
## свободная клетка рядом с c, ближе к бойцу e
static func beside(b, e, c: Vector2i) -> Vector2i:
	if b.dist(e.c, c) == 1:
		return e.c
	var l: Array = b.ring(c, 1).filter(func(z): return z != c and (b.vacant(z) or z == e.c) and not b.pools.has(z))
	l.sort_custom(func(x, y): return b.xy(x).distance_to(b.xy(e.c)) < b.xy(y).distance_to(b.xy(e.c)))
	return l[0] if l.size() else Vector2i(-1, -1)
static func three(b, p: Vector2i, t: Vector2i) -> Array:
	return [t] + b.ring(t, 1).filter(func(c): return c != t and b.dist(c, p) == 1)

static func blocked(b, e, A: Dictionary, q = null) -> String:
	if A.R.pw in ["pounce", "snatch"] and q and beside(b, e, q.c).x < 0:
		return "Рядом с ним негде сесть"
	return ""
static func cells(b, e, A: Dictionary, q) -> Array:
	if A.R.pw == "weave":
		return [] if q == null or heavy(b, q) else b.men.filter(func(z): return z != q and not z.dead and not b.hidden(z, e) and not heavy(b, z) and b.dist(z.c, e.c) <= int(A.r) and not b.open_pit(z.c) and not b.open_pit(q.c)).map(func(z): return z.c)
	if q == null or heavy(b, q) or Hero.boss(q):
		return []
	return b.ring(q.c, 4).filter(func(c): return b.vacant(c) or b.open_pit(c) and b.who(c) == null)

static func hits(b, e, A: Dictionary, p: Vector2i, q, t: Vector2i) -> Array:
	var R: Dictionary = A.R
	var l: Array = []
	match R.pw:
		"hurl":
			if R.has("through"):
				for z in Hero.row(b, p, t, int(R.through)):
					var w = b.who(z[0])
					if w and b.foe(w, e):
						l.append([w, 1.0, {flat = R.flat}, l.size() * 55.0])
			else:
				l.append([q, 1.0, {flat = R.flat}, 0.0])
		"skyfall":
			l.append([q, 1.0, {flat = R.flat}, 0.0])
			for z in Hero.foes(b, e, t, 1):
				if z != q:
					l.append([z, 1.0, {flat = R.crowd}, 120.0])
		"snip":
			var weak: bool = q.hp < q.mx * R.reap and not Hero.boss(q) and not b.Bosses.on(q)
			l.append([q, 1.0, {flat = maxi(int(R.flat), q.hp + 1 if weak else 0), pierce = 1.0}, 0.0])
		"pounce", "snatch", "smash":
			l.append([q, 1.0, {flat = R.flat}, 0.0])
		"squall":
			for z in Hero.foes(b, e, p, int(A.r)):
				l.append([z, 1.0, {flat = R.flat}, b.dist(z.c, p) * 90.0])
		"melt":
			for c in three(b, p, t):
				var w = b.who(c)
				if w and b.foe(w, e):
					l.append([w, 1.0, {flat = R.flat}, 0.0])
		"nags":
			for z in Hero.foes(b, e, t, int(A.area)):
				l.append([z, 1.0, {flat = R.flat}, 80.0 * l.size()])
	return l

## насколько это выгодно компьютеру сверх урона
static func worth(b, e, A: Dictionary, q, c: Vector2i) -> Dictionary:
	match A.R.pw:
		"glare":
			var l: Array = Hero.foes(b, e, c, 2) if A.aim == "around" else [q]
			return {s = 0.3 * l.filter(func(z): return not stoned(z)).size() - 0.1}
		"knell":
			return {s = 0.45}
		"weave":  # вытаскивает вражеского стрелка к своему бойцу ближнего боя
			if q.u.range < 2:
				return {s = -1.0}
			for z in cells(b, e, A, q):
				var w = b.who(z)
				if w != e and not b.foe(w, e) and w.u.range == 1 and b.min_foe(w.c, w) > 1:
					return {s = 0.3, cell = z}
			return {s = -1.0}
		"snatch":  # уносит к своим или в воду
			var l := cells(b, e, A, q)
			if l.is_empty():
				return {s = 0.0}
			var near: Callable = func(z): return Hero.foes(b, e, z, 1).size() * 2 + (3 if b.open_pit(z) else 0)
			l.sort_custom(func(x, y): return near.call(x) > near.call(y))
			return {s = 0.1, cell = l[0]}
		"squall":
			return {s = 0.05}
	return {s = 0.0}

# ================================================================ пассивные
## страж не пускает мимо себя: враг остановился и получил удар
static func halt(b, e) -> bool:
	var stop := false
	for q in b.men.duplicate():
		var h: Array = b.arr(q, "halt")
		if h.is_empty() or q.dead or not b.foe(q, e) or b.stun(q) or b.dist(q.c, e.c) > int(h[0]) or q.h.get("halted", {}).get(e.uid, -1) == b.round_:
			continue
		if not q.h.has("halted"):
			q.h.halted = {}
		q.h.halted[e.uid] = b.round_
		stop = true
		b.pop(e.c, "down", Color("ffd36a"))
		b.reply(q, e, h[1], "не пройдёшь")
		if e.dead:
			break
	return stop
static func blood(b, e) -> float:
	var g: Array = b.arr(e, "goldblood")
	return g[1] if g.size() and e.hp < e.mx * g[0] else 0.0
static func dazzle(b, a) -> float:
	var x := 0.0
	for q in b.men:
		if not q.dead and b.foe(q, a) and b.dist(q.c, a.c) == 1:
			x = maxf(x, b.has(q, "dazzle"))
	return x
static func struck(b, a, t) -> void:
	var g: Array = b.arr(t, "goldblood")
	if g.size() and t.hp < t.mx * g[0] and not a.dead:
		b.fx.append({kind = "god", n = "gold", c = t.c, to = b.flat(a.c), z = 30.0, t = b.clk, ms = 420.0})
		b.hurt(a, g[2], t, "кровь из золота")
## молния в клинке: прыгает на врага рядом с целью
static func zap(b, a, q) -> void:
	var n: float = b.sum(a, "zap")
	if n <= 0:
		return
	var l: Array = b.men.filter(func(z): return z != q and not z.dead and b.foe(z, a) and b.dist(z.c, q.c) == 1)
	if l.size():
		Storm.zap(b, b.xy(q.c) - Vector2(0, 26), b.xy(l[0].c) - Vector2(0, 26), 300.0)
		b.noise("zap*.7")
		b.hurt(l[0], n, a, "молния")
## Назначенный час настал
static func toll(b, e, s: Dictionary) -> void:
	b.fx.append({kind = "god", n = "sun", c = e.c, z = 60.0, t = b.clk, ms = 760.0, drop = 300.0})
	b.noise("bell_dark*.8+dark_magic*.5")
	await b.wait(300)
	b.quake(e.c, 6, true)
	for q in b.men.duplicate():
		if q != e and not q.dead and not b.foe(q, e) and b.dist(q.c, e.c) == 1:
			b.hurt(q, s.v.crowd, s.by, "час настал")
	b.hurt(e, s.v.bell, s.by, "час настал")

# ================================================================ действие
## до удара: грифон уже в воздухе
static func start(b, e, A: Dictionary, q, t: Vector2i, T: float) -> void:
	match A.R.pw:
		"pounce", "snatch":
			await b.wait(170)
			b.noise("wings+hawk@.7")
			b.fx.append({kind = "god", n = "down", c = e.c, z = -6.0, t = b.clk, ms = 700.0})
			var c := beside(b, e, t)
			if c.x >= 0:
				Hero.lift(b, e, c, 120.0, maxf(200.0, T - b.clk))
		"skyfall":
			b.noise("zap*.5+zap*.4")
		"smash", "melt":
			b.noise("fire_hit*.4@.7")
## миг удара. Возвращает тех, кого задело сверх hits
static func act(b, e, A: Dictionary, q, t: Vector2i, cell: Vector2i) -> Array:
	var R: Dictionary = A.R
	var more: Array = []
	var p: Vector2 = b.flat(t)
	match R.pw:
		"hurl":
			var l: Array = Hero.row(b, e.c, t, int(R.get("through", 1)))
			var end: Vector2 = b.flat(l[-1][0]) if R.has("through") and l.size() else p
			var ms: float = b.flat(e.c).distance_to(end) / 1.1 + 60.0
			b.fx.append({kind = "god", n = "spear", c = t, z = 60.0, from = b.flat(e.c), to = end, blade = e.id == "sudya_pavshikh", t = b.clk, ms = ms * 2.2, go = ms})
			b.noise("miss_whoosh*.8+zap*.4")
			if not R.has("through"):
				await b.wait(ms)
			b.noise("stab*.7+zap*.5")
		"skyfall":
			Storm.bolt(b, b.xy(t), {h = 420.0})
			Storm.clap(b, 1.0)
			b.quake(t, 9, true)
			for z in Hero.foes(b, e, t, 1):
				if z != q:
					Storm.zap(b, b.xy(t) - Vector2(0, 10), b.xy(z.c) - Vector2(0, 20), 320.0)
		"weave":
			var w = b.who(cell)
			if w == null or heavy(b, q) or heavy(b, w):
				b.float_(q, "не сдвинуть", Color("cfd8dc"))
				return []
			b.fx.append({kind = "god", n = "thread", c = t, z = 80.0, a = q, b = w, t = b.clk, ms = 900.0})
			b.noise("harp*.7+mg_spark*.4")
			await b.wait(260)
			var was: Vector2i = q.c
			Hero.lift(b, q, w.c, 34.0, 620.0)
			Hero.lift(b, w, was, 60.0, 620.0)
			await b.wait(620)
			for z in [q, w]:
				b.snare(z)
				if R.has("st") and b.foe(z, e) and not z.dead:
					b.add_st(z, R.st, e)
		"knell":
			var l: Array = Hero.foes(b, e, e.c, int(A.r)).filter(func(z): return z != q)
			l.sort_custom(func(x, y): return b.dist(x.c, q.c) < b.dist(y.c, q.c))
			b.noise("bell_dark+dark_magic*.5")
			for z in [q] + l.slice(0, 1):
				b.fx.append({kind = "god", n = "omen", c = z.c, z = 50.0, t = b.clk, ms = 760.0})
				b.add_st(z, [["mark", 3, {bell = R.bell, crowd = R.crowd}]], e)
				b.float_(z, "час назначен", DOOM)
		"snip":
			b.fx.append({kind = "god", n = "cut", c = t, z = 60.0, from = b.flat(e.c) - Vector2(0, 30), t = b.clk, ms = 620.0})
			b.noise("light_steel*.5@1.5+string*.7@1.4")
		"pounce":
			b.quake(t, 9, true)
			b.noise("claw_hit+stone_hit*.5+wings*.5")
			b.fx.append({kind = "god", n = "down", c = t, z = 40.0, t = b.clk, ms = 760.0})
		"snatch":
			b.noise("claw_hit*.6+wings")
			if cell.x < 0 or not cell in cells(b, e, A, q):
				b.float_(q, "не поднять", Color("cfd8dc"))
				return []
			var side := beside(b, e, cell)
			Hero.lift(b, q, cell, 130.0, 820.0)
			if side.x >= 0:
				Hero.lift(b, e, side, 150.0, 980.0)
			await b.wait(820)
			b.quake(cell, 11, true)
			b.noise("stone_hit*.8+flesh_hit")
			b.fx.append({kind = "god", n = "down", c = cell, z = 40.0, t = b.clk, ms = 760.0})
			b.snare(q)
			b.soak(q, e)
			for z in Hero.foes(b, e, cell, 1):
				if z != q:
					more.append([z, 1.0, {flat = R.crowd, late = 1}, 0.0])
		"squall":
			b.noise("whirlwind*.8+wings+blow_in")
			b.fx.append({kind = "god", n = "wind", c = e.c, r = int(A.r), z = 70.0, t = b.clk, ms = 720.0})
		"smash":
			b.quake(t, 8, true)
			b.noise("blunt_hit@.8+fire_hit*.7")
			b.fx.append({kind = "god", n = "sparks", c = t, z = 50.0, t = b.clk, ms = 560.0})
		"melt":
			b.quake(t, 10, true)
			b.noise("explosion_big*.6+fire_hit+stone_hit*.5@.7")
			for c in three(b, e.c, t):
				if b.iced(c):
					continue
				b.fx.append({kind = "god", n = "sparks", c = c, z = 50.0, t = b.clk, ms = 560.0})
				b.fires = b.fires.filter(func(z): return z.c != c)
				b.fires.append({c = c, n = 2, t = b.clk, ally = e.ally})
		"glare":
			var l: Array = Hero.foes(b, e, e.c, int(A.r)) if A.aim == "around" else [q]
			b.noise("stone_hit*.6@.6+dark_magic*.5+snake_strike*.5")
			for z in l:
				b.fx.append({kind = "god", n = "gaze", c = z.c, from = b.flat(e.c) - Vector2(-8 * e.f, 44), z = 60.0, t = b.clk, ms = 640.0})
			await b.wait(260)
			for z in l:
				if not z.dead:
					b.add_st(z, R.st, e)
					b.float_(z, "окаменел" if not heavy(b, z) else "замедлен", Color("cfd8dc"))
		"nags":
			b.noise("snake_strike*.7+miss_whoosh*.6")
			b.fx.append({kind = "god", n = "knot", c = t, from = b.flat(e.c) - Vector2(0, 40), z = 70.0, t = b.clk, ms = 380.0})
			await b.wait(380)
			b.noise("snake_bite+rattle*.6")
			for c in b.ring(t, 1):
				if b.inside(c):
					b.fx.append({kind = "god", n = "snakes", c = c, z = 24.0, t = b.clk, ms = 900.0, o = p})
	return more

# ================================================================ вид
static func px(b, p: Vector2, s: float, c: Color) -> void:
	b.draw_rect(Rect2((p - Vector2(s, s) / 2).round(), Vector2(s, s).round()), c)
static func rope(b, l: PackedVector2Array, w: float, c: Color) -> void:
	b.draw_polyline(l, Color(INK, c.a), w + 3)
	b.draw_polyline(l, c, w)
static func draw(b, g: Dictionary) -> void:
	var t: float = b.clk - g.t
	if t < 0:
		return
	var u: float = clampf(t / g.ms, 0, 1)
	var p: Vector2 = b.flat(g.c)
	var fade: float = clampf((1 - u) * 3, 0, 1)
	match g.n:
		"spear":  # летит остриём вперёд, потом молнией возвращается в руку
			var a: Vector2 = g.from - Vector2(0, 32)
			var c: Vector2 = g.to - Vector2(0, 24)
			var go: bool = t < g.go
			var k: float = t / g.go if go else 1 - (t - g.go) / (g.ms - g.go)
			var q := a.lerp(c, k)
			var v := (c - a).normalized()
			if not go:
				for i in 3:
					b.draw_polyline(Storm.jag(a.lerp(c, maxf(0, k - 0.3)), q, int(t / 40.0) + i * 7), Color(0.64, 0.91, 0.98, 0.5), 2)
			for i in 6:  # искры следа
				var z := q - v * (14 + i * 9) * (1 if go else -1) + Vector2(0, sin(t * 0.05 + i * 2) * 4)
				px(b, z, 4 - i * 0.5, Color(0.64, 0.91, 0.98, 0.9 - i * 0.14))
			b.draw_set_transform(q.round(), v.angle())
			if g.blade:
				b.draw_colored_polygon(PackedVector2Array([Vector2(-14, -6), Vector2(18, -6), Vector2(28, 0), Vector2(18, 6), Vector2(-14, 6)]), INK)
				b.draw_colored_polygon(PackedVector2Array([Vector2(-12, -4), Vector2(17, -4), Vector2(25, 0), Vector2(17, 4), Vector2(-12, 4)]), Color("42455a"))
				b.draw_rect(Rect2(-10, -1, 28, 2), Color("ff6a5a"))
				b.draw_rect(Rect2(-17, -9, 5, 18), INK)
				b.draw_rect(Rect2(-16, -8, 3, 16), Color("f0c85a"))
				b.draw_rect(Rect2(-25, -2, 9, 4), Color("8a5a1e"))
			else:
				b.draw_rect(Rect2(-30, -3, 46, 6), INK)
				b.draw_rect(Rect2(-29, -2, 44, 4), Color("c8922e"))
				b.draw_rect(Rect2(-29, -2, 44, 1), Color("fff2b4"))
				b.draw_colored_polygon(PackedVector2Array([Vector2(12, -7), Vector2(20, -8), Vector2(36, 0), Vector2(20, 8), Vector2(12, 7)]), INK)
				b.draw_colored_polygon(PackedVector2Array([Vector2(14, -5), Vector2(20, -6), Vector2(33, 0), Vector2(20, 6), Vector2(14, 5)]), Color("d0d0cc"))
				b.draw_colored_polygon(PackedVector2Array([Vector2(14, -4), Vector2(20, -5), Vector2(31, 0)]), Color("fffdf2"))
			b.draw_set_transform(Vector2.ZERO)
		"thread":  # нити между двумя бойцами: натянулись, переплелись, растаяли
			var a: Vector2 = b.pos_of(g.a) - Vector2(0, 30)
			var c: Vector2 = b.pos_of(g.b) - Vector2(0, 30)
			var n := (c - a).orthogonal().normalized()
			for i in 3:
				var l := PackedVector2Array()
				for j in 13:
					var z := j / 12.0
					l.append(a.lerp(c, z) + n * sin(z * PI) * sin(z * 9.0 + t * 0.012 + i * 2.1) * 12)
				rope(b, l, 2, Color(THR if i else Color("f0c85a"), fade))
			for q in [a, c]:
				for i in 6:
					var r: float = i * TAU / 6 + t * 0.008
					px(b, q + Vector2(cos(r) * 20, sin(r) * 20), 4, Color(THR, fade))
		"omen", "sun":  # чёрное солнце: знак над головой, потом оно падает
			var k := clampf(t / g.drop, 0, 1) if g.n == "sun" else 0.0
			var q := p - Vector2(0, 92 - 78 * k * k)
			var r: float = 15.0 * clampf(t / 160.0, 0, 1) * (1.0 if g.n == "omen" or t < g.drop else 1 - (t - g.drop) / (g.ms - g.drop))
			if g.n == "sun" and t > g.drop:
				var z: float = (t - g.drop) / (g.ms - g.drop)
				for i in 14:
					var a := i * TAU / 14
					px(b, p + Vector2(cos(a) * 44 * z, sin(a) * 22 * z - sin(z * PI) * 18), 8 * (1 - z) + 2, INK if i % 2 else DOOM)
			if r > 1:
				for i in 10:
					var a := i * TAU / 10 + t * 0.003
					var v := Vector2(cos(a), sin(a))
					b.draw_colored_polygon(PackedVector2Array([q + v.orthogonal() * 4 + v * r * 0.8, q + v * (r + 9), q - v.orthogonal() * 4 + v * r * 0.8]), Color(DOOM, fade))
				b.draw_circle(q, r + 1, Color(INK, fade))
				b.draw_circle(q, r - 2, Color(0.11, 0.1, 0.16, fade))
				b.draw_polyline(PackedVector2Array([q + Vector2(-r * 0.5, 0), q + Vector2(0, -r * 0.35), q + Vector2(r * 0.5, 0), q + Vector2(0, r * 0.35), q + Vector2(-r * 0.5, 0)]), Color("f490a0", fade), 2)
				px(b, q, 4, Color("ff8aa8", fade))
		"cut":  # нить от врага, её перерезают
			var c := p - Vector2(0, 30)
			var m: Vector2 = g.from.lerp(c, 0.55)
			var off := clampf((t - 90) / 420.0, 0, 1)
			for s in [[c, 1.0], [g.from, -1.0]]:
				var l := PackedVector2Array()
				for j in 8:
					var z: float = j / 7.0 * (1 - off * 0.75)
					l.append(s[0].lerp(m, z) + Vector2(0, sin(z * 7 + t * 0.02) * 5 + off * z * 26))
				rope(b, l, 2, Color(THR, fade))
			if t < 260:
				for i in 8:
					var a := i * TAU / 8
					px(b, m + Vector2(cos(a), sin(a)) * (4 + t * 0.09), 4, Color.WHITE)
		"down":  # перья и пыль
			for i in 12:
				var a := i * TAU / 12 + 0.3
				var z := p + Vector2(cos(a) * (14 + 40 * u) + sin(t * 0.008 + i) * 5, sin(a) * 18 * u - 34 * u * (1 - u) * 2 + 8)
				if i % 2:
					b.draw_circle(z, 7 * (1 - u) + 2, Color(0.75, 0.7, 0.66, 0.45 * fade))
				else:
					b.draw_set_transform(z.round(), a + t * 0.004)
					b.draw_rect(Rect2(-6, -2, 12, 5), Color(INK, fade))
					b.draw_rect(Rect2(-5, -1, 10, 3), Color("9c7c8c", fade))
					b.draw_rect(Rect2(-5, 0, 10, 1), Color("e4d4dc", fade))
					b.draw_set_transform(Vector2.ZERO)
		"wind":  # дуги ветра расходятся от крыльев
			for i in 9:
				var a := i * TAU / 9 + 0.2
				var r: float = (20 + 62 * g.r * u) * (0.85 + 0.15 * sin(i * 3.0))
				var l := PackedVector2Array()
				for j in 7:
					var w := a + (j - 3) * 0.09
					l.append(p + Vector2(cos(w) * r, sin(w) * r * 0.8 - 14) + Vector2(0, sin(j * 1.1 + t * 0.02) * 3))
				b.draw_polyline(l, Color(0.1, 0.12, 0.2, 0.5 * fade), 6)
				b.draw_polyline(l, Color(0.9, 0.95, 1.0, 0.9 * fade), 3)
				if i % 3 == 0:
					b.draw_set_transform((p + Vector2(cos(a) * r, sin(a) * r * 0.8 - 20)).round(), a + t * 0.01)
					b.draw_rect(Rect2(-6, -2, 12, 5), Color(INK, fade))
					b.draw_rect(Rect2(-5, -1, 10, 3), Color("c8b4c0", fade))
					b.draw_set_transform(Vector2.ZERO)
		"sparks":  # раскалённые брызги
			for i in 16:
				var a := i * TAU / 16 + 0.1
				var s := 0.6 + (i * 7 % 5) * 0.16
				var z := p + Vector2(cos(a) * 46 * u * s, sin(a) * 20 * u * s - sin(u * PI) * (30 + i * 11 % 30) * s + 4)
				px(b, z, 7 * (1 - u) + 2, Color(INK, fade))
				px(b, z, 5 * (1 - u) + 1, [Color("ffe08a"), Color("ff9a2a"), Color("ec5a1c")][i % 3])
			for i in 5:
				b.fx_at(b, "fire_s", int(t / 60.0) + i, p + Vector2((i - 2) * 11, 8 - absi(i - 2) * 3), Color(1, 1, 1, fade))
		"gaze":  # взгляд: две полосы света тянутся к врагу и рассыпаются каменной пылью
			var c := p - Vector2(0, 28)
			var k := clampf(t / 200.0, 0, 1)
			for s in [-3, 3]:
				var l := PackedVector2Array()
				for j in 9:
					var z := j / 8.0 * k
					l.append(g.from.lerp(c, z) + Vector2(0, s + sin(z * 16 - t * 0.03) * 3))
				b.draw_polyline(l, Color(INK, 0.6 * fade), 5)
				b.draw_polyline(l, Color("c0f060", fade), 2)
			if t > 200:
				var z: float = (t - 200) / (g.ms - 200)
				for i in 12:
					var a := i * TAU / 12
					px(b, p + Vector2(cos(a) * 26, 14 - 62 * z + sin(a) * 9), 6 - i % 3, [Color("7e828a"), Color("a8acb2"), Color("565a62")][i % 3] * Color(1, 1, 1, fade))
		"gold":  # золото брызжет из трещин
			for i in 9:
				var z: Vector2 = (p - Vector2(0, 30)).lerp(g.to - Vector2(0, 26), u) + Vector2(sin(i * 2.4) * 16 * (1 - u), cos(i * 1.7) * 14 - sin(u * PI) * 16)
				px(b, z, 7 - i % 3, INK)
				px(b, z, 5 - i % 3, Color("fff2b4") if i % 2 else Color("f0c85a"))
		"knot":  # клубок змей летит и крутится
			var q: Vector2 = g.from.lerp(p - Vector2(0, 8), u) - Vector2(0, sin(u * PI) * 56)
			for i in 6:
				var a := i * TAU / 6 + t * 0.014
				worm(b, q + Vector2(cos(a), sin(a)) * 3, a, 15, t, i)
		"snakes":  # расползаются от места падения, кусают и уходят
			for i in 2:
				var d: Vector2 = (p - g.o).normalized() if p != g.o else Vector2(1, 0).rotated(i * PI)
				var q: Vector2 = g.o.lerp(p, clampf(u * 1.8, 0, 1)) + d.orthogonal() * (i * 22 - 11) + d * 16 * u
				worm(b, q + Vector2(0, 8), d.angle() + sin(t * 0.01 + i) * 0.3, 22, t, i, fade)
static func worm(b, q: Vector2, a: float, L: float, t: float, i: int, fade := 1.0) -> void:
	var v := Vector2(cos(a), sin(a))
	var l := PackedVector2Array()
	for j in 7:
		l.append(q - v * (j - 3) * L / 6.0 + v.orthogonal() * sin(j * 1.3 + t * 0.018 + i * 2) * 3.5)
	var c: Color = [Color("c84a2c"), Color("4c9a5c"), Color("8a62bc")][i % 3]
	b.draw_polyline(l, Color(INK, fade), 7)
	b.draw_polyline(l, Color(c, fade), 4)
	px(b, l[0], 9, Color(INK, fade))
	px(b, l[0], 7, Color(c, fade))
	px(b, l[0] + v * 2, 2, Color("f4ffc8", fade))
