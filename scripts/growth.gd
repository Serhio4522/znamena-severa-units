extends RefCounted
## Экран прокачки. Раскладка со страницы «11. Повышение» в unit_trees_v7_visual:
## внизу боец сейчас, над ним карточки тех, кем он станет, а за их спиной
## стоят маленькие квадратики с вопросами, а кем игрок уже бывал — силуэтом. К ним идут короткие стрелочки: видно, какая ветка куда растёт.

const W := 320.0
const SIZES := [[30.0, 24.0, 19.0, 16.0], [20.0, 15.0, 14.0, 13.0]]  # вторая строка: мельче уже нельзя, дальше стопка
const GAP := 11.0  # место под стрелочку
const NAMES := {hp = "ОЗ", atk = "Атака", def = "Броня", ini = "Инициатива", agi = "Ловкость", move = "Ход", range = "Дальность"}
const ICONS := {hp = "heart", atk = "atk", def = "def", ini = "ini", agi = "agi", move = "move", range = "range"}
const SHADE := Color(0.6, 0.6, 0.68)   # невыбранное
const MUTED := Color(0.82, 0.76, 0.7)  # золото рамок без блеска

## Первое нажатие по карточке выбирает её и рассказывает о бойце внизу, второе повышает.
static func draw(m) -> void:
	m.wall_()
	var f: Dictionary = S.g.squad[m.sel]
	var u: Dictionary = D.units[f.id]
	var ks: Array = D.kids_of(f.id)
	if not m.up_pick in ks:
		m.up_pick = ""
	var end: float = m.H - m.BOT - 6
	var top: float = m.TOP + 48
	var q := "Кем станет %s?" % u.name
	if ks.is_empty():
		_final(m, f, u, top, end)
		q = "Прокачка"
	else:
		var h := _about_h(ks)
		_paths(m, u, ks, top, end - h - 30)
		_hint(m, f, u, end - h - 24)
		if m.up_pick:
			_about(m, D.units[m.up_pick], end - h, h)
		else:
			_now(m, f, u, end - h, h)
	if D.headw(q) > 236:
		q = "Кем станет?"
	m.header("", func(): m.go("squad"))
	if not m.toasting():
		D.head(m.ui, W / 2 + 16, m.TOP + 7, q)

## почему бойца ещё нельзя повысить до k, пусто — можно
static func _why(f: Dictionary, k: String) -> String:
	var no: String = S.allowed(k)
	return no if no else "" if S.g.creative or f.xp >= S.need_to(f.id, k) else "Нужно опыта: %d из %d" % [f.xp, S.need_to(f.id, k)]

## строка над нижней панелью: что будет от следующего нажатия
static func _hint(m, f: Dictionary, u: Dictionary, y: float) -> void:
	var r := Rect2(8, y, 304, 20)
	var s := "Нажмите на бойца, чтобы узнать о нём"
	var col := D.CREAM
	if m.up_pick:
		s = _why(f, m.up_pick)
		col = D.RED
		if s == "":
			s = "Нажмите ещё раз, и %s повысится" % f.name.get_slice(" ", 0)
			col = Color("fff0a8").lerp(Color("ffc850"), 0.5 + 0.5 * sin(m.now * 5))
	D.nine(m.ui, "tag", r)
	if m.boldw(s) < 290:
		m.B(W / 2, y + 2, s, col, 1)
	else:
		m.T(W / 2, y + 6, s, col, 1, 1)

## высота нижней панели одна на всех: карточки не прыгают между нажатиями
static func _about_h(ks: Array) -> float:
	var h := 90.0
	for k in ks:
		var v: Dictionary = D.units[k]
		var q := 57.0
		for A in v.ab:
			q += _line(A).size() * 11 + 3
		h = maxf(h, q)
	return minf(h, 168)
static func _line(A: Dictionary) -> PackedStringArray:
	return D.lines(A.n + ". " + A.t, 268)
