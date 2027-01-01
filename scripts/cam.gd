extends RefCounted
## Камера боя: крупный вид едет за тем, кто ходит, и держит в кадре бьющего и цель. Для дальнего удара отъезжает.
## Поле двигают пальцем, щипком и колесом. Пока игрок сам смотрит поле, камера его не уводит до следующего хода.
## Кто бьёт и куда, говорит battle.gd в look

const PAD := Vector2(8, 24)  # сколько оставить между бойцом и краем окна, точек экрана
const CALM := Vector2(0.78, 0.82)  # спокойная зона: пока боец и цель в ней, камера стоит. Уже этого нельзя: ездит вдвое больше (проверка calm)
const SMALL := 30.0  # сдвиги меньше половины клетки не делаются
var a: Node  # Arena
var z := 1.0
var p := Vector2.ZERO  # какая точка поля посередине окна
var zv := 0.0
var pv := Vector2.ZERO
var zu := 0.0  # какое приближение хочет игрок, 0 — ещё не спрашивали
var to := Vector2.ZERO
var tz := 1.0
var last: Variant = null  # ради чего ехала в последний раз
var turn_n := -1
var moves := 0  # сколько раз за ход решала, куда смотреть
var door_n := -1  # в каком ходу уже показали тропу
var easy := 0  # сколько раз подряд хватило бы обычного приближения
var free := false  # игрок смотрит поле сам
var live := false
var at := 0
var save_at := 0

func reset() -> void:
	live = false
	free = false
	zu = 0.0
	last = null
	turn_n = -1
	door_n = -1
	easy = 0

## окно между лентой ходов и нижней плашкой, в точках экрана
func room() -> Rect2:
	var y: float = a.TOP + a.TAPE + (38.0 if a.boss_was >= 0 else 0.0)  # под полосой босса никто не прячется
	return Rect2(0, y, a.W + 2 * a.OX, a.H - a.BOT - 86 - y)
## что можно показывать: поле и немного вокруг. Дальше картинки нет
func land() -> Rect2:
	var fw: float = Battle.COLS * Battle.HW + Battle.HW / 2
	var fh: float = Battle.ROWS * Battle.HR + 18
	var side := 58.0 if a.fld.K.get("edge", "") in ["wall", "swall", "cwall", "hwall", "gwall", "iwall"] else 22.0  # у замка видны боковые стены
	var up := 118.0 if a.fld.K.has("vale") else 78.0  # в долине над полем видны стволы и стены великанов
	return Rect2(-side / 2, -up, fw + side, fh + 56 + up)
## всё поле целиком
func whole() -> float:
	var l := land()
	var r := room()
	return minf(minf((a.W + 2 * minf(a.OX, 170)) / l.size.x, r.size.y / l.size.y), 1.12)
## крупный вид: примерно в полтора-два раза крупнее. Если рядом есть увеличение, при котором точка рисунка занимает целое число точек экрана, берём его
func close() -> float:
	var w := whole()
	var n := clampf(1.1, w * 1.5, w * 1.8)
	n = maxf(minf(n, 1.5), w * 1.25)
	var s := dots()
	for i in [roundf(n * s), ceilf(n * s), floorf(n * s)]:
		if i / s >= w * 1.45 and i / s <= w * 1.85:
			return i / s
	return n
func dots() -> float:
	return maxf(0.1, a.get_viewport().get_final_transform().x.x)
func is_near() -> bool:
	return zu > whole() * 1.12
func wish() -> float:
	if zu <= 0:
		zu = clampf(close() * float(S.opt.get("zoom", 1.0)), whole() * 1.2, whole() * 2.8) if S.opt.get("near", true) else whole()
	zu = maxf(zu, whole())
	return zu

## кнопка «всё поле / крупно»
func toggle() -> void:
	S.opt.near = not is_near()
	S.opt.zoom = 1.0
	zu = close() if S.opt.near else whole()
	tz = zu
	free = false
	if a.bt.cur and not a.bt.unseen(a.bt.cur):
		to = hold(box_of(a.bt.cur).get_center(), tz)
	S.save_opt()
