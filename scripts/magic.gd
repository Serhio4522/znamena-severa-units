extends RefCounted
## Эффекты способностей без своей картинки: лечение, молитва, колокол, ковка, печать, кандалы, щиты, топот, приручение.
## Щиты, цепи, печать и пыль — картинки art/wards.png (tools/wards.py), кольца и круги выложены крупным пикселем (ring, disc).
## Похожие в «Тесте способностей»: arcane() в art/app.html

const INK := Color("120e1c")

## какой эффект у способности A бойца e. Пусто — хватит общего знака
static func pick(e, A: Dictionary) -> String:
	var R: Dictionary = A.R
	var st: Array = R.get("st", [])
	if R.has("tame"):
		return "tame"
	if R.has("mute") or st.any(func(s): return s[2].has("mute")):
		return "seal"
	if A.n == "Кандалы":
		return "shackle"
	if R.has("trample"):
		return "stampede"
	if e.u.branch == "church" and A.aim == "around":
		return "heal" if st.any(func(s): return s[2].has("regen")) else "purify" if R.has("cleanse") else "peal"
	if R.has("heal"):
		return "heal"
	if A.aim == "touch" and e.u.branch == "peasant":
		return "forge"
	if A.aim == "around" and st.any(func(s): return s[2].has("block")):
		return "shields"
	return ""
static func long(kind: String) -> float:
	return {tame = 900.0, seal = 1100.0, shackle = 1100.0, stampede = 700.0, peal = 950.0, purify = 1200.0, heal = 950.0, forge = 700.0, shields = 1700.0, guarded = 560.0}.get(kind, 700.0)

static func bit(ci: CanvasItem, p: Vector2, r: float, c: Color) -> void:
	ci.draw_rect(Rect2((p - Vector2(r, r)).round(), Vector2(r * 2, r * 2)), c)
static var t_ward: Texture2D
static var wards := {}
static func _load() -> void:
	if t_ward == null:
		t_ward = load("res://art/wards.png")
		wards = D.js("wards.json")
## кадр i картинки n, точка опоры в p. part — какая доля видна сверху: щит вылезает из земли
static func piece(ci: CanvasItem, n: String, i: int, p: Vector2, col := Color.WHITE, part := 1.0) -> void:
	_load()
	var m: Dictionary = wards[n]
	var q: Array = m.at[clampi(i, 0, m.at.size() - 1)]
	var h := roundf(m.h * part)
	ci.draw_texture_rect_region(t_ward, Rect2(roundf(p.x) - m.x, roundf(p.y) - m.y + m.h - h, m.w, h), Rect2(q[0], q[1], m.w, h), col)

static var _round := {}
## кольцо или круг из точек 2x2: r и w уже чётные, flat_ — во сколько раз сплюснуто
static func _oval(r: float, w: float, flat_: float, full: bool) -> Texture2D:
	var key := Vector4(r, w, flat_, int(full))
	if not _round.has(key):
		if _round.size() > 240:
			_round.clear()
		var W := int(r) + 5  # в точках по 2
		var H := int(r * flat_) + 5
		var im := Image.create(W, H, false, Image.FORMAT_RGBA8)
		var a := r / 2.0
		var c := Vector2(W / 2.0, H / 2.0)
		for y in H:
			for x in W:
				var v := Vector2(x + 0.5 - c.x, (y + 0.5 - c.y) / flat_)
				var d := v.length() - a
				if full:
					if d <= 0:
						im.set_pixel(x, y, Color.WHITE)
				else:
					var tilt := lerpf(1.0, flat_, absf(v.normalized().y)) if v != Vector2.ZERO else 1.0  # толщина одинакова со всех сторон
					var z := absf(d) * tilt
					if z <= w / 4.0 + 0.25:
						im.set_pixel(x, y, Color.WHITE)
					elif z <= w / 4.0 + 1.25:
						im.set_pixel(x, y, Color(INK, 0.75))
		im.resize(W * 2, H * 2, Image.INTERPOLATE_NEAREST)
		_round[key] = ImageTexture.create_from_image(im)
	return _round[key]
static func ring(ci: CanvasItem, p: Vector2, r: float, c: Color, w := 3.0, flat_ := 0.45) -> void:
	if r < 3 or c.a <= 0:
		return
	r = snappedf(r, 2.0 if r < 60 else 6.0)
	var t := _oval(r, maxf(2, snappedf(w, 2.0)), flat_, false)
	ci.draw_texture(t, (p - t.get_size() / 2).round(), c)
