class_name Arena
extends Kit
## Экран боя: поле, лента ходов сверху, карточка бойца снизу, шестиугольники способностей над целями

const Cam = preload("res://scripts/cam.gd")
const Forecast = preload("res://scripts/forecast.gd")
const Boss = preload("res://scripts/bosses.gd")
var cam := Cam.new()  # крупный вид, едет за тем, кто ходит
var bt: Battle
var fld: Field
var aim_trap := {}
var aim_cell := {}  # способность героя ждёт клетку: {o, got}
var opts: Array = []  # шестиугольники: {A, q, c, why}
var okey := ""
var on_end := Callable()
var info: Battle.F = null
var tap_t := 0
var tap_who: Battle.F = null
var btitle := ""
var tape_x := {}  # где сейчас каждая карточка ленты ходов
var tape_t := 0.0
var tape_at := -1.0
var tape_n := -1
var tape_l: Array = []
var quick := false  # для проверок: бой считается сразу, без показа
var can_flee := true
const TAPE := 66.0  # высота ленты ходов
var go_ask: Battle.F = null  # кого спросили, уходить ли
var go_t := 0
var sel_A := {}  # способность, выбранная внизу: числа под врагами считаются для неё, нажатие на цель её применяет
var sel_of: Battle.F = null
var hint_ := {}  # короткая подсказка над бойцом: {q, s, t}
var fore_key := ""
var hurts := {}  # что снимет удар: {боец: {lo, hi, why, sure, may}}, см. forecast.gd
var wait_from := 0  # с какого мгновения ждём игрока: палец, опущенный раньше, метил в прошлый ход
var was_wait := false

func build_arena() -> void:
	cam.a = self
	fld = Field.new()
	add_child(fld)
	for n in [fld.front, fld.air, fld.glow]:  # это рисуется поверх бойцов
		add_child(n)
	show_field(false)
func show_field(on: bool) -> void:
	for n in [fld, fld.front, fld.air, fld.glow]:
		n.visible = on

func battle(mine: Array, foes: Array, o: Dictionary, end: Callable) -> void:
	if bt:
		bt.queue_free()
	bt = Battle.new()
	bt.ask_ward = OS.get_cmdline_user_args().is_empty()
	bt.material = pixel
	bt.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	add_child(bt)
	bt.ground.snow = o.get("snow", 0.0)
	bt.gold = o.get("gold", 300)
	on_end = end
	btitle = o.get("title", "Битва")
	can_flee = o.get("flee", true)
	bt.ground_plan = Field.plan(o.get("field", "forest"), o.get("seed", 0), mine.size(), foes.size() + o.get("wing", []).size(), o.get("tiny", false), o.get("size", []))
	bt.ground_plan.house = o.get("house", "")
	move_child(bt, fld.get_index() + 1)
	bt.wing = o.get("wing", [])
	bt.wing_tint = o.get("wing_tint", Color.WHITE)
	bt.wolves = o.get("wolves", 0)
	bt.setup(mine, foes, 0, o.get("tint", Color.WHITE))
	S.Lair.crown(bt, o.get("lord", ""))  # хозяин логова крепче обычного
	bt.enlist(foes, o.get("hurt", []), bt.wing.size() > 0)
	bt.enlist(bt.wing, o.get("wing_hurt", []))
	Storm.sky(bt)
	if not can_flee:
		bt.shut = bt.exits
		bt.exits = []
	bt.speed = S.opt.speed
	bt.over.connect(_over)
	bt.fast = quick
	tape_x = {}
	tape_at = -1.0
	scroll.tape = 0.0
	tape_o = 0.0
	boss_form = 1
	boss_was = 1.0 if bt.men.any(func(q): return Boss.on(q)) else -1.0
	aim_trap = {}
	info = null
	go_ask = null
	okey = ""
	fore_key = ""
	hurts = {}
	sel_A = {}
	hint_ = {}
	was_wait = false
	cam.reset()
	if not quick:
		fld.build(bt.ground_plan, pixel)
		show_field(true)
	go("battle")
	Snd.play(o.get("music", ["battle_medieval", "battle_battlegrounds"].pick_random()))
	fit()
	bt.start()
	if not can_flee:
		say("Враг догнал вас: с поля не уйти")

func _over(win: bool) -> void:
	Snd.play("")
	Snd.sting("stinger_victory" if win else "stinger_defeat")
	on_end.call(win, bt)
func leave_arena() -> void:
	show_field(false)
	if bt:
		bt.queue_free()
		bt = null

func fit() -> void:
	if bt == null:
		return
	bt.set_process(info == null and (modal.is_empty() or modal.has("btns")))  # пока читают свиток, бой стоит
	cam.step()
	var up: Array = bt.risen()
	if up.size() or fld.has_meta("up"):  # земля встаёт дыбом
		fld.fm.set_shader_parameter("quakes", up.size())
		if up.size():
			var l := up.duplicate()
			while l.size() < 19:
				l.append(Vector4.ZERO)
			fld.fm.set_shader_parameter("quake", l)
			fld.set_meta("up", 1)
		else:
			fld.remove_meta("up")
	var hit_t: float = bt.clk - bt.shake_t
	if bt.quakes.size() and hit_t < 150 and cam.still() and S.opt.get("shake", true):  # вздрагивает только от удара о землю, коротко
		bt.position.y += sin(hit_t / 19.0) * 1.3 * (1.0 - hit_t / 150.0)
	for n in [fld, fld.front, fld.air, fld.glow]:
		n.scale = bt.scale
		n.position = bt.position

func scr_of(p: Vector2) -> Vector2:
	return (bt.position + p * bt.scale.x) - Vector2(OX, 0)
## точка поля под точкой экрана
func on_field(p: Vector2) -> Vector2:
	return (p + Vector2(OX, 0) - bt.position) / bt.scale.x
func cell_at(p: Vector2) -> Vector2i:
	var f := on_field(p)
	var b = Vector2i(-1, -1)
	var bd := 40.0
	for y in Battle.ROWS:
		for x in Battle.COLS * 2:
			var c = Vector2i(x, y)
			if Battle.inside(c):
				var d = (bt.xy(c) - Vector2(0, 4)).distance_to(f)
				if d < bd:
					bd = d
					b = c
	return b
const NEAR := 15.0  # насколько палец может промахнуться, точек экрана
## сколько от точки поля до фигурки бойца, 0 — попали
func gap_man(q: Battle.F, f: Vector2) -> float:
	var k := D.bulk(q.u.sp)
	var o := f - bt.pos_of(q)
	return Vector2(maxf(0, absf(o.x) - 20 * k), maxf(0, maxf(-58 * k - o.y, o.y - 10))).length()
func gap_cell(c: Vector2i, f: Vector2) -> float:
	return maxf(0, (bt.xy(c) - Vector2(0, 4)).distance_to(f) - 29)
## ближайшее к пальцу из списка бойцов или клеток, если он промахнулся не дальше NEAR
func nearest(l: Array, p: Vector2) -> Variant:
	var f := on_field(p)
	var b: Variant = null
	var bd := NEAR / bt.scale.x + 0.01
	for q in l:
		var d: float = gap_cell(q, f) if q is Vector2i else minf(gap_man(q, f), gap_cell(q.c, f) + 0.5)
		if d < bd:
			bd = d
			b = q
	return b