## о выбранном бойце: все числа и способности словами
static func _about(m, v: Dictionary, y: float, h: float) -> void:
	m.panel(Rect2(8, y, 304, h))
	m.B(18, y + 8, v.name, D.GOLD)
	m.T(302, y + 11, D.rank(v), D.CREAM, 1, 2)
	var x := 16.0
	for k in NAMES:
		D.ico(m.ui, ICONS[k], x + 6, y + 31, 0.75)
		x += 17 + m.T(x + 15, y + 26, str(v[k])) + 7
	var yy := y + 42
	if v.ab.is_empty():
		m.P(18, yy + 3, 284, "Способности появятся дальше по ветке." if D.kids_of(v.id).size() else "Особых способностей нет.", D.CREAM, 1)
	for A in v.ab:
		var l := _line(A)
		var room := int((y + h - 8 - yy) / 11)
		if room < 1:
			break
		D.ab_icon(m.ui, A.icon, 24, yy + 7)
		for i in mini(l.size(), room):
			m.T(36, yy, l[i] + ("…" if i == room - 1 and l.size() > room else ""), D.GREEN if i == 0 and A.st != "old" else D.CREAM)
			yy += 11
		yy += 3

## боец сейчас
static func _now(m, f: Dictionary, u: Dictionary, y: float, h: float) -> void:
	m.panel(Rect2(8, y, 304, h))
	y += roundf((h - 84) / 2)
	D.slot(m.ui, f.id, Rect2(15, y + 6, 72, 72), Color.WHITE, "slot_2")
	var x := 97.0
	m.B(x, y + 6, f.name, D.GOLD)
	var need := S.need(f.id)
	m.T(x, y + 22, "%s, %s" % [u.name, D.rank(u)])
	if S.g.creative:
		m.T(x, y + 35, "Креатив: опыт не нужен", D.CREAM)
	else:
		var ok: bool = f.xp >= need
		m.T(x, y + 35, "Опыт %d из %d" % [f.xp, need] + (", можно повысить" if ok else ""), D.GREEN if ok else D.CREAM)
	_stats(m, u, x, y + 49)

static func _stats(m, u: Dictionary, x: float, y: float) -> void:
	var i := 0
	for k in NAMES:
		var xx = x + i % 4 * 51
		D.ico(m.ui, ICONS[k], xx + 7, y + 5 + i / 4 * 15, 0.75)
		m.T(xx + 17, y + i / 4 * 15, str(u[k]))
		i += 1

static func _changes(u: Dictionary, v: Dictionary) -> Array:
	return NAMES.keys().filter(func(k): return u[k] != v[k])
static func _skills(v: Dictionary) -> Array:
	return v.ab.filter(func(A): return A.st != "old")
static func _tw(cw: float) -> float:
	return cw - 14
static func _skill_h(A: Dictionary, w: float) -> float:
	return maxf(16, D.lines(A.n, w - 20).size() * 11) + 14 + D.lines(A.t, w).size() * 11

