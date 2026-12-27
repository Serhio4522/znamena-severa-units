class_name Rewind
extends RefCounted
## Перемотка боя для «Отката времени» и «Шага в прошлое»: пока идёт бой, запоминает, кто где стоял и какой кадр играл,
## а потом ведёт бойцов назад по их же следам. Картинок не хранит, только числа.
const GAP := 60.0  # мс между снимками
const MOST := 420  # больше снимков не храним: старая половина прореживается
const HUE := Color("7fb6ff")
var b: Battle
var l: Array = []  # {t часы, w время без простоя, e {боец: [поза, кадр, где, куда смотрит, ОЗ]}}
var last := -999.0
var w := 0.0
var sig := 0
var fl: Array = []  # числа урона и лечения: [w, где, текст, цвет]
var play := {}  # что проигрывается: {t0, ms, l, only, to}
var shine := -9999.0

var who: Array = []  # маги, ради которых идёт запись
var full := false  # нужен весь бой или только сам маг

## запись идёт, только пока на поле жив маг, которому она нужна, и он ещё не потратил способность: телефон зря не грузим
static func need(b_: Battle) -> void:
	var l: Array = b_.men.filter(func(e): return wish(b_, e, ["rewind", "stepback"]))
	if l.is_empty():
		b_.rew = null
		b_.snaps.clear()
		return
	if b_.rew == null:
		b_.rew = Rewind.new()
		b_.rew.b = b_
	b_.rew.who = l
	b_.rew.full = l.any(func(e): return wish(b_, e, ["rewind"]))
static func wish(b_: Battle, e: Battle.F, l: Array) -> bool:
	return b_.acts(e).any(func(A): return A.R.get("pw", "") in l and not (A.R.has("once") and e.used.has(A.n)))

func on(e: Battle.F) -> bool:
	return play.size() > 0 and (play.only == null or play.only == e)

static func pose(q: Battle, e: Battle.F) -> Array:
	var n: int = e.u.sp.an[e.an].size() if e.u.sp.an.has(e.an) else 1
	var i := int(maxf(0, q.clk - e.t0) * e.u.sp.anims.get(q.anim_key(e.an), [9])[0] / 1000.0)
	if e.hold and e.an == "walk":
		i %= n
	elif i >= n:
		return ["idle", 0]
	return [e.an, i]

func tick() -> void:
	if play.size():
		step()
		return
	if b.clk - last < GAP:
		return
	if who.any(func(e): return e.dead or not b.men.has(e)):  # маг погиб или ушёл
		need(b)
		if b.rew == null:
			return
	var c := {}
	var still := true
	var h := 0
	for e in b.men if full else who:
		var z := pose(b, e)
		var p := b.pos_of(e)
		still = still and z[0] == "idle"
		h = hash([h, p.round(), e.hp])
		c[e] = [z[0], z[1], p, e.f, e.hp]
	for f in b.floats if full else []:
		if not f.has("rec") and f.s.substr(0, 1) in ["−", "-", "+"]:
			f.rec = 1
			fl.append([w, f.p - Vector2(0, f.up), f.s, f.col])
	if still and h == sig:  # все стоят: простой не пишем
		last = b.clk
		return
	sig = h
	w += minf(90, b.clk - last)
	last = b.clk
	l.append({t = b.clk, w = w, e = c})
	if l.size() > MOST:
		var m := l.size() / 2
		var s: Array = []
		for i in l.size():
			if i > m or i % 2:
				s.append(l[i])
		l = s
## старше t помнить незачем
func trim(t: float) -> void:
	var i := 0
	while i < l.size() - 1 and l[i].t < t - GAP:
		i += 1
	l = l.slice(i)
	if l.size():
		fl = fl.filter(func(f): return f[0] >= l[0].w)

## провести бойцов назад к мигу t за ms. only — один боец, to — {боец: точка, где он обязан оказаться}
func back(t: float, only: Variant, to: Dictionary) -> void:
	last = -999.0
	tick()
	trim(t)
	if l.size() < 2:
		await b.wait(500)
		return
	var ms := 1500.0 + 700.0 * clampf((l[-1].w - l[0].w - 3000.0) / 16000.0, 0, 1)
	play = {t0 = b.clk, ms = ms, only = only, to = to, l = l, fl = fl if only == null else []}
	await b.wait(ms)
	step(1.0)
	for e in b.men:
		if on(e):
			e.an = "idle"
			e.t0 = b.clk
			e.from = e.at
	play = {}
	l = []
	fl = []
	sig = 0
	shine = b.clk