## боец под пальцем или совсем рядом
func man_at(p: Vector2) -> Battle.F:
	var e = bt.who(cell_at(p))
	if e and not bt.unseen(e):
		return e
	return nearest(bt.men.filter(func(q): return not bt.unseen(q)), p)
## во что целил палец: боец или клетка. Сначала тот, кого можно ударить, потом клетка, куда можно пойти, потом остальные
func aimed(p: Vector2) -> Variant:
	var f := on_field(p)
	var c := cell_at(p)
	var open := func(x: Vector2i) -> bool: return bt.way.has(x) and not bt.way[x].busy and bt.who(x) == null and sel_A.is_empty()
	var foes: Array = targets()
	var q: Variant = nearest(foes, p)
	if q and (gap_man(q, f) <= 0 or q.c == c or not open.call(c)):
		var o: Battle.F = bt.who(c)  # палец на клетке другого бойца, а этот только рядом
		if o == null or o in foes or bt.unseen(o) or gap_man(q, f) <= 0:
			return q
	if open.call(c):
		return c
	var m := man_at(p)
	if m and (m.c == c or gap_man(m, f) <= 0):
		return m
	var w: Variant = nearest(bt.way.keys().filter(open), p)
	return w if w != null else m if m else c
## в кого на самом деле уйдёт удар: у вихря значок над бойцом, а цель рядом
func victim(o: Dictionary) -> Battle.F:
	return o.get("foe", o.q)
## кого сейчас можно выбрать целью
func targets() -> Array:
	options()
	var l: Array = []
	if sel_A.size():
		for o in opts:
			if o.A == sel_A and not o.why:
				l.append(o.q)
	else:
		l = foresee().keys().filter(func(q): return bt.foe(q, bt.cur))
	return l
## для камеры: где стоят цели, сначала ближние
func sights() -> Array:
	var l := targets()
	if l.is_empty():
		l = bt.men.filter(func(q): return bt.foe(q, bt.cur) and not bt.unseen(q))
	var c: Vector2i = bt.cur.c
	l.sort_custom(func(a, b): return Battle.dist(a.c, c) < Battle.dist(b.c, c))
	return l
## что снимет удар или выбранная способность каждому, до кого боец достаёт. Считается один раз, пока ничего не изменилось
func foresee() -> Dictionary:
	if not bt.waiting or bt.cur == null or not bt.cur.ally:
		hurts = {}
		fore_key = ""
		return hurts
	var e := bt.cur
	options()
	var o: Dictionary = {}  # на какую способность нажимают прямо сейчас
	if down != null and not moved and down.has("opt") and down.opt.A != BOOM and not down.opt.why:
		o = down.opt
	var k := "%s|%s|%s|%s|%s" % [okey, sel_A.get("n", ""), [o.A.n, o.q.uid] if o else "", [bt.arc.t, bt.arc.c] if bt.arc.size() else "", bt.gold]
	if k == fore_key:
		return hurts
	fore_key = k
	hurts = {}
	if bt.arc.size():
		hurts = Forecast.of(bt, e, bt.arc.A, bt.who(bt.arc.t), bt.arc.c, bt.arc.t)
	elif o:
		hurts = Forecast.of(bt, e, o.A, null if bt.on_self(o.A) else victim(o), o.c, victim(o).c)
	elif sel_A.size():
		for x in opts:
			if x.A == sel_A and not x.why:
				var d: Dictionary = Forecast.of(bt, e, x.A, victim(x), x.c, victim(x).c)
				if x.has("foe"):
					hurts.merge(d)
				if d.has(x.q):
					hurts[x.q] = d[x.q]
	elif bt.can_hit(e):
		for q in bt.men:
			if bt.foe(q, e) and not bt.hidden(q, e):
				var c: Variant = bt.hit_from(e, q, bt.way)
				if c != null:
					var d: Dictionary = Forecast.of(bt, e, {}, q, c, q.c)
					if d.has(q):
						hurts[q] = d[q]
	return hurts

## бросок бумеранга: первое нажатие показывает полёт, второе бросает, другая клетка меняет полёт
const BOOM := {n = "Бросок", icon = "wind", aim = "shot", r = 1, R = {m = "act"}, t = "Выбрать клетку, вокруг которой бумеранг развернётся. Цель получает полный удар, все на пути туда и обратно по 60%."}
func aim_arc(A: Dictionary, from: Vector2i, t: Vector2i) -> void:
	bt.arc = {c = from, t = t, A = A, r = bt.reach_r(bt.cur, from) if A.is_empty() else int(A.r), l = bt.loop_hits(bt.cur, from, t)}
	say("Ещё раз на ту же клетку: бросить. Другая клетка: другой полёт", true)
func arc_tap(c: Vector2i) -> void:
	var a: Dictionary = bt.arc
	var e = bt.cur
	if c == a.t:
		bt.arc = {}
		Snd.tap()
		if a.A.is_empty():
			bt.chosen.emit({t = "hit", q = bt.who(c), at = c, c = a.c})
		else:
			bt.chosen.emit({t = "use", A = a.A, q = bt.who(c), c = a.c})
	elif c.x >= 0 and c != a.c and Battle.dist(a.c, c) <= a.r and not bt.screened(a.c, c) and not bt.stones.has(c) and (a.A.is_empty() or bt.who(c) and bt.foe(bt.who(c), e) and bt.blocked(e, a.A, bt.who(c)) == ""):
		Snd.tap()
		aim_arc(a.A, a.c, c)
	else:
		bt.arc = {}

func options() -> void:
	var e = bt.cur
	var k = "%d|%d|%d|%s|%d" % [e.uid, e.act, e.mv, e.c, bt.stats.skills + bt.stats.hits]
	if k == okey:
		return
	okey = k
	opts = []
	if sel_of != e:
		sel_of = e
		sel_A = {}
	if e.act <= 0:
		return
	if bt.loops(e, {}) and bt.can_hit(e):
		opts.append({A = BOOM, q = e, c = e.c, why = ""})
	for A in bt.acts(e):
		if bt.on_self(A) or A.has("trap"):
			opts.append({A = A, q = e, c = e.c, why = bt.blocked(e, A)})
			continue
		if bt.spins(A):  # вихрь: значок над самим бойцом, он раскручивается там, где стоит
			var near: Array = bt.spun(e, A)
			var why: String = bt.blocked(e, A, near[0] if near.size() else null)
			opts.append({A = A, q = e, foe = near[0] if near.size() else e, c = e.c, why = why if why else "" if near.size() else "Рядом нет врагов"})
			continue
		for q in bt.pool(e, A):
			var c: Variant = bt.spot(e, A, q.c, bt.way)
			if c != null:
				opts.append({A = A, q = q, c = c, why = bt.blocked(e, A, q)})