## карточки следующих бойцов, под каждой способность и цена
static func _paths(m, u: Dictionary, ks: Array, top: float, end: float) -> void:
	var n := ks.size()
	var gap := 4.0
	var full := (304.0 - gap * (n - 1)) / n
	var cw := minf(full, 190)
	var rows := 0
	var names := 0
	var deep := 0
	var ah := 0.0
	var why := 0
	for k in ks:
		var v: Dictionary = D.units[k]
		rows = maxi(rows, _changes(u, v).size())
		names = maxi(names, D.lines(v.name, cw - 8).size())
		deep = maxi(deep, D.depth(k))
		var h := 0.0
		for A in _skills(v):
			h += _skill_h(A, _tw(full)) + 6
		ah = maxf(ah, h)
		if S.allowed(k):
			why = maxi(why, D.lines(S.allowed(k), _tw(full)).size())
	if ah:
		ah += 10
	var pay: bool = u.branch != "hero" and not S.rich()
	var nh: float = 0.0 if S.g.creative else 12.0 + 14 * (1 + int(pay)) + why * 11
	var stack := 0.0
	for i in mini(deep, 4):
		stack += SIZES[0][i] + GAP
	# портрет побольше, если путей мало и место есть
	var pw := 72.0
	var rh := 13.0
	var free := end - top - stack - nh - ah - 12
	for big in [136.0, 104.0]:
		if big <= cw - 12 and free >= big + 24 + names * 11 + rows * rh:
			pw = big
			break
	var ch := pw + 23 + names * 11 + rows * rh
	ah = minf(ah, ah + free - ch)
	free = maxf(0, free - ch)
	if free > rows * 2:
		rh += 2
		ch += rows * 2
		free -= rows * 2
	var g := clampf(free / 6, 0, 8)
	var y := roundf(top + stack + maxf(0, free / 2 - g))
	g = roundf(g)
	if ah == 0 and n == 1:
		full = cw
	for i in n:
		var k: String = ks[i]
		var v: Dictionary = D.units[k]
		var on: bool = k == m.up_pick
		var free_: bool = m.up_pick == ""  # пока никто не выбран, все одинаково яркие
		var cx := roundf(W / 2 + (i - (n - 1) / 2.0) * (full + gap))
		var x := roundf(cx - cw / 2)
		var fx := roundf(cx - full / 2)
		var no: String = S.allowed(k)
		var col := Color.WHITE if on or free_ else Color(0.8, 0.8, 0.86)
		_behind(m, k, cx, minf(cw, 150), y, on)
		m.mark("ups", Rect2(fx, y - stack, full, stack))
		m.mark("cards", Rect2(fx, y, full, ch + 6 + g * 2 + (ah + 3 if ah > 0 else 0.0) + nh))
		m.hit(Rect2(fx, y - stack, full, stack + ch), func(): pick(m, k))
		_box(m, Rect2(x, y, cw, ch), "panel_dark", on)
		D.slot(m.ui, k, Rect2(cx - pw / 2, y + 8, pw, pw), col if no == "" else Color(0.5, 0.5, 0.6), "slot_4" if on else "slot_0")
		if no:
			D.ico(m.ui, "lock", cx + pw / 2 - 10, y + pw - 5, 0.9)
		var yy := y + pw + 13
		for s in D.lines(v.name, cw - 8):
			m.T(cx, yy, s, D.GOLD if on else D.CREAM, 1, 1)
			yy += 11
		yy += 3
		for q in _changes(u, v):
			_change(m, q, u[q], v[q], cx, cw, yy)
			yy += rh
		yy = y + ch + 3 + g
		if ah > 0:
			var r := Rect2(fx, yy, full, ah)
			D.nine(m.ui, "slot_1" if _skills(v).size() else "slot_0", r, Color(0.85, 0.85, 0.85) if on else SHADE)
			_skill(m, k, v, r)
			yy += ah + 3 + g
		if nh:
			var r := Rect2(fx, yy, full, nh)
			D.nine(m.ui, "slot_0", r, Color(0.9, 0.85, 0.8) if on else SHADE)
			_price(m, u, v, r, pay, no)
			m.hit(r, pick.bind(m, k))

static func pick(m, k: String) -> void:
	if m.up_pick != k:
		m.up_pick = k
		return
	var f: Dictionary = S.g.squad[m.sel]
	var no := _why(f, k)
	if no:
		m.say(no, true)
	else:
		m.promote(f)

static func _box(m, r: Rect2, name: String, on: bool) -> void:
	if on:
		m.ui.draw_rect(r.grow(2), D.INK)
		m.ui.draw_rect(r.grow(1), Color("c79a4a"))
	D.nine(m.ui, name, r, Color.WHITE if on else Color(0.78, 0.76, 0.84))

static func _change(m, q: String, a: int, b: int, cx: float, cw: float, y: float) -> void:
	var good := D.GREEN if b > a else D.RED
	if cw > 120:  # места хватает на слово
		var x := cx - 66
		D.ico(m.ui, ICONS[q], x + 6, y + 5, 0.75)
		m.T(x + 17, y, NAMES[q], D.DIM)
		m.T(cx + 66 - 21, y, "%d →" % a, D.DIM, 1, 2)
		m.T(cx + 66, y, str(b), good, 1, 2)
		return
	D.ico(m.ui, ICONS[q], cx - 30, y + 5, 0.75)
	m.T(cx + 9, y, "%d →" % a, D.DIM, 1, 2)
	m.T(cx + 14, y, str(b), good)

