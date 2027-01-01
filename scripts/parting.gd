extends RefCounted
## Сцены ухода. Хозяина логова и стража врат не добивают: на последнем очке здоровья бой кончается.
## Дракон взлетает с поля, гидра уползает в топь, страж отдаёт ключ, и ключ сам отпирает врата.
## Картинки собирает ../znamena-severa-units/art/boss/parting.py. Пропустить сцену нельзя: пока она идёт, кнопок на экране нет
const WHO := ["ognennyy_drakon", "ledyanoy_drakon", "yadovitaya_gidra", "strazh_vrat"]
static var t_art: Texture2D
static var at := {}

static func pic(ci: CanvasItem, n: String, p: Vector2, k := 1.0, flip := false, col := Color.WHITE, kx := 1.0) -> void:
	if t_art == null:
		t_art = load("res://art/parting.png")
		at = JSON.parse_string(FileAccess.get_file_as_string("res://data/parting.json"))
	var a: Array = at[n]
	var w: float = a[2] * k * kx
	var x: float = p.x - (a[2] - a[4] if flip else a[4]) * k * kx
	ci.draw_texture_rect_region(t_art, Rect2(x, p.y - a[5] * k, -w if flip else w, a[3] * k), Rect2(a[0], a[1], a[2], a[3]), col)

# ================================================================ на поле боя
## хозяина ранили в последний раз: он больше не дерётся
static func due(b, t) -> bool:
	return t.h.has("lord") and t.id in WHO and not t.ally
static func yield_(b, t, src) -> void:
	t.hp = 1
	t.st = []
	t.windup = {}
	t.leap = {}
	b.parting = t
	if src and b.foe(src, t):
		b.gain(src, 3)
		src.kills += 1
## секунды сцены на поле
static func ms(e) -> float:
	return 1900.0 if e.id == "strazh_vrat" else 4300.0 if e.id == "yadovitaya_gidra" else 3900.0
static func play(b, e) -> void:
	e.h.part = b.clk
	e.an = "idle"
	e.hold = false
	if e.id == "strazh_vrat":  # каменный страж рушится прямо на поле
		b.play(e, "death", true)
		b.noise("giant@.6")
		b._later(620, "quake+stone_hit@.5+debris")
		b.shake_t = b.clk + 620
		await b.wait(ms(e))
		return
	Snd.sting("roar_hydra__0")
	if e.id == "yadovitaya_gidra":
		e.f = 1 if e.c.x >= b.COLS else -1  # ползёт к ближнему краю
		for q in [900, 1700, 2500, 3200]:
			b._later(q, "splash*.8")
	elif e.id != "strazh_vrat":
		for q in 6:
			b._later(600 + q * 480, "whirlwind*.45@.9")
	await b.wait(ms(e))
## рисует хозяина, пока он уходит. false — рисовать как обычно
static func draw(b, e, p: Vector2, k: float, col: Color) -> bool:
	if not e.h.has("part") or e.id == "strazh_vrat":
		return false
	var s: float = (b.clk - e.h.part) / 1000.0
	if e.id == "yadovitaya_gidra":
		return crawl(b, e, p, k, col, s)
	if s < 0.6:
		return false
	s -= 0.6
	var u := maxf(0, s - 0.9)
	var up := 34 * smoothstep(0.0, 1.0, s) + u * u * 105 + u * 26
	var x: float = e.f * (u * u * 52 + u * 18)
	b.draw_set_transform(p + Vector2(x, 0), 0, Vector2(1, 0.42))  # тень остаётся на земле и бледнеет
	b.draw_circle(Vector2.ZERO, 30 * k * (1.0 - minf(0.45, up / 500.0)), Color(0.03, 0.05, 0.08, 0.36 * clampf(1.0 - up / 330.0, 0, 1)))
	b.draw_set_transform(Vector2.ZERO)
	if up < 90:  # крылья гонят пыль по земле
		for j in 10:
			var v := fposmod(s * 2.1 + j * 0.31, 1.0)
			var d := Vector2.from_angle(j * TAU / 10 + 0.3)
			var q := p + Vector2(d.x * (24 + v * 58), d.y * (8 + v * 22)) * k * 0.8
			var z := 5 - int(v * 4)
			b.draw_rect(Rect2(q.round() - Vector2(z, z), Vector2(z, z) * 2), Color(0.80, 0.80, 0.84, 0.42 * (1 - v)))
	pic(b, e.id + str(int(s * 11) % 8), (p + Vector2(x, -up + sin(s * 11 * TAU / 8.0) * 3)).round(), k, e.f < 0, col)
	return true