func use(o: Dictionary) -> void:
	if o.why:
		say(o.why)
		return
	if o.A == BOOM:  # вершина дуги сначала у ближнего врага или прямо вперёд
		var e = bt.cur
		var l = bt.ring(e.c, bt.reach_r(e)).filter(func(c): return c != e.c and not bt.screened(e.c, c) and not bt.stones.has(c))
		var foes = bt.men.filter(func(q): return bt.foe(q, e) and not bt.hidden(q, e))
		foes.sort_custom(func(a, b): return Battle.dist(a.c, e.c) < Battle.dist(b.c, e.c))
		var z: Vector2i = foes[0].c if foes.size() else e.c + Vector2i(e.f * 4, 0)
		l.sort_custom(func(a, b): return bt.xy(a).distance_to(bt.xy(z)) < bt.xy(b).distance_to(bt.xy(z)))
		if l.size():
			aim_arc({}, e.c, l[0])
		return
	if bt.loops(bt.cur, o.A):
		if bt.arc.get("A", {}) == o.A and bt.arc.t == o.q.c:
			arc_tap(o.q.c)
		else:
			aim_arc(o.A, o.c, o.q.c)
		return
	bt.arc = {}
	if o.A.R.has("pw") and Hero.wants(o.A):
		var l: Array = Hero.cells(bt, bt.cur, o.A, null if bt.on_self(o.A) else victim(o))
		if l.size():
			aim_cell = {o = o, got = []}
			bt.pick_cells = l
			say(Hero.ask(o.A))
			return
	if o.A.has("trap"):
		aim_trap = o.A
		bt.pick_cells = bt.ring(o.q.c, int(o.A.r)).filter(func(c): return c != o.q.c and bt.trap_at(c).is_empty() and not bt.iced(c) and (o.A.has("net") or bt.vacant(c)))
		say("Куда поставить? Нажмите на жёлтую клетку")
		return
	bt.chosen.emit({t = "use", A = o.A, q = null if bt.on_self(o.A) else victim(o), c = o.c})

## клетка для способности героя: врата просят вторую
func cell_tap(z: Variant) -> void:
	var o: Dictionary = aim_cell.get("o", {})
	bt.pick_cells = []
	if z == null:
		aim_cell = {}
		return
	aim_cell.got.append(z)
	if o.A.R.pw == "gates" and aim_cell.got.size() < 2:
		bt.pick_cells = Hero.cells(bt, bt.cur, o.A, null, z)
		say("Где поставить второй портал?")
		return
	var a := {t = "use", A = o.A, q = null if bt.on_self(o.A) else victim(o), c = o.c, cell = aim_cell.got[0], cell2 = aim_cell.got[-1]}
	aim_cell = {}
	Snd.tap()
	bt.chosen.emit(a)
## нажатие на поле пальцем. Палец, опущенный ещё до начала этого хода, ничего не решает: он метил в прошлого бойца
func field_tap(p: Vector2) -> void:
	if bt.waiting and down_t < wait_from:
		return
	battle_tap(p)
func battle_tap(p: Vector2) -> void:
	if info:
		info = null
		return
	hint_ = {}
	var c = cell_at(p)
	var e = bt.cur
	if bt.asking:
		var l: Array = bt.wards(bt.asking)
		var w: Variant = nearest(l, p)
		var m := man_at(p)
		if m and not m in l and m.c == c and (w == null or gap_man(w, on_field(p)) > 0):  # палец точно на другом: соседа за него не выбираем
			hint(m, "Его прикрыть нельзя")
		elif w:
			bt.chosen.emit({t = "ward", q = w})
		return
	if not bt.waiting:
		peek(man_at(p))
		return
	if bt.pick_cells.size():
		var z: Variant = nearest(bt.pick_cells, p)
		if aim_cell:
			cell_tap(z)
		elif z != null:
			if aim_trap:
				var A = aim_trap
				aim_trap = {}
				bt.pick_cells = []
				bt.chosen.emit({t = "use", A = A, at = z, c = e.c})
			else:
				bt.chosen.emit({t = "cell", c = z})
		elif aim_trap:
			aim_trap = {}
			bt.pick_cells = []
		return
	if bt.arc.size():
		var m: Variant = nearest(bt.men.filter(func(q): return bt.foe(q, e) and not bt.unseen(q)), p)
		arc_tap(m.c if m and (c.x < 0 or gap_man(m, on_field(p)) <= 0) and not (bt.who(c) and bt.foe(bt.who(c), e)) else c)  # пустая клетка рядом с врагом тоже цель
		return
	var f := on_field(p)
	if c == e.c and c in bt.exits:  # стоит на тропе: нажал на него самого, значит уходит
		step_out(e)
		return
	for d in bt.exits + bt.shut:  # следы сапог и всё, что ниже них: там поля уже нет, промахнуться нельзя
		var o: Vector2 = f - bt.door_at(d)
		if absf(o.x) < 30 and o.y > -11 or absf(o.x) < 48 and o.y > 4:
			step_out(e)
			return
	if e.tow and e.act > 0:
		var z: Variant = nearest(bt.toss_cells(e), p)
		if z != null:
			bt.chosen.emit({t = "toss", c = z})
			return
	var to: Variant = aimed(p)
	if to is Vector2i:
		sel_A = {}  # нажал на землю: передумал применять и просто идёт
		if bt.way.has(to) and not bt.way[to].busy:
			bt.chosen.emit({t = "move", c = to})
		elif to.x >= 0:
			say(why_far(e, to))
		return
	var q: Battle.F = to
	if sel_A.size():
		for o in opts:
			if o.A == sel_A and o.q == q:
				if o.why:
					hint(q, o.why)
				else:
					use(o)
				return
		var was := sel_A
		sel_A = {}  # не достал — способность снята, и следующий тап снова обычный ход или удар
		if q != e and was.get("aim", "") != "self" and bt.foe(q, e) != was.has("ally"):
			hint(q, "«%s» отсюда не достаёт" % was.n)
			return
	if not bt.foe(q, e):
		var no: String = "" if q == e else bt.trade_no(e, q, bt.way)
		if q != e and no == "":  # на своего: меняются местами
			Snd.tap()
			bt.chosen.emit({t = "swap", q = q})
			return
		peek(q)
		if no and q != e:
			hint_.s += ". Местами не поменяться: " + no
		return
	if not bt.can_hit(e):
		hint(q, "Оружие перезаряжается" if e.cd.has("shot") else "%s уже %s" % [e.name, S.past(e.id, "бил", "била")])
		return
	var h: Variant = bt.hit_from(e, q, bt.way)
	if h == null:
		hint(q, "Не достать: подойдите ближе")
		return
	for s in e.st:
		if s.v.has("only") and s.by and not s.by.dead and s.by != q:
			hint(q, "Его дразнит %s: бить можно только его" % s.by.name)
			return
	Snd.tap()
	if bt.loops(e, {}):
		aim_arc({}, h, q.c)
		return
	bt.chosen.emit({t = "hit", q = q, c = h})
## короткая подсказка над бойцом. Ход она не тратит и ничего не закрывает
func hint(q: Battle.F, s: String) -> void:
	hint_ = {q = q, s = s, t = Time.get_ticks_msec()}
	Snd.ui("ui_error", 0.4)
func peek(q: Battle.F) -> void:
	if q == null:
		return
	hint_ = {q = q, s = "Ходит сейчас. Пропустить: песочные часы" if q == bt.cur and bt.waiting else "ОЗ %d из %d" % [q.hp, q.mx], t = Time.get_ticks_msec()}
	Snd.tap()
