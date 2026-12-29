class_name Holy
extends RefCounted
## Чудеса Церкви: что появляется у цели при критическом ударе (строки ce_* в crit.gd) и ноты Певчего и Регента.
## Картинки рисует ../znamena-severa-units/art/holy.py

static func go(b: Battle, e: Battle.F, q: Battle.F, z: Array, T: float) -> void:
	var foot: Vector2 = b.xy(q.c)
	var mid := foot - Vector2(0, 26)
	var t: float = maxf(b.clk, T + z[1])
	match z[0]:
		"holy":  # картинка целиком у ног цели: крест, серафим, гриб
			b.fx.append({kind = "crit", n = z[2], c = q.c, z = 5.0, t = t, rot = 0.0, p = foot + Vector2(0, z[4]), f = e.f, s = z[5] if z.size() > 5 else 1.0, ms = float(z[3])})
		"beam":
			b.fx.append({kind = "pillar", c = q.c, z = 3.0, t = t, ms = float(z[2])})
		"spores":
			b.fx.append({kind = "spores", c = q.c, z = 6.0, p = mid + Vector2(randf_range(-10, 10), -14), t = t, ms = 850})
		"sword":
			b.fx.append({kind = "fall", n = "holysword", c = q.c, z = z[3] + 4.0, p = foot + Vector2(z[2], z[3] - 6), t = t - 200, drop = 200.0, ms = 1000.0, slant = 0.0})
		"sun":
			b.fx.append({kind = "holy", w = "sun", c = q.c, z = 30.0, p = foot + Vector2(0, -122), t = T - 460, ms = float(z[2]), hit = 460.0})
		"archangel":
			b.fx.append({kind = "holy", w = "archangel", c = q.c, z = 30.0, p = mid + Vector2(0, 4), f = e.f, t = T - 520, ms = 1050.0, hit = 520.0})
		"belldrop":
			b.fx.append({kind = "holy", w = "bell", c = q.c, z = 30.0, p = foot + Vector2(0, 6), t = T - 380, ms = 1450.0, hit = 380.0})
		"ringfire":
			for s in [-1, 1]:  # дальняя половина кольца за врагом, ближняя перед ним
				b.fx.append({kind = "holy", w = "ringfire", c = q.c, z = 16.0 * s, p = foot, side = s, t = T - 600, ms = 1150.0, hit = 600.0})
		"firepath":
			b.fx.append({kind = "holy", w = "firepath", c = q.c, z = -12.0, p0 = b.xy(e.c), p = foot, t = T - 620, ms = 1200.0, hit = 200.0})
		"toll":
			b.fx.append({kind = "holy", w = "toll", c = q.c, z = 12.0, p = mid, n = int(z[2]), col = Color(z[3] if z.size() > 3 else "ffe28a"), t = t, ms = 420.0 + 110.0 * z[2]})
			if b.xy(q.c) and not q.fling.size():
				q.fling = {k = "shiver", t = t, ms = 420.0, v = Vector2.ZERO}
		"saints":
			b.fx.append({kind = "holy", w = "saints", c = q.c, z = 26.0, p = foot, n = int(z[3]), t = T - 420, ms = float(z[2]), hit = 420.0})

## ноты летят от рта по дуге и лопаются звоном на враге, его трясёт
static func song(b: Battle, e: Battle.F, q: Battle.F, T: float, loud: bool) -> void:
	var gold: bool = e.id == "ce_regent_khora"
	var p0: Vector2 = b.pos_of(e) + Vector2(8 * e.f, -32)
	var p1: Vector2 = b.xy(q.c) - Vector2(0, 30)
	var n := 7 if loud and gold else 5 if loud else 4  # у Певчего (тир 2) нот немного, хор Регента богаче
	for i in n:
		b.fx.append({kind = "holy", w = "note", c = q.c, z = 34.0, n = "note_gold" if gold else "note_ice", i = i, p0 = p0, p = p1 + Vector2(i * 37 % 29 - 14, i * 23 % 25 - 14), t = T - 330 + i * 75, hit = 330.0, ms = 620.0, big = 1.35 if loud and gold else 1.1 if loud else 1.0, h = 26.0 + i % 3 * 13})
		b._later(maxf(0, T + i * 75 - b.clk), "gold_hit*.35@%.2f" % ([1.5, 1.68, 1.89, 2.0, 2.25, 1.89, 2.5][i % 7] * (0.7 if gold else 1.0)))
	if not loud:
		b.fx.append({kind = "holy", w = "toll", c = q.c, z = 12.0, p = p1, n = 2, col = Color("ffe28a") if gold else Color("bff6ff"), t = T, ms = 520.0})
	Crit.after(b, T, func(): if not q.dead: q.fling = {k = "shiver", t = b.clk, ms = 480.0, v = Vector2.ZERO})

static func fling(g: Dictionary, u: float) -> Vector2:
	match g.k:
		"back":  # отлетел от удара и вернулся на место
			return -g.v * 30.0 * (sin(PI * 0.5 * u / 0.25) if u < 0.25 else 1.0 - smoothstep(0.35, 1.0, u)) + Vector2(0, -12.0 * sin(PI * minf(1, u * 2.6)))
		"shiver":
			return Vector2(roundf(sin(u * 58.0) * 5.0 * (1 - u)), 0)
		"hop":  # дёрнулся вверх от удара снизу
			return -g.v * 5.0 * sin(PI * u) + Vector2(0, -13.0 * sin(PI * pow(u, 0.6)))
		"nudge":  # качнулся назад
			return -g.v * 10.0 * sin(PI * pow(u, 0.5))
	return Vector2.ZERO