static func _skill(m, k: String, v: Dictionary, r: Rect2) -> void:
	var l := _skills(v)
	var w := _tw(r.size.x)
	var x := r.position.x + 7
	var y := r.position.y + 8
	if l.is_empty():
		m.P(x, y, w, "Новых способностей нет", D.DIM, 1)
		return
	for A in l:
		var room := int((r.end.y - y - maxf(16, D.lines(A.n, w - 20).size() * 11) - 18) / 11)
		if room < 1:
			break
		D.ab_icon(m.ui, A.icon, x + 8, y + 7)
		var y0 := y
		y = maxf(m.P(x + 20, y if D.lines(A.n, w - 20).size() > 1 else y + 3, w - 20, A.n, D.GREEN), y + 16)
		m.T(x, y + 1, "новая" if A.st == "new" else "стала сильнее", D.DIM)
		y = m.P(x, y + 14, w, A.t, D.CREAM, 0, true, room) + 6
		m.hit(Rect2(r.position.x, y0 - 4, r.size.x, y - y0), pick.bind(m, k))

static func _price(m, u: Dictionary, v: Dictionary, r: Rect2, pay: bool, no: String) -> void:
	var x := r.position.x + 7
	var y := r.position.y + 8
	var wide := r.size.x > 120
	var l := [["xp", ("Нужно опыта: %d" if wide else "%d опыта") % S.need_to(u.id, v.id)]]
	if pay and u.tree == "merchant":
		l.append(["gold", ("Приносит: +%d → +%d в день" if r.size.x > 200 else "+%d → +%d в день") % [S.PURSE[clampi(u.tier, 0, 4)], S.PURSE[clampi(v.tier, 0, 4)]]])
	elif pay:
		l.append(["gold", ("Содержание: %d → %d в день" if r.size.x > 200 else "%d → %d в день") % [S.wage_of(u.id), S.wage_of(v.id)]])
	for q in l:
		D.ico(m.ui, q[0], x + 6, y + 5, 0.75)
		m.T(x + 17, y, q[1], D.CREAM)
		y += 14
	if no:
		m.P(x, y, _tw(r.size.x), no, D.RED)

## дальние ступени за спиной карточки: ряды маленьких квадратиков, от каждого бойца стрелочки к тем, кем он может стать
static func _behind(m, id: String, cx: float, cw: float, y: float, on: bool) -> void:
	var rows := []  # ступени: [[кто (в стопке их несколько), номер родителя в прошлом ряду]]
	var cur := [[[id], 0]]
	var ends := 0  # сколько веток уже закончилось ниже
	for z in 4:
		var next := []
		var piles := []
		for i in cur.size():
			var kids := {}
			for u in cur[i][0]:
				for k in D.kids_of(u):
					kids[k] = 1
			for k in kids:
				next.append([[k], i])
			if kids.size():
				piles.append([kids.keys(), i])
		if next.is_empty():
			break
		ends += cur.size() - piles.size()
		if (next.size() + ends) * (SIZES[1][z] + 2) > cw + 2:  # по одному не влезают: стопка от каждого
			next = piles
		rows.append(next)
		cur = next
	if rows.is_empty():
		return
	# места: крайние квадратики стоят ровным рядом, боец точно посередине под своими следующими, поэтому стрелочки прямые
	var spots := []
	for z in rows.size():
		var l := []
		l.resize(rows[z].size())
		spots.append(l)
	var count := [0.0]
	var place := [Callable()]
	place[0] = func(z: int, i: int) -> float:
		var l := []
		if z + 1 < rows.size():
			for j in rows[z + 1].size():
				if rows[z + 1][j][1] == i:
					l.append(place[0].call(z + 1, j))
		if l.is_empty():
			l = [count[0]]
			count[0] += 1
		spots[z][i] = (l[0] + l[-1]) / 2
		return spots[z][i]
	var first := []
	for i in rows[0].size():
		first.append(place[0].call(0, i))
	place[0] = Callable()
	var mid: float = (first[0] + first[-1]) / 2
	var reach := 0.5
	for l in spots:
		for v in l:
			reach = maxf(reach, absf(v - mid) + 0.5)
	var unit: float = minf(cw / (reach * 2), SIZES[0][mini(rows.size() - 1, 3)] + 6)
	if rows.size() == 1:
		unit = minf(cw / (reach * 2), SIZES[0][0] + 6)
	unit = floorf(unit / 2) * 2
	var dark := (MUTED if on else SHADE)
	var line := Color("d9a441") if on else Color("8f86a3")
	var from := [cx]
	var fy := y
	for z in rows.size():
		var n: int = rows[z].size()
		var near := 99.0
		for i in range(1, n):
			near = minf(near, spots[z][i] - spots[z][i - 1])
		var s: float = maxf(minf(SIZES[0][z], floorf(near * unit) - 3), 12)
		var top := fy - GAP - s
		var xs := []
		for i in n:
			xs.append(roundf(cx + (spots[z][i] - mid) * unit))
		_arrows(m, rows[z], from, xs, fy, top + s, line.darkened(z * 0.08))
		for i in n:
			var r := Rect2(roundf(xs[i] - s / 2), top, s, s)
			if rows[z][i][0].size() > 1:  # несколько вариантов: края нижних карточек видны сверху
				for d in [4, 2]:
					m.ui.draw_rect(Rect2(r.position + Vector2(d / 2, -d), Vector2(s - d, 3)).grow(1), D.INK)
					m.ui.draw_rect(Rect2(r.position + Vector2(d / 2, -d), Vector2(s - d, 2)), line.darkened(0.15 + d * 0.08))
			m.ui.draw_rect(r.grow(1), D.INK)
			D.nine(m.ui, "slot_4" if on else "slot_0", r, dark.darkened(z * 0.07))
			var met: Array = rows[z][i][0].filter(func(q): return S.met(q))
			if met.size():  # этой веткой игрок уже ходил: вместо вопроса силуэт
				m.ui.draw_rect(r.grow(-2), (Color("7d6038") if on else Color("565069")).darkened(z * 0.05))
				D.pic(m.ui, met[0], r.grow(-2 if s >= 24 else -1), Color(0.05, 0.03, 0.08))
				continue
			var k := 2 if s >= 24 else 1
			m.T(roundf(xs[i]) + k, top + roundf((s - 8 * k) / 2), "?", (Color("d8ac5c") if on else Color("9d94a8")).darkened(z * 0.05), k, 1)
		from = xs
		fy = top