func hint_paint() -> void:
	if hint_.is_empty():
		return
	var q: Battle.F = hint_.q
	var t: int = Time.get_ticks_msec() - hint_.t
	if t > 2800 or q.dead or q.gone or bt.unseen(q):
		hint_ = {}
		return
	var l := D.lines(hint_.s, 150)
	var w := D.width(q.name)
	for s in l:
		w = maxf(w, D.width(s))
	w += 40
	var h := 22.0 + l.size() * 11
	var p := scr_of(bt.pos_of(q) - Vector2(0, 62 * D.bulk(q.u.sp)))
	var x := roundf(clampf(p.x - w / 2, 4 - OX, W + OX - w - 4))
	var y := roundf(clampf(p.y - h - 2 - maxf(0, 1 - t / 90.0) * -5, TOP + TAPE + (42 if boss_was >= 0 else 4), H - BOT - 90 - h))
	panel(Rect2(x, y, w, h))
	T(x + 8, y + 6, q.name, D.BLUE if q.ally else D.RED)
	for i in l.size():
		T(x + 8, y + 17 + i * 11, l[i], D.CREAM)
	var r := Rect2(x + w - 28, y + h / 2 - 11, 22, 22)
	var pr := hit(r.grow(5), func(): info = q; hint_ = {})
	D.nine(ui, "btn_scroll" + ("_d" if pr else ""), r)
	B(r.get_center().x, r.position.y + 3 + int(pr), "i", Color("4a2822"), 1, true)
## способность в нижней плашке: нажать — выбрать, ещё раз — убрать, подержать — прочитать
func pick_ability(A: Dictionary) -> void:
	var e := bt.cur
	if A.R.m != "act" or not e.ally or not bt.waiting or e.act <= 0:
		ability_info(A)
		return
	bt.arc = {}
	if sel_A == A:
		sel_A = {}
		return
	var why := bt.blocked(e, A)
	if why:
		say(why, true)
		return
	options()
	var l := opts.filter(func(o): return o.A == A)
	if l.is_empty():
		say("%s: некого, подойдите ближе" % A.n, true)
		return
	sel_A = A
	say("%s: нажмите на цель" % A.n if l[0].q != e else "%s: нажмите на значок над бойцом" % A.n)

## лента ходов: по центру крупно тот, кто ходит, слева в тени уже походившие, справа следующие. Карточки плавно едут, павшие исчезают.
## Невидимых врагов в ленте нет: когда ходит такой, в середине знак вопроса
const CARD := 34.0
var tape_o := 0.0  # насколько ленту отлистали
var tape_t0 := 0.0  # когда её трогали
func _tape() -> void:
	var t: float = Time.get_ticks_msec() / 1000.0
	var d: float = clampf(t - tape_t, 0.0, 0.1) * bt.pace()
	tape_t = t
	var m = roundf(W * 0.36)
	var was: Dictionary = tape_x
	tape_x = {}
	# порядок пересчитывается несколько раз в секунду, а не каждый кадр: сортировка всех бойцов дорогая
	if t - tape_at > 0.15 or bt.hist.size() != tape_n:
		tape_at = t
		tape_n = bt.hist.size()
		tape_l = []
		var n := 0
		for q in bt.tape(14, 40):
			if q.i == 0 or not bt.unseen(q.e):
				if q.i > 0:
					n += 1
					q.i = n
				tape_l.append(q)
	var l: Array = tape_l.filter(func(q): return bt.men.has(q.e))
	var y := TOP + 31.0
	# ленту можно листать пальцем: влево — кто пойдёт дальше, вправо — кто уже ходил. Отпустили, и через четыре секунды она сама вернётся
	var o: float = scroll.get("tape", 0.0)
	var far := func(i: int) -> float: return 46 + (absi(i) - 1) * (CARD + 5) if i else 0.0
	if l.size():
		o = clampf(o, -maxf(0.0, far.call(mini(0, l[0].i)) - m + CARD / 2 + 6), maxf(0.0, far.call(maxi(0, l[-1].i)) - (W - m) + CARD / 2 + 6))
	if not is_equal_approx(o, tape_o) or down != null and skey == "tape":
		tape_t0 = t
	elif t - tape_t0 > 4.0:
		o = 0.0 if absf(o) < 1 else o * exp(-d * 9)
	scroll.tape = o
	tape_o = o
	hits.append({r = Rect2(-OX, y - 21, W + 2 * OX, 42), fn = Callable(), hold = Callable(), key = Vector2(-8, -8), scroll = "tape"})
	# подложка: слева прошлое, справа будущее
	ui.draw_rect(Rect2(-OX, y - 21, W + 2 * OX, 42), Color(0.05, 0.04, 0.08, 0.55))
	ui.draw_rect(Rect2(-OX, y - 21, W + 2 * OX, 1), Color(D.GOLD, 0.35))
	ui.draw_rect(Rect2(-OX, y + 20, W + 2 * OX, 1), Color(D.GOLD, 0.35))
	for q in l:
		var to: float = m + (signf(q.i) * (46 + (absf(q.i) - 1) * (CARD + 5)) if q.i else 0.0)
		var x: float = was.get(q.key, to if was.is_empty() else to + 40 * (1 if q.i >= 0 else -1))
		tape_x[q.key] = lerpf(x, to, 1 - exp(-d * 11)) if absf(x - to) > 0.4 else to
	for q in l:
		if q.i:
			_card(q, tape_x[q.key], m, y, o)
	for q in l:
		if q.i == 0:
			_card(q, tape_x[q.key], m, y, o)