## гидра разворачивается и уползает, с каждым шагом глубже уходя в жижу
static func crawl(b, e, p: Vector2, k: float, col: Color, s: float) -> bool:
	if s < 0.5:
		return false
	s -= 0.5
	var l: Array = e.u.sp.an.walk
	var low := 78 * k * pow(clampf(s / 3.5, 0, 1), 1.6)
	var q := (p + Vector2(e.f * s * 24 * k, 0)).round()
	for j in 7:  # след из слизи
		var v := s - j * 0.45
		if v > 0:
			b.draw_set_transform(p + Vector2(e.f * j * 0.45 * 24 * k, 4), 0, Vector2(1, 0.4))
			b.draw_circle(Vector2.ZERO, 15 * k, Color(0.30, 0.42, 0.12, 0.34 * clampf(1.6 - v * 0.4, 0, 1)))
			b.draw_set_transform(Vector2.ZERO)
	b.ripple(q, k * 1.5, 1)
	D.cut = q.y + 3
	D.frame(b, e.id, "walk", int(s * 9) % l.size(), q + Vector2(0, low), k, e.f < 0, col)
	D.cut = 1e9
	b.ripple(q, k * 1.5, 2)
	for j in 8:
		var v := fposmod(s * 1.3 + j * 0.37, 1.0)
		var o := q + Vector2(sin(j * 5.1) * 34 * k, cos(j * 3.3) * 8)
		var r := 2 + int(v * 5)
		b.draw_rect(Rect2(o.round() - Vector2(r, r + 1), Vector2(r, r) * 2), Color(0.45, 0.56, 0.24, 0.75 * (1 - v)))
	return true

# ================================================================ врата: отдельный экран
const GATE := 11.6
const NEAR := [4.5, 8.1]  # с какой по какую секунду замок виден вблизи
const RUNE := Color("6fe6ee")
const WARM := Color("ffc24a")
## тяжёлые звуки сцены: когда и что
const LOUD := [[0.35, "stone_hit*.7@.8"], [1.05, "giant@.6"], [1.75, "quake+stone_hit@.5+debris"], [2.15, "armor_hit*.7@.7"], [3.0, "blow_in*.6"], [5.25, "shield_block*.9"], [5.95, "chain*.9"], [6.25, "melee_swing*.5@.5+shield_block*.6@1.2"],
	[6.75, "chain*.9@1.1"], [7.0, "shield_block*.9@.8"], [7.35, "stone_hit*.6@.7+shield_block*.9@.7"]]
## Просьба автора 02.01.2027: страж сначала падает, и только потом ключ сам вставляется в скважину и поворачивается.
## Три плана: страж рушится у врат, ключ поднимается из снега · замок вблизи: ключ входит, засовы отходят один за другим · врата раскрываются
## t — секунды от начала, h — высота экрана, who — герой, он стоит и смотрит
static func gate(ci: CanvasItem, t: float, w: float, h: float, ox: float, who: String) -> void:
	if t > NEAR[0] and t < NEAR[1]:
		_near(ci, t, w, h, ox)
	else:
		_far(ci, t, w, h, ox, who)
	for z in NEAR:  # мягкая смена плана
		var d := absf(t - z)
		if d < 0.22:
			ci.draw_rect(Rect2(-ox, 0, w + 2 * ox, h), Color(0.03, 0.03, 0.07, 1 - d / 0.22))