static func ring(b: Battle, p: Vector2, r: float, col: Color, a: float, w := 4.0) -> void:
	b.draw_arc(p, r, 0, TAU, 40, Color(0.10, 0.07, 0.14, a * 0.55), w + 3)
	b.draw_arc(p, r, 0, TAU, 40, Color(col, a), w)
	b.draw_arc(p, r - 1, PI * 1.05, PI * 1.6, 14, Color(1, 1, 1, a), w * 0.5)

static func flame(b: Battle, i: int, p: Vector2, t: float, k: float) -> void:
	if k <= 0.05:
		return
	b.fx_at(b, "fire_l" if k > 0.8 else "fire_m" if k > 0.45 else "fire_s", int(t / 80.0) + i * 3, p, Color(1, 1, 1, clampf(k * 3, 0, 1)))

static func draw(b: Battle, g: Dictionary) -> void:
	var t: float = b.clk - g.t
	if t < 0 or t > g.ms:
		return
	var u: float = t / g.ms
	match g.w:
		"note":
			if t < g.hit:
				var k: float = t / g.hit
				var p: Vector2 = g.p0.lerp(g.p, k) + Vector2(0, -g.h * sin(PI * k))
				b.draw_set_transform(p.round(), sin(t / 60.0 + g.i) * 0.25, Vector2.ONE * g.big * minf(1, 0.5 + k * 1.5))
				b.fx_at(b, g.n, g.i, Vector2.ZERO)
				b.draw_set_transform(Vector2.ZERO)
			else:
				var k: float = (t - g.hit) / (g.ms - g.hit)
				b.draw_set_transform(g.p.round(), 0, Vector2.ONE * 0.5 * g.big)
				b.fx_at(b, "star_gold" if g.n == "note_gold" else "star_aqua", int(k * 6), Vector2.ZERO, Color(1, 1, 1, clampf((1 - k) * 2, 0, 1)))
				b.draw_set_transform(Vector2.ZERO)
		"toll":
			for i in int(g.n):
				var k: float = (t - i * 110.0) / 420.0
				if k > 0 and k < 1:
					ring(b, g.p, 12 + 62 * sqrt(k), g.col, 1 - k * k, 5.0 - 3.0 * k)
		"sun":
			var s: float = minf(1, t / 260.0) * (1.0 if t < g.ms - 200 else (g.ms - t) / 200.0)
			var p: Vector2 = g.p + Vector2(0, 22 * (1 - smoothstep(0.0, 1.0, minf(1, t / g.hit))))
			b.draw_circle(p, 58 * s, Color(1, 0.88, 0.5, 0.16))
			b.draw_set_transform(p.round(), 0, Vector2.ONE * s * (1.0 if t < g.hit or t > g.hit + 160 else 1.18))
			b.fx_at(b, "sun", int(t / 90.0), Vector2.ZERO)
			b.draw_set_transform(Vector2.ZERO)
		"archangel":
			var a := 1.0
			var i := int(t / 80.0) % 4
			var p: Vector2 = g.p + Vector2(-150 * g.f, -120) * (1.0 - pow(minf(1, t / g.hit), 1.6))
			if t < 160:
				a = t / 160.0
			if t > g.hit - 60:
				i = 4 if t < g.hit + 90 else 5 if t < g.hit + 190 else 6
			if t > g.hit + 190:
				var k: float = (t - g.hit - 190) / (g.ms - g.hit - 190)
				p += Vector2(-46 * g.f, -70) * k * k
				a = 1 - k
			b.draw_set_transform(p.round(), 0, Vector2(g.f * 1.15, 1.15))
			b.fx_at(b, "archangel", i, Vector2.ZERO, Color(1, 1, 1, a))
			b.draw_set_transform(Vector2.ZERO)
		"bell":  # падает, накрывает врага, гудит и уходит вверх
			var k: float = minf(1, t / g.hit)
			var a: float = clampf(minf(t / 60.0, (g.ms - t) / 260.0), 0, 1)
			var up: float = maxf(0, (t - g.ms + 420) / 420.0)
			var i := 0 if k < 1 else 3 if t > g.hit + 640 else 1 + int((t - g.hit) / 80.0) % 2
			Crit.shade(b, g.p, 14 + 30 * k)
			b.fx_at(b, "bigbell", i, g.p + Vector2(0, -330 * (1 - k * k) - 120 * up * up), Color(1, 1, 1, a))
		"ringfire":
			var k: float = minf(1, t / g.hit)
			var r: float = lerpf(66, 17, k * k)
			var s: float = minf(1, t / 160.0) * clampf((g.ms - t) / 350.0, 0, 1)
			for i in 12:
				var w: float = i * TAU / 12 + t * 0.0032
				if signf(sin(w)) == g.side:
					flame(b, i, g.p + Vector2(cos(w) * r, sin(w) * r * 0.44 + 4), t, s * (0.75 if k < 1 else 1.0))
		"firepath":
			for i in 7:
				var v: float = t - i * 55.0
				if v > 0:
					flame(b, i, g.p0.lerp(g.p, 0.18 + 0.8 * i / 6.0) + Vector2(0, sin(i * 2.1) * 5 + 2), t, minf(1, v / 110.0) * clampf((g.ms - t - (6 - i) * 40) / 420.0, 0, 1) * 0.8)
		"saints":
			var a: float = clampf(minf(t / 260.0, (g.ms - t) / 280.0), 0, 1)
			for i in int(g.n):
				var w: float = lerpf(-1.12, 1.12, i / float(g.n - 1))
				var o := Vector2(sin(w) * 66, -52 - cos(w) * 58 + sin(t / 170.0 + i) * 2 - 14 * (1 - a))
				b.fx_at(b, "saint", int(t / 110.0) + i, g.p + o, Color(1, 1, 1, a * 0.95))