## большая полоса здоровья босса под лентой ходов. У каждой формы своя полоса и свой цвет: первая кончилась — на её месте наливается вторая
var boss_was := -1.0  # светлый след того, что только что сняли
var boss_form := 1
func _boss_bar() -> void:
	var l: Array = bt.men.filter(func(q): return Boss.on(q) and not q.dead)
	if l.is_empty() and bt.parting and Boss.on(bt.parting):
		l = [bt.parting]
	if l.is_empty():
		boss_was = -1.0
		boss_form = 1
		return
	var e: Battle.F = l[0]
	var K: Dictionary = Boss.KIT[e.id]
	var f: int = e.h.boss.form
	var B: Array = Boss.bar(e)
	var col: Color = K.c[f - 1]
	var full := clampf(float(B[0]) / maxf(1, B[1]), 0, 1)
	var since: float = bt.clk - e.h.boss.t
	if f == 2 and since < 900:  # новая полоса наливается
		full *= smoothstep(0.0, 1.0, since / 900.0)
		boss_was = full
	if boss_was < full or f != boss_form:
		boss_was = full
	boss_form = f
	boss_was = move_toward(boss_was, full, get_process_delta_time() * 0.45)
	var y := TOP + TAPE + 15.0
	var r := Rect2(12, y, W - 24, 17)
	hit(Rect2(r.position.x, y - 11, r.size.x, 31), func(): info = e)
	var now := Time.get_ticks_msec() / 1000.0
	# тень под полосой, чтобы она читалась на любом поле
	ui.draw_rect(Rect2(6, y - 12, W - 12, 34), Color(0.03, 0.03, 0.06, 0.45))
	# оправа
	ui.draw_rect(r.grow(4), D.INK)
	ui.draw_rect(r.grow(3), Color("8a5a1e"))
	ui.draw_rect(Rect2(r.position - Vector2(3, 3), Vector2(r.size.x + 6, 1)), Color("f0c85a"))
	ui.draw_rect(Rect2(r.position - Vector2(3, 3), Vector2(1, r.size.y + 6)), Color("c8922e"))
	ui.draw_rect(r.grow(1), D.INK)
	ui.draw_rect(r, Color("1c1420"))
	# под первой полосой видна вторая: сразу понятно, что бой одной не кончится
	if f == 1:
		ui.draw_rect(Rect2(r.position + Vector2(0, r.size.y - 4), Vector2(r.size.x, 4)), Color(K.c[1].darkened(0.45)))
	var w := roundf(r.size.x * full)
	ui.draw_rect(Rect2(r.position, Vector2(roundf(r.size.x * boss_was), r.size.y)), Color("fff0d0") if f == 2 else Color("ffe0a0"))
	if w > 0:
		ui.draw_rect(Rect2(r.position, Vector2(w, r.size.y)), col.darkened(0.42))
		ui.draw_rect(Rect2(r.position, Vector2(w, r.size.y - 4)), col)
		ui.draw_rect(Rect2(r.position + Vector2(0, 1), Vector2(w, 3)), col.lightened(0.42))
		for i in int(w / 6.0):  # переливы внутри: камень, золото, пламя, лёд, яд
			var v := 0.5 + 0.5 * sin(now * 2.2 + i * 1.7) * sin(now * 1.3 + i * 0.6)
			if v > 0.62:
				ui.draw_rect(Rect2(r.position + Vector2(i * 6 + 1, 6 + i * 5 % 6), Vector2(4, 2)), Color(col.lightened(0.55), (v - 0.62) * 1.8))
		ui.draw_rect(Rect2(r.position + Vector2(w - 2, 0), Vector2(2, r.size.y)), col.lightened(0.65))
	for i in range(1, 10):  # деления
		ui.draw_rect(Rect2(r.position + Vector2(roundf(r.size.x * i / 10.0), 0), Vector2(1, r.size.y)), Color(0.05, 0.03, 0.08, 0.5))
	for s in [0, 1]:  # наконечники оправы
		var x: float = r.position.x - 6 if s == 0 else r.end.x + 6
		var c := Vector2(x, y + r.size.y / 2)
		for z in [[10.0, D.INK], [8.0, Color("8a5a1e")], [6.0, Color("f0c85a")], [4.0, D.INK], [3.0, col.lightened(0.2)]]:
			ui.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -z[0]), c + Vector2(z[0] * 0.8, 0), c + Vector2(0, z[0]), c + Vector2(-z[0] * 0.8, 0)]), z[1])
	var name_w := T(16, y - 11, e.u.name, D.GOLD, 1)
	T(16 + name_w + 6, y - 11, K.f[f - 1], col.lightened(0.35), 1)
	for i in 2:  # сколько форм ещё впереди
		var c := Vector2(W - 20 - (1 - i) * 13, y - 6)
		var on: bool = i + 1 >= f
		ui.draw_circle(c, 5, D.INK)
		ui.draw_circle(c, 4, (K.c[i] if on else Color("3a3440")))
		if on:
			ui.draw_circle(c - Vector2(1, 1), 1.5, K.c[i].lightened(0.5))
	T(W / 2, y + 4, "%d / %d" % B, Color.WHITE, 1, 1)
	if f == 2 and since < 700:  # вспышка в миг смены формы
		ui.draw_rect(r.grow(4), Color(1, 1, 1, 0.8 * (1 - since / 700.0)))

func _card(q: Dictionary, x: float, m: float, y: float, o := 0.0) -> void:
	x -= o
	m -= o
	if x < -OX - 24 or x > W + OX + 24:
		return
	var s = roundf(lerpf(50, CARD, clampf(absf(x - m) / 40, 0, 1)))
	var r = Rect2(roundf(x - s / 2), roundf(y - s / 2), s, s)
	var e: Battle.F = q.e
	var team: Color = Color("3f8fe0") if e.ally else Color("9a62ff") if e.third else Color("d8412f")
	var now: bool = q.i == 0
	if now:
		var u := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.005)
		ui.draw_rect(r.grow(5), Color(1.0, 0.78, 0.30, 0.16 + 0.14 * u))
		ui.draw_rect(r.grow(3), D.INK)
		ui.draw_rect(r.grow(2), D.GOLD)
	else:
		ui.draw_rect(r.grow(1), D.INK)
	D.nine(ui, "slot_2" if e.ally else "slot_3" if e.third else "slot_red", r)
	if bt.unseen(e):
		T(x, y - 8, "?", D.GOLD, 2, 1)
	else:
		D.pic(ui, e.id, r.grow(-3), e.tint, not e.ally)
	ui.draw_rect(Rect2(r.position.x + 2, r.end.y - 5, s - 4, 4), D.INK)  # здоровье под портретом
	if not bt.unseen(e):
		ui.draw_rect(Rect2(r.position.x + 3, r.end.y - 4, (s - 6) * clampf(float(e.hp) / e.mx, 0, 1), 2), team)
	if q.i < 0:  # уже ходил: в тени
		ui.draw_rect(r, Color(0.08, 0.07, 0.11, 0.66 * clampf((m - x) / 40, 0, 1)))
	elif now:
		var c := Vector2(roundf(x), r.end.y + 4)
		for z in [[8.0, D.INK], [5.0, D.GOLD]]:
			ui.draw_colored_polygon(PackedVector2Array([c + Vector2(-z[0], -1), c + Vector2(z[0], -1), c + Vector2(0, z[0])]), z[1])
	if not bt.unseen(e):
		hit(r, func(): cam.go(bt.pos_of(e)); peek(e), func(): info = e)

func ground_name(c: Vector2i) -> String:
	if bt.stones.has(c):
		return "Здесь не пройти и не прострелить"
	if bt.pools.has(c):
		return {water = "Вода: не войти, но можно столкнуть врага", lava = "Лава: не войти, но можно столкнуть врага", bog = "Топь: шаг стоит двух ходов"}[bt.pit()]
	if bt.cover.has(c):
		return "Укрытие: броня +3, стрелы слабее на четверть"
	if bt.high.has(c):
		return "Высота: стрелкам дальность +1, остальным удар сильнее"
	return ""
## почему на эту клетку сейчас не встать
func why_far(e: Battle.F, c: Vector2i) -> String:
	if bt.stones.has(c) or bt.pools.has(c) and bt.pit() != "bog":
		return ground_name(c)
	if not bt.inside(c):
		return "Здесь поле кончается"
	if bt.way.has(c):
		return "Клетка занята"
	if e.mv <= 0:
		return "Шаги кончились"
	if bt.WAYS.any(func(d): return bt.way.has(c + d) and bt.way[c + d].n < e.mv and bt.way[c + d].n and bt.zoned(e, c + d)):
		return "Враг рядом: мимо него за один ход не пройти"
	return "Так далеко не дойти"
## увести бойца с поля: первое нажатие спрашивает, второе уводит
func step_out(e: Battle.F) -> void:
	var c: Vector2i = bt.way_out(e, bt.way)
	if c.x < 0:
		var no := bt.stay_why(e)
		if no.has("near") and go_ask == e and Time.get_ticks_msec() - go_t < 4000:
			go_ask = null
			Snd.tap()
			bt.chosen.emit({t = "move", c = no.near})
			return
		go_ask = e if no.has("near") else null
		go_t = Time.get_ticks_msec()
		say(no.s)
	elif go_ask == e and Time.get_ticks_msec() - go_t < 4000:
		go_ask = null
		Snd.tap()
		bt.chosen.emit({t = "leave", c = c})
	else:
		go_ask = e
		go_t = Time.get_ticks_msec()
		say("%s покинет бой. Нажмите на тропу ещё раз" % e.name)