static func disc(ci: CanvasItem, p: Vector2, r: float, c: Color, flat_ := 0.45) -> void:
	if r < 2 or c.a <= 0:
		return
	var t := _oval(snappedf(r, 2.0), 2.0, flat_, true)
	ci.draw_texture(t, (p - t.get_size() / 2).round(), c)
static func links(ci: CanvasItem, l: PackedVector2Array) -> void:
	for i in l.size():
		piece(ci, "link", i % 2, l[i])
static func heart(ci: CanvasItem, p: Vector2, a: float) -> void:
	for q in [[-3, -2, 3, 3], [1, -2, 3, 3], [-3, 0, 7, 2], [-2, 2, 5, 1], [-1, 3, 3, 1]]:
		ci.draw_rect(Rect2((p + Vector2(q[0], q[1]) * 1.6 - Vector2(1, 1)).round(), Vector2(q[2], q[3]) * 1.6 + Vector2(2, 2)), Color(INK, a))
	for q in [[-3, -2, 3, 3], [1, -2, 3, 3], [-3, 0, 7, 2], [-2, 2, 5, 1], [-1, 3, 3, 1]]:
		ci.draw_rect(Rect2((p + Vector2(q[0], q[1]) * 1.6).round(), Vector2(q[2], q[3]) * 1.6), Color(Color("e8566a"), a))

## три удара в колокол: вспышка у колокола и волны звона. o — где колокол, k — время между ударами, wide — докуда слышно
static func gong(ci: CanvasItem, p: Vector2, o: Vector2, t: float, k: float, wide: float) -> void:
	var b := p + o
	for i in 3:
		var u := (t - i * k) / 750.0
		if u < 0 or u > 1:
			continue
		var a := 1 - u
		var r := 14 + wide * (0.7 + 0.15 * i) * (1 - (1 - u) * (1 - u))
		var c := Color(Color("ffd866") if i != 1 else Color("fff2c0"), a)
		ring(ci, b, r, c, 6.0 - 3 * u, 1.0)
		ring(ci, b, r * 0.72, Color(c, a * 0.5), 2.0, 1.0)
		if u < 0.2:
			for j in 8:
				var v := Vector2.from_angle(j * PI / 4 + 0.2)
				var far := r + 7 + 40 * u  # лучи из крупных точек летят перед кольцом, а не внутри: иначе выходит колесо
				for z in 3:
					bit(ci, b + v * (far + z * 4), 3.0 - z * 0.5, INK)
				for z in 3:
					bit(ci, b + v * (far + z * 4), 2.0 - z * 0.5, Color("fff6d0"))