static func _far(ci: CanvasItem, t: float, w: float, h: float, ox: float, who: String) -> void:
	var g := roundf(h * 0.63)  # земля у порога
	var c := w / 2
	const Z := 2.4
	var fell := clampf(1 - (t - 1.75) / 0.5, 0, 1) if t > 1.75 else 0.0  # рухнул: всё вздрогнуло
	var shake := Vector2(sin(t * 71) * 6, cos(t * 57) * 5).round() * fell * fell
	if t > NEAR[1] and t < 8.9:
		shake += Vector2(roundf(sin(t * 60)), 0)
	ci.draw_set_transform(shake)
	_sky(ci, t, w, h, ox, g)
	var open := smoothstep(0.0, 1.0, (t - 8.3) / 2.1)
	_beyond(ci, t, c, g, Z, open)
	D.land_at(ci, "v_gates_", c + shake.x, g + shake.y, Z)
	var k := 1.0 - 0.80 * open  # створы складываются к петлям: шире всего у петель, края темнее
	var col := Color.WHITE.darkened(0.45 * open)
	for z in [["leafl", -1], ["leafr", 1]]:
		var a := _a(z[0])
		var l: float = c - a[4] * Z
		ci.draw_texture_rect_region(t_art, Rect2(shake + Vector2(l if z[1] < 0 else l + a[2] * Z * (1 - k), g - a[5] * Z), Vector2(a[2] * Z * k, a[3] * Z)), Rect2(a[0], a[1], a[2], a[3]), col)
	var lock := Vector2(c + 1, g - 66)
	if open < 0.5:
		pic(ci, "disc", lock + shake, 0.62, false, Color(1, 1, 1, 1 - open * 2))
		if t > NEAR[1]:
			pic(ci, "bow6", lock + shake, 0.62, false, Color(1, 1, 1, 1 - open * 2))
			for r in [40, 27, 16]:
				ci.draw_circle(lock + shake, r, Color(WARM, 0.13 * (1 - open * 2)))
	if open > 0:  # из щели бьёт рассвет, по снегу тянется полоса света
		ci.draw_colored_polygon(PackedVector2Array([Vector2(c - 60 * open, g), Vector2(c + 60 * open, g), Vector2(c + 170 * open, h), Vector2(c - 170 * open, h)]), Color(1.0, 0.82, 0.55, 0.20 * open))
	_keeper(ci, t, Vector2(118 - ox * 0.3, g + 92) + shake)
	_key(ci, t, lock + shake, Vector2(118 - ox * 0.3, g + 92) + shake)
	D.idle(ci, who, Vector2(w - 40, g + 150) + shake, D.units[who].sp.scale * 1.45, true)
	if open > 0 and t < GATE - 0.6:  # со створ сыплется иней
		for j in 26:
			var v := fposmod(t * 0.9 + j * 0.618, 1.0)
			ci.draw_rect(Rect2(Vector2(c - 78 + fposmod(j * 47.0, 156.0) + sin(j + t * 3) * 3, g - 150 + v * 150).round(), Vector2(2, 2) if j % 3 else Vector2(3, 3)), Color(0.88, 0.94, 1.0, (1 - v) * 0.8))
	ci.draw_set_transform(Vector2.ZERO)
## страж: трещины, качнулся, рухнул навзничь. Ключ выпал из рук
static func _keeper(ci: CanvasItem, t: float, p: Vector2) -> void:
	const K := 1.75
	ci.draw_set_transform(p, 0, Vector2(1, 0.34))
	ci.draw_circle(Vector2.ZERO, 54, Color(0.04, 0.06, 0.12, 0.42))
	ci.draw_set_transform(Vector2.ZERO)
	if t < 1.0:
		D.frame(ci, "strazh_vrat", "hurt", clampi(int(t * 7), 0, D.units.strazh_vrat.sp.an.hurt.size() - 1) if t > 0.35 else 0, p + Vector2(roundf(sin(t * 50) * 1.5) if t > 0.35 else 0.0, 0), K)
	else:
		var n: int = D.units.strazh_vrat.sp.an.death.size()
		pic(ci, "fall%d" % clampi(int((t - 1.0) / 0.85 * (n - 1)), 0, n - 1), p, K)
	if t > 0.35:  # из него сыплется каменная крошка, а при падении летят осколки
		for j in 14:
			var v := fposmod(t * 1.3 + j * 0.27, 1.0)
			if t < 1.7:
				_bit(ci, p + Vector2(sin(j * 7.3) * 40, -96 + v * 92), 5 - j % 3, j)
		var u := (t - 1.72) / 0.9
		if u > 0 and u < 1:
			for j in 22:
				var a := j * TAU / 22
				_bit(ci, p + Vector2(cos(a) * (30 + 84 * u), sin(a) * 18 * u - sin(u * PI) * (22 + j * 13 % 46)), (8 - j % 4) * (1 - u * 0.5), j)
			for j in 18:  # снежное облако
				var a := j * TAU / 18 + 0.2
				ci.draw_circle((p + Vector2(cos(a) * (36 + 66 * u), sin(a) * 15 - 10 * u)).round(), 13 * (1 - u) + 3, Color(0.86, 0.92, 1.0, 0.5 * (1 - u)))