func skip_ask() -> void:
	bt.chosen.emit({t = "skip"})
## клавиши в бою: пробел — пропустить ход, A — автобой, цифры — способности слева направо
func battle_key(k: int, phys: int) -> bool:
	if info:
		if k in [KEY_ESCAPE, KEY_SPACE, KEY_ENTER, KEY_KP_ENTER]:
			info = null
			return true
	if phys == KEY_A:
		toggle_auto()
		return true
	if k == KEY_ESCAPE and (aim_trap or aim_cell):
		aim_trap = {}
		aim_cell = {}
		bt.pick_cells = []
		return true
	if not bt.waiting:
		return false
	if k == KEY_SPACE:
		skip_ask()
		return true
	if k >= KEY_1 and k <= KEY_9 and bt.pick_cells.is_empty():
		options()
		if k - KEY_1 < opts.size():
			use(opts[k - KEY_1])
		return true
	return false
## курсор над полем: рамка клетки, а над врагом — сколько снимет удар
func hover_paint() -> void:
	if not pc or not modal.is_empty() or info or not bt.waiting or bt.cur == null or find(mouse) != null:
		return
	var c = cell_at(mouse)
	var to: Variant = aimed(mouse)
	var q: Battle.F = null if to is Vector2i else to
	if q or to.x >= 0:
		c = q.c if q else to
	if c.x < 0:
		return
	var p = scr_of(bt.xy(c) - Vector2(0, 4))
	var z = bt.scale.x
	var pts = PackedVector2Array()
	for i in 7:
		pts.append(p + Vector2(sin(i * PI / 3), cos(i * PI / 3)) * Vector2(33, 27) * z)
	ui.draw_polyline(pts, D.INK, 4)
	ui.draw_polyline(pts, D.RED if q and bt.foe(q, bt.cur) else Color.WHITE, 2)
	if q == null and ground_name(c):
		var s = ground_name(c)
		var w = D.width(s)
		var x = clampf(p.x, w / 2 + 8 - OX, W + OX - w / 2 - 8)
		ui.draw_rect(Rect2(roundf(x - w / 2) - 5, p.y + 27 * z + 2, w + 10, 15), Color(0.05, 0.04, 0.10, 0.85))
		T(x, p.y + 27 * z + 5, s, D.CREAM, 1, 1)
	if q and bt.foe(q, bt.cur) and bt.can_hit(bt.cur):
		if hurts.has(q):  # рамка не закрывает число
			harm(q)
			return
		var s = "Не достать"
		var w = D.width(s)
		var x = clampf(p.x, w / 2 + 8 - OX, W + OX - w / 2 - 8)
		var y = p.y + 27 * z + 5
		ui.draw_rect(Rect2(roundf(x - w / 2) - 5, y - 3, w + 10, 15), Color(0.05, 0.04, 0.10, 0.85))
		T(x, y, s, D.DIM, 1, 1)

func battle_hold(p: Vector2) -> void:
	info = man_at(p)

var taken: Array = []  # где на экране сейчас кнопки способностей
func status(e: Battle.F, p: Vector2, low := 0.0) -> void:
	p.y += 11 * bt.scale.x - 4 + low
	var l = e.st.filter(func(s): return D.abi.has(s.i)).slice(0, 3)
	var extra = e.st.size() - l.size()
	if l.is_empty():
		return
	var x = p.x - (l.size() - 1) * 8
	for d in [0, 24, -24, 36, -36, 48, -48]:  # место под бойцом занято кнопкой способности: встаём рядом с ней
		var r = Rect2(x + d - 8, p.y + 5, l.size() * 16, 16)
		if not taken.any(func(q): return q.intersects(r)):
			x += d
			break
	for s in l:
		D.ab_icon(ui, s.i, x, p.y + 13, 0.85)
		if s.n:
			T(x + 2, p.y + 13, str(s.n), Color.WHITE)
		x += 16
	if extra > 0:
		T(x - 4, p.y + 9, "+%d" % extra, D.DIM)

## видна ли точка поля между лентой и плашкой
func in_view(p: Vector2) -> bool:
	return cam.room().grow(6).has_point(bt.position + p * bt.scale.x)
## числа под врагом: сколько снимет удар. Череп — добьёт наверняка, бледный череп с вопросом — может добить. Возвращает, сколько места заняли
func harm(e: Battle.F) -> float:
	var o: Dictionary = hurts.get(e, {})
	if o.is_empty():
		return 0.0
	var p := scr_of(bt.pos_of(e) + Vector2(0, 11)) + Vector2(0, 2)
	var s: String = "0" if o.hi <= 0 else str(o.lo) if o.lo == o.hi else "%d–%d" % [o.lo, o.hi]
	var ic: String = {guard = "def", shield = "def", dodge = "agi"}.get(o.why, "skull" if o.may else "")
	var w := D.width(s)
	var full := w + (15 if ic else 0) + (6 if o.may and not o.sure else 0)
	var x := roundf(p.x - full / 2)
	ui.draw_rect(Rect2(x - 3, p.y, full + 6, 13), Color(0.05, 0.03, 0.08, 0.86))
	ui.draw_rect(Rect2(x - 3, p.y + 12, full + 6, 1), Color("d8412f") if o.sure else Color(D.GOLD, 0.6))
	if ic:
		D.ico(ui, ic, x + 6, p.y + 6, 0.7, Color.WHITE if o.sure or o.why else Color(1, 1, 1, 0.6))
		x += 15
		if o.may and not o.sure:
			T(x - 2, p.y + 2, "?", D.CREAM)
			x += 6
	T(x, p.y + 2, s, Color("c9d2e8") if o.why or o.hi <= 0 else Color("ffb0a0") if o.sure else D.GOLD)
	return 13.0