## p — цель, o — тот, кто применяет, u — доля времени 0..1, one — первая ли это цель
static func draw(ci: CanvasItem, kind: String, p: Vector2, o: Vector2, u: float, one: bool, f_ := 1) -> void:
	var fade: float = clampf((1 - u) * 3, 0, 1)
	match kind:
		"heal":  # тёплый свет у ног, вверх поднимаются крестики
			ring(ci, p, 12 + 16 * minf(1, u * 3), Color(0.72, 0.95, 0.55, 0.85 * fade))
			for i in 7:
				var f := u * 1.5 - i * 0.09
				if f > 0 and f < 1:
					var q := p + Vector2((i * 23 % 44) - 22, 4 - 58 * f)
					var c := Color(Color("fff4b8") if i % 2 == 0 else Color("a6ea7a"), minf(1, (1 - f) * 2.5))
					var r := 5.0 if i % 3 == 0 else 3.0
					ci.draw_rect(Rect2((q - Vector2(r, 1)).round(), Vector2(r * 2, 2)), c)
					ci.draw_rect(Rect2((q - Vector2(1, r)).round(), Vector2(2, r * 2)), c)
		"peal":  # услышал набат: под ногами круг, вверх летят золотые стрелки
			ring(ci, p, 24 * minf(1, u * 4), Color(Color("ffd866"), fade))
			for i in 3:
				var f := u * 1.5 - i * 0.2
				if f > 0 and f < 1:
					var q := (p + Vector2(0, -6 - 52 * f)).round()
					var a := minf(1, (1 - f) * 2.5)
					piece(ci, "arrow", 0, q, Color(1, 1, 1, a))
		"purify":  # свет смывает беду: чёрные клочья отрываются и тают, над головой крест
			var w := 22 * minf(1, u * 5) * minf(1, (1 - u) * 4)
			for z in [[w + 5, 0.12], [w, 0.14], [w * 0.5, 0.16]]:
				ci.draw_rect(Rect2((p.x - z[0]), p.y - 92, z[0] * 2, 94), Color(1, 0.94, 0.68, z[1]))
			ring(ci, p, 25 * minf(1, u * 4), Color(Color("fff2c0"), fade))
			for i in 10:
				var f := clampf(u * 1.5 - i * 0.045, 0, 1)
				var s := -1.0 if i % 2 else 1.0
				var q := p + Vector2(s * (9 + i % 4 * 3 + 38 * f * f + 3 * sin(f * 9 + i)), -8 - i * 5 - 26 * f)
				var r := (3.2 - i % 3 * 0.8) * (1 - f)
				if r > 0.5:
					bit(ci, q, r + 1, Color("120e1c"))
					bit(ci, q, r, Color("6b3a8c") if i % 3 else Color("3a2450"))
			if u > 0.35:
				var f := minf(1, (u - 0.35) * 5)
				var q := (p - Vector2(0, 74)).round()
				for z in [[INK, 2.0], [Color("fff6d0"), 0.0]]:
					ci.draw_rect(Rect2(q - Vector2(2 + z[1], 11 * f + z[1]), Vector2(4 + 2 * z[1], 22 * f + 2 * z[1])), Color(z[0], fade))
					ci.draw_rect(Rect2(q - Vector2(8 * f + z[1], 5 + z[1]), Vector2(16 * f + 2 * z[1], 4 + 2 * z[1])), Color(z[0], fade))
		"forge":  # удар молота: вспышка и искры дугой
			var q := p - Vector2(0, 26)
			for hit in 2:
				var f := (u - hit * 0.35) / 0.5
				if f < 0 or f > 1:
					continue
				if f < 0.25:
					for v in [Vector2(12, 2), Vector2(2, 12)]:
						ci.draw_rect(Rect2((q - v).round(), v * 2), Color("fff6d0"))
				for i in 9:
					var v := Vector2.from_angle(-PI * (0.08 + 0.105 * i + hit * 0.03)) * (26 + i * 13 % 22)
					bit(ci, q + v * f + Vector2(0, 46 * f * f), 2.0 if i % 2 == 0 else 1.5, Color(Color("ffb640") if f < 0.5 else Color("e8602c"), 1 - f * f))
		"seal":  # печать сжимается на цели и запирает уста
			var q := p - Vector2(0, 30)
			var f := minf(1, u * 3)
			if f < 1:  # кольцо слетается к цели, потом проступает сама печать
				ring(ci, q, 60 - 34 * f, Color(Color("c892ff"), 0.4 + 0.6 * f), 4.0, 1.0)
				for i in 8:
					bit(ci, q + Vector2.from_angle(i * TAU / 8 + (1 - f) * 4) * (60 - 34 * f), 3, Color("f2e2ff"))
			if f > 0.55:
				piece(ci, "seal", 6 if u > 0.55 else int(u * 34) % 6, q + Vector2(0, -3 if u > 0.55 and u < 0.62 else 0), Color(1, 1, 1, fade * minf(1, (f - 0.55) * 4)))
		"shackle":  # цепь вылетает к ногам и обвивает их
			var f := minf(1, u * 3.4)
			var l := PackedVector2Array()
			if u < 0.62:
				var a := o + Vector2(0, -24)
				var b := a.lerp(p + Vector2(0, -4), f)
				var n := maxi(2, int(a.distance_to(b) / 6))
				for i in n + 1:
					l.append(a.lerp(b, i / float(n)) + Vector2(0, sin(i * PI / n) * 9))
				links(ci, l)
			if f >= 1:  # железо смыкается на ногах
				var z := minf(1, (u - 0.29) * 6)
				var o_ := roundf((1 - z) * 10)
				piece(ci, "cuff", 0, p + Vector2(0, -4 - o_), Color(1, 1, 1, fade))
				piece(ci, "cuff", 1, p + Vector2(0, -4 + o_), Color(1, 1, 1, fade))
				if z < 1:
					for i in 6:
						bit(ci, p + Vector2.from_angle(-PI * (0.1 + 0.16 * i)) * (8 + 16 * z), 1.5, Color("fff2c0"))
		"shields":  # перед каждым союзником из земли встаёт башенный щит, держится и рассыпается
			var at := p + Vector2(18 * f_, 12)
			var up := clampf(u / 0.13, 0, 1)
			up = 1 - (1 - up) * (1 - up)
			var jolt := roundf(-3 * sin(clampf((u - 0.13) / 0.06, 0, 1) * PI))  # встал и осел
			var i := 0
			if u > 0.26 and u < 0.44:
				i = 1 + int((u - 0.26) / 0.18 * 7)
			elif u > 0.80:
				i = 8 + int((u - 0.80) / 0.20 * 4)
			disc(ci, at + Vector2(0, -1), 17 * up, Color(0.05, 0.05, 0.09, 0.45 * fade))
			piece(ci, "shield", i, at + Vector2(0, jolt), Color.WHITE, up)
			if u < 0.34:
				piece(ci, "dust", int(u / 0.34 * 7), at + Vector2(0, 2))
		"guarded":  # щит принял удар: вспыхнул и рассыпался
			var at := p + Vector2(18 * f_, 12)
			if u < 0.3:
				piece(ci, "shield", 3, at + Vector2(-f_ * 3 * int(u < 0.15), 0), Color(1.7, 1.7, 1.6) if u < 0.12 else Color.WHITE)
			else:
				piece(ci, "shield", 8 + int((u - 0.3) / 0.7 * 4), at)
			for i in 8:
				var v := Vector2.from_angle(-PI * (0.05 + 0.13 * i)) * (14 + i * 7 % 9)
				bit(ci, at - Vector2(0, 22) + v * (0.6 + u * 1.6) + Vector2(0, 30 * u * u), 2.0 * (1 - u) + 0.5, Color("fff2c0") if i % 2 else Color("b9c8d8"))
		"stampede":  # пыль столбом вдоль всего пути
			if one:
				var n := maxi(4, int(o.distance_to(p) / 13))
				for i in n:
					var f := u * 1.9 - i / float(n)
					if f > 0 and f < 1:
						var q := o.lerp(p, i / float(n)) + Vector2(0, (i % 3) * 6 - 6)
						piece(ci, "puff", int(f * 6), q - Vector2(0, 6 * f))
		"tame":  # зверь наелся и подружился
			ring(ci, p, 10 + 18 * minf(1, u * 3), Color(Color("e8a05a"), fade))
			for i in 3:
				var f := u * 1.4 - i * 0.16
				if f > 0 and f < 1:
					heart(ci, p + Vector2((i - 1) * 17 + sin(f * 7 + i) * 3, -24 - 34 * f), minf(1, (1 - f) * 2.5))