static func _bit(ci: CanvasItem, p: Vector2, s: float, j: int) -> void:
	ci.draw_rect(Rect2((p - Vector2(s, s) / 2).round() - Vector2(1, 1), Vector2(s + 2, s + 2)), Color("120e1c"))
	ci.draw_rect(Rect2((p - Vector2(s, s) / 2).round(), Vector2(s, s)), [Color("646c78"), Color("969c9e"), Color("39404f")][j % 3])
## ключ: вылетел из рук, крутясь, воткнулся в снег; руны на нём загораются, он поднимается и плывёт к замку
static func _key(ci: CanvasItem, t: float, lock: Vector2, p: Vector2) -> void:
	if t < 1.0 or t > NEAR[0]:
		return
	var a := p + Vector2(34, -66)
	var b := p + Vector2(84, 14)  # где упал
	var pos := b
	var rot := 2.75
	var k := 1.75
	var glow := clampf((t - 2.5) / 0.5, 0, 1)
	if t < 2.1:  # крутится в воздухе
		var u := (t - 1.0) / 1.1
		pos = a.lerp(b, u) - Vector2(0, sin(u * PI) * 92)
		rot = lerpf(0.98, 2.75 + TAU, smoothstep(0.0, 1.0, u))
	elif t < 3.0:  # торчит из снега и дрожит
		rot += sin((t - 2.1) * 34) * 0.10 * exp(-(t - 2.1) * 4)
	else:
		var u := smoothstep(3.0, 4.5, t)
		pos = b.lerp(lock + Vector2(0, 34), u) - Vector2(0, sin(u * PI) * 74)
		rot = lerpf(2.75, 0.0, smoothstep(3.0, 3.9, t))
		k = lerpf(1.75, 1.1, u)
	for r in [40, 27, 16]:
		ci.draw_circle(pos, r, Color(RUNE, (0.10 + 0.03 * sin(t * 6)) * glow))
	var under_ := t > 2.05 and t < 3.05
	ci.draw_set_transform(pos.round() - (Vector2(0, 30) if under_ else Vector2(0, 30) * (1 - smoothstep(3.0, 3.3, t)) if t >= 3.0 else Vector2.ZERO), rot)
	pic(ci, "key", Vector2.ZERO, k)
	ci.draw_set_transform(Vector2.ZERO)
	if under_:  # снег вокруг бородки
		for j in 7:
			ci.draw_circle(b + Vector2(-17 + j * 6, 9 + sin(j * 2.0) * 2), 5 + j % 3, Color("c8d6ea") if j % 2 else Color("e6eefa"))
	if t > 3.0:
		for j in 14:  # голубые искры тянутся за ключом
			var v := fposmod(t * 1.1 + j * 0.27, 1.0)
			ci.draw_rect(Rect2((pos + Vector2(sin(j * 4.0 + t) * 20, 10 + v * 54)).round(), Vector2(3, 3) if v < 0.4 else Vector2(2, 2)), Color(RUNE, 1 - v))