## кто остался за краем: значок у края окна со стрелкой к нему, нажать — камера едет туда
func markers() -> void:
	if not cam.is_near() and bt.look.is_empty() or bt.asking:
		return
	var v := cam.room()
	v.position.x -= OX
	var goals: Array = []
	var aims := targets() if bt.waiting and bt.cur and bt.cur.ally else []
	for q in bt.men:
		if not bt.unseen(q) and (not q.ally or q in aims) and not in_view(bt.pos_of(q) - Vector2(0, 20)):
			goals.append([bt.pos_of(q) - Vector2(0, 20), q, q in aims])
	if bt.waiting and bt.exits.size() and (bt.left_list.size() or go_ask or bt.cur.ally and bt.cur.hp < bt.cur.mx * 0.35):  # началось бегство: где тропа
		var d := bt.door_at(bt.exits[0]).lerp(bt.door_at(bt.exits[-1]), 0.5)
		if not in_view(d - Vector2(0, 8)):
			goals.append([d, null, bt.way_out(bt.cur, bt.way).x >= 0])
	var m := v.get_center()
	var box := v.grow(-15)
	box.end.y -= 2
	var put: Array = []
	for g in goals:
		var o := scr_of(g[0]) - m
		var k := minf((box.size.x / 2) / maxf(0.01, absf(o.x)), (box.size.y / 2) / maxf(0.01, absf(o.y)))
		var side := absf(o.x) * box.size.y > absf(o.y) * box.size.x  # у боковой стены или сверху и снизу
		put.append([m + o * k, o, side, g])
	put.sort_custom(func(a, b): return a[0].y < b[0].y if a[2] and b[2] else a[0].x < b[0].x)
	var busy: Array = [Rect2(W - 40 - 14, H - BOT - 84 - 42 - 36 - 14, 60, 90)]
	for z in put:
		var c: Vector2 = z[0]
		for i in 24:  # не налезать на соседей
			var n := c + (Vector2(0, 1) if z[2] else Vector2(1, 0)) * 25.0 * ceilf(i / 2.0) * (1 if i % 2 else -1)
			if box.grow(1).has_point(n) and not busy.any(func(b): return b.has_point(n)):
				c = n
				break
		busy.append(Rect2(c - Vector2(24, 24), Vector2(48, 48)))
		c = c.round()
		var q: Battle.F = z[3][1]
		var on: bool = z[3][2]
		var pr := hit(Rect2(c - Vector2(15, 15), Vector2(30, 30)), cam.go.bind(z[3][0]), (func(): info = q) if q else Callable())
		hits[-1].pan = 1
		var r := Rect2(c - Vector2(11, 11 - int(pr)), Vector2(22, 22))
		var a: Vector2 = z[1].normalized()
		a = Vector2(signf(a.x), 0) if z[2] else Vector2(0, signf(a.y))
		var b := a.orthogonal()
		for w in [[7.0, D.INK], [5.0, D.GOLD if on else Color("9a62ff") if q and q.third and not q.ally else Color("d8412f") if q and not q.ally else Color("c9bfd2")]]:
			ui.draw_colored_polygon(PackedVector2Array([r.get_center() + a * (10 + w[0]), r.get_center() + a * 9 + b * (w[0] + 1), r.get_center() + a * 9 - b * (w[0] + 1)]), w[1])
		ui.draw_rect(r.grow(1), D.INK)
		if on:
			ui.draw_rect(r.grow(1), D.GOLD, false, 1)
		if q:
			D.nine(ui, "slot_2" if q.ally else "slot_3" if q.third else "slot_red", r)
			D.pic(ui, q.id, r.grow(-2), q.tint, not q.ally)
		else:
			D.nine(ui, "slot_1" if on else "slot_0", r)
			ui.draw_texture_rect(Battle.t_steps, r.grow(-3), false)

func battle_paint() -> void:
	if bt.waiting != was_wait:
		was_wait = bt.waiting
		wait_from = Time.get_ticks_msec()
	fit()
	var z = bt.scale.x
	# шестиугольники способностей
	taken.clear()
	if bt.waiting and bt.cur and bt.pick_cells.is_empty():
		options()
		var by := {}
		for o in opts:
			if sel_A.size() and o.A != sel_A or not in_view(bt.pos_of(o.q) - Vector2(0, 20)):  # кто за краем, на того указывает стрелка
				continue
			by.get_or_add(o.q, []).append(o)
		var L = by.keys()
		L.sort_custom(func(a, b): return a.c.y < b.c.y)
		for q in L:
			var l: Array = by[q]
			var p = scr_of(bt.pos_of(q) - Vector2(0, 26 if q.dead else 88 if D.bulk(q.u.sp) > 1 else 72))
			var n = l.size()
			for i in n:
				var x = p.x + (i - (mini(n, 2) - 1) / 2.0) * 25 if i < 2 else p.x
				var y = p.y - (0 if i < 2 else 22)
				y = maxf(y, TOP + TAPE + 18)
				x = clampf(x, 14 - OX, W + OX - 14)
				var o = l[i]
				taken.append(Rect2(x - 14, y - 15, 28, 30))
				var pr = hit(Rect2(x - 14, y - 15, 28, 30), use.bind(o), func(): ability_info(o.A))
				hits[-1].merge({opt = o, pan = 1})
				D.spr(ui, "shex_" + ("grey" if o.why else "gold" if q == bt.cur or o.A.has("ally") else "blue"), x - 13, y - 14 + (1 if pr else 0))
				D.ab_icon(ui, o.A.icon, x, y + (1 if pr else 0), 1.0, Color(1, 1, 1, 0.45) if o.why else Color.WHITE)
				if o.why and bt.cur.cd.has(o.A.n):
					T(x + 5, y + 3, str(bt.cur.cd[o.A.n]), Color.WHITE)
	bt.hurts = foresee()
	for e in bt.men:
		if not bt.unseen(e) and in_view(bt.pos_of(e)):
			status(e, scr_of(bt.pos_of(e)), harm(e))
	markers()
	for f in bt.floats + (bt.rew.falls() if bt.rew else []):
		var u: float = (bt.clk - f.t) / 1100.0
		if u < 0:
			continue
		var p = scr_of(f.p - Vector2(0, f.up + 8))
		var c: Color = f.col
		c.a = 1.0 if u < 0.7 else (1 - u) / 0.3
		T(clampf(p.x, 24 - OX, W + OX - 24), p.y - 16 * minf(1, u * 1.6) - (16 if f.get("big", 0) == 1 else 4 if f.get("big", 0) else 0), f.s, c, 2 if f.get("big", 0) == 2 and u < 0.75 else 1, 1)
	hint_paint()
	hover_paint()
	# очередь сверху
	var y0 := H - BOT - 84 - 42  # скорость: у нижней плашки справа, под большим пальцем
	D.nine(ui, "beam", Rect2(-OX - 4, -4, W + 2 * OX + 8, TOP + TAPE + 2))
	_tape()
	_boss_bar()
	ibtn(W - 40, y0, 36, "speed" if bt.speed > 1 else "play", func(): bt.speed = 1.0 if bt.speed > 1.5 else 2.0; S.opt.speed = bt.speed; S.save_opt(), "wood")
	hit(Rect2(W - 37, y0 - 34, 30, 30), cam.toggle)
	D.nine(ui, "btn_wood", Rect2(W - 37, y0 - 34, 30, 30))
	page.art(ui, "far" if cam.is_near() else "near", W - 33, y0 - 32)
	# карточка внизу
	var y = H - BOT - 84
	D.nine(ui, "panel_dark", Rect2(2, y, W - 4, 82))
	block(Rect2(0, y, W, 84))
	var e = bt.cur
	if bt.asking:
		D.slot(ui, bt.asking.id, Rect2(9, y + 9, 46, 46))
		T(60, y + 9, bt.asking.u.name, D.BLUE)
		P(60, y + 24, W - 130, "Кого прикрыть в этом бою? Нажмите на бойца слева или справа.", D.CREAM)
		btn(Rect2(W - 72, y + 38, 62, 34), "АВТО", toggle_auto, "green" if bt.auto else "wood", "", true)
		return
	if e == null:
		return
	if bt.unseen(e):
		D.nine(ui, "slot_red", Rect2(9, y + 9, 46, 46))
		T(32, y + 24, "?", D.GOLD, 2, 1)
		T(64, y + 24, "Кто-то крадётся…", D.RED)
		btn(Rect2(W - 72, y + 38, 62, 34), "АВТО", toggle_auto, "green" if bt.auto else "wood", "", true)
		return
	D.slot(ui, e.id, Rect2(9, y + 9, 46, 46))
	hit(Rect2(7, y + 7, 50, 50), func(): info = e)
	T(60, y + 9, e.name if D.width(e.name) < 170 else e.u.name, D.BLUE if e.ally else D.RED)
	if e.name != e.u.name:
		T(60 + minf(D.width(e.name), 170) + 6, y + 9, e.u.name if D.width(e.name) + D.width(e.u.name) < 165 else "", D.DIM)
	bar(Rect2(60, y + 21, 92, 12), float(e.hp) / e.mx)
	T(106, y + 22, "%d/%d" % [e.hp, e.mx], Color.WHITE, 1, 1)
	var sx := 160.0
	for q in [["atk", roundi(bt.attack(e) * maxf(0.1, 1 + bt.sum(e, "out") + bt.aura(e, "out"))), e.u.atk], ["def", roundi(bt.armor(e)), e.u.def], ["move", e.mv, 99]]:
		D.ico(ui, q[0], sx + 6, y + 27, 0.75)
		if q[0] == "atk" and e.man and e.man.get("might", 0):  # выпил зелье силы: число уже с ним
			D.ico(ui, "potion_might", sx + 11, y + 32, 0.42)
		sx += 14 + T(sx + 14, y + 22, str(q[1]), D.GREEN if q[1] > q[2] else D.RED if q[1] < q[2] and q[2] < 99 else D.CREAM) + 6
	var ax := 60.0
	for A in e.u.ab:
		if A.R.m == "out":
			continue
		var act: bool = A.R.m == "act"
		var why = bt.blocked(e, A) if act and e.ally else ""
		var r = Rect2(ax, y + 38, 24, 24)
		hit(r, pick_ability.bind(A), func(): ability_info(A))
		if sel_A == A:
			for g in [[15.0, D.GOLD], [13.0, D.INK]]:
				ui.draw_circle(Vector2(ax + 12, y + 50), g[0], g[1])
		D.spr(ui, "shex_" + ("grey" if not act or why else "gold"), ax - 1, y + 36, 1.0, Color.WHITE if act else Color(0.7, 0.7, 0.8))
		D.ab_icon(ui, A.icon, ax + 12, y + 50)
		if act and not why and e.ally:
			marks.ability = r
		if act and e.cd.has(A.n):
			T(ax + 17, y + 53, str(e.cd[A.n]), Color.WHITE)
		ax += 27
	btn(Rect2(W - 72, y + 38, 62, 34), "АВТО", toggle_auto, "green" if bt.auto else "wood", "", true)
	if bt.waiting and e.ally:
		btn(Rect2(W - 108, y + 38, 34, 34), "", skip_ask, "stone", "glass")
	var here = "В укрытии: броня +3, стрелы слабее" if bt.cover.has(e.c) else "На высоте: стреляет на клетку дальше" if bt.high.has(e.c) and e.u.range > 1 else "На высоте: удар вниз сильнее" if bt.high.has(e.c) else ""
	var tip = bt.note if bt.clk - bt.note_t < 2600 else ("Ход врага" if not e.ally else here if here else sel_A.n + ": нажмите на цель" if sel_A.size() else "Оранжевые клетки: там пики, напоретесь" if bt.sharp else ("Нажмите на клетку, врага или своего" if bt.own.size() else "Нажмите на клетку или на врага") if bt.waiting else here)
	T(10, y + 65, tip if D.width(tip) < 196 else tip.left(38) + "…", D.GOLD if bt.clk - bt.note_t < 2600 else D.DIM)
	if info:
		fighter_info(info)