## стрелочки между рядами: ствол вверх от родителя, перекладина и короткие острия у каждого ребёнка
static func _arrows(m, row: Array, from: Array, xs: Array, y0: float, y1: float, col: Color) -> void:
	var mid := roundf(y0 - 4)
	for p in from.size():
		var kids := range(row.size()).filter(func(i): return row[i][1] == p)
		if kids.is_empty():
			continue
		var a: float = roundf(from[p])
		var lo: float = minf(a, xs[kids[0]])
		var hi: float = maxf(a, xs[kids[-1]])
		var l := [Rect2(a, mid, 1, y0 - mid), Rect2(lo, mid, hi - lo + 1, 1)]
		for i in kids:
			var x: float = xs[i]
			l.append(Rect2(x, y1 + 1, 1, mid - y1 - 1))
			l.append(Rect2(x - 1, y1 + 2, 3, 1))
			if y0 - y1 > 7:
				l.append(Rect2(x - 2, y1 + 3, 5, 1))
		for r in l:
			m.ui.draw_rect(r.grow(1), D.INK)
		for r in l:
			m.ui.draw_rect(r, col)

## дальше расти некуда: просто хорошо показать бойца
static func _final(m, f: Dictionary, u: Dictionary, top: float, end: float) -> void:
	m.panel(Rect2(8, top, 304, end - top))
	D.slot(m.ui, f.id, Rect2(W / 2 - 68, top + 16, 136, 136), Color.WHITE, "slot_4")
	var y := top + 162
	m.T(W / 2, y, f.name, D.GOLD, 1, 1)
	m.T(W / 2, y + 13, "%s, %s" % [u.name, D.rank(u)], D.CREAM, 1, 1)
	m.T(W / 2, y + 30, "Это вершина ветки, выше расти некуда", D.DIM, 1, 1)
	_stats(m, u, 64, y + 50)
	y += 88
	for A in u.ab:
		var h := 18 + D.lines(A.t, 258).size() * 11
		if y + h > end - 10:
			break
		D.ab_icon(m.ui, A.icon, 26, y + 7)
		m.T(40, y, A.n, D.GREEN)
		m.hit(Rect2(12, y - 2, 296, h), func(): m.ability_info(A))
		y = m.P(40, y + 12, 262, A.t) + 6