## предмет, брошенный рукой: капкан или кусок мяса
static func thrown(ci: CanvasItem, s: Dictionary, k: float) -> void:
	var p: Vector2 = s.p0.lerp(s.p1, k) - Vector2(0, 4 * k * (1 - k) * s.h)
	ci.draw_set_transform(s.p0.lerp(s.p1, k) + Vector2(0, 26 * (1 - k)), 0, Vector2(1, 0.42))
	ci.draw_circle(Vector2.ZERO, 8 + 6 * k, Color(0, 0, 0, 0.3))
	ci.draw_set_transform(p.round(), sin(k * PI * 2) * 0.55 * (1 - k) + (1 - k) * -0.5 * s.f, Vector2.ONE * (0.7 + 0.3 * k))
	if s.trap:
		var m: Dictionary = D.traps
		ci.draw_texture_rect_region(D.t_trap, Rect2(-m.anchor[0], -m.anchor[1], m.w, m.h), Rect2(0, m.rows.find(s.trap) * m.h, m.w, m.h))
	else:
		for q in [[-9, -6, 14, 11, INK], [4, -2, 9, 5, INK], [-8, -5, 12, 9, Color("a8403c")], [-7, -5, 7, 3, Color("d87a68")], [5, -1, 7, 3, Color("ece0c4")]]:
			ci.draw_rect(Rect2(q[0], q[1], q[2], q[3]), q[4])
	ci.draw_set_transform(Vector2.ZERO)