func toggle_auto() -> void:
	bt.auto = not bt.auto
	aim_trap = {}
	aim_cell = {}
	bt.pick_cells = []
	if bt.waiting or bt.asking:
		bt.chosen.emit({t = "auto"})
## кнопки «отступить» нет: бойцов уводят по одному по тропе за спиной
func flee() -> void:
	say("Уйти можно по тропе внизу поля: нажмите на следы" if can_flee else "Враг догнал вас: с поля не уйти", true)

const MODE := {hit = "при каждом ударе", act = "по нажатию", out = "вне боя"}
func ab_kind(A: Dictionary) -> String:
	return MODE.get(A.R.m, "работает сама") + (", перезарядка %d" % A.R.cd if A.R.has("cd") else "") + (", раз за бой" if A.R.has("once") else "")
func ability_info(A: Dictionary) -> void:
	var long = D.headw(A.n) >= 220
	var draw_it = func(y): _ab_head(A, y, long)
	modal = {title = "Способность" if long else A.n, ph = 42.0 if long else 28.0, paint = draw_it, text = A.t + "\n\n(" + ab_kind(A) + ")"}
func _ab_head(A: Dictionary, y: float, long: bool) -> void:
	D.ab_icon(ui, A.icon, W / 2, y + 10, 1.5)
	if long:
		T(W / 2, y + 26, A.n, D.BROWN, 1, 1, false)

func fighter_info(e: Battle.F) -> void:
	var t: Array = e.u.ab.map(func(A): return [A, D.lines(A.t, 216)])
	var h: float = 104 + t.reduce(func(n, q): return n + 18 + q[1].size() * 11, 0) + (0 if t.size() else 12)
	var y := roundf((H - h) / 2)
	hits.append({r = Rect2(-OX, 0, W + 2 * OX, H), fn = func(): info = null, hold = Callable(), key = Vector2(-5, -5)})
	page.put("боец %d" % e.uid, y, h, fighter_body.bind(e, y, t))
	ui.draw_rect(Rect2(-OX, 0, W + 2 * OX, H), Color(0.03, 0.02, 0.07, 0.5 * page.dim()))
func fighter_body(e: Battle.F, y: float, t: Array) -> void:
	D.slot(ui, e.id, Rect2(38, y + 16, 54, 54), Color.WHITE, "slot_2" if e.ally else "slot_red")
	B(100, y + 14, e.name, D.BROWN, 0, true)
	T(100, y + 29, "%s, %s" % [e.u.name, D.rank(e.u)] if e.name != e.u.name else D.rank(e.u), Color("7a4426"), 1, 0, false)
	bar(Rect2(100, y + 41, 112, 12), float(e.hp) / e.mx)
	T(156, y + 42, "%d/%d" % [maxi(0, e.hp), e.mx], Color.WHITE, 1, 1)
	var x := 100.0
	for q in [["atk", roundi(bt.attack(e))], ["def", roundi(bt.armor(e))], ["ini", roundi(bt.ini(e))], ["agi", e.u.agi], ["move", bt.moves(e)], ["range", bt.reach_r(e)]]:
		D.ico(ui, q[0], x + 6, y + 64, 0.7)
		var up_: bool = q[0] == "atk" and q[1] > int(e.u.atk)
		if up_ and e.man and e.man.get("might", 0):
			D.ico(ui, "potion_might", x + 11, y + 69, 0.42)
		x += 14 + T(x + 14, y + 59, str(q[1]), Color("2f7a34") if up_ else D.BROWN, 1, 0, false) + 5
	page.art(ui, "line", 52, y + 74)
	y += 90
	if t.is_empty():
		T(W / 2, y, "Особых способностей нет", Color("7a4426"), 1, 1, false)
	for q in t:
		D.ab_icon(ui, q[0].icon, 51, y + 8)
		B(64, y - 1, q[0].n, D.BROWN, 0, true)
		y += 13
		for s in q[1]:
			T(64, y, s, Color("5c3826"), 1, 0, false)
			y += 11
		y += 5