## щипок и колесо: q — точка окна, которая остаётся под пальцами
func pinch(k: float, q: Vector2) -> void:
	var w := whole()
	var f := field(q)
	zu = clampf(wish() * k, w, w * 2.8)
	z = zu
	tz = zu
	zv = 0.0
	free = true
	p = hold(f - (q - room().get_center()) / z)
	to = p
	pv = Vector2.ZERO
	S.opt.near = is_near()
	S.opt.zoom = zu / close() if S.opt.near else 1.0
	save_at = Time.get_ticks_msec() + 700
func drag(d: Vector2) -> void:
	free = true
	p = hold(p - d / z)
	to = p
	tz = z
	pv = Vector2.ZERO
	zv = 0.0
## поехать к точке поля и остаться там
func go(q: Vector2) -> void:
	free = true
	tz = wish()
	to = hold(q, tz)
func field(q: Vector2) -> Vector2:
	return p + (q - room().get_center()) / z

## не выехать за край поля
func hold(q: Vector2, k := -1.0) -> Vector2:
	if k < 0:
		k = z
	var l := land()
	var h := room().size / k / 2
	for i in 2:
		q[i] = l.get_center()[i] if h[i] * 2 >= l.size[i] - 1 else clampf(q[i], l.position[i] + h[i], l.end[i] - h[i])
	return q

static func box(q: Vector2, k := 1.0) -> Rect2:
	return Rect2(q.x - 30, q.y - 62 * k, 60, 62 * k + 26)
func fits(r: Rect2, k: float) -> bool:
	var v := room().size / k - PAD * 2 / k
	return r.size.x <= v.x and r.size.y <= v.y
func box_of(q: Battle.F, c := Vector2i(-9, -9)) -> Rect2:
	return box(a.bt.xy(q.c if c.x < -8 else c), D.bulk(q.u.sp))
## половина окна в точках поля: tight — спокойная середина кадра, иначе всё, что не под рамками
func half(k: float, tight: bool) -> Vector2:
	return room().size * CALM / 2 / k if tight else (room().size / 2 - PAD) / k
func seen(r: Rect2) -> bool:
	return Rect2(to - half(tz, false), half(tz, false) * 2).encloses(r)

## сделать так, чтобы r было видно. Уже видно посередине — камера стоит. Иначе сдвигается ровно настолько, насколько нужно,
## и отъезжает, только если r не помещается. Назад приближается не сразу, а заодно с другим движением
func show(r: Rect2, tight: bool, who: Array = []) -> void:
	var k := tz
	if not fits(r, tz):
		var v := room().size - PAD * 2
		tz = clampf(minf(v.x / r.size.x, v.y / r.size.y), whole(), tz)
		easy = 0
	elif tz < wish() - 0.001 and fits(r, wish()):
		easy += 1
	var q := to
	for t in 2:
		var h := half(tz, tight)
		var w := half(tz, false)
		for i in 2:
			var b := h[i] if r.size[i] <= h[i] * 2 else w[i]
			var lo := r.end[i] - b
			var hi := r.position[i] + b
			q[i] = (lo + hi) / 2 if lo > hi + 0.01 else clampf(to[i], lo, hi)
		q = hold(q, tz)
		for i in 2:  # ради мелочи не едем
			if is_equal_approx(k, tz) and absf(q[i] - to[i]) < SMALL and to[i] - w[i] <= r.position[i] and to[i] + w[i] >= r.end[i]:
				q[i] = to[i]
		if t == 0 and easy >= 3 and q != to and fits(r, wish()):  # всё равно едем: заодно вернуть приближение
			tz = wish()
			k = tz
			easy = 0
		else:
			break
	to = clear_of(hold(q, tz), who)

## кто-то из who оказался под лупой и кнопкой скорости: подвинуть поле ровно настолько, чтобы вышел
func clear_of(q: Vector2, who: Array) -> Vector2:
	var v := room()
	var corner := Rect2(a.W - 42, v.end.y - 80, 600, 600)
	var under := func(o: Vector2) -> Array:
		return who.map(func(b): return Rect2(v.get_center() + (b.position - o) * tz, b.size * tz).intersection(corner).size).filter(func(x): return x.x > 1 and x.y > 1)
	var l: Array = under.call(q)
	var best := q
	for s in l:
		for i in 2:
			var o := q
			o[i] += (s[i] + 2) / tz
			o = hold(o, tz)
			if under.call(o).is_empty() and (best == q or o.distance_to(q) < best.distance_to(q)):
				best = o
	return best