## замок вблизи. turn — доля поворота: идёт двумя рывками, между ними щелчок
static func _near(ci: CanvasItem, t: float, w: float, h: float, ox: float) -> void:
	const Z := 3.0
	var c := Vector2(roundf(w / 2), roundf(h * 0.44))
	var T := t - NEAR[0]
	var in_ := clampf((T - 0.15) / 0.65, 0, 1)
	in_ = in_ * in_
	var turn := 0.5 * smoothstep(1.35, 1.75, T) + 0.5 * smoothstep(2.1, 2.5, T)
	var hit := maxf(exp(-(T - 0.8) * 9) if T > 0.8 else 0.0, maxf(exp(-(T - 1.75) * 9) if T > 1.75 else 0.0, exp(-(T - 2.5) * 8) * 1.5 if T > 2.5 else 0.0))
	c += Vector2(roundf(sin(t * 83) * 4), roundf(cos(t * 67) * 3)) * hit
	var gap := smoothstep(2.75, 3.6, T) * 8  # створы дрогнули: в щели виден рассвет
	ci.draw_rect(Rect2(-ox, 0, w + 2 * ox, h), Color("10131c"))
	var d := _a("door")
	for y in [-1, 0, 1]:
		for s in [-1, 1]:
			var half: float = d[2] / 2.0
			var x: float = c.x + (0.0 if s > 0 else -half * Z) + s * gap
			ci.draw_texture_rect_region(t_art, Rect2(roundf(x), c.y + (y - 0.5) * d[3] * Z, half * Z, d[3] * Z), Rect2(d[0] + (half if s > 0 else 0.0), d[1], half, d[3]), Color(0.86, 0.9, 1.0))
			if half * Z < w / 2 + ox:  # широкий экран: доски повторяются к краям
				ci.draw_texture_rect_region(t_art, Rect2(roundf(x + s * half * Z), c.y + (y - 0.5) * d[3] * Z, half * Z, d[3] * Z), Rect2(d[0] + (half if s > 0 else 0.0), d[1], half, d[3]), Color(0.7, 0.75, 0.86))
	if gap > 0:
		for z in [[3.0, 0.10], [1.6, 0.25], [0.7, 0.9]]:
			ci.draw_rect(Rect2(c.x - gap * z[0], 0, gap * 2 * z[0], h), Color(1.0, 0.82, 0.5, z[1]))
	# четыре засова поперёк щели: отходят по одному, пока ключ поворачивается
	for i in 4:
		var s := -1.0 if i % 2 else 1.0
		var y: float = c.y + [-236.0, -176.0, 176.0, 236.0][i]
		var go: float = clampf((turn - [0.1, 0.35, 0.6, 0.85][i]) / 0.14, 0, 1)
		var x: float = c.x + s * (-16 + 190 * go)
		pic(ci, "bolt", Vector2(x, y), Z * 0.84, s > 0, Color.WHITE)
		for q in [-1, 1]:
			pic(ci, "hasp", Vector2(c.x + q * (62 + gap), y), Z * 0.9)
		if go > 0 and go < 1:
			for j in 6:  # искры от железа
				ci.draw_rect(Rect2((Vector2(c.x + s * 62, y) + Vector2(sin(j * 9.0 + t * 40) * 22, cos(j * 5.0 + t * 31) * 16)).round(), Vector2(3, 3)), Color("fff0b0"))
	ci.draw_circle(c + Vector2(0, 7), 140, Color(0.02, 0.02, 0.05, 0.45))
	pic(ci, "disc", c, Z)
	for i in 8:  # рунные камни загораются по кругу, после поворота — золотые
		var a := Vector2(sin(i * TAU / 8), -cos(i * TAU / 8)) * 34 * Z
		var on := T > 0.8 + i * 0.05
		if on:
			var gold := turn * 8 > i + 0.5
			for r in [22, 14]:
				ci.draw_circle(c + a, r, Color(WARM if gold else RUNE, 0.18 + 0.05 * sin(t * 6 + i)))
			pic(ci, "runeg" if gold else "rune", c + a, Z)
	# ключ: летит от зрителя в скважину, стержень уходит внутрь, остаётся кольцо
	if T < 0.8:
		var k := lerpf(7.0, Z, in_)
		pic(ci, "bow0", c + Vector2(0, 190 * (1 - in_)) , k)
		for j in 10:
			var v := fposmod(t * 2.0 + j * 0.3, 1.0)
			ci.draw_rect(Rect2((c + Vector2(sin(j * 4.0) * 46, 190 * (1 - in_) + 30 + v * 90)).round(), Vector2(4, 4)), Color(RUNE, 1 - v))
	else:
		ci.draw_circle(c + Vector2(0, 5), 36, Color(0.02, 0.02, 0.05, 0.4))
		pic(ci, "bow%d" % clampi(int(turn * 6.99), 0, 6), c, Z)
	if hit > 0.02:  # щелчок: вспышка кольцом
		for j in 16:
			var a := j * TAU / 16
			var r := 62 + (1 - minf(hit, 1)) * 120
			ci.draw_rect(Rect2((c + Vector2(cos(a), sin(a)) * r).round(), Vector2(5, 5) * clampf(hit, 0.3, 1)), Color(WARM if T > 1.75 else RUNE, minf(1, hit)))