func at(v: float) -> int:
	var i := 0
	var j: int = play.l.size() - 1
	while i < j:
		var m := (i + j + 1) >> 1
		if play.l[m].w <= v:
			i = m
		else:
			j = m - 1
	return i
func now(u: float) -> float:
	return lerpf(play.l[-1].w, play.l[0].w, smoothstep(0, 1, u))
func fix(e: Battle.F, u: float) -> Vector2:
	var z: Array = play.l[0].e.get(e, [])
	return (play.to[e] - z[2]) * smoothstep(0.7, 1.0, u) if z.size() and play.to.has(e) else Vector2.ZERO

func step(u := -1.0) -> void:
	if u < 0:
		u = clampf((b.clk - play.t0) / play.ms, 0, 1)
	var c: Dictionary = play.l[at(now(u))].e
	for e in b.men:
		if not on(e) or not c.has(e):
			continue
		var z: Array = c[e]
		e.at = z[2] + fix(e, u)
		e.mt = -1
		e.pt = -9999
		e.fling = {}
		e.froze = -1
		e.pause = 0
		e.hold = false
		e.flew = Vector2.ZERO
		e.f = z[3]
		if play.only == null:
			e.hp = maxi(1, z[4])
		e.an = z[0]
		e.t0 = b.clk - (z[1] + 0.5) * 1000.0 / e.u.sp.anims.get(b.anim_key(e.an), [9])[0]

func tone() -> float:
	return clampf((b.clk - play.t0) / 160.0, 0, 1) * clampf((play.t0 + play.ms - b.clk) / 160.0, 0, 1)
## синие тени позади бойца: где он был только что
func trail(e: Battle.F, k: float) -> void:
	var u := clampf((b.clk - play.t0) / play.ms, 0, 1)
	var q := now(u)
	var sp: float = maxf(1.0, (play.l[-1].w - play.l[0].w) / play.ms)
	for s in [[230.0, 0.22], [140.0, 0.36], [65.0, 0.52]]:
		var z: Array = play.l[at(q + s[0] * sp)].e.get(e, [])
		if z.size():
			var p: Vector2 = z[2] + fix(e, u)
			if p.distance_to(e.at) > 3:
				D.frame(b, e.id, z[0], z[1], p.round(), k, z[3] < 0, Color(0.45, 0.72, 1.5, s[1] * e.vis))
## синева на земле
func under() -> void:
	if play.size() and play.only == null:
		b.draw_rect(Rect2(-900, -900, 3200, 4200), Color(0.08, 0.23, 0.53, 0.34 * tone()))
## числа опускаются обратно в бойцов: их рисует arena.gd вместе с обычными
func falls() -> Array:
	if play.is_empty():
		return []
	var q := now(clampf((b.clk - play.t0) / play.ms, 0, 1))
	var span := maxf(900, (play.l[-1].w - play.l[0].w) / play.ms * 300)
	return play.fl.filter(func(f): return q > f[0] and q < f[0] + span).map(func(f): return {p = f[1], up = 0, t = b.clk - 1100.0 * (q - f[0]) / span, s = f[2], col = f[3]})
## вверх бегут искры, в конце вспышка
func over() -> void:
	if b.clk - shine < 380:
		b.draw_rect(Rect2(-900, -900, 3200, 4200), Color(0.75, 0.89, 1.0, 0.42 * pow(1 - (b.clk - shine) / 380.0, 2)))
	if play.is_empty() or play.only != null:
		return
	var o := b.xy(b.cur.c) if b.cur else Vector2.ZERO
	for j in 30:
		var z := fposmod(b.clk * 0.0011 + j * 0.618, 1.0)
		b.draw_rect(Rect2((o + Vector2(fposmod(j * 0.381 + 0.07, 1.0) * 460 - 230, 260 - 560 * z)).round(), Vector2(2, 3 + j % 4)), Color(0.75, 0.9, 1.0, 0.8 * tone() * (1 - z)))