## начался ход игрока: виден боец и хотя бы одна цель, до которой он достаёт
func start_turn() -> void:
	var bt: Battle = a.bt
	var r := box_of(bt.cur)
	if bt.cur.c in bt.exits:  # стоит на выходе: тропа под ногами видна
		r = r.merge(box(bt.door_at(bt.cur.c)))
	var l: Array = a.sights()
	if l.any(func(q): return seen(box_of(q))):
		l = []
	for q in l:
		var r2 := r.merge(box_of(q))
		if fits(r2, maxf(whole(), wish() * 0.72)):  # ради ближней цели можно немного отъехать, дальних покажут стрелки у края
			r = r2
			break
	show(r, true, [box_of(bt.cur)])
func still() -> bool:
	return p.distance_to(to) < 1.0 and pv.length() < 6.0

func step() -> void:
	var bt: Battle = a.bt
	var now := Time.get_ticks_msec()
	var dt := clampf((now - at) / 1000.0, 0.0, 0.1)
	at = now
	if save_at and now > save_at:
		save_at = 0
		S.save_opt()
	if not live:
		tz = wish()
		to = hold(box_of(bt.cur).get_center() if bt.cur else land().get_center() + Vector2(0, land().size.y * 0.2), tz)
	if bt.hist.size() != turn_n:  # новый ход: игрок досмотрел, камера снова сама
		turn_n = bt.hist.size()
		free = false
		moves = 0
	# решает один раз: когда известно, куда боец пойдёт и ударит, или когда игроку пора выбирать
	var why: Variant = null
	if bt.look.size():
		if not bt.unseen(bt.look.e):
			why = bt.look
	elif bt.asking:
		why = bt.asking
	elif bt.waiting and bt.pick_cells.size():
		why = bt.pick_cells
	elif bt.waiting and moves == 0:
		why = turn_n
	if why != null and not is_same(why, last) and not free:
		last = why
		if bt.look.size():
			var r := Rect2()
			for c in bt.look.l:
				r = box_of(bt.look.e, c) if not r.has_area() else r.merge(box_of(bt.look.e, c))
			show(r, moves == 0 and not bt.auto, [box_of(bt.look.e), box_of(bt.look.e, bt.look.l[-1])])
		elif bt.asking:
			var r := box_of(bt.asking)
			for q in bt.wards(bt.asking):
				r = r.merge(box_of(q))
			show(r, false)
		elif bt.pick_cells.size():
			var r := box(bt.xy(bt.pick_cells[0]))
			for c in bt.pick_cells:
				r = r.merge(box(bt.xy(c)))
			show(r, false)
		else:
			start_turn()
		moves += 1
	elif bt.waiting and bt.cur and bt.cur.ally and bt.cur.c in bt.exits and door_n != turn_n and not free:  # встал на тропу: показать следы под ногами
		door_n = turn_n
		show(box(bt.door_at(bt.cur.c)), false)
	if not live:
		live = true
		p = to
		z = tz
		pv = Vector2.ZERO
		zv = 0.0
	# мягкая пружина: трогается и останавливается плавно
	var om := 7.0 * clampf(bt.pace(), 1.0, 1.7)
	var x := om * dt
	var e := 1.0 / (1.0 + x + 0.48 * x * x + 0.235 * x * x * x)
	var d := p - to
	var t := (pv + d * om) * dt
	pv = (pv - t * om) * e
	p = to + (d + t) * e
	var dz := z - tz
	var tq := (zv + dz * om) * dt
	zv = (zv - tq * om) * e
	z = tz + (dz + tq) * e
	if absf(z - tz) < 0.0005:
		z = tz
	p = hold(p)
	# поле стоит ровно по точкам экрана
	var s := dots()
	bt.scale = Vector2(z, z)
	bt.position = ((room().get_center() - p * z) * s).round() / s