static func _a(n: String) -> Array:
	if at.is_empty():
		t_art = load("res://art/parting.png")
		at = JSON.parse_string(FileAccess.get_file_as_string("res://data/parting.json"))
	return at[n]
static func _sky(ci: CanvasItem, t: float, w: float, h: float, ox: float, g: float) -> void:
	var l := -ox
	var ww := w + ox * 2
	for i in 24:
		ci.draw_rect(Rect2(l, i * g / 24, ww, g / 24 + 1), Color("0b1020").lerp(Color("33476b"), i / 23.0))
	for j in 46:
		ci.draw_rect(Rect2(Vector2(l + fposmod(j * 83.7, ww), fposmod(j * 51.3, g * 0.5)).round(), Vector2(2, 2)), Color(0.8, 0.88, 1, 0.25 + 0.3 * absf(sin(t * 0.8 + j))))
	for z in [[0.60, 92.0, Color("27365a"), 3.0], [0.74, 70.0, Color("1c2845"), 8.0]]:  # горы уступами
		for x in range(int(l), int(l + ww), 4):
			var y: float = g * z[0] + absf(fposmod(x * 0.011 * z[3] * 0.5 + z[3], 2.0) - 1.0) * z[1] + sin(x * 0.17 + z[3]) * 6
			ci.draw_rect(Rect2(x, roundf(y / 4) * 4, 4, g - y), z[2])
	ci.draw_rect(Rect2(l, g - 14, ww, h - g + 14), Color("8fa3bf"))
	for i in 12:
		ci.draw_rect(Rect2(l, g - 14 + i * (h - g + 14) / 12, ww, (h - g + 14) / 12 + 1), Color("8fa3bf").lerp(Color("3a4868"), i / 11.0))
	for j in 60:  # сугробы и следы
		var q := Vector2(l + fposmod(j * 61.9, ww), g + fposmod(j * 37.3, h - g))
		ci.draw_rect(Rect2(q.round(), Vector2(10 + j % 5 * 6, 3)), Color(0.80, 0.88, 1.0, 0.20) if j % 2 else Color(0.14, 0.19, 0.32, 0.22))
## долина за вратами: рассвет, скалы и дорога
static func _beyond(ci: CanvasItem, t: float, c: float, g: float, z: float, open: float) -> void:
	var r := Rect2(c - 34 * z, g - 84 * z, 68 * z, 83 * z)
	for i in 20:
		ci.draw_rect(Rect2(r.position.x, r.position.y + i * r.size.y / 20, r.size.x, r.size.y / 20 + 1), Color("1a2440").lerp(Color("f0b070"), pow(i / 19.0, 1.5)).darkened(0.75 * (1 - open)))
	for x in range(int(r.position.x), int(r.end.x), 4):
		var y := g - 52 - absf(fposmod(x * 0.045, 2.0) - 1.0) * 46
		ci.draw_rect(Rect2(x, roundf(y / 4) * 4, 4, g - z - roundf(y / 4) * 4), Color("35304e").darkened(0.6 * (1 - open)))
	for i in 8:
		var y := g - 33 + i * 4
		ci.draw_rect(Rect2(c - 8 - i * 5, y, 16 + i * 10, 4), Color("b8a890").darkened(0.15 + 0.6 * (1 - open)))
