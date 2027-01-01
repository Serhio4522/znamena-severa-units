class_name Battle
extends Node2D
const Magic = preload("res://scripts/magic.gd")
const Items = preload("res://scripts/items.gd")
const Mind = preload("res://scripts/mind.gd")
const Haunt = preload("res://scripts/haunt.gd")
## Бой на шестиугольниках. Правила перенесены из art/battle.js проекта znamena-severa-units.
## Клетка — Vector2i(столбец*2 или +1, ряд): соседи по бокам стоят через 2, по диагонали через 1.

signal chosen(a: Dictionary)
signal over(win: bool)

const HW := 62.0
const HR := 54.0
static var COLS := 7
static var ROWS := 11
const COVER := 3  # броня за укрытием
const HILL := 1.15  # удар с высоты вниз
const WAYS: Array[Vector2i] = [Vector2i(2, 0), Vector2i(-2, 0), Vector2i(1, -1), Vector2i(-1, -1), Vector2i(1, 1), Vector2i(-1, 1)]
const BURN := 0.05  # горение за ход
const HERD := 0.5  # больше этого звери от своих укротителей не получают
const BRITTLE := 1.3  # дробящий удар по замёрзшему
const BLAZE := 2.0  # горение отравленного
const CLOSE := 0.7  # лук вплотную
const SPREAD := 0.15
const STEP := 210.0  # мс на клетку
const DASH := 95.0
const LAVA := 0.15  # лава снимает столько ОЗ сразу и каждый ход
const BLADE := 0.42  # скорость клинков, точек за мс
const PLAIN := {m = "hit", x = 1.0, strike = 1}
const GOOD := ["aim", "shield", "leaf", "soul", "howl", "hide", "rage", "cure", "up", "block", "heart", "ward", "drum"]
const HEAVY := ["kostyanoy_golem", "kostyanoy_koloss", "kostyanoy_titan"]
const AIM := {side = 90.0, up = 30.0, down = 150.0, upl = -30.0, downl = 210.0, up2 = 60.0, down2 = 120.0}

class F:
	extends RefCounted
	var alt := false  # зверь: прошлый удар был укусом
	var id := ""
	var u := {}
	var name := ""
	var man := {}  # запись в отряде, если боец оттуда
	var c := Vector2i.ZERO
	var ally := false
	var third := false  # третья сторона: защитники замка в тройном бою или волки. Им враги и герой, и злодей
	var f := 1
	var hp := 1
	var mx := 1
	var st: Array = []
	var cd := {}
	var used := {}
	var act := 1
	var mv := 0
	var done := false
	var started := false
	var dead := false
	var gone := false
	var left := false  # ушёл с поля живым
	var bon := {}  # прибавки от предметов
	var owe := 0  # столько шагов уже отдал, меняясь местами: вычтутся из его хода
	var tow: F = null  # кого тащит на аркане
	var flew := Vector2.ZERO  # с какого и по какое мгновение питомец не на плече
	var fling := {}  # цель дёрнули или подбросили, scripts/crit.gd
	var froze := -1  # замер на кадре замаха: копит критический удар
	var grip := 1.0  # поймал бумеранг: следующий бросок сильнее
	var ward: F = null  # кого прикрывает: один союзник слева или справа, выбран в начале боя
	var vis := 1.0  # видно ли на поле: невидимый враг не рисуется
	var out := 0
	var amb := 0
	var qi := 0
	var ran := 0
	var line := 0
	var fought := false
	var extra := false
	var chain := false  # добил врага: сразу бьёт следующего
	var wise := false  # в этот ход видит опасность, scripts/mind.gd
	var turns := 0  # сколько раз уже ходил
	var again := false
	var life := 0
	var by: F = null
	var ill := false
	var tamed := false
	var slot := -1  # какой по счёту во вражеском отряде на карте: по нему после боя видно, кто выжил
	var auto := false
	var eaten := 0
	var stolen := 0
	var spent := 0
	var souls := 0
	var fury := 0
	var atk_up := 0.0
	var par: Array = []
	var flip := false
	var rise := {}
	var windup := {}
	var leap := {}
	var xp := 0
	var calm := 0  # сколько раз применил способность не на врага
	var kills := 0
	var uid := 0
	var tint = Color.WHITE
	var rules: Array = []
	# картинка
	var an := "idle"
	var t0 := 0.0
	var hold := false
	var pause := 0.0  # сколько ждать на кадре pause_at: бумеранг ещё летит назад
	var pause_at := 6
	var at := Vector2.ZERO
	var from := Vector2.ZERO
	var mt := -1.0
	var mms := 1.0
	var push := Vector2.ZERO
	var pt := -9999.0
	var pms := 1.0
	var hop := -9999.0
	var hit := -9999.0
	var born := -9999.0
	var dt := 0.0
	var seed := 0.0
	var h := {}  # что помнят способности главных героев, scripts/hero.gd

var men: Array = []  # живые
var fallen: Array = []
var left_list: Array = []  # ушли с поля по тропе
var fled := false  # бой не выигран, но кто-то ушёл
var exits: Array = []  # клетки нижнего ряда, откуда уходят
var shut: Array = []  # те же клетки, когда уйти нельзя: злодей сам догнал героя
var traps: Array = []
var gases: Array = []
var fires: Array = []
var walls: Array = []
var zones: Array = []  # стяги, дым, метель, паутина и врата героев
var snaps := {}  # каким был бой в начале ходов бойца: {боец: [бой, …]}, для отката времени
var rew: Rewind = null  # запись боя для перемотки, scripts/rewind.gd
var ground_plan := {}  # план поля, см. field.gd
var hay := {}  # стог: сколько охапок осталось (scripts/hay.gd)
var stones := {}  # камни, деревья, колонны: не пройти и не прострелить
var pools := {}  # вода и лава: не пройти, но стрелять можно
var cover := {}  # укрытия: броня и защита от стрел
var high := {}  # высоты: стрелкам дальше, остальным удар сильнее
var clk := 0.0
var speed := 1.0
var fast := false
var auto := false
const AUTO := 2.4  # во сколько раз автобой быстрее обычного
var due := 0.0  # когда должно было кончиться последнее ожидание и в каком кадре оно кончилось
var due_at := -1
var running := false
var ended := false
var parting: F = null  # хозяин логова сдался на последнем очке здоровья
const Parting := preload("res://scripts/parting.gd")
const Bosses := preload("res://scripts/bosses.gd")
const Gods := preload("res://scripts/gods.gd")
var round_ := 1
var hist: Array = []  # кто уже ходил, по порядку: [боец, какой это его ход]
var cur: F = null
var waiting := false  # ждём игрока
var pick_cells: Array = []
var look := {}  # на что смотреть камере: {e — кто бьёт, l — клетки}
var hurts := {}  # сколько снимет удар игрока: {боец: {lo, hi, ...}}, на полоске здоровья это светлая часть
var uid := 0
var gold := 300
var last := {}
var shots: Array = []
var fx: Array = []
var floats: Array = []
var note := ""
var note_t := -9999.0
var ground = {snow = 0.0, dark = 0.0, shift = Vector2.ZERO}
var way := {}
var stats = {hits = 0, skills = 0}
var shake_t := -999.0
var quakes: Array = []  # удар о землю: {c, t, h}, клетки встают столбиками и опадают
const HEAVE := 560.0
var sags: Array = []  # где земля просела под тяготением (scripts/grav.gd)
func heave(q: Dictionary) -> float:
	var u: float = (clk - q.t) / HEAVE
	if u <= 0 or u >= 1:
		return 0.0
	return q.h * (sin(u / 0.22 * PI / 2) if u < 0.22 else pow(1.0 - (u - 0.22) / 0.78, 1.7) + 0.10 * absf(sin((u - 0.22) * 14.0)) * (1.0 - u))
func rise(c: Vector2i) -> float:
	var h := 0.0
	for q in quakes:
		if q.c == c:
			h = maxf(h, heave(q))
	return h
func risen() -> Array:
	quakes = quakes.filter(func(q): return clk < q.t + HEAVE)
	var l: Array = []
	for q in quakes:
		var h := heave(q)
		if h > 0.5 and l.size() < 19:
			l.append(Vector4(flat(q.c).x, flat(q.c).y, h, 0))
	l.sort_custom(func(a, b): return a.y < b.y)
	return Grav.add_to(self, l) if sags.size() else l
## земля вокруг c вздыбилась: h высота, mid — и сама клетка
func quake(c: Vector2i, h: float, mid := false, wait_ := 0.0) -> void:
	shake_t = clk
	if fast:
		return
	for q in ring(c, 1):
		if (q != c or mid) and not pools.has(q):  # вода столбиком не встаёт
			var k := 1.0 if q == c or not mid else 0.45
			quakes.append({c = q, t = clk + wait_ + (0.0 if q == c or not mid else 70.0), h = h * k})
			fx.append({kind = "clods", c = q, o = c, t = clk + wait_ + (0.0 if q == c or not mid else 70.0), ms = 640, k = k})
var pairs: Array = []
var chaining := false  # ходящий только что добил врага: ему даётся один удар, а не ещё один ход
var peril := {}  # чем грозит клетка тому, кто думает: 1 — отнимет почти всё, больше — убьёт (scripts/mind.gd)
var avoid := {}  # видимые капканы: умный их обходит
var play_ := {}  # связка врагов в этом бою: {id, n — сколько раз удалась}

# ================================================================ начало
func add_man(id: String, c: Vector2i, ally: bool, man := {}) -> F:
	var e = F.new()
	var u: Dictionary = D.units[id]
	uid += 1
	e.id = id
	e.u = u
	e.name = u.name
	e.c = c
	e.ally = ally
	e.f = 1 if ally else -1
	e.mx = u.hp
	e.hp = u.hp
	e.uid = uid
	e.man = man
	e.seed = randf() * 9
	if man:
		e.mx = man.max
		e.hp = clampi(man.hp, 1, man.max)
		e.name = man.name
		e.bon = Items.bonus(man.get("items", []))
		for r in Items.rules(man.get("items", [])):
			for k in r:  # своя такая же способность складывается с силой вещи
				if k in Items.STACK:
					for a in u.ab:
						if a.R.m != "out" and a.R.get(k) is float:
							r[k] = maxf(r[k], a.R[k] + r[k])
			e.rules.append(r)
			if r.has("open"):
				add_st(e, r.open)
		e.mx += int(e.bon.get("hp", 0))
		e.hp += int(e.bon.get("hp", 0))
		if man.get("might", 0):
			e.atk_up += 0.25
	for a in u.ab:
		if a.R.m != "out" and not (a.R.m == "act" and a.R.has("pw")):
			e.rules.append(a.R)
	e.at = xy(c)
	e.mv = u.move
	e.born = clk
	men.append(e)
	return e

func setup(mine: Array, foes: Array, seed := 0, tint := Color.WHITE) -> void:
	var r = RandomNumberGenerator.new()
	r.seed = seed if seed else randi()
	if ground_plan.is_empty():
		ground_plan = Field.plan(Field.KIND.keys().pick_random(), int(r.seed) % 1000000 + 1, mine.size(), foes.size())
	COLS = ground_plan.w
	ROWS = ground_plan.h
	stones = ground_plan.stones
	pools = ground_plan.pools
	cover = ground_plan.cover
	high = ground_plan.high
	exits = ground_plan.get("exits", [])
	Mind.dig(self, foes)
	if exits.is_empty():
		for x in [COLS - 1, COLS, COLS + 1]:
			if inside(Vector2i(x, ROWS - 1)) and not iced(Vector2i(x, ROWS - 1)):
				exits.append(Vector2i(x, ROWS - 1))
	var gap := 2 if ROWS >= 12 else 1 if ROWS >= 10 else 0  # за спиной остаётся место: уйти с поля стоит хода
	var lean: int = -3 * int(ground_plan.get("flank", 1)) if wing.size() else 0  # тройной бой: оба отряда отходят от того края, где стоит третий
	for side in 2:
		var l: Array = (mine if side == 0 else foes).duplicate()
		var ids = l.map(func(m): return m.id if m is Dictionary else m)
		var near: Array = []
		var far: Array = []
		for i in l.size():
			var row_: int = l[i].get("row", -1) if l[i] is Dictionary else -1
			(far if row_ == 1 or row_ < 0 and (D.units[ids[i]].range > 1 or D.units[ids[i]].role in ["support", "healer"]) else near).append(l[i])
		while near.size() > mini(6, COLS):
			far.append(near.pop_back())
		while far.size() > mini(6, COLS):
			near.append(far.pop_back())
		for k in 2:
			var row: Array = near if k == 0 else far
			var y = (ROWS - 2 + k - gap) if side == 0 else (1 - k + mini(gap, 1))
			var n = row.size()
			var free_: bool = side == 0 and row.all(func(m): return m is Dictionary and m.has("col"))  # как расставил игрок, с пустыми местами
			if free_:
				row.sort_custom(func(a, b): return a.col < b.col)
			for i in n:
				var x = roundi(COLS - n + i * 2 + (1 if n % 2 == 0 else 0))
				if free_:
					x = COLS - 3 + int(row[i].col) * 2
				if lean:
					var half: int = 4 if free_ else n
					x += clampi(COLS + lean, half, COLS * 2 - half) - COLS
				if (x + y) % 2 != 0:
					x += -1 if x >= COLS else 1
				var c = closest(Vector2i(clampi(x, y % 2, COLS * 2 - 2 + y % 2), y), 12)
				var m = row[i]
				var e = add_man(m.id if m is Dictionary else m, c, side == 0, m if m is Dictionary else {})
				if side == 1:
					e.tint = tint if i == 0 and k == 0 else Color.WHITE
	if wing.size():  # тройной бой: в замке защитники, сбоку в пролом лезет злодей
		for e in men:
			e.third = not e.ally
		flank(wing, ground_plan.get("flank", 1), false, wing_tint)
	for e in men:
		var v: float = has(e, "feast")
		if v:
			for a in men:
				if not foe(a, e):
					a.hp += roundi(a.mx * v)
	for e in men.duplicate():
		for z in arr(e, "pets"):
			var q := spawn(z, e.c + Vector2i(1 if e.f > 0 else -1, -1 if e.ally else 1), e.ally, 0, e)
			if q:
				q.done = false
				q.tint = Color.WHITE
	Hero.setup(self)
	Hay.setup(self)
	Mind.setup(self)
	settle()
	for e in men:
		e.vis = 0.0 if unseen(e) else 1.0

var wing := []  # третий отряд, который стоит сбоку у пролома: злодей под стенами чужого замка
var wing_tint := Color.WHITE
var wolves := 0  # столько волков прибежит на шум в третьем круге
## третий отряд встаёт у бокового края: бойцы впереди, стрелки за ними
func flank(l: Array, side: int, third: bool, tint := Color.WHITE) -> void:
	var o := Vector2i(0 if side < 0 else COLS * 2 - 1, ROWS / 2 - 1)
	var cells: Array = []
	for y in range(2, ROWS - 3):
		for x in COLS * 2:
			var c := Vector2i(x, y)
			if inside(c) and vacant(c) and not pools.has(c):
				cells.append(c)
	var deep := func(c: Vector2i) -> int: return c.x if side < 0 else COLS * 2 - 1 - c.x
	cells.sort_custom(func(a, b): return deep.call(a) + absi(a.y - o.y) * 1.6 < deep.call(b) + absi(b.y - o.y) * 1.6)
	cells = cells.slice(0, l.size())
	cells.sort_custom(func(a, b): return deep.call(a) > deep.call(b))
	var order_ := range(l.size())
	order_.sort_custom(func(a, b): return D.units[l[a]].range < D.units[l[b]].range)
	for i in mini(cells.size(), l.size()):
		var e := add_man(l[order_[i]], cells[i], false)
		e.third = third
		e.f = -side
		e.tint = tint if order_[i] == 0 else Color.WHITE
## волки услышали бой и бросаются на всех
func howl() -> void:
	var l: Array = []
	for i in wolves:
		l.append("volk")
	wolves = 0
	flank(l, 1 if randf() < 0.5 else -1, true)
	for e in men:
		if e.third:
			e.born = clk
			e.done = true
	noise("howl")
	say("На шум прибежали волки")
	settle()

## враги приходят с ранами прошлого боя. foes — отряд с карты, h — доли здоровья по порядку
func enlist(foes: Array, h: Array, third := false) -> void:
	var l: Array = range(foes.size())
	for e in men:
		if not e.ally and e.by == null and e.man.is_empty() and e.third == third:
			for i in l:
				if foes[i] == e.id:
					e.slot = i
					l.erase(i)
					if i < h.size() and h[i] < 1.0:
						e.hp = clampi(roundi(e.mx * h[i]), 1, e.mx)
					break

func start() -> void:
	running = true
	clk = 1.0
	say("Бой начался")
	await wait(500)
	await pledges()
	Hero.mark(self)
	while not ended:
		var l = order()
		if l.is_empty():
			new_round()
			if round_ > 60:  # никто не победил: живые расходятся, своих это не губит
				for e in men.filter(func(q): return q.ally and not q.ill and not q.man.is_empty()):
					leave(e)
				finish(false)
			continue
		await turn(l[0])
		if not fast:
			await wait(90)
		check()

func check() -> void:
	if ended:
		return
	if parting:
		finish(true)
		return
	var a := false
	var b := false
	for e in men:
		if not e.ill and e.life == 0:
			if e.ally != e.flip:
				a = true
			else:
				b = true
	for e in fallen:
		if e.rise:
			if e.ally:
				a = true
			else:
				b = true
	if a and b:
		return
	finish(a)

func finish(win: bool) -> void:
	fled = not win and left_list.size() > 0
	ended = true
	waiting = false
	for e in men:
		if e.ally == win:
			e.xp += 1
	if parting and not fast:
		await Parting.play(self, parting)
	await wait(900 if parting == null else 200)
	over.emit(win)

# ================================================================ время и картинка
func _process(d: float) -> void:
	if not running or fast:
		return
	clk += minf(d, 0.05) * 1000.0 * pace()
	if rew:
		rew.tick()
	queue_redraw()

## скорость боя: выбранная игроком, в автобое ещё в AUTO раз. Все движения, выстрелы, цифры и звуки идут по clk
func pace() -> float:
	return speed * (AUTO if auto and not ended else 1.0)
func wait(ms: float) -> void:
	if fast:
		clk += ms
		return
	# остаток кадра не теряется: иначе на большой скорости каждое ожидание длиннее нужного
	var t = (due if due_at == Engine.get_process_frames() else clk) + ms
	while clk < t:
		await get_tree().process_frame
	due = t
	due_at = Engine.get_process_frames()

func until(t: float) -> void:
	if t > clk:
		await wait(t - clk)

func play(e: F, an: String, hold := false) -> void:
	e.an = an
	e.t0 = clk
	e.hold = hold
	e.pause = 0.0
func ms_of(e: F, an: String) -> float:
	var a: Array = e.u.sp.anims.get(anim_key(an), [9, 0, 0, 0])
	return e.u.sp.an[an].size() * 1000.0 / a[0] if e.u.sp.an.has(an) else 500.0
func anim_key(an: String) -> String:
	return "skill" if an.begins_with("c") and an != "crit" else an
func fps_of(e: F, an: String) -> float:
	return e.u.sp.anims.get(anim_key(an), [9, 0, 0, 0])[0]

func xy(c: Vector2i) -> Vector2:
	return Vector2(c.x * HW / 2 + 31, c.y * HR + (26 if high.has(c) else 40))
## середина клетки на земле, без учёта высоты
static func flat(c: Vector2i) -> Vector2:
	return Vector2(c.x * HW / 2 + 31, c.y * HR + 40)
func pos_of(e: F) -> Vector2:
	var p = e.at
	if e.mt >= 0:
		var k = clampf((clk - e.mt) / e.mms, 0, 1)
		p = e.from.lerp(e.at, k)
	var t = clk - e.pt
	if t >= 0 and t < e.pms + 260:
		p += e.push * (smoothstep(0.35, 1.0, t / e.pms) if t < e.pms else 1.0 - (t - e.pms) / 260.0)
	if e.fling.size():
		p += Crit.fling(e.fling, clk)
	return p

func float_(e: F, s: String, col := Color.WHITE) -> void:
	if unseen(e):
		return
	if fast:
		return
	var n := 0
	for q in floats:
		if q.e == e and clk - q.t0 < 350:
			n += 1
	floats.append({e = e, p = pos_of(e), s = s, col = col, t = clk + n * 190, t0 = clk, up = 74 if D.bulk(e.u.sp) > 1 else 60})

func say(s: String) -> void:
	note = s
	note_t = clk
func noise(r: Variant, vol := 1.0) -> void:
	if not fast:
		Snd.rec(r, vol)
func body(e: F, k: int) -> Variant:
	var b: Array = D.sound.body.get(e.u.snd[1], D.sound.body.human)
	return b[k] if k < b.size() else ""

# ================================================================ поле
static func dist(a: Vector2i, b: Vector2i) -> int:
	var x = absi(a.x - b.x)
	var y = absi(a.y - b.y)
	return y + maxi(0, (x - y) / 2)
static func inside(c: Vector2i) -> bool:
	return c.y >= 0 and c.y < ROWS and c.x >= 0 and c.x < COLS * 2 and (c.x + c.y) % 2 == 0
func ring(c: Vector2i, r: int) -> Array:
	var l: Array = []
	for y in range(-r, r + 1):
		for x in range(-2 * r, 2 * r + 1):
			if (x + y) % 2 == 0 and dist(Vector2i.ZERO, Vector2i(x, y)) <= r and inside(c + Vector2i(x, y)):
				l.append(c + Vector2i(x, y))
	return l
func who(c: Vector2i) -> F:
	for e in men:
		if e.c == c and not e.gone:
			return e
	return null
func iced(c: Vector2i) -> bool:
	return stones.has(c) or pools.has(c) and pit() != "bog" or walls.any(func(w): return w.c == c)
func vacant(c: Vector2i) -> bool:
	return inside(c) and who(c) == null and not iced(c)
## что в низинах поля: вода, лава или топь. В воду и лаву самому не войти, но туда можно столкнуть
## насколько мельче нарисован боец
func small(e: F) -> float:
	return 1.0 if e.u.branch in D.GIANTS or not Field.KIND.get(ground_plan.get("kind", ""), {}).has("vale") else LITTLE
func pit() -> String:
	var k: String = ground_plan.get("kind", "")
	return "lava" if k == "lava" else "bog" if k in ["swamp", "mire"] else "water"
func open_pit(c: Vector2i) -> bool:
	return pools.has(c) and inside(c) and who(c) == null
## барахтается: ни бить, ни отвечать не может, ход уходит на то, чтобы выбраться
func sunk(e: F) -> bool:
	return pools.has(e.c) and pit() != "bog" and not afloat(e)
func bogged(e: F) -> bool:
	return pools.has(e.c) and pit() == "bog" and not afloat(e)
func soak(q: F, by: F = null) -> void:
	if q.dead or afloat(q) or not pools.has(q.c):
		return
	q.mv = 0
	q.windup = {}
	var k := pit()
	fx.append({kind = "dunk", c = q.c, t = clk + q.mms * 0.8, ms = 700, hot = k == "lava"})
	if k == "lava":
		noise("fire_hit@.8+venom_splash*.6@.7")
		add_st(q, [["fire", 2, {burn = 1}]], by)
		hurt(q, maxf(8, q.mx * LAVA), by, "лава")
	else:
		noise("venom_splash*.8@%s" % ("1.1" if k == "water" else ".7"))
		float_(q, "в воде" if k == "water" else "увяз", Color("8fd0ff") if k == "water" else Color("b9c46a"))
## тратит ход, чтобы выбраться на ближайший берег
func climb(e: F) -> void:
	var c := closest(e.c, 9)
	say("%s выбирается %s" % [e.name, "из лавы" if pit() == "lava" else "из воды"])
	if c.x >= 0:
		await face(e, signi(c.x - e.c.x))
		play(e, "walk", true)
		noise("venom_splash*.5@1.3")
		slide(e, c, 420.0)
		await wait(460)
	if not e.dead:
		play(e, "idle")
	settle()
## пойманного на аркан можно забросить в воду, лаву или топь рядом с ним
func toss_cells(e: F) -> Array:
	return ring(e.tow.c, 1).filter(func(c): return open_pit(c) and dist(c, e.c) <= 2) if e.tow and not e.tow.dead and not afloat(e.tow) else []
func closest(c: Vector2i, r := 4) -> Vector2i:
	for i in r + 1:
		for q in ring(c, i):
			if dist(c, q) == i and vacant(q) and not pools.has(q):
				return q
	return Vector2i(-1, -1)
func on_ray(a: Vector2i, b: Vector2i) -> bool:
	return a.y == b.y or absi(a.x - b.x) == absi(a.y - b.y)
## by — кто стреляет: камень катапульты летит поверх стен и камней
func screened(a: Vector2i, b: Vector2i, by: F = null, skip := Vector2i(-1, -1)) -> bool:
	if by and by.id == "katapulta":
		return false
	for w in walls.map(func(w): return w.c) + stones.keys():
		if w == skip:
			continue
		var p = flat(a)
		var q = flat(b)
		var r = flat(w)
		var d = (q - p)
		var L = maxf(1, d.length())
		var u = (r - p).dot(d) / L
		if u > 20 and u < L - 20 and absf((r - p).cross(d)) / L < 24:
			return true
	return false

# ================================================================ свойства бойцов
func has(e: F, k: String) -> Variant:
	var m: Variant = 0
	if e.ill:
		return m
	for r in e.rules:
		if r.has(k):
			var v: Variant = r[k]
			if not (v is Array or v is Dictionary or m is Array) and m > v:
				continue
			else:
				m = v
	return m
func arr(e: F, k: String) -> Array:
	var v: Variant = has(e, k)
	return v if v is Array else []
func sum(e: F, k: String) -> float:
	var s := 0.0
	for x in e.st:
		if x.v.has(k) and (x.v[k] is float or x.v[k] is int):
			s += x.v[k]
	return s
func stun(e: F) -> bool:
	return sum(e, "stun") > 0
func foe(a: F, b: F) -> bool:
	return a.ally != b.ally or a.third != b.third
## своё ли это q: ловушка, облако или круг на земле
func ours(z: Dictionary, q: F) -> bool:
	return z.ally == q.ally and (z.get("by") == null or z.by.third == q.third)
func near(e: F, k: String, enemy: bool) -> Array:
	return men.filter(func(a): return a != e and foe(a, e) == enemy and arr(a, k).size() and dist(a.c, e.c) <= arr(a, k)[0])
## лучшая прибавка от своих рядом (знамёна, командиры, псалмы)
func aura(e: F, k: String) -> float:
	var m := 0.0
	for a in men:
		if foe(a, e) or a.ill or (a == e and k != "def"):
			continue
		for r in a.rules:
			if r.has("aura") and r.aura.has(k) and dist(a.c, e.c) <= r.aura.r:
				m = maxf(m, r.aura[k])
	return m
func armor(e: F) -> float:
	var d: float = e.u.def + e.bon.get("def", 0) + sum(e, "def") + aura(e, "def") + Gods.blood(self, e) + e.h.get("bones", 0) + int(Hero.sea(self, e).get("df", 0))
	if cover.has(e.c):
		d += COVER
	if has(e, "purse"):
		d += minf(has(e, "purse"), gold / 100)
	if has(e, "phalanx"):
		d += minf(has(e, "phalanx"), men.filter(func(a): return a != e and not foe(a, e) and dist(a.c, e.c) == 1).size())
	return maxf(0, d)
func attack(e: F) -> float:
	var k := 1.0
	if e.u.branch == "spirit":
		for a in men:
			if not foe(a, e) and has(a, "spirits"):
				k = maxf(k, 1.0 + has(a, "spirits"))
	if beast(e):
		var hd := 0.0
		for a in men:
			if not foe(a, e) and has(a, "herd"):
				hd += has(a, "herd")
		k += minf(hd, HERD)
	return (e.u.atk + e.bon.get("atk", 0)) * (1.0 + e.atk_up) * k
func ini(e: F) -> float:
	return maxf(0, e.u.ini + e.bon.get("ini", 0) + sum(e, "ini") + aura(e, "ini")) * (0.5 if sum(e, "iniHalf") else 1.0)
func moves(e: F) -> int:
	return maxi(0, int(e.u.move + e.bon.get("move", 0) + sum(e, "move")))
func reach_r(e: F, c := Vector2i(-9, -9)) -> int:
	var r: int = e.u.range
	if r > 1:
		if high.has(e.c if c.x < -8 else c):
			r += 1
		r += int(e.bon.get("range", 0))
		if not e.ran and (c.x < -8 or c == e.c):
			r += int(has(e, "reachup"))
		for a in men:
			if a != e and not foe(a, e) and arr(a, "scope").size() and dist(a.c, e.c) <= arr(a, "scope")[0]:
				r += 1
				break
	return r
func beast(e: F) -> bool:
	return e.u.branch == "beast"
func big(e: F) -> bool:
	return D.bulk(e.u.sp) > 1 or e.id in HEAVY
func light(e: F) -> bool:
	return not (beast(e) and D.bulk(e.u.sp) > 1.2) and not e.u.branch in D.GIANTS and not e.id in HEAVY and not has(e, "solid")
func undead(e: F) -> bool:
	return e.u.branch in ["skeleton", "spirit"]
func caster(e: F) -> bool:
	return e.u.branch == "sorcerer" or e.u.kind == "magic"
func in_front(t: F, a: F) -> bool:
	var d = a.c.x - t.c.x
	return d == 0 or signi(d) == t.f
func ahead(t: F, c: Vector2i) -> bool:  # клетка впереди: в ту сторону, куда боец смотрит
	return signi(c.x - t.c.x) == t.f
func behind(t: F, c: Vector2i) -> bool:
	return c.x != t.c.x and signi(c.x - t.c.x) != t.f
func hidden(e: F, by: F) -> bool:
	return foe(e, by) and sum(e, "hide") > 0 and not spotted(e, by.ally)
## заметили ли невидимку: чутьём издали или вплотную. Самых скрытных (deep) не видно и вплотную
func spotted(e: F, ally: bool) -> bool:
	var deep: bool = has(e, "deep")
	for a in men:
		if a.ally == ally and not a.ill:
			var d := dist(a.c, e.c)
			if d <= 1 and not deep or has(a, "see") and d <= has(a, "see"):
				return true
	return false
## невидимый враг: игроку его не показываем вовсе
func unseen(e: F) -> bool:
	return not e.ally and sum(e, "hide") > 0 and not e.dead and not spotted(e, true)
## наткнулись на невидимку
func expose(e: F) -> void:
	e.st = e.st.filter(func(s): return not s.v.has("hide"))
	e.out = 1
	noise("sense*.6")
## освящённое оружие ранит духов в полную силу
func holy(e: F) -> bool:
	return e.u.branch == "church" and e.id != "ce_poslushnik" or e.id.begins_with("hero_paladin")
# ---------------------------------------------------------------- бумеранг: петля туда одной стороной, обратно другой
var arc := {}  # бросок, который игрок примеряет: {c = откуда, t = куда, A, l = кого заденет}
static var loop_way := {}
var crit_all := false  # для проверки: каждый удар критический
## бьёт ли сейчас вторым обычным ударом. Звери чередуют: раз укусил, раз ударил лапой
func second(e: F) -> bool:
	if e.u.branch == "beast":
		e.alt = not e.alt
		return not e.alt
	return randf() < (0.44 if e.id == "gadyuka" else 0.28)
var kick_all := false  # проверка: каждый обычный удар — второй
var mul := 1.0  # множитель текущего удара: по пути бумеранг бьёт слабее, чем цель
func loops(e: F, A: Dictionary) -> bool:
	return e.u.sp.get("fly", {}).get("t", "") == "back" and (A.is_empty() or A.aim == "shot" and not A.has("area") and not A.has("line"))
## точка петли: k от 0 до 1 летит туда, от 1 до 2 обратно
static func loop_at_(a: Vector2, b: Vector2, k: float) -> Vector2:
	var d := b - a
	var n := d.orthogonal().normalized() * clampf(d.length() * 0.3, 32.0, 62.0)
	return a.lerp(b, k) + n * sin(PI * k) if k < 1 else b.lerp(a, k - 1) - n * sin(PI * (k - 1))
## клетки под петлёй по порядку: [клетка, когда над ней]. Сама цель одна, в миг разворота
func loop_cells(p: Vector2i, t: Vector2i) -> Array:
	var v := t - p
	if not loop_way.has(v):
		var at := func(c: Vector2i) -> Vector2: return Vector2(c.x * HW / 2, c.y * HR)
		var l: Array = []
		var near_: Array = []
		for y in range(-9, 10):
			for x in range(-18, 19):
				if (x + y) % 2 == 0 and dist(Vector2i.ZERO, Vector2i(x, y)) <= dist(Vector2i.ZERO, v) + 1:
					near_.append(Vector2i(x, y))
		for i in 81:
			var k := i / 40.0
			var q := loop_at_(Vector2.ZERO, at.call(v), k)
			var b := Vector2i.ZERO
			var bd := 1e9
			for c in near_:
				var z: float = q.distance_to(at.call(c))
				if z < bd:
					bd = z
					b = c
			if b == Vector2i.ZERO or b == v or bd > 28:
				continue
			if l.size() and l[-1][0] == b and k - l[-1][3] < 0.1:
				l[-1][3] = k
				if bd < l[-1][2]:
					l[-1][1] = k
					l[-1][2] = bd
			else:
				l.append([b, k, bd, k])
		l.append([v, 1.0, 0.0, 1.0])
		l.sort_custom(func(x, y): return x[1] < y[1])
		loop_way[v] = l
	return loop_way[v].map(func(z): return [p + z[0], z[1]]).filter(func(z): return inside(z[0]))
## кого заденет бросок из p в t: {q, k = когда, x = доля урона}
func loop_hits(e: F, p: Vector2i, t: Vector2i) -> Array:
	var part: float = has(e, "loop") if has(e, "loop") else 0.6
	var l: Array = []
	for z in loop_cells(p, t):
		var q := who(z[0])
		if q and q != e and foe(q, e) and not hidden(q, e):
			l.append({q = q, k = z[1], x = (1.0 if z[0] == t else part) * e.grip})
	return l
func loop_worth(e: F, p: Vector2i, t: Vector2i) -> float:
	var s := 0.0
	for h in loop_hits(e, p, t):
		s += worth(e, h.q, {x = h.x, strike = 1})
	return s

# ---------------------------------------------------------------- защита союзника
var ask_ward := false  # спросить игрока, кого прикрывать, если рядом двое
var asking: F = null  # кто сейчас выбирает подопечного
var stand := {}  # кто сейчас вышел вперёд: {b = защитник, t = подопечный}
var flying := false  # удар летит издалека: от него собой не закрыть
func foe_or(q: F, e: F) -> bool:
	return q == null or foe(q, e)
func D_body(id: String) -> Variant:
	var b: Array = D.sound.body.get(D.units[id].snd[1], D.sound.body.human)
	return b[0]
func guards(e: F) -> bool:
	return arr(e, "body").size() > 0 or has(e, "warden") > 0
func beside(a: F, b: F) -> bool:
	return beside_c(a.c, b.c)
static func beside_c(a: Vector2i, b: Vector2i) -> bool:
	return a.y == b.y and absi(a.x - b.x) == 2
func wards(e: F) -> Array:
	var l := men.filter(func(q): return q != e and not foe(q, e) and not q.ill and beside(q, e) and (arr(e, "body").size() or q.u.branch == "trapper"))
	l.sort_custom(func(a, b): return a.mx + armor(a) * 5 < b.mx + armor(b) * 5)
	return l
func pledge(e: F, q: F) -> void:
	e.ward = q
	pop(q.c, "shield", D.BLUE)
	float_(q, "под защитой", D.BLUE)
## в начале боя каждый защитник берёт себе одного подопечного
func pledges() -> void:
	for e in men.duplicate():
		if not guards(e) or e.ward or e.dead:
			continue
		var l := wards(e)
		if l.is_empty():
			continue
		if l.size() > 1 and ask_ward and human(e) and not fast:
			asking = e
			say("%s: кого прикрыть, слева или справа?" % e.u.name)
			var a: Dictionary = await chosen
			asking = null
			if a.get("t", "") == "ward":
				l = [a.q]
		pledge(e, l[0])
## кто закроет собой t от ближнего удара a
func guard_for(a: F, t: F, o := {}) -> F:
	if flying or o.get("area", 0) or o.has("inn") or a.u.kind == "arrow" or a.u.range > 2 or dist(a.c, t.c) > 2:
		return null
	for b in men:
		if b.ward == t and b != a and not foe(b, t) and foe(b, a) and beside(b, t) and not stun(b) and not sunk(b):
			var y := arr(b, "body")
			if y.is_empty() or int(b.used.get("body%d" % round_, 0)) < y[2]:
				return b
	return null
func share(b: F) -> float:
	return arr(b, "body")[1] if arr(b, "body").size() else has(b, "warden")
## тяжёлый щит между стрелком и целью: стрелы до неё не долетают. Камни великанов и катапульты летят поверх
func bulwark(a: F, t: F) -> F:
	if a.u.branch in D.GIANTS or a.u.sp.get("lob", false) or a.u.sp.get("round", "") == "boulder" or dist(a.c, t.c) < 2:
		return null
	var v := xy(a.c) - xy(t.c)
	for b in men:
		if b != t and not foe(b, t) and has(b, "cover") and dist(b.c, t.c) == 1 and not stun(b) and not sunk(b) and absf(v.angle_to(xy(b.c) - xy(t.c))) < (1.12 if int(has(b, "cover")) > 2 else 0.62):  # широкая спина закрывает всех троих за собой
			return b
	return null
## защитник выбегает вперёд подопечного, лицом к врагу
func step_in(b: F, t: F, a: F) -> void:
	stand = {b = b, t = t}
	if fast:
		return
	var v := (xy(a.c) - xy(t.c)).normalized()
	noise("light_steel*.6@1.1")
	if a.c.x != t.c.x:
		b.f = signi(a.c.x - t.c.x)
	play(b, "walk", true)
	for q in [[b, xy(t.c) + v * 25.0], [t, xy(t.c) - v * 24.0]]:
		q[0].from = pos_of(q[0])
		q[0].at = q[1]
		q[0].mt = clk
		q[0].mms = 260.0
	await wait(280)
	if not b.dead:
		play(b, "idle")
## встречает удар оружием: его замах приходит в тот же миг
func clash(b: F, a: F, ms: float) -> void:
	var ways: Array = AIM.keys().filter(func(w): return b.u.sp.an.has("attack_" + w))
	if fast or ways.is_empty():
		return
	var an: String = "attack_" + pick_way(b, xy(a.c), ways)
	var own: float = (b.u.sp.anims.get(an, [12, 0, 4, 0])[2] + 0.3) * 1000.0 / fps_of(b, an)
	await wait(maxf(0, ms - own))
	if not b.dead and stand.get("b") == b:
		play(b, an)
		await wait(minf(own, ms))
		noise("sword_clash*.9+shield_block*.6")
func step_back() -> void:
	for q in [stand.b, stand.t]:
		if q.dead or fast:
			continue
		q.from = pos_of(q)
		q.at = xy(q.c)
		q.mt = clk
		q.mms = 240.0
	stand = {}

func snared(e: F) -> bool:
	return traps.any(func(z): return z.got == e and z.c == e.c)
func brave(e: F) -> bool:
	return undead(e) or men.any(func(a): return not foe(a, e) and has(a, "brave") and dist(a.c, e.c) <= has(a, "brave"))
## держится над водой и топью. Только духи: драконы перелетают через бойцов, но по воде не ходят
func afloat(e: F) -> bool:
	return e.u.branch == "spirit"
func ghost(e: F) -> bool:
	return afloat(e) or has(e, "fly")
func gain(e: F, n: int) -> void:
	if e and not e.dead and not e.ill:
		e.xp += n
func secret(e: F, n: String) -> bool:
	return e.name.to_lower().contains(n)

# ================================================================ урон
func calc(a: F, t: F, o := {}) -> Array:
	var k: String = a.u.kind
	var far = dist(a.c, t.c) > 1
	var shot = k == "arrow" or (a.u.range > 1 and k != "magic")
	var x: float = o.get("x", 1.0)
	var strike: bool = o.get("strike", 0)
	x *= Bosses.hide(t, strike)
	if o.has("shatter") and Gods.stoned(t):  # каменная стрела раскалывает окаменевшего
		o = o.merged({flat = o.shatter}, true)
		x *= 2.0  # камень вдвое крепче, но не для этой стрелы
	var past: bool = o.get("breach", 0) or o.get("hook", 0) or (strike and has(a, "vs")) or sum(t, "far") > 0 or has(a, "breaker") > 0
	var def = armor(t) * (1.0 - clampf(maxf(maxf(o.get("pierce", 0), has(a, "breaker")), (has(a, "pierce") if strike else 0.0) + sum(a, "pierce")), 0, 1))
	var dread := 0.0
	for e in near(a, "dread", true):
		dread = maxf(dread, arr(e, "dread")[1])
	x *= maxf(0.1, 1.0 + sum(a, "out") + (sum(a, "aim") + sum(a, "next") if strike else 0.0) + aura(a, "out") - dread)
	if arr(a, "anger").size():
		var g = arr(a, "anger")
		x *= 1.0 + minf(g[2], floorf((1.0 - float(a.hp) / a.mx) / g[0]) * g[1])
	if has(a, "bane") is Array and t.u.branch in has(a, "bane"):
		x *= has(a, "baneX")
	if strike:
		if k == "arrow" and not far:
			x *= CLOSE
		if sum(a, "hide") and a.u.range > 1:
			x *= 1.3
		if has(a, "vs") and (caster(t) or t.u.range > 1):
			x *= has(a, "vs")
		if has(a, "smite") and t.u.branch in ["skeleton", "spirit"]:
			x *= 1.0 + has(a, "smite")
		if has(a, "fell") and (big(t) or t.u.branch in D.GIANTS):
			x *= 1.0 + has(a, "fell")
		if has(a, "beast") and beast(t):
			x *= 1.0 + has(a, "beast")
		if has(a, "cav") and t.u.cav:
			x *= has(a, "cav")
		if has(a, "wounded") and t.hp < t.mx * 0.5:
			x *= 1.0 + has(a, "wounded")
		if has(a, "back") and behind(t, a.c):
			x *= has(a, "back")
		if has(a, "surprise") and (a.amb or sum(a, "hide")):
			x *= has(a, "surprise")
		if k == "blunt" and t.st.any(func(s): return s.i == "frost"):
			x *= BRITTLE
		if has(a, "prey") and (stun(t) or sum(t, "daze") > 0):  # оглушённого добивают
			x *= has(a, "prey")
		if snared(t):
			var sn := 1.0
			for e in men:
				if not foe(e, a):
					sn = maxf(sn, has(e, "snared"))
			x *= sn
		if arr(a, "charge").size():
			x *= 1.0 + minf(arr(a, "charge")[1], a.ran * arr(a, "charge")[0])
	x *= Hero.out(self, a, t, o)
	if high.has(a.c) and not high.has(t.c) and a.u.range <= 2:
		x *= HILL
	if beast(a):
		for e in near(a, "pack", false):
			x *= 1.0 + arr(e, "pack")[1]
			break
	if sum(t, "hide") and men.any(func(e): return not foe(e, a) and has(e, "bare")):
		x *= 1.2
	if o.get("inn", 0):
		x *= 1.0 - o.inn
	var flat: bool = o.has("flat")
	var n: float = ((o.flat if flat else attack(a)) + o.get("add", 0) + (o.get("low", 0) if flat and t.u.agi < 6 else 0)) * x
	if o.get("half", 0) and t.u.agi > 10:
		n /= 2
	n = maxf(1, n - def)
	if has(t, "undead"):
		n *= 0.7 if k in ["arrow", "stab"] else 1.3 if k == "blunt" else 1.0
	if has(t, "ether") and k != "magic" and not holy(a) and not has(a, "smite"):  # металл проходит сквозь духа
		n *= 0.25
	if has(t, "iron") and k != "magic":
		n *= 1.0 - has(t, "iron")
	if k == "magic":
		n *= (1.0 - aura(t, "mag")) * (1.0 - has(t, "spell"))
	if not past and has(t, "front") and in_front(t, a):
		n *= 1.0 - has(t, "front")
	if shot:
		if cover.has(t.c) and not past:
			n *= 0.75
		if has(t, "windy"):
			n *= 1.0 - has(t, "windy")
		if not past and not o.get("area", 0) and bulwark(a, t):
			n = 0
	n *= maxf(0.1, 1.0 + sum(t, "inn") + Hero.sea(self, t).get("inn", 0.0))
	if has(t, "phantom") and men.any(func(q): return q.ill and q.by == t):
		n *= 1.0 - has(t, "phantom")
	if not o.get("breach", 0):
		var g := 0.0
		for e in near(t, "guard", false):
			g = maxf(g, arr(e, "guard")[1])
		n *= 1.0 - g
	if a.ill:
		n = 0
	var pure := 0.0
	if strike and not a.ill and has(a, "gold"):
		pure = gold * has(a, "gold")
		if a.id == "zolotoy_baron" and secret(a, "мидас"):
			pure = gold * 0.08 + 3
	return [(maxi(1, roundi(n * (1 - SPREAD))) if n else 0) + roundi(pure), (maxi(1, roundi(n * (1 + SPREAD))) if n else 0) + roundi(pure)]

func hurt(t: F, n: float, src: F = null, why := "") -> int:
	var d = roundi(n)
	if t.dead or t == parting:
		return 0
	if d > 0:
		d = Hero.soak(self, t, d, src, why)
		if d <= 0 or t.dead:
			return 0
	d = Bosses.cap(self, t, d)
	t.hp -= d
	float_(t, ("−%d" % d if d else "0") + (" " + why if why else ""), D.RED if d else Color("cfd8dc"))
	t.hit = clk
	if d and not t.dead and t.hp > 0 and t.an in ["idle", "hurt"]:
		play(t, "hurt")
	if t.hp <= 0 and Parting.due(self, t):
		Parting.yield_(self, t, src)
	elif t.hp <= 0:
		die(t, src, why)
	return d
func heal(e: F, n: float) -> void:
	if e.dead:
		return
	if sum(e, "noheal"):
		float_(e, "не лечится", Color("c9a6ff"))
		return
	n = Hero.heal(self, e, n * (1.0 + has(e, "medic")))
	var d = mini(e.mx - e.hp, roundi(n))
	if d > 0:
		e.hp += d
		float_(e, "+%d" % d, D.GREEN)
		pop(e.c, "heart", D.GREEN)

func die(t: F, src: F, why := "") -> void:
	t.hp = 0
	t.dead = true
	t.dt = clk
	var mor: Dictionary = {}
	for s in t.st:
		if s.v.has("mor"):
			mor = s.v
		if s.v.has("vs"):
			t.h.vs = s.by
	Haunt.leave(self, t)
	t.st = []
	t.windup = {}
	t.leap = {}
	men.erase(t)
	if t.ill:
		float_(t, "иллюзия", Color("c9a6ff"))
		pop(t.c, "hide", Color("c9a6ff"))
		return
	var r = arr(t, "reborn")
	if r.size() and int(t.used.get("reborn", 0)) < (2 if has(t, "twice") else 1):
		t.used.reborn = int(t.used.get("reborn", 0)) + 1
		t.atk_up += has(t, "twice")
		t.rise = {n = int(r[0]), hp = r[1], need = r.size() > 2}
	for e in men:
		var q = arr(e, "reap")
		if q.size() and dist(e.c, t.c) <= q[0] and e.souls < q[3]:
			e.souls += 1
			e.atk_up += q[1]
			add_st(e, [["soul", 0, {up = 1}]])
			heal(e, e.mx * q[2])
		if has(e, "oath") and e.ward == t:
			e.atk_up += has(e, "oath")
			float_(e, "+30% урона", D.GOLD)
			add_st(e, [["rage", 0, {up = 1}]])
	if src and src != t and foe(src, t):
		gain(src, 3)
		src.kills += 1
		if has(src, "drain"):
			heal(src, src.mx * has(src, "drain"))
		if has(src, "loot"):
			gold += int(has(src, "loot"))
			float_(src, "+%d золота" % has(src, "loot"), D.GOLD)
		if has(src, "vanish"):
			src.out = 0
			add_st(src, [["hide", 0, {hide = 1}]])
			src.mv = int(has(src, "vanish"))
			src.extra = true
		if src == cur and int(src.h.get("ch", 0)) < int(has(src, "killstep")):  # Викинг бьёт ещё одного, Берсерк ещё двоих
			src.h.ch = int(src.h.get("ch", 0)) + 1
			src.chain = true
		if has(src, "frenzy") and src.h.get("fr", -1) != src.turns:
			if src.id.begins_with("hero_"):  # не больше раза за ход
				src.h.fr = src.turns
			for q in men.duplicate():
				if q != t and not q.dead and foe(q, src) and dist(q.c, src.c) == 1 and not hidden(q, src):
					hit_on(src, q, {x = 1.0, strike = 1})
					break
		if has(src, "terror") and why == "казнь":
			for e in men:
				if not foe(e, t) and dist(e.c, t.c) == 1:
					add_st(e, [["weak", 2, {out = -0.2}]], src)
	play(t, "death", true)
	fallen.append(t)
	Hero.died(self, t, src)
	if not fast:
		for ev in body(t, 2):
			_later(ev[0] * 90, ev[1])
	if why == "яд" and mor:
		var c = t.c
		await wait(500)
		if vacant(c):
			fallen.erase(t)
			spawn("skelet", c, mor.side, 2)

func _later(ms: float, r: Variant) -> void:
	await wait(ms)
	noise(r)

## костяной дракон сошёл со спины хозяина и жив: за плечом пусто
func look_id(e: F) -> String:
	return "hero_skelet_drakon_bez" if e.id == "hero_skelet_drakon" and D.units.has("hero_skelet_drakon_bez") and men.any(func(q): return q.by == e and q.id == "sum_drakon" and not q.dead) else e.id
func spawn(id: String, c: Vector2i, ally: bool, life := 0, by: F = null, ill := false) -> F:
	c = closest(c)
	if c.x < 0:
		return null
	var e = add_man(id, c, ally)
	e.life = life
	e.by = by
	e.third = by != null and by.third and by.ally == ally
	e.ill = ill
	e.done = true
	if ill:
		e.hp = 1
		e.mx = 1
	if id != "sum_drakon":
		pop(c, "hide" if ill else "soul", Color("c9a6ff"))
	return e
func revive(t: F, part: float) -> void:
	var c = closest(t.c)
	if c.x < 0:
		return
	fallen.erase(t)
	t.dead = false
	t.rise = {}
	t.c = c
	t.at = xy(c)
	t.mt = -1
	t.hp = maxi(1, roundi(t.mx * part))
	t.done = true
	t.started = false
	t.born = clk
	men.append(t)
	play(t, "idle")
	float_(t, "встал", D.GREEN)
	pop(c, "soul", D.GREEN)

func add_st(q: F, l: Array, from: F = null) -> void:
	for s in l:
		var i: String = s[0]
		var v: Dictionary = (s[2] if s.size() > 2 else {}).duplicate()
		if from and ((v.has("pct") or v.has("flat") or v.has("atk")) and has(q, "undead") or v.has("skip") and brave(q) or (v.has("stun") or v.has("down")) and has(q, "solid")):
			float_(q, "не действует", Color("cfd8dc"))
			continue
		if v.has("keep") and Gods.heavy(self, q):  # великана и босса в камень не обратить: только тяжелеет
			i = "slow"
			v = {move = -2}
		if v.has("soakhp"):
			q.h.soak = maxi(q.h.get("soak", 0), int(v.soakhp))
		if v.has("pair") and from:  # второму союзнику рядом с провидицей — то же самое
			v.erase("pair")
			var two := men.filter(func(z): return z != q and z != from and not foe(z, from) and not z.ill and not z.dead and dist(z.c, from.c) <= 3 and not sum(z, i))
			two.sort_custom(func(x, y): return min_foe(x.c, x) < min_foe(y.c, y))
			if two.size():
				add_st(two[0], [[i, s[1], v.duplicate()]], from)
				pop(two[0].c, "h_lantern", D.GOLD)
		if Bosses.deaf(q, v):
			float_(q, "не действует", Color("cfd8dc"))
			continue
		if v.has("burn") and sum(q, "wet"):
			float_(q, "мокрый: не горит", D.BLUE)
			continue
		if v.has("mor"):
			v.side = from.ally
		if v.has("atk") and from:
			v.flat = maxi(1, roundi(attack(from) * v.atk))
		var o: Dictionary = {}
		for x in q.st:
			if x.i == i:
				o = x
		if o:
			o.n = maxi(o.n, int(s[1]))
			o.t = clk
			o.v.merge(v, true)
			if from:
				o.by = from
		else:
			q.st.append({i = i, n = int(s[1]), v = v, by = from, t = clk, fresh = q == cur})
			if v.has("pct") or v.has("flat"):
				spark("splash", q.c, Vector2(0, -18), -1.0)
func drop(q: F, i: String) -> void:
	q.st = q.st.filter(func(s): return s.i != i)

## отбросить на клетку прочь; true — получилось
func shove(q: F, from: Vector2i, a: F = null, wall := 0.0) -> bool:
	if has(q, "solid") or q.u.move == 0:
		float_(q, "не сдвинуть", Color("cfd8dc"))
		return false
	var d = xy(q.c) - xy(from)
	if d == Vector2.ZERO:
		d = Vector2(1, 0)
	var l: Array = WAYS.map(func(w): return q.c + w)
	l.sort_custom(func(x, y): return (xy(x) - xy(q.c)).normalized().dot(d) > (xy(y) - xy(q.c)).normalized().dot(d))
	for c in l.slice(0, 3):
		if vacant(c) or open_pit(c) and not afloat(q):  # в воду, лаву и топь тоже летит
			slide(q, c, 200.0, a)
			return true
	if wall and a:
		hurt(q, attack(a) * wall, a, "об стену")
		var o = who(l[0])
		if o and foe(o, a):
			hurt(o, attack(a) * wall, a, "столкнулись")
	return false
func bounce(q: F) -> void:
	if q == null or has(q, "solid") or q.u.move == 0:
		return
	var l: Array = WAYS.map(func(w): return q.c + w).filter(func(c): return vacant(c))
	if l.size():
		slide(q, l.pick_random(), 260.0)
		q.hop = clk
func slide(q: F, c: Vector2i, ms := 200.0, by: F = null) -> void:
	var was := q.c
	q.from = pos_of(q)
	q.c = c
	q.at = xy(c)
	q.mt = clk
	q.mms = ms
	q.st = q.st.filter(func(s): return not s.v.has("stay"))
	Mind.moved(self, by, q, was)
	snare(q)
	soak(q, by)

# ================================================================ ловушки
func trap_at(c: Vector2i) -> Dictionary:
	for z in traps:
		if z.c == c and z.got == null:
			return z
	return {}
func seen_trap(z: Dictionary) -> bool:
	return z.got != null or not z.hid or z.ally or men.any(func(a): return a.ally and has(a, "see") and dist(a.c, z.c) <= has(a, "see"))
func lay(e: F, c: Vector2i, A: Dictionary) -> void:
	if not inside(c) or trap_at(c):
		return
	var T: Dictionary = A.R.trap
	traps.append({c = c, kind = A.trap, n = A.n, ally = e.ally, by = e, t0 = clk, t = 0.0, got = null, hid = T.get("hid", 0), dmg = T.get("dmg", 0), big = T.get("big", 1), st = T.get("st", [])})
	var q = who(c)
	if q:
		snare(q)
func snare(q: F) -> bool:
	if q.dead or q.ill:
		return false
	var z = trap_at(q.c)
	if z.is_empty() or ours(z, q) or ghost(q) or (has(q, "trample") and q.ran > 1):
		return false
	z.got = q
	z.t = clk
	noise("trap")
	if z.dmg:
		hurt(q, maxf(1, z.dmg * (z.big if big(q) else 1) - armor(q)), z.by, "ловушка")
	if not q.dead:
		add_st(q, z.st, z.by)
	return true

# ================================================================ удар
func reply(t: F, a: F, x: float, why := "в ответ") -> void:
	var r = calc(t, a, {x = x})
	hurt(a, (r[0] + r[1]) / 2.0, t, why)
	if "пик" in why:  # видно, что наткнулся он сам: пика вышла навстречу
		pop(a.c, "pierce", Color("ffd36a"))
		noise("trap", 0.7)
## какие клетки боец q держит под пикой против e: Мастер пик — 2 клетки вперёд от всех, упор пики — клетка перед ним от конницы
func pikes(q: F, e: F) -> Array:
	var r := int(has(q, "zone"))
	if q.dead or stun(q) or not r and not (has(q, "brace") and e and e.u.cav):
		return []
	return ring(q.c, maxi(1, r)).filter(func(c): return inside(c) and not stones.has(c) and (dist(c, q.c) == 2 and ahead(q, c) if r else c != q.c and (c.x == q.c.x or ahead(q, c))))

## Уклонение за круг: увернулся один раз (Танцующий клинок два), и до следующего круга удары по нему проходят.
## Иначе ловкого бойца не достать вообще: он отскакивал от каждого
func can_evade(t: F) -> bool:
	return int(t.h.get("ev", 0)) < (2 if has(t, "parryAll") else 1)
func evaded(t: F) -> void:
	t.h.ev = int(t.h.get("ev", 0)) + 1
## вероятность увернуться прямо сейчас, не больше половины
func luck(t: F) -> float:
	return clampf(has(t, "dodge") + sum(t, "dodge"), 0.0, 0.5) if can_evade(t) else 0.0

func hit_on(a: F, t: F, o: Dictionary) -> int:
	if t.dead or not t in men:
		return -1
	var area: bool = o.get("area", 0)
	var close: bool = not area and a.u.range == 1 and dist(a.c, t.c) == 1 and not stun(t) and not sunk(t)
	var b: F = stand.b if stand.get("t") == t and not area and not o.has("inn") else guard_for(a, t, o)
	if b and not b.dead:
		if arr(b, "body").size():
			b.used["body%d" % round_] = int(b.used.get("body%d" % round_, 0)) + 1
		if stand.is_empty():
			float_(b, "прикрыл", D.BLUE)
		Mind.shielded(self, b, t)
		pop(t.c, "shield", D.BLUE)
		var q = o.duplicate()
		q.inn = share(b)
		hit_on(a, b, q)
		return -1
	if flying and not area and not o.get("breach", 0) and not o.get("hook", 0) and a.u.kind != "magic":
		var w := bulwark(a, t)
		if w:
			pop(w.c, "shield", D.BLUE)
			noise("shield_block+arrow_impact*.5")
			Mind.shielded(self, w, t)
			return -1
	if sum(t, "block") and not o.get("breach", 0):
		drop(t, "block")
		float_(t, "щит", D.BLUE)
		if not fast:  # щит Бастиона принял удар
			fx.append({kind = "magic", m = "guarded", c = t.c, o = t.c, one = true, t = clk, ms = Magic.long("guarded"), f = t.f})
			noise("shield_block")
		return -1
	if close and has(t, "slip") and t.u.agi > a.u.agi and can_evade(t):
		var l = ring(t.c, 1).filter(func(c): return vacant(c))
		l.sort_custom(func(x, y): return dist(x, a.c) > dist(y, a.c))
		if l.size():
			evaded(t)
			slide(t, l[0])
			reply(t, a, has(t, "slip"))
			return -1
	if close and has(t, "parry") and can_evade(t):
		var k: int = a.uid if has(t, "parryAll") else 0
		if not k in t.par:
			t.par.append(k)
			evaded(t)
			float_(t, "блок", Color("cfd8dc"))
			reply(t, a, has(t, "parry"))
			return -1
	if not area and not sum(a, "aim") and randf() < luck(t) + sum(a, "blind") + Gods.dazzle(self, a):
		evaded(t)
		float_(t, "мимо", Color("cfd8dc"))
		if has(t, "mock"):
			add_st(a, [["weak", 2, {out = -0.15}]], t)
		if has(t, "laugh") and randf() < has(t, "laugh"):
			add_st(a, [["stun", 1, {stun = 1}]], t)
		return -1
	if close and has(t, "brace") and a.u.cav and in_front(t, a) and a.ran:
		reply(t, a, has(t, "brace"), "упор пики")
		if a.dead:
			return -1
	var r = calc(a, t, o)
	Mind.struck(self, a, t)
	var v: bool = o.get("strike", 0) and has(a, "vs") and (caster(t) or t.u.range > 1)
	var n = hurt(t, r[0] + randf() * (r[1] - r[0]), a, "×1.5" if v else "")
	stats.hits += 1
	if o.get("strike", 0) and sum(a, "aim"):  # прицел с колена тратится одним выстрелом
		a.st = a.st.filter(func(s): return not s.v.has("aim"))
	if o.get("strike", 0) and sum(a, "next"):  # бубен: один удар сильнее
		drop(a, "drum")
	Hero.after(self, a, t, n, o)
	if n and not t.dead and arr(t, "rage").size() and t.fury < arr(t, "rage")[1]:
		t.fury += 1
		t.atk_up += arr(t, "rage")[0]
		add_st(t, [["rage", 0, {up = 1}]])
	if close and n > 0:
		Gods.struck(self, a, t)
	if close and n > 0 and Bosses.on(t):
		Bosses.struck(self, a, t)
	if close and has(t, "thorns") and n:
		hurt(a, maxf(1, n * has(t, "thorns")), t, "шипы")
	if close and o.get("strike", 0) and not t.dead and has(t, "counter") and not a.dead:
		reply(t, a, has(t, "counter"))
	return n

## всё, что срабатывает при каждом ударе оружием
func on_hit(a: F, q: F, n: int, dmg: int) -> void:
	if a.id == "prashchnik" or a.u.name == "Пращник":
		if q.id == "goliaf" and secret(a, "давид") and randf() < 0.5 and not q.dead:
			hurt(q, q.hp, a, "Давид!")
	if dmg > 0:
		Gods.zap(self, a, q)
	for r in a.rules:
		if r.has("holy") and dmg > 0:
			for e in men:
				if e != a and not foe(e, a) and dist(e.c, a.c) == 1:
					heal(e, dmg * r.holy)
		if q.dead:
			continue
		if (r.m == "hit" or r.has("on")) and r.has("st"):
			add_st(q, r.st, a)
		if r.has("stun") and r.m != "act" and (randf() < (r.stun[1] if q.u.agi > 10 else r.stun[0]) or Mind.sure(self, a, q)):
			add_st(q, [["stun", 1, {stun = 1}]], a)
		if r.has("execute") and q.hp < q.mx * r.execute and not (r.has("spare") and (Hero.boss(q) or Bosses.on(q))):
			hurt(q, attack(a) if q.man.get("hero", false) or q.tint != Color.WHITE else float(q.hp), a, "казнь")
		if r.has("unhorse") and q.u.cav:
			add_st(q, [["down", 1, {stun = 1}]], a)
		if r.has("shove") and not q.dead:
			for i in int(r.shove):
				shove(q, a.c)
		if r.has("run") and a.ran and not q.dead:
			for i in int(r.run):
				shove(q, a.c)
		if r.has("ram") and a.line >= r.ram and not q.dead:
			shove(q, a.c)
		if r.has("tip") and n == 0 and randf() < r.tip:
			add_st(q, [["down", 1, {stun = 1}]], a)
		if r.has("steal") and a.stolen < r.steal[1]:
			a.stolen += int(r.steal[0])
			gold += int(r.steal[0])
			float_(a, "+%d золота" % r.steal[0], D.GOLD)
		if r.has("spread"):
			for z in men:
				if z != q and not foe(z, q) and dist(z.c, q.c) == 1:
					add_st(z, q.st.filter(func(s): return s.v.has("pct") or s.v.has("flat")).map(func(s): return [s.i, s.n, s.v]), a)
	if n == 0:
		if has(a, "behind"):
			var c = 2 * q.c - a.c if dist(a.c, q.c) == 1 else q.c + (q.c - a.c) / 2
			var z = who(c)
			if z and foe(z, a):
				hit_on(a, z, {x = has(a, "behind"), strike = 1, area = 1})
		var ric = arr(a, "rico")
		var from = q
		var hitl = [q]
		for x in ric:
			var l = men.filter(func(z): return foe(z, a) and not z in hitl and dist(z.c, from.c) == 1)
			if l.is_empty():
				break
			hitl.append(l[0])
			hit_on(a, l[0], {x = x, strike = 1, area = 1})
			if randf() < 0.15 and a.rules.any(func(r): return r.has("stun")):
				add_st(l[0], [["stun", 1, {stun = 1}]], a)
			from = l[0]

## чем именно бьёт: доля урона, пробой, крюк. n — какая по счёту цель. По нему же считает подсказка урона (forecast.gd)
func power_of(a: F, A: Dictionary, n: int) -> Dictionary:
	var use = not A.is_empty()
	var R: Dictionary = A.R if use else PLAIN
	var o = {x = R.xs[mini(n, R.xs.size() - 1)] if R.has("xs") else maxf(0.2, R.get("x", 1.0) - R.fall * n) if R.has("fall") else R.get("x", 1.0), strike = int(R.m == "hit" or R.has("strike")), area = int(R.has("flat") or (use and not A.has("most") and (A.has("area") or A.aim == "around")))}
	for k in ["flat", "low", "half", "pierce", "breach", "hook", "shatter"]:
		if R.has(k):
			o[k] = R[k]
	if not use:
		for r in a.rules:
			if r.m == "hit":
				for k in ["pierce", "breach", "hook"]:
					if r.has(k):
						o[k] = r[k]
	if not use:
		for r in a.rules:
			if r.m == "hit" and r.has("x"):
				o.x = maxf(o.x, r.x)
	if R.has("spend"):
		o.add = a.spent
	o.x *= mul
	return o
func land(a: F, A: Dictionary, q: F, n: int, g: Dictionary) -> void:
	var use = not A.is_empty()
	var R: Dictionary = A.R if use else PLAIN
	if use and await special(a, A, q, g, n):
		return
	var deals: bool = R.m == "hit" or R.has("x") or R.has("flat") or R.has("xs")
	var ok = not deals
	if deals:
		var o := power_of(a, A, n)
		for i in (1 + maxi(0, int(A.cnt) - g.foes.size()) if use and A.has("cnt") and n == 0 else 1):
			var h = hit_on(a, q, o)
			if h >= 0:
				ok = true
				if o.strike:
					on_hit(a, q, n, h)
				if R.has("drain"):
					heal(a, h)
				if o.strike and has(a, "leech"):
					heal(a, h * has(a, "leech"))
			if q.dead:
				break
	if ok and (R.has("breach") or a.rules.any(func(r): return r.m == "hit" and r.has("breach"))):
		drop(q, "shield")
		drop(q, "block")
	if q.dead or not ok or a.dead and deals:
		return
	if use and R.m != "hit" and R.has("st"):
		add_st(q, R.st, a)
	if use and R.has("first") and q == g.q:
		add_st(q, R.first, a)
	if use and R.has("stun") and R.m == "act" and n == 0 and randf() < R.stun[0]:
		add_st(q, [["stun", 1, {stun = 1}]], a)
	if R.has("push") or (R.has("toss") and light(q)):
		var c: Vector2i = g.mid if g.has("mid") and A.has("area") else a.c
		for i in int(R.get("push", 1)):
			if q.dead or not shove(q, c, a, R.get("wall", 0.0) if i == 0 else 0.0):
				break
	if R.has("pull") and not q.dead:
		var to_ := pull_to(a, q, a.c)
		if to_.x >= 0 and dist(a.c, q.c) > 1 and not has(q, "solid"):
			if R.has("tow"):
				a.tow = q
			slide(q, to_, 440.0 if use and a.u.sp.get("fly", {}).get("t", "") == "rope" else 200.0, a)  # верёвка тянет, а не дёргает
	if use and R.has("club") and has(a, "crack"):
		add_st(q, [["crack", 2, {def = -has(a, "crack")}]], a)
		drop(q, "shield")

## куда аркан притянет q, если бросить его из клетки p: ближняя к пойманному, а вода и свой капкан важнее
func pull_to(a: F, q: F, p: Vector2i) -> Vector2i:
	var b := Vector2i(-1, -1)
	var bs := 99.0
	for d in WAYS:
		var c := p + d
		var z := dist(c, q.c) - (0.5 if pools.has(c) else 9.0 if trap_at(c) and ours(trap_at(c), a) else 0.0)
		if z < bs and (vacant(c) or c == a.c and inside(c) or open_pit(c) and not afloat(q)):
			bs = z
			b = c
	return b

## способности, которые делают с целью что-то особенное
func special(a: F, A: Dictionary, q: F, g: Dictionary, n: int) -> bool:
	var R: Dictionary = A.R
	if R.has("leave"):
		spend(int(R.cost))
		men.erase(q)
		q.gone = true
		q.dt = clk
		fx.append({kind = "leave", e = q, t = clk, ms = 900})
		return true
	if R.has("turn"):
		spend(int(R.cost))
		q.ally = a.ally
		q.third = a.third
		q.st = []
		add_st(q, [["puppet", 0, {}]])
		return true
	if R.has("tame"):
		q.ally = a.ally
		q.third = a.third
		q.st = []
		q.tamed = true
		q.done = true
		pop(q.c, "paw", D.GREEN)
		return true
	if R.has("grave"):
		var l = fallen.filter(func(x): return x != q and dist(x.c, a.c) <= A.r)
		l.push_front(q)
		for x in l.slice(0, int(R.grave)):
			fallen.erase(x)
			spawn("skelet", x.c, a.ally, int(R.get("life", 0)), a)
		return true
	if R.has("raise"):
		var l = fallen.filter(func(x): return x != q and not foe(x, a) and dist(x.c, a.c) <= R.near)
		l.push_front(q)
		for x in l.slice(0, int(R.raise)):
			revive(x, 0.3)
	if R.has("raise"):
		return true
	if R.has("heal"):
		if q.dead:
			a.used.miracle = 1
			revive(q, 0.3)
		else:
			heal(q, q.mx * R.heal)
			if R.has("clean"):
				q.st = q.st.filter(func(s): return not (s.v.has("pct") or s.v.has("flat") or s.v.has("burn") and a.u.tree == "elder"))
		return true
	if R.has("cleanse"):
		q.st = q.st.filter(func(s): return not (s.v.has("skip") or s.v.has("stun") or s.v.get("move", 0) < 0))
		pop(q.c, "cure", D.GREEN)
		return true
	if R.has("swap"):
		var c = q.c
		q.c = a.c
		a.c = c
		q.at = xy(q.c)
		a.at = xy(a.c)
		q.mt = -1
		a.mt = -1
		pop(q.c, "swap", D.GOLD)
		pop(a.c, "swap", D.GOLD)
		snare(q)
		snare(a)
		return true
	if R.has("strip") and not R.has("x"):
		strip(a, q, int(R.strip))
		return true
	if R.has("later"):
		q.qi = -99
		float_(q, "ходит последним", D.GOLD)
		return true
	if R.has("ace"):
		q.done = true
		a.again = true
		float_(q, "теряет ход", D.GOLD)
		return true
	if R.has("order"):
		var l = ring(q.c, int(R.order)).filter(func(c): return vacant(c))
		if l.is_empty():
			return true
		var c: Vector2i = l.pick_random()
		if human(a):
			say("Куда шагнёт враг?")
			pick_cells = l
			waiting = true
			var ch: Dictionary = await chosen
			waiting = false
			pick_cells = []
			if ch.t == "cell":
				c = ch.c
			else:
				l.sort_custom(func(x, y): return min_foe(x, q) < min_foe(y, q))
				c = l[0]
		slide(q, c)
		return true
	if R.has("mimic"):
		var L: Dictionary = last.get(not a.ally, {})
		if L.is_empty():
			return true
		for x in men.duplicate():
			if foe(x, a) and (x == q or (L.A.has("area") and dist(x.c, q.c) <= L.A.area) or (L.A.aim == "around" and dist(x.c, a.c) <= L.A.r)):
				if L.R.has("x"):
					hit_on(a, x, {x = L.R.x * R.mimic, area = 1})
				elif L.R.has("flat"):
					hit_on(a, x, {x = R.mimic, flat = L.R.flat, area = 1})
				if not x.dead and L.R.has("st"):
					add_st(x, L.R.st, a)
		return true
	if R.has("over"):
		var c = 2 * q.c - a.c
		var h = hit_on(a, q, {x = R.x, strike = 1})
		if h >= 0:
			on_hit(a, q, 0, h)
	if R.has("over"):
		var c = 2 * q.c - a.c
		if vacant(c):
			a.c = c
			a.at = xy(c)
			a.st = a.st.filter(func(s): return not s.v.has("stay"))
			snare(a)
	return R.has("over")

func strip(a: F, q: F, k: int) -> void:
	var l = q.st.filter(func(s): return s.i in GOOD and (k != 3 or s.i in ["shield", "block"]))
	q.st = q.st.filter(func(s): return not s in l)
	float_(q, "без усилений" if l.size() else "усилений нет", D.GOLD)
	if k == 2 and l.size():
		var s: Dictionary = l[0]
		s.fresh = true
		s.t = clk
		a.st.append(s)
func spend(n: int) -> void:
	gold = maxi(0, gold - n)
func min_foe(c: Vector2i, e: F) -> int:
	var m := 99
	for x in men:
		if foe(x, e):
			m = mini(m, dist(x.c, c))
	return m

func self_do(e: F, A: Dictionary) -> void:
	var R: Dictionary = A.R
	if R.has("self"):
		add_st(e, R.self, e)
	if R.has("howl"):
		for a in men:
			if not foe(a, e) and beast(a):
				add_st(a, R.howl, e)
	if R.has("eat"):
		for q in men.filter(func(q): return not foe(q, e) and q.id == "skelet" and q != e and dist(q.c, e.c) == 1).slice(0, int(R.eat[0]) - e.eaten):
			men.erase(q)
			pop(q.c, "skull", D.GREEN)
			e.eaten += 1
			var h = roundi(e.u.hp * R.eat[1])
			e.mx += h
			e.hp += h
			e.atk_up += R.eat[2]
			float_(e, "+%d ОЗ" % h, D.GREEN)
	if R.has("ill"):
		men = men.filter(func(q): return not (q.ill and q.by == e))
		for i in int(R.ill):
			spawn(e.id, e.c, e.ally, 0, e, true)
	if R.has("illAll"):
		for a in men.filter(func(a): return not foe(a, e) and not a.ill):
			spawn(a.id, a.c, a.ally, int(R.illAll), a, true)
	if R.has("shuffle"):
		var l = men.filter(func(q): return not foe(q, e) and dist(q.c, e.c) <= 3).slice(0, int(R.shuffle))
		var c = l.map(func(q): return q.c)
		for i in l.size():
			slide(l[i], c[(i + 1) % c.size()])
	if A.has("summon"):
		for s in A.summon:
			spawn(s[2], e.c + Vector2i(2 * int(s[0]) * e.f, int(s[1])), e.ally, 0, e)
	if R.has("leap"):
		var l = men.filter(func(x): return foe(x, e) and dist(x.c, e.c) <= A.r)
		for x in l:
			add_st(x, R.st, e)
	if R.has("leap"):
		e.leap = {r = int(R.leap), n = round_}

# ================================================================ чем и куда можно
func route(e: F, free_mv := -1) -> Dictionary:
	var mv = free_mv if free_mv >= 0 else e.mv
	var w = {e.c: {n = 0, busy = false, j = 0}}
	var q = [e.c]
	var i := 0
	var gh: bool = ghost(e)
	var jump: bool = has(e, "jump")
	var tr: bool = has(e, "trample")
	while i < q.size():
		var o: Vector2i = q[i]
		i += 1
		var W: Dictionary = w[o]
		if W.n >= mv or (W.n and zoned(e, o)):
			continue
		var door: Vector2i = Hero.gate(self, e, o)
		for d in WAYS + ([door - o] if door.x >= 0 else []):
			var c = o + d
			var step := 2 if pools.has(c) and not afloat(e) else 1  # топь вязкая
			if w.has(c) and w[c].n <= W.n + step or not inside(c) or iced(c) and not Hero.own_wall(self, e, c) or avoid.has(c) or step > 1 and W.n + 1 >= mv and W.n:
				continue
			var b = who(c)
			if b and hidden(b, e):  # не видит, что там кто-то стоит
				b = null
			if b and not gh and not (jump and W.j == 0) and foe(b, e):
				continue
			w[c] = {n = W.n + step, busy = b != null or iced(c), j = W.j + int(b != null), from = o}
			q.append(c)
	if Bosses.on(e):  # Вожак на цепи
		for c in w.keys():
			if c != e.c and Bosses.tied(self, e, c):
				w[c].busy = true
	return w
func path(w: Dictionary, c: Vector2i) -> Array:
	var l: Array = []
	while w.has(c) and w[c].has("from"):
		l.push_front(c)
		c = w[c].from
	return l
## почему e не может поменяться местами со своим q. Пусто — может. Шаги тратят оба: кто уже ходил, отдаст их в свой следующий ход.
## Меняться можно сколько угодно раз, пока хватает шагов
func trade_no(e: F, q: F, w: Dictionary) -> String:
	if q.ill or q.windup or q.leap or e.tow or stun(q) or snared(q) or sunk(q) or sunk(e) or chaining or moves(q) <= 0 or men.any(func(a): return a.tow == q):
		return "сейчас не меняется"
	if pools.has(e.c) and pit() != "bog" and not afloat(q) or pools.has(q.c) and pit() != "bog" and not afloat(e):
		return "там не устоять"
	var n: int = trade(e, q, w).get("n", 99)
	return "далеко" if n > e.mv else "ему не хватит хода" if n > moves(q) - q.owe else ""
## дорога до своего q и её цена в шагах: {n, p}
func trade(e: F, q: F, w: Dictionary) -> Dictionary:
	var b := {}
	for d in WAYS:
		var c: Vector2i = q.c + d
		if w.has(c) and (c == e.c or not w[c].busy and not zoned(e, c)):
			var n: int = w[c].n + (2 if pools.has(q.c) and not afloat(e) else 1)
			if b.is_empty() or n < b.n:
				b = {n = n, p = path(w, c)}
	return b
func partners(e: F, w: Dictionary) -> Array:
	return men.filter(func(q): return q != e and not foe(q, e) and trade_no(e, q, w) == "")
func swap_with(e: F, q: F) -> void:
	var T := trade(e, q, route(e))
	var home := e.c
	if T.p.size() and not await walk(e, T.p):
		return
	var to := q.c
	q.owe += T.n
	e.mv = maxi(0, e.mv - (2 if pools.has(to) and not afloat(e) else 1))
	var ms: float = 170.0 + 90.0 * T.n
	play(e, "walk", true)
	play(q, "walk", true)
	slide(q, home, ms)
	slide(e, to, ms)
	noise(body(q, 0), 0.5)
	await wait(ms)
	for a in [e, q]:
		if not a.dead:
			play(a, "idle")
	settle()
## рядом с врагом ближнего боя приходится остановиться
func zoned(e: F, c: Vector2i) -> bool:
	return not ghost(e) and not e.u.cav and not has(e, "jump") and not sum(e, "hide") and men.any(func(q): return foe(q, e) and not q.ill and not sunk(q) and q.u.range <= 2 and (dist(q.c, c) <= 1 or has(q, "zone") and dist(q.c, c) <= has(q, "zone") and ahead(q, c)))
func can_hit(e: F) -> bool:
	return e.act > 0 and not e.cd.has("shot")
## выход, до которого боец дойдёт и успеет уйти за этот ход: клетка или (-1, -1). Уйти можно, пока остался шаг или удар;
## рядом с врагом шаги кончаются, поэтому мимо него уходят только с несделанным ударом
func way_out(e: F, w: Dictionary) -> Vector2i:
	var b := Vector2i(-1, -1)
	var n := 99
	if e.ally and not e.flip and not e.ill and not e.windup and not chaining:
		for c in exits:
			if w.has(c) and w[c].n < n and (c == e.c and (e.mv > 0 or e.act > 0) or c != e.c and not w[c].busy and (e.act > 0 or w[c].n < e.mv and not zoned(e, c))):
				n = w[c].n
				b = c
	return b
## почему боец сейчас не уйдёт с поля. near — клетка, куда ему встать, чтобы уйти следующим ходом
func stay_why(e: F) -> Dictionary:
	if shut.size():
		return {s = "Враг сам догнал вас: с этого поля не уйти"}
	if e.flip or e.ill:
		return {s = "%s сейчас вас не слушает" % e.name}
	if e.windup:
		return {s = "%s готовит удар и не может уйти" % e.name}
	if chaining:
		return {s = "Это ход на удар: выберите врага рядом"}
	if exits.is_empty():
		return {s = "Отсюда не уйти"}
	if e.act <= 0 and e.mv <= 0:
		return {s = "Шаги кончились: уйдёт в свой следующий ход"}
	var free := exits.filter(func(c): return who(c) == null or who(c) == e or hidden(who(c), e))
	if free.is_empty():
		var q := who(exits[0])
		return {s = "Тропу занял враг" if exits.all(func(c): return foe(who(c), e)) else "На тропе стоит %s: пусть сначала уйдёт этот боец" % (q.name if q.ally else who(exits.filter(func(c): return who(c).ally)[0]).name)}
	if e.mv <= 0:
		return {s = "Шаги кончились: до тропы дойдёт следующим ходом"}
	free.sort_custom(func(a, b): return dist(a, e.c) < dist(b, e.c))
	var c := e.c
	for o in free:  # ближний выход мог закрыть враг: пробуем соседний
		var z := F.new()
		z.c = o
		c = toward(e, z, way)
		if c != e.c:
			break
	if c == e.c:
		return {s = "Дорогу к тропе закрыли"}
	return {s = "За этот ход не уйти. Ещё раз: %s подойдёт к тропе" % e.name, near = c}
## увести бойца с поля: он пропустит остаток боя и сохранит здоровье
func leave(e: F) -> void:
	e.tow = null
	e.left = true
	e.gone = true
	e.st = []
	men.erase(e)
	left_list.append(e)
	fx.append({kind = "off", e = e, t = clk, ms = 900})
	say("%s уходит с поля" % e.name)
	for i in 3:
		noise(body(e, 0), 0.5)
		await wait(200)
	settle()
## откуда ударить: {c, n} или пусто
func hit_from(e: F, q: F, w: Dictionary) -> Variant:
	if sum(q, "far") and e.u.kind == "arrow":  # помеченного достаёт отовсюду
		return e.c
	if dist(e.c, q.c) <= reach_r(e) and not screened(e.c, q.c, e) and not Hero.smoked(self, e.c, q.c) and peril.get(e.c, 0.0) < 0.1:
		return e.c
	var low = reach_r(e, Vector2i(-5, -5))
	var b: Variant = null
	var bs := 999.0
	for c in w:
		var r = low + int(low > 1 and high.has(c))
		if not w[c].busy and dist(c, q.c) <= r and not screened(c, q.c, e) and not Hero.smoked(self, c, q.c):
			var s: float = w[c].n * 1.0 + (0.0 if signi(q.c.x - c.x) == e.f else 0.2) - (dist(c, q.c) * 0.1 if r > 1 else 0.0) - (0.45 if cover.has(c) else 0.0) - (0.35 if high.has(c) else 0.0) + (0.5 if trap_at(c) and trap_at(c).ally == e.ally else 0.0) + peril.get(c, 0.0) * 9.0
			if s < bs:
				bs = s
				b = c
	return b
func lane(a: Vector2i, b: Vector2i) -> Variant:
	var n = dist(a, b)
	if n == 0 or not on_ray(a, b):
		return null
	var l: Array = []
	for i in range(1, n):
		var c = a + (b - a) / n * i
		if iced(c) or (who(c) and who(c) != cur):
			return null
		else:
			l.append(c)
	return l
## с какого расстояния начинается рывок: героям-наездникам и паладинам можно и вплотную, остальным нужен разбег
func near_(A: Dictionary) -> int:
	return 1 if A.R.get("pw", "") == "charge" and not A.R.has("run") else 2
func spot(e: F, A: Dictionary, q: Vector2i, w: Dictionary) -> Variant:
	var b: Variant = null
	var bs := 999.0
	for c in w:
		if w[c].busy:
			continue
		var own := Hay.by(self, c) if A.R.get("pw", "") == "hay" else Vector2i(-1, -1)  # свой стог броску не помеха
		if own.x < 0 and A.R.get("pw", "") == "hay":
			continue
		var ar = int(A.r) + (reach_r(e, c) - int(e.u.range) if A.aim == "shot" else 0)
		var d = dist(c, q)
		var s: float = w[c].n + (0.0 if signi(q.x - c.x) == e.f else 0.2) + peril.get(c, 0.0) * 9.0
		if A.has("dash"):
			if d >= near_(A) and d <= int(A.dash) + 1 and lane(c, q) != null:
				s -= d * 0.01
			else:
				continue
		elif d > ar or (d == 0 and A.aim != "around") or ((A.R.has("rays") or A.has("line") and A.R.has("trample")) and not on_ray(c, q)) or (A.aim in ["shot", "place"] and (screened(c, q, null, own) or Hero.smoked(self, c, q))):
			continue
		if s < bs:
			bs = s
			b = c
	return b

func blocked(e: F, A: Dictionary, q: F = null) -> String:
	var R: Dictionary = A.R
	if e.dead:
		return "Боец погиб"
	if (e.mv <= 0 or e.act <= 0) if R.has("useMove") else e.act <= 0:
		return "Этот боец уже сходил"
	if e.cd.has(A.n):
		return "Перезарядка: ещё %d" % e.cd[A.n]
	if R.has("once") and e.used.has(A.n):
		return "Раз за бой: уже применил"
	if sum(e, "mute"):
		return "Заколдован: не может колдовать"
	if R.has("pw") and Hero.blocked(self, e, A, q) != "":
		return Hero.blocked(self, e, A, q)
	if R.has("strike") and e.cd.has("shot"):
		return "Оружие перезаряжается"
	if R.has("cost") and gold < R.cost:
		return "Нужно %d золота" % R.cost
	if R.has("eat"):
		if e.eaten >= R.eat[0]:
			return "Больше не поглотит"
	if R.has("eat") and not men.any(func(x): return not foe(x, e) and x.id == "skelet" and x != e and dist(x.c, e.c) == 1):
		return "Рядом нет своего Скелета"
	if R.has("trap"):
		var T: Dictionary = R.trap
		if T.has("max") and e.used.get(A.n, 0) >= T.max:
			return "Больше ловушек нет"
		if T.has("field") and traps.filter(func(z): return z.by == e and z.got == null).size() >= T.field:
			return "На поле уже %d" % T.field
	if R.has("mimic") and not last.has(not e.ally):
		return "Враг ещё не применял умений"
	if R.has("shuffle") and men.filter(func(x): return not foe(x, e) and dist(x.c, e.c) <= 3).size() < 2:
		return "Рядом нужно двое своих"
	if q and q != e:
		for s in e.st:
			if s.v.has("only") and s.by and not s.by.dead and not A.has("ally") and foe(q, e) and q != s.by:
				return "Его дразнит " + s.by.name
		if R.has("merc"):
			if undead(q):
				return "Духов и нежить не подкупить"
		if R.has("merc") and (q.u.tier > R.merc or q.hp >= q.mx * 0.4 or q.man.get("hero", false) or q.tint != Color.WHITE):
			return "Нужен враг, у которого ОЗ ниже 40%"
		if R.has("weakTo") and q.hp >= q.mx * R.weakTo:
			return "Нужен враг, у которого ОЗ ниже 50%"
		if R.has("mage") and not caster(q):
			return "Действует только на магов"
		if R.has("each") and q.used.has(A.n):
			return "Этому уже помог"
		if R.has("tame"):
			if not beast(q) or q.hp >= q.mx * R.tame[1]:
				return "Нужен раненый зверь"
		if R.has("tame"):
			var s: String = "monster" if q.u.role == "monster" or q.id.contains("drakon") or q.id.contains("gidra") else "big" if D.bulk(q.u.sp) > 1.2 or q.u.role == "bigbeast" else "small"
			if ["small", "big", "monster"].find(s) > ["small", "big", "monster"].find(R.tame[0]):
				return "Такого зверя ему не приручить"
	return ""
## кого можно выбрать целью
func pool(e: F, A: Dictionary) -> Array:
	var R: Dictionary = A.R
	if R.has("grave"):
		return fallen.filter(func(q): return q.rise.is_empty())
	if R.has("raise"):
		return fallen.filter(func(q): return not foe(q, e))
	if R.get("pw", "") == "encore":  # свой, который в этом круге уже ходил. Героя не подгонишь
		return men.filter(func(q): return not foe(q, e) and q != e and q.done and not q.ill and not q.man.get("hero", false))
	var l = men.filter(func(q): return not hidden(q, e) and foe(q, e) != A.has("ally") and (q != e) and not (R.has("heal") and q.hp >= q.mx))
	if R.has("heal") and R.has("miracle") and not e.used.has("miracle"):
		l.append_array(fallen.filter(func(q): return not foe(q, e) and q.rise.is_empty()))
	return l
func on_self(A: Dictionary) -> bool:
	return A.aim == "self" or A.has("me") or (A.aim == "around" and A.has("ally")) or A.R.has("leap")
## вихрь оружием вокруг себя: боец жмёт на себя, а не на врага
func spins(A: Dictionary) -> bool:
	return A.has("aim") and A.aim == "around" and A.R.has("strike") and not A.R.has("rays") and not A.has("ally")
## кого вихрь достанет с этого места, ближние первыми
func spun(e: F, A: Dictionary) -> Array:
	return scope(e, A, e.c, null, e.c).foes if spins(A) else []
func acts(e: F) -> Array:
	return e.u.ab.filter(func(A): return A.R.m == "act" and (A.R.get("pw", "") != "hay" or Hay.near(self, e)))  # сено — только у стога

## кого и какие клетки заденет: {foes, gap, cells, q, mid}
func scope(e: F, A: Dictionary, p: Vector2i, q: F, t: Vector2i) -> Dictionary:
	var g = {foes = [q] if q else [], cells = [], gap = [], q = q, mid = t}
	if A.is_empty():
		return g
	var R: Dictionary = A.R
	var ok = func(x: F) -> bool: return x != e and (R.has("all") or foe(x, e) != A.has("ally")) and not (foe(x, e) and hidden(x, e))
	var V = xy(t) - xy(p)
	if on_self(A) and A.aim != "around":
		g.foes = []
		return g
	if A.aim == "around":
		var whirls: bool = e.u.sp.get("fly", {}).get("t", "") == "back"
		var l = men.filter(func(x): return ok.call(x) and dist(p, x.c) <= A.r and (not R.has("rays") or on_ray(p, x.c)) and (not whirls or dist(p, x.c) == A.r))
		l.sort_custom(func(a, b): return a == q and b != q or (b != q and dist(p, a.c) < dist(p, b.c)))
		if A.has("most"):
			l = l.slice(0, int(A.most))
		if A.has("me"):
			l.append(e)
		g.foes = l
		g.cells = ring(p, mini(5, int(A.r))).filter(func(c): return c != p and (not R.has("rays") or on_ray(p, c)) and (not whirls or dist(p, c) == A.r))
	if A.has("arc"):
		var opp = 2 * p - t
		g.cells = ring(p, 1).filter(func(c): return c != p and c != opp and (A.arc > 3 or dist(c, t) <= 1))
		g.foes = men.filter(func(x): return ok.call(x) and x.c in g.cells)
	if A.has("area"):
		g.cells = ring(t, int(A.area))
		for x in men:
			if x != q and ok.call(x) and dist(x.c, t) <= A.area:
				g.foes.append(x)
	if A.has("wall") or A.has("net"):
		var l = WAYS.map(func(w): return t + w).filter(func(c): return (xy(c) - xy(p)).length() > 10)
		var dd = V.length()
		l.sort_custom(func(a, b): return absf((xy(a) - xy(p)).length() - dd) < absf((xy(b) - xy(p)).length() - dd))
		var a: Vector2i = l[0]
		g.cells = [t, a, 2 * t - a].filter(func(c): return inside(c) and c != p)
		if A.has("wall"):
			g.cells = [a, 2 * a - t if dist(a, t) == 1 else a, a + (a - t).abs()].filter(func(c): return vacant(c))
			if g.cells.is_empty():
				g.cells = ring(t, 1).filter(func(c): return vacant(c)).slice(0, 3)
	if R.has("cone"):
		var an = V.angle()
		g.cells = ring(p, maxi(2, int(R.cone))).filter(func(c): return c != p and absf(angle_difference((xy(c) - xy(p)).angle(), an)) < 0.55)
		g.foes = men.filter(func(x): return ok.call(x) and x.c in g.cells)
	if A.has("line"):
		var L = V.length()
		var l: Array = []
		for x in men:
			if x == q or ok.call(x) and dist(p, x.c) <= maxi(reach_r(e, p), int(A.r)):
				var v = xy(x.c) - xy(p)
				var d = v.dot(V) / L
				if x == q or (d > 20 and absf(v.cross(V)) / L < 18):
					l.append([d, x])
		l.sort_custom(func(a, b): return a[0] < b[0])
		var i := 0
		for k in l.size():
			if l[k][1] == q:
				i = k
		if A.line < 9:
			var a0 = maxi(0, i - int(A.line) + 1)
			l = l.slice(a0, a0 + int(A.line))
		g.foes = l.map(func(z): return z[1])
		g.gap = l.map(func(z): return z[0])
		g.cells = ring(p, int(A.r)).filter(func(c): var v = xy(c) - xy(p); return v.dot(V) / L > 20 and absf(v.cross(V)) / L < 18)
	if A.has("fan"):
		g.foes = []
		g.gap = []
		for s in [0, -1, 1]:
			var n = Vector2.from_angle(V.angle() + s * PI / 3)
			for x in men:
				if ok.call(x) and dist(p, x.c) <= A.fan and not x in g.foes:
					var v = xy(x.c) - xy(p)
					if v.dot(n) > 20 and absf(v.cross(n)) < 20:
						g.foes.append(x)
						g.gap.append(v.dot(n))
		if q and not q in g.foes:
			g.foes.append(q)
			g.gap.append(V.length())
	if A.has("cnt"):
		var l = men.filter(func(x): return x != q and ok.call(x) and dist(p, x.c) <= A.r)
		l.sort_custom(func(a, b): return dist(t, a.c) < dist(t, b.c))
		g.foes.append_array(l.slice(0, int(A.cnt) - 1))
	return g

# ================================================================ движение
func face(e: F, x: int) -> void:
	if x == 0 or x == e.f:
		return
	if e.u.sp.an.has("turn") and not beast(e):
		play(e, "turn")
		await wait(ms_of(e, "turn"))
		e.f = x
		play(e, "idle")
	else:
		e.f = x
		e.hop = clk
		await wait(60)

func walk(e: F, l: Array, dash := false) -> bool:
	var dir := Vector2i.ZERO
	e.line = 0
	for c in l:
		var lurk := who(c)
		if lurk and hidden(lurk, e) and (not ghost(e) or c == l[-1]):
			expose(lurk)
			e.mv = 0
			play(e, "idle")
			settle()
			return false
		await face(e, signi(c.x - e.c.x) if c.y == e.c.y else signi(l[-1].x - e.c.x))
		if e.an != "walk":
			play(e, "walk", true)
		var d: Vector2i = c - e.c
		e.line = e.line + 1 if d == dir else 1
		dir = d
		var was: Vector2i = e.c
		var hopped := dist(was, c) > 1  # шагнул сквозь врата
		if hopped:
			Hero.prop(self, "puff", xy(was))
			Hero.prop(self, "puff", xy(c))
			noise("dark_magic*.7@1.4")
		e.from = xy(c if hopped else e.c)
		e.c = c
		e.at = xy(c)
		e.mt = clk
		e.mms = DASH if dash else 90.0 if unseen(e) else STEP
		if e.tow:
			drag(e, was)
		if not dash:
			e.mv = maxi(0, e.mv - (2 if pools.has(c) and not afloat(e) else 1))
		e.ran += 1
		noise(body(e, 0), 0.12 if unseen(e) else 0.55)
		await wait(e.mms)
		e.st = e.st.filter(func(s): return not s.v.has("stay"))
		for q in men:
			if foe(q, e) and has(q, "zone") and dist(q.c, e.c) == 2 and ahead(q, e.c) and not stun(q) and not e.uid in q.par:
				q.par.append(e.uid)
				reply(q, e, has(q, "brace"), "стена пик")
		var halted: bool = await Hero.passed(self, e)
		if not e.dead and Gods.halt(self, e):
			halted = true
		if e.dead:
			return false
		if halted:
			e.mv = 0
			play(e, "idle")
			settle()
			return false
		if who_two(e):
			continue
		if snare(e):
			e.mv = 0
			play(e, "idle")
			return false
	play(e, "idle")
	settle()
	return true
## враг на аркане идёт след в след: was — клетка, откуда ушёл хозяин
func drag(e: F, was: Vector2i) -> void:
	var q := e.tow
	if q.dead or q.gone or dist(q.c, was) > 1:
		e.tow = null
	elif dist(q.c, e.c) > 1:
		var to := was  # если по пути вода, лава или свой капкан, врага протащит через них
		for d in WAYS:
			var c: Vector2i = q.c + d
			if dist(c, e.c) == 1 and (open_pit(c) and not afloat(q) or trap_at(c) and ours(trap_at(c), e) and vacant(c)):
				to = c
				break
		slide(q, to, e.mms, e)
		if q.dead or snared(q) or pools.has(q.c):
			e.tow = null
func who_two(e: F) -> bool:
	return men.any(func(q): return q != e and q.c == e.c)

func pick_way(e: F, t: Vector2, ways: Array) -> String:
	var v = t - xy(e.c)
	var a = rad_to_deg(atan2(v.x * e.f, -v.y))
	var b := "side"
	var bo := 999.0
	for w in ways:
		var o = absf(fposmod(a - AIM[w] + 540, 360) - 180)
		if o < bo - 0.01:
			bo = o
			b = w
	return b

func pop(c: Vector2i, icon: String, col := Color.WHITE) -> void:
	if not fast:
		fx.append({kind = "pop", c = c, icon = icon, col = col, t = clk, ms = 650})

func spark(n: String, c: Vector2i, o := Vector2.ZERO, z := 2.0) -> void:
	if not fast:
		fx.append({kind = "one", n = n, c = c, o = o, z = z, t = clk, ms = 900})

## боец бьёт или применяет способность A (пустая — обычный удар) по q или по клетке t
func perform(e: F, A: Dictionary, q: F, t: Vector2i) -> void:
	# чем показывать
	var use = not A.is_empty()
	var S = A
	if not use:
		for a in e.u.ab:
			if a.R.m == "hit" and a.c != null and e.u.sp.casts.has(a.c):
				S = a
	var R: Dictionary = A.R if use else PLAIN
	var self_only: bool = use and on_self(A) and (A.aim != "around")
	pay(e, A, use and (self_only or q != null and not foe(q, e)))
	if use:
		stats.skills += 1
		last[e.ally] = {R = R, A = A, n = A.n}
	if use and R.has("pw"):
		var pick: Dictionary = e.h.get("pick", {})
		e.h.erase("pick")
		await Hero.go(self, e, A, q, t, pick)
		return
	if R.has("windup") and not e.used.has("_go"):  # замах: удар в начале следующего хода
		await face(e, signi(t.x - e.c.x))
		e.windup = {A = A, c = t}
		await wait(400)
		return
	if t != e.c:
		var sx = signi(t.x - e.c.x)
		await face(e, sx)
	var hitS: bool = not use and not S.is_empty() and (S.has("line") or S.has("most") or S.aim == "around")
	var g = scope(e, A if use else (S if hitS else {}), e.c, q, t)
	if look.is_empty() or look.e != e:
		look = {e = e, l = [e.c, t]}
	var sp: Dictionary = e.u.sp
	var V = xy(t) - xy(e.c)
	var hit_ms := 0.0
	var fly := false
	var key := ""
	var an := ""
	var C := {}
	var landf := 4
	var k := 1.0
	var fly_: Dictionary = sp.get("fly", {})
	var how: String = "lash" if not use and Hero.LASH.has(e.id) and (not e.id in Hero.LASH2 or not crit_all and (kick_all or randf() < 0.28)) else "zap" if not use and Storm.ZAPS.has(e.id) else "tear" if not use and Storm.TEARS.has(e.id) else fly_.get("t", "")
	var whirl: bool = use and how == "back" and A.aim == "around"  # бумеранг облетает круг
	var roped: bool = use and how == "rope" and R.has("pull")  # аркан тянет врага
	var rain: bool = use and how == "sling" and A.has("area") and R.has("x") and not A.has("burn")  # горсть камней падает на область
	var looped: bool = loops(e, A)
	var free_ := false  # на обратном пути никого не задел
	var pull := false
	var hawk: bool = use and how == "back" and A.has("area")  # кружит над местом
	var round_: String = sp.get("round", "") if use and A.aim == "around" and R.get("strike", 0) else ""  # топор проходит по кругу или молот бьёт о землю
	var toss: bool = use and (S.c == null or not sp.casts.has(S.c)) and (A.has("trap") or R.has("tame"))  # капкан или приманка летят из руки
	var magic: String = Magic.pick(e, A) if use and (S.c == null or not sp.casts.has(S.c)) else ""
	if not S.is_empty() and S.c != null and sp.casts.has(S.c):
		key = S.c
		C = sp.casts[key]
		var w = pick_way(e, xy(t), C.ways.filter(func(x): return AIM.has(x)) if not C.ways.has("none") else ["side"])
		an = "c%s_%s" % [key, w]
		if not sp.an.has(an):
			an = "c%s_side" % key
		if not sp.an.has(an):
			an = "skill"
		k = 1000.0 / fps_of(e, an)
		landf = int(C.land) if C.land else 4
		hit_ms = landf * k
	else:
		var ways = AIM.keys().filter(func(w): return sp.an.has("attack_" + w))
		an = "attack_" + pick_way(e, xy(t), ways)
		if use and (toss or not R.has("x") and R.m != "hit" or A.aim in ["around", "gaze", "place", "self"]) and not (whirl or roped or how == "back" and A.aim == "shot" and not hawk) or hawk or ways.is_empty():
			an = "idle" if sp.get("round", "") and round_ == "" else "c_side" if sp.an.has("c_side") else "skill"  # в skill вспышка нарисована сбоку, а цель может стоять где угодно
		k = 1000.0 / fps_of(e, an)
		hit_ms = ((sp.anims.get(an, [9, 0, 4, 0])[2] + 0.3) if not an in ["skill", "c_side", "idle"] else (sp.anims.skill[2] + 0.25) if round_ or magic in ["peal", "purify"] and sp.anims.skill[2] else 4.0) * k
	if use and sp.an.has(R.get("pose", "")) and key == "":  # у способности своё движение
		an = R.pose
		k = 1000.0 / fps_of(e, an)
		hit_ms = (sp.anims[an][2] + 0.3) * k
	stand = {}
	flying = false
	var hard: bool = q and foe(q, e) and (not use or R.get("strike", 0) or R.m == "hit") and not (use and (A.has("area") or A.aim == "around"))
	var pole_: bool = sp.has("stub") and not sp.has("start") and fly_.is_empty()
	if dist(e.c, t) > 1 and not pole_ and (not use or A.aim == "shot"):
		flying = true
	var saver: F = guard_for(e, q) if hard else null
	if saver:
		await step_in(saver, q, e)
	var crit_: Dictionary = Crit.all().get(Crit.key(e.id), {n = "", w = 0, k = []}) if Crit.can(self, e, A) and (q or looped) and foe_or(q, e) and (crit_all or randf() < Crit.CHANCE) else {}
	if how == "lash" and e.id in Hero.LASH2:
		crit_ = {}
	if crit_.size() and an.begins_with("attack") and sp.an.has("crit") and not crit_.has("way"):  # своя атака всем телом, строка crit в листе бойца
		an = Hero.crit_way(self, e, t)
		hit_ms = (sp.anims[an][2] + 0.3) * k
	elif (an.begins_with("attack") or C.size()) and not use and sp.an.has("kick") and (sp.has("start") or an.ends_with("_side") and dist(e.c, t) == 1) and (kick_all or second(e)):  # второй обычный удар
		an = "kick"
		key = ""
		C = {}
		k = 1000.0 / fps_of(e, an)
		hit_ms = (sp.anims.kick[2] + 0.3) * k
		how = "snake" if e.id == "gadyuka" else fly_.get("t", "")
	elif (an.begins_with("attack") or C.size()) and not use and not fast and not sp.an.has("kick") and (e.u.kind == "arrow" or e.id in ["pa_konnyy_luchnik", "pa_nalyotchik"]) and sp.has("start") and sp.an.has("arrow") and (kick_all or randf() < 0.2):  # второй выстрел: натянул до упора, стрела летит вдвое быстрее
		pull = true
	var poke: bool = not use and dist(e.c, t) == 1 and sp.an.has("stab") and an.begins_with("attack")  # копьё вплотную колет, а не летит
	if poke:
		an = "stab"
		k = 1000.0 / fps_of(e, an)
		hit_ms = (sp.anims.stab[2] + 0.3) * k
	play(e, an)
	if pull:
		var pf := maxi(1, int(C.go) - 1) if C.get("go") else 3
		await wait(pf * k)
		e.froze = pf
		noise("string*.5@.7")
		await wait(420)
		e.froze = -1
		e.t0 = due - pf * k - 1
	if poke:
		e.h.tilt = [clampf(atan2(V.y, absf(V.x)), -0.56, 0.56) * e.f, e.t0, hit_ms]
	var early := false
	if crit_.size() and (an.begins_with("crit") or an.begins_with("attack")) and not fast:  # замах длиннее: боец замирает и копит силу
		if q and not use and not looped and (pole_ or dist(e.c, t) == 1 and e.u.range <= 1):  # вблизи всё, что видно до удара (кто-то встаёт, что-то падает с неба), начинается вместе с замахом
			early = true
			Crit.go(self, e, saver if saver else q, clk + crit_.w + hit_ms)
		await wait(2 * k)
		e.froze = 2
		var s1: Array = sp.get("start", {}).get("up", [16, -46])
		if not crit_.has("calm"): fx.append({kind = "glint", c = e.c, z = 20.0, p = pos_of(e) + Vector2(s1[0] * 0.8 * e.f, clampf(s1[1], -58, -40)), t = clk, ms = float(crit_.w)})
		noise("sense*.5@1.3")
		await wait(crit_.w)
		e.froze = -1
		e.t0 = due - 2 * k - 1  # ровно с кадра 2: из-за округления мелькал кадр 1
	var T0 = e.t0
	if use and q and Haunt.enters(e, R):  # дух струйкой дыма уходит в цель
		hit_ms = Haunt.enter(self, e, q, T0)
	var big_ := func(T: float) -> void:  # росчерк, звери и птицы в миг удара
		var z: F = saver if saver else q if q else g.foes[0] if g.foes.size() else null
		if z and not fast:
			Crit.go(self, e, z, T)
	if how == "tear" and flying and crit_.is_empty():
		Storm.tear(self, e, saver.c if saver else t, T0 + hit_ms)
		noise("stone_hit*.7@.8+rolling*.5@.9")
	if saver:
		clash(saver, e, hit_ms)
	var end = T0 + ms_of(e, an)
	var pole: bool = sp.has("stub") and not sp.has("start") and fly_.is_empty()  # алебарда и копьё достают через клетку сами, лететь нечему
	var ranged: bool = not pole and not poke and not toss and not (use and R.has("trample")) and t != e.c and (dist(e.c, t) > 1 or e.u.range > 1) and (not use or A.aim in ["shot"] and not hawk or roped) and not (S.has("fromxy")) or whirl
	var caught: F = who(t) if how == "rope" and fly_.get("loop", 0) else null
	var w3: Array = weapon(e) if how != "snake" else ["", "rattle*.8+snake_lunge*.5", "snake_bite+venom_splash*.7@.9"]
	if use and R.has("over") and vacant(2 * t - e.c):  # сальто: летит над целью, пока крутится, и бьёт на середине пути
		e.from = pos_of(e)
		e.at = xy(2 * t - e.c)
		e.mt = T0 + hit_ms - 1.8 * k
		e.mms = 3.6 * k
	elif t != e.c and not ranged and (not use or A.aim in ["blow", "touch"] or R.has("strike") and A.aim != "gaze") :
		e.push = V.normalized() * (maxf(4, sp.anims.get("attack_side", [0, 0, 0, 9])[3]) + (V.length() - 62) * 0.62 * float(pole and V.length() > 90))
		e.pt = T0
		e.pms = hit_ms
		if crit_.has("push"):
			e.push *= crit_.push
	if magic in ["peal", "purify"] and sp.anims.skill[2] and not fast:  # три удара в колокол: кадры 2, 4 и 6
		fx.append({kind = "gong", c = e.c, o = (Vector2(20, -58) if e.id == "ce_zvonar" else Vector2(30, -46)) * Vector2(e.f, 1), t = T0 + 2 * k, k = 2 * k, ms = 4 * k + 750, wide = 90.0 if e.id == "ce_zvonar" else 170.0})
		for i in 3:
			_later((2 + 2 * i) * k, "gold_hit*%.1f@%s+gold_heavy*.4@.7" % [0.6 + 0.2 * i, "1.1" if e.id == "ce_zvonar" else ".6"])
	if use and not fast:
		for ev in (e.u.snd[2] if A.get("own", 0) else D.units[A.src].snd[2]):
			_later(ev[0] * k, ev[1])
	if hawk:  # с руки срывается ястреб, кружит над местом и падает на врагов
		hit_ms = 1650.0
		end = maxf(end, T0 + 2350)
		magic = ""
		if not fast:
			for i in (2 if int(A.area) > 1 else 1):
				fx.append({kind = "hover", row = 1 if e.id == "pa_yastrebnik" else 0, c = t, z = 60.0, p0 = pos_of(e) + Vector2(-16 * e.f, -44), p1 = xy(t) - Vector2(0, 26), r = 34.0 + 30.0 * int(A.area), turn = i * PI, t = T0 + 380, hit = hit_ms - 380, ms = hit_ms + 320, f = e.f})
			e.flew = Vector2(T0 + 380, T0 + hit_ms + 700)
			_later(380, "wings*.8@1.2+hawk*.7")
			_later(hit_ms - 260, "wings@1.4")
			for x in g.foes:
				fx.append({kind = "crit", n = "claws_bone" if x == g.foes[0] else "claws_gold", c = x.c, z = 6.0, p = xy(x.c) - Vector2(0, 26), rot = 0.0, f = e.f, t = T0 + hit_ms, ms = 370.0})
	var all_six: bool = use and R.has("rays")
	if all_six:
		hit_ms = 4 * k  # ножи срываются в начале кадра 4
	var was_ := shots.size()
	if (ranged or C.get("shot")) and not all_six:
		var go: float = (C.go * k) if C.get("shot") else (sp.anims.get(an, [12, 0, 4, 0])[2] + 1) * k
		if go <= 0:
			go = 4 * k
		if how == "rope":
			go -= k
		var ss: Array = D.sound.skillshot.get(S.src if not S.is_empty() else "", w3 if w3.size() == 3 else ["", w3[0], w3[1]])
		if not fast:
			noise(ss[0])
		await until(T0 + go)
		noise("bow_release@.72" if pull else ss[1])
		var way_ = an.get_slice("_", 1)
		var s0: Array = sp.get("start", {}).get(way_, sp.get("start", {}).get("side", [24, -28]))
		if an == "kick" and sp.has("kick0"):
			s0 = sp.kick0
		var p0 = pos_of(e) + Vector2(s0[0] * e.f, s0[1])
		var many: Array = [t]
		var wall: F = bulwark(e, q) if q and foe(q, e) and flying and hard and e.u.kind != "magic" else null
		if wall:
			many = [wall.c]
		if S.has("cnt") and use:
			many = range(int(S.cnt)).map(func(i): return g.foes[i].c if i < g.foes.size() else t)
		if S.has("fan") and use:
			many = [-1, 0, 1].map(func(s): return Vector2(V.angle() + s * PI / 3, 0))
		if S.has("line") and g.foes.size():
			many = [g.foes[-1].c]
		var step := 90.0
		if rain:
			step = 110.0
			many = g.foes.map(func(x): return x.c)
			if not many.has(t):
				many.push_front(t)
			for c in g.cells:
				if not many.has(c):
					many.append(c)
			many = many.slice(0, maxi(g.foes.size(), 3 if int(A.area) == 1 else 5))
		var lob: bool = sp.lob
		var v = 0.36 if not lob else 0.24
		var first := 0.0
		for i in many.size():
			var p1: Vector2 = xy(many[i]) + Vector2(0, -26 if not sp.roll else -8) if many[i] is Vector2i else xy(e.c) + Vector2.from_angle(many[i].x) * HW * int(S.fan)
			var ms = maxf(70, p0.distance_to(p1) / v)
			if lob:
				ms = maxf(600, ms)
			var h: float = maxf(62, p0.distance_to(p1) * 0.42) if lob else 0.0
			if how == "sling" and fly_.has("pole"):  # праща на шесте бросает навесом, град падает круто сверху
				h = p0.distance_to(p1) * 0.24
				ms *= 1.15
				if sp.get("round", "") == "boulder":
					h = maxf(150.0, h * 1.5)
					ms = maxf(780.0, ms)
					p1 += Vector2(0, 20)
				if rain:
					h = 70 + p0.distance_to(p1) * 0.3
					ms = maxf(520, ms * 1.4)
					p1 += Vector2(randf_range(-9, 9), randf_range(8, 18))
			if how == "rope":
				ms = 90.0 if not fly_.loop else maxf(150, ms)
			elif how in ["pillar", "thorns"]:
				ms = 170.0
			elif how == "angel":  # спустился, занёс меч и вонзил: удар на шестом кадре
				ms = 560.0
			elif how == "brand":  # знак чертится над целью, под ногами раскаляется круг, огонь бьёт снизу вверх
				ms = 590.0
			elif how == "shroom":
				h = 26 + p0.distance_to(p1) * 0.2
				ms = maxf(380, ms * 1.3)
			elif how == "back":
				ms *= 1.3
			var an2 = "arrow" if sp.an.has("arrow") else ""
			if C.get("shot") and sp.an.has("s" + key):
				an2 = "s" + key
			if whirl or looped:
				first = 0.0
				break
			if crit_.has("cast"):  # чудо критического удара вместо обычного: что появится, решает Crit.LIST
				first = crit_.cast
				continue
			if how == "snake":
				var a_ := pos_of(e) + Vector2(26 * e.f, 3)
				var b_ := xy(t) + Vector2(-14 * e.f, 2)
				ms = maxf(260, a_.distance_to(b_) / 0.17) + 140
				Hero.snake(self, e.f, a_, b_, ms)
				first = ms
				continue
			if how == "lash":
				ms = 560.0
				Hero.lash(self, e, many[i], ms)
				first = ms
				continue
			if how == "zap":  # молния бьёт сразу, у крита своя картинка
				if crit_.is_empty():
					Storm.zap(self, pos_of(e) + Vector2(30 * e.f, -44), p1, 300.0, {k = Storm.ZAPS[e.id]})
					if not fast:
						Hero.prop(self, "mag_zaphit", p1, {k = 0.9, d = 46.0})
				first = 40.0
				continue
			if how == "tear":  # ком уже поднят в начале замаха
				first = 430.0 if crit_.is_empty() else 560.0
				continue
			if how in ["pillar", "thorns", "angel", "brand"]:
				if not fast:
					fx.append({kind = how, c = many[i], t = clk, ms = {angel = 1090, brand = 1180}.get(how, 900), n = "brand_s" if e.id == "ce_inkvizitor" else how})
				first = ms
				continue
			shots.append({kind = how, col = fly_.get("c", []), loop = fly_.get("loop", 0), bow = (0.0 if use and A.n == "Боевой бумеранг" else 0.26) if how == "back" else 0.0, q = caught, back = ((840.0 if roped else 420.0) if fly_.get("loop", 0) else 150.0) if how == "rope" else 0.0, p0 = p0, p1 = p1, t = clk + i * step, ms = ms, h = h, id = e.id, an = an2, f = e.f, spin = lob or sp.roll or how in ["back", "spin", "sling", "shroom"] or S.has("toss") and S.toss is float and S.toss > 20, beam = C.get("beam"), elem = orb(e, S, an2, lob or sp.roll), icon = S.get("icon", ""), up = -26})
			if how == "sling" and not fast:
				fx.append({kind = "chips", c = many[i] if many[i] is Vector2i else t, p = p1, t = clk + i * step + ms, ms = 420})
			if how == "shroom" and not fast:
				fx.append({kind = "spores", c = many[i] if many[i] is Vector2i else t, p = p1, t = clk + i * step + ms, ms = 800})
			if i == 0:
				first = ms
		if pull:
			for i in range(mini(was_, shots.size()), shots.size()):
				shots[i].crit = {trail = "fff2b0", big = 1.15}
				shots[i].ms = maxf(50, shots[i].ms * 0.5)
				shots[i].h *= 0.4
			first = maxf(50, first * 0.5)
		if not use and has(e, "volley") and shots.size() > was_:  # Шторм клинков: веер из-за спины сходится во враге
			var z: Dictionary = shots.pop_back()
			var d_: Vector2 = (z.p1 - z.p0).normalized()
			var n_ := Vector2(-d_.y, d_.x)
			var v_ := int(has(e, "volley"))
			for i in v_:
				var o_: float = (i - (v_ - 1) / 2.0) * 9.5
				shots.append(z.merged({p0 = pos_of(e) + d_ * 8 - Vector2(0, 28) + n_ * o_, p1 = z.p1 - d_ * 14 + n_ * o_ * 0.35, t = z.t + absf(i - (v_ - 1) / 2.0) * 38}, true))
			first += 38
		if crit_.has("shot"):
			for i in range(mini(was_, shots.size()), shots.size()):
				if shots[i].t >= clk:
					shots[i].crit = crit_.shot
					shots[i].ms /= crit_.shot.get("fast", 1.0)
					shots[i].h *= 0.0 if crit_.shot.has("flat") else 1.0
			if shots.size() > was_:
				first /= crit_.shot.get("fast", 1.0)
		hit_ms = clk - T0 + first
		if how == "rope" and fly_.get("loop", 0):  # петля падает на цель, затягивается, и только потом тянет
			hit_ms += CATCH
			e.pause_at = int(sp.anims.get(an, [12, 0, 4, 0])[2]) + 1
			var over: float = hit_ms + (620 if roped else 200)
			e.pause = maxf(0, over - (e.pause_at + 1) * k)
			end = maxf(end + e.pause, T0 + over)
		if sp.get("lob", false) or sp.get("roll", false):  # новый камень в руке только тогда, когда прежний долетел: до того руки пусты
			var n_: int = sp.an[an].size() if sp.an.has(an) else 8
			var land_: float = hit_ms
			for z in shots.slice(was_):
				land_ = maxf(land_, z.t + z.ms - T0)
			if land_ > (n_ - 1) * k:
				if sp.an.has("bare"):  # опустил руки, дышит; камень упал — поднимает новый (man)
					e.h.bare = [(n_ - 1) * k, land_, k, T0]
					end = maxf(end, T0 + land_ + 2 * k)
				else:
					e.pause_at = n_ - 2  # в последнем кадре камень уже в руке
					e.pause = land_ - (n_ - 1) * k
					end = maxf(end + e.pause, T0 + land_ + k)
		if use and S.has("breath") and not fast:  # дыхание стелется по клеткам вслед за сгустком
			fx.append({kind = "breath", cells = g.cells if g.cells.size() else [t], p = e.c, t = clk, ms = first + 620, ice = S.breath == "ice"})
			var z: Dictionary = shots.pop_back() if shots.size() > was_ else {}  # вместо летящего сгустка струя из пасти
			if z.size():
				var far_ := maxf(z.p0.distance_to(z.p1), fx[-1].cells.map(func(x): return dist(x, e.c) * 62.0 - 20).max())
				fx.append({kind = "plume", p0 = z.p0, p1 = z.p0 + (z.p1 - z.p0).normalized() * far_, t = clk, ms = 820.0, ice = S.breath == "ice"})
		if g.gap.size():
			var d0 := 24.0
			var a0: float = g.gap[0]
			hit_ms = clk - T0 + maxf(40, (a0 - d0) / v)
			g.gap = g.gap.map(func(z): return maxf(0, (z - a0) / v))
		elif many.size() > 1:
			g.gap = range(g.foes.size()).map(func(i): return i * step)
		else:
			g.gap = []
		if how == "back" and not (use and A.n == "Боевой бумеранг"):
			var home = p0 + Vector2(-4 * e.f, -8)
			var fly2 := 0.0
			if whirl:
				var turns := 2 if R.has("push") else 1
				fly2 = 200 + 620.0 * turns
				shots.append({kind = "ring", bow = 0.0, p0 = p0, p1 = home, mid = xy(e.c) - Vector2(0, 24), turns = turns, t = clk, ms = fly2, h = 0.0, id = e.id, an = "arrow", f = e.f, spin = true, beam = null, elem = "", burn = R.has("st")})
				g.foes.sort_custom(func(a, b): return whirl_at(e, a.c) < whirl_at(e, b.c))
				g.gap = g.foes.map(func(x): return whirl_at(e, x.c) * 620.0)
				hit_ms = clk - T0 + 100 + (g.gap[0] if g.gap.size() else 0.0)
				var z0: float = g.gap[0] if g.gap.size() else 0.0
				g.gap = g.gap.map(func(z): return z - z0)
				if turns == 2:  # второй круг отбрасывает
					var n0: int = g.foes.size()
					g.own = []
					g.mul = []
					for i in n0 * 2:
						g.own.append(A if i >= n0 else {})
						g.mul.append(0.5 if i >= n0 else R.x * 0.5)
					g.gap.append_array(g.gap.map(func(z): return z + 620.0))
					g.foes.append_array(g.foes.duplicate())
				fly2 -= hit_ms - (clk - T0)
			elif looped:
				var leg := maxf(300, xy(e.c).distance_to(xy(t)) / 0.25)
				var H := loop_hits(e, e.c, t)
				shots.append({kind = "loop", a = xy(e.c) - Vector2(0, 26), b = xy(t) - Vector2(0, 26), p0 = p0, p1 = home, t = clk, ms = leg * 2, h = 0.0, id = e.id, an = "arrow", f = e.f, spin = true, beam = null, elem = ""})
				if crit_.size():
					shots[-1].crit = crit_.get("shot", {})
					if q or H.size():
						q = q if q else H[0].q
						big_.call(clk + leg * (1.0 if H.is_empty() or H.any(func(z): return z.k == 1.0) else H[0].k))
						crit_ = crit_.merged({done = 1})
				g.foes = H.map(func(z): return z.q)
				g.mul = H.map(func(z): return z.x)
				g.own = H.map(func(z): return A if use and z.k == 1.0 else {})
				g.gap = H.map(func(z): return z.k * leg)
				var z0: float = g.gap[0] if g.gap.size() else leg
				g.gap = g.gap.map(func(z): return z - z0)
				hit_ms = clk - T0 + z0
				fly2 = leg * 2 - z0
				free_ = not H.any(func(z): return z.k > 1.0)
				e.grip = 1.0
			else:
				var last_: Vector2 = shots[-1].p1
				var t1 = T0 + hit_ms
				if hawk:
					shots.append({kind = "ring", bow = 0.0, p0 = last_, p1 = last_, mid = xy(t) - Vector2(0, 34), near = 1, turns = 2, t = t1, ms = 760.0, h = 0.0, id = e.id, an = "arrow", f = e.f, spin = true, beam = null, elem = "", burn = false})
					t1 += 760
				fly2 = maxf(120, last_.distance_to(home) / 0.3)
				shots.append({kind = "back", bow = 0.26, p0 = last_, p1 = home, t = t1, ms = fly2, h = 0.0, id = e.id, an = "arrow", f = e.f, spin = true, beam = null, elem = ""})
				fly2 += t1 - T0 - hit_ms
			e.pause_at = int(fly_.get("wait", 6))
			e.pause = maxf(0, hit_ms + fly2 - (e.pause_at + 1) * k)
			end += e.pause
		elif how == "back":  # тяжёлый бумеранг не вернётся: рука пуста, потом достаёт новый
			e.pause_at = int(fly_.get("wait", 6))
			e.pause = maxf(0, hit_ms + 420 - (e.pause_at + 1) * k)
			end += e.pause
		if crit_.size() and not looped:
			hit_ms += crit_.get("late", 0) if not fast else 0
			end = maxf(end, T0 + hit_ms + 300)
			big_.call(T0 + hit_ms)
		await until(T0 + hit_ms)
		if not looped or g.foes.size():
			noise(ss[2])
		if sp.get("round", "") == "boulder":
			quake(t, 18, true)
	else:
		g.gap = [] if not use or not A.has("arc") else range(g.foes.size()).map(func(i): return i * 70.0)
		if round_ == "sweep":  # каждому достаётся в тот миг, когда топор над его клеткой
			g.foes.sort_custom(func(a, b): return sweep_at(e, a.c) < sweep_at(e, b.c))
			g.gap = g.foes.map(func(x): return sweep_at(e, x.c) * k)
			if not fast:
				for i in [0, 2, 4]:
					_later(hit_ms + i * k - 60, "miss_whoosh*.7@.8")
		elif round_ == "quake" and not fast:
			_later(2.2 * k, "stone_hit*.6@.9")
		if not use:
			await until(T0 + maxf(0, hit_ms - 90))
			noise(w3[-2])
		if S.has("breath") and not fast:
			fx.append({kind = "breath", cells = g.cells if g.cells.size() else [t], p = e.c, t = clk + hit_ms * 0.4, ms = hit_ms + 500, ice = S.breath == "ice"})
		if crit_.size() and not early:
			big_.call(T0 + hit_ms)
		if how == "song" and not fast:  # ноты летят от рта к врагам
			for x in (g.foes.filter(func(z): return foe(z, e)) if use else [q] if q else []):
				Holy.song(self, e, x, T0 + hit_ms, crit_.size() > 0)
		await until(T0 + hit_ms)
		if all_six:  # все шесть клинков срываются разом, каждый летит до конца своей линии
			g.foes.sort_custom(func(a, b): return dist(a.c, e.c) < dist(b.c, e.c))
			g.gap = g.foes.map(func(x): return dist(x.c, e.c) * HW / BLADE)
			noise("miss_whoosh@1.3+throwknife*.7")
			for d in WAYS:
				var far := 0
				while far < int(A.r) and not stones.has(e.c + d * (far + 1)):
					far += 1
				if far and not fast:
					var p1 := flat(e.c + d * far) - Vector2(0, 26)
					var p0 := flat(e.c) - Vector2(0, 26)
					for j in 2:  # за каждым клинком гонится второй
						shots.append({kind = "blade", p0 = p0.lerp(p1, 0.12), p1 = p1, t = clk + j * 90, ms = p0.distance_to(p1) / BLADE, h = 0.0, id = e.id, an = "arrow", f = e.f, spin = false, beam = null, elem = ""})
			end = maxf(end, clk + A.r * HW / BLADE + 200)
		if toss:
			var a0 = pos_of(e) + Vector2(22 * e.f, -36)
			var b0 = xy(t) - Vector2(0, 0 if A.has("trap") else 16)
			var ms = clampf(a0.distance_to(b0) / 0.24, 360, 640)
			if not fast:
				shots.append({kind = "toss", trap = A.get("trap", ""), p0 = a0, p1 = b0, h = 34 + a0.distance_to(b0) * 0.18, t = clk, ms = ms, f = e.f})
			noise("miss_whoosh@.9")
			await wait(ms)
			if A.has("trap"):
				noise("light_steel*.7@.8+wood_hit*.6")
				if not fast:
					fx.append({kind = "chips", c = t, p = b0, t = clk, ms = 380})
			end = maxf(end, clk + 250)
		if round_ == "quake":
			quake(e.c, 22)
			noise("stone_hit@.7+wood_hit@.6")
		if not use or R.has("strike") and round_ != "sweep":
			noise(w3[-1])
	# вспышка у цели
	if not fast:
		var has_boom: bool = key != "" or not S.is_empty() and S.c != null
		has_boom = has_boom and sp.an.has("b" + key)
		var spots: Array = [t] if S.has("area") or g.foes.is_empty() else g.foes.map(func(x): return x.c)
		if not S.has("each") and not S.has("line") and not S.has("cnt") and not S.has("fan") and has_boom:
			spots = [t]
		if use and self_only:
			spots = [e.c]
		if not use and key == "" and (e.id == "ub_alkhimik" or e.id == "ub_master_yadov"):  # колба бьётся и от обычного броска
			var bn: String = "b" if sp.an.has("b") else "bub_alkhimik"
			fx.append({kind = "boom", id = e.id, an = bn, c = t, t = clk, k = k, from = 7, f = e.f, ms = 3 * k + 200, fire = false})
		if use or key != "":
			for i in spots.size():
				if has_boom:
					fx.append({kind = "boom", id = e.id, an = "b" + key, c = spots[i], t = clk + (g.gap[i] if i < g.gap.size() else 0.0), k = k, from = landf, f = e.f, ms = (10 - landf) * k + 250, fire = S.src in BLASTS})
				elif magic:
					fx.append({kind = "magic", m = magic, c = spots[i], o = e.c, one = i == 0, t = clk + minf(i * 60, 240), ms = Magic.long(magic), f = who(spots[i]).f if who(spots[i]) else e.f})
					if not magic in ["peal", "purify", "shields", "seal", "shackle"]:
						fx.append({kind = "sign", c = spots[i], icon = A.icon, t = clk + 120, ms = 800})
				elif use and round_ == "" and not rain and not roped and not whirl and not toss and not Haunt.takes(e, R):
					pop(spots[i], A.icon, D.GOLD if A.has("ally") or self_only else Color("ffb07a"))
		if use and round_ == "" and not magic in ["peal", "purify"] and g.cells.size() and (A.has("area") or A.has("arc") or A.aim == "around" or R.has("cone")) and not has_boom:
			fx.append({kind = "cells", cells = g.cells, t = clk, ms = 420, col = Color("ff8a4a") if not A.has("ally") else Color("8fe08a")})
		if R.has("flat"):
			shake_t = clk
	# что происходит
	if use:
		if self_only or A.aim == "around" and (R.has("self") or R.has("leap")):
			self_do(e, A)
		if A.has("trap"):
			await wait(180)
			var l: Array = g.cells if A.has("net") else [t]
			if not A.has("net") and int(R.trap.get("per", 1)) > 1:
				l.append_array(ring(t, 1).filter(func(c): return c != e.c and vacant(c) and trap_at(c).is_empty() and dist(c, e.c) <= A.r).slice(0, int(R.trap.per) - 1))
			for c in l:
				lay(e, c, A)
		if A.has("gas"):
			for c in g.cells:
				gases.append({c = c, n = int(A.gas), ally = e.ally, by = e, st = R.st})
			Mind.poured(self, e, g.foes)
		if A.has("burn") and g.cells.size():
			for c in g.cells:
				if (not who(c) or foe(who(c), e)) and not Hero.watery(self, c):  # на воде огонь не горит
					fires.append({c = c, n = int(A.burn), t = clk, ally = e.ally})
			Mind.poured(self, e, g.foes)
		if A.has("wall"):
			for c in g.cells:
				walls.append({c = c, n = int(A.wall) + 1, id = e.id, t = clk, key = key})
		if R.has("rock") and has(e, "block"):  # на клетке встаёт гора, а кто там стоял, отлетает на случайную соседнюю
			bounce(who(t))
			if vacant(t):
				Hero.wall(self, t, "gora" if e.id == "syn_gor" else "zaval", 1)
		if R.has("dread2"):
			for x in men:
				if undead(x) and foe(x, e) and dist(x.c, e.c) <= R.dread2:
					add_st(x, [["stun", 1, {stun = 1}]], e)
	if not self_only and not A.has("trap"):
		var l: Array = g.foes
		if use and A.has("wall"):
			l = []
		var tb = clk
		for i in l.size():
			if i < g.gap.size():
				await until(tb + g.gap[i])
			if e.dead and i > 0:
				break
			if use and R.has("each"):
				l[i].used[A.n] = 1
			mul = (g.mul[i] if g.has("mul") else 1.0) * (Crit.X if crit_.size() else 1.0)
			if crit_.size() and i == 0:
				stats.crits = stats.get("crits", 0) + 1
			if looped and i:
				noise(weapon(e)[2] if weapon(e).size() == 3 else "wood_hit")
			if use and l[i] == e:
				add_st(e, R.get("st", []), e)
				if R.has("heal"):  # котёл на всех: пьёт и сам
					special(e, A, e, g, i)
			else:
				await land(e, (g.own[i] if g.has("own") else A) if use else ({} if S.is_empty() or not hitS else S), l[i], i, g)
			mul = 1.0
			if crit_.size() and not fast:  # крупная золотая цифра
				for z in floats:
					if z.e == l[i] and z.t0 == clk and z.s.begins_with("−"):
						z.big = 2
						z.col = D.GOLD
			if use and R.has("strip") and R.has("x") and not l[i].dead:
				strip(e, l[i], int(R.strip))
	if use and R.has("trample") and q and not e.dead:
		var n = g.foes.size()
		var c: Vector2i = (g.foes[-1].c if n else t) + (t - e.c) / maxi(1, dist(e.c, t))
		c = closest(c, 2)
		if c.x >= 0:
			slide(e, c)
	if use and not e.dead:
		Mind.rang(self, e, A)
	if use and R.has("more") and not e.dead:
		e.act = 1
	if use and R.has("tow") and e.tow and not e.dead:  # враг на верёвке: можно тащить за собой
		e.mv = moves(e)
		if e.tow.dead or snared(e.tow) or pools.has(e.tow.c):
			e.tow = null
		elif human(e):
			say("Враг на аркане: ведите его за собой")
	flying = false
	await until(maxf(end - 120, clk + (160 if not fast else 0)))
	if looped and free_ and has(e, "catch") and not e.dead:
		e.grip = 1.0 + has(e, "catch")
	if stand.size():
		step_back()
	if not e.dead:
		play(e, "idle")
	look = {}
	settle()

## какой по счёту топор проходит клетку c: сверху-сзади через правый бок к левому (кадры 2–7 раскрутки)
func sweep_at(e: F, c: Vector2i) -> int:
	return maxi(0, [Vector2i(-1, -1), Vector2i(1, -1), Vector2i(2, 0), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(-2, 0)].find(Vector2i((c.x - e.c.x) * e.f, c.y - e.c.y)))

## где на круге стоит клетка c: 0 — перед бойцом, дальше по ходу полёта
func whirl_at(e: F, c: Vector2i) -> float:
	var v = xy(c) - xy(e.c)
	return fposmod(atan2(v.y * 1.2, v.x * e.f) + PI * 0.5, TAU) / TAU

const LOUD := {rope0 = ["", "miss_whoosh@1.25", "wood_hit*.7@1.7+light_steel*.35@1.7"], rope1 = ["string*.4@.8", "miss_whoosh@.9", "wood_hit*.4@1.2+string*.6@.7"], sling = ["", "melee_swing*.6@1.2+miss_whoosh@1.1", "stone_hit@1.05"], back = ["", "miss_whoosh@.85", "wood_hit@1.15"],
	spin = ["", "miss_whoosh", "sword_clash*.8@1.1"], pillar = ["sense*.35@1.4", "light_arrow@.8", "light_hit@.85"], angel = ["sense*.5@1.2", "light_arrow@.7", "light_hit@.75+sword_clash*.5@1.2"], brand = ["paper*.6", "spell@.8", "fire_hit@.9"], shroom = ["", "miss_whoosh*.8@1.2", "leaves*.8@.8+wood_hit*.3@1.5"], thorns = ["sense*.3@.9", "leaves@.8", "wood_hit*.6+leaves*.6"], bell = ["", "melee_swing*.7@.9", "gold_hit@.6+gold_heavy*.4@.7"], song = ["", "sense*.6@1.3", "light_hit*.7@1.3"]}
func weapon(e: F) -> Array:
	var w: String = e.u.snd[0]
	if w.begins_with("own_"):  # свой звук бойца, sound/sounds.py
		return D.sound.shot[w] if D.sound.shot.has(w) else D.sound.weapon[w]
	var fl: Dictionary = e.u.sp.get("fly", {})
	if fl.size():
		if fl.t in ["bow", "xbow"]:
			return D.sound.shot[fl.t]
		return LOUD[fl.t + (str(int(fl.loop)) if fl.t == "rope" else "")]
	if D.sound.shot.has(w):
		return D.sound.shot[w]
	if D.sound.weapon.has(w):
		return D.sound.weapon[w]
	if e.u.range > 2:
		return D.sound.shot[{arrow = "bow", magic = "light", stab = "throwknife"}.get(e.u.kind, "throw")]
	return D.sound.weapon[{blade = "steel", stab = "pike", blunt = "club", magic = "staff"}.get(e.u.kind, "steel")]

## calm — способность не на врага: за неё опыт идёт только первые три раза за бой, иначе бойца можно растить, нажимая одну кнопку
func pay(e: F, A: Dictionary, calm := false) -> void:
	var plain = A.is_empty()
	var R: Dictionary = PLAIN if plain else A.R
	e.calm += int(calm)
	if not calm or e.calm <= 3:
		gain(e, 1)
	var skirm: bool = plain and has(e, "skirm") or false
	if R.has("useMove"):
		e.mv = 0
	else:
		e.fought = true
		e.amb = 0
		if e.st.any(func(s): return s.v.has("hide")):
			e.amb = 1
			e.out = 1
			e.st = e.st.filter(func(s): return not s.v.has("hide"))
		e.act = 0
		if not skirm:
			e.mv = 0
	if not plain:
		if R.has("cd"):
			e.cd[A.n] = int(R.cd) + 1
		if R.has("once"):
			e.used[A.n] = 1
		if R.has("trap") and R.trap.has("max"):
			e.used[A.n] = int(e.used.get(A.n, 0)) + 1
		if R.has("spend"):
			e.spent = roundi(gold * R.spend)
			gold -= e.spent
			float_(e, "−%d золота" % e.spent, D.GOLD)
	if (plain or R.has("strike")) and has(e, "reload"):
		e.cd.shot = 2

# ================================================================ ходы
func order() -> Array:
	var l = men.filter(func(e): return not e.done)
	l.sort_custom(func(a, b): return a.qi > b.qi or (a.qi == b.qi and (ini(a) > ini(b) or (ini(a) == ini(b) and a.uid < b.uid))))
	return l
## лента ходов без конца: [{e, key, i}], i = 0 — кто ходит, меньше нуля — уже ходили, больше — будут ходить. Павших в ней нет
func tape(back: int, ahead: int) -> Array:
	var alive = func(e: F) -> bool: return not e.dead and men.has(e)
	var l: Array = []
	var past = hist.filter(func(q): return alive.call(q[0]))
	var now: bool = hist.size() > 0 and alive.call(hist[-1][0])
	var n: int = past.size()
	for i in range(maxi(0, n - back - 1), n):
		l.append({e = past[i][0], key = "%d:%d" % [past[i][0].uid, past[i][1]], i = i - n + (1 if now else 0)})
	var nth := {}
	var next: Array = order().filter(func(e): return alive.call(e) and not (now and e == hist[-1][0]))
	var rest: Array = men.filter(func(e): return not e.dead)
	rest.sort_custom(func(a, b): return ini(a) > ini(b) or (ini(a) == ini(b) and a.uid < b.uid))
	var i := 1 if now else 0
	while i <= ahead and (next.size() or rest.size()):
		for e in next:
			nth[e] = nth.get(e, e.turns) + 1
			l.append({e = e, key = "%d:%d" % [e.uid, nth[e]], i = i})
			i += 1
		next = rest
	return l

func human(e: F) -> bool:
	return e.ally and not auto and not fast and not e.auto and not e.flip

func upkeep(e: F) -> bool:
	e.started = true
	e.act = 1
	e.ran = 0
	e.line = 0
	e.fought = false
	e.mv = maxi(0, moves(e) - e.owe)
	e.owe = 0
	if e.cd.has("shot"):
		float_(e, "перезаряжает", Color("cfd8dc"))
	for a in near(e, "chill", true):
		e.mv = maxi(0, e.mv - 1)
		var p: float = arr(a, "chill")[1]
		float_(e, "−1 ход", D.BLUE)
		if p:
			hurt(e, e.mx * p, a, "холод")
	if e.dead or Hero.begin(self, e):
		return true
	if bogged(e) and e.mv > 1:
		e.mv = maxi(1, e.mv - 2)
		float_(e, "вязнет: −2 хода", Color("b9c46a"))
	if sunk(e) and pit() == "lava":
		add_st(e, [["fire", 2, {burn = 1}]])
		hurt(e, maxf(8, e.mx * LAVA), null, "лава")
		if e.dead:
			return true
	if fires.any(func(f): return f.c == e.c):
		add_st(e, [["fire", 1, {burn = 1}]])
	for g in gases:
		if g.c == e.c and not ours(g, e):
			add_st(e, g.st, g.by)
	var rg = aura(e, "regen") + sum(e, "regen") + has(e, "mend")
	if rg and e.hp < e.mx:
		heal(e, e.mx * rg)
	var safe = near(e, "antidote", false).size() > 0
	var weak = men.any(func(a): return not foe(a, e) and arr(a, "antidote").size())
	for s in e.st.duplicate():
		if e.dead:
			break
		if s.v.has("bell"):
			e.st.erase(s)
			await Gods.toll(self, e, s)
			continue
		if s.v.has("doom"):
			e.st.erase(s)
			if s.by:
				hurt(e, attack(s.by) * s.v.doom, s.by, "метка")
				if e.dead and s.v.has("verdict") and not s.by.dead:
					s.by.done = false
					s.by.started = false
					s.by.qi = 50
					add_st(s.by, [["hide", 0, {hide = 1}]])
			continue
		if s.v.has("pct") or s.v.has("flat"):
			if safe:
				float_(e, "яд не берёт", D.GREEN)
			else:
				hurt(e, (s.v.flat if s.v.has("flat") else e.mx * s.v.pct) * (0.5 if weak else 1.0), s.by, "яд")
		if s.v.has("burn") and not e.dead and not has(e, "fireproof"):
			hurt(e, e.mx * BURN * (BLAZE if e.st.any(func(z): return z.v.has("pct") or z.v.has("flat")) else 1.0), s.by, "огонь")
	if e.dead:
		return true
	var skip := false
	for s in e.st:
		if s.v.has("skip") and randf() < s.v.skip:
			skip = true
	if stun(e) or skip:
		float_(e, "пропускает ход", D.GOLD)
		for s in e.st:
			if s.v.has("stun") and s.n < 2:
				s.v = {daze = 1}
				s.n = 1
				s.fresh = true
		e.mv = 0
		e.act = 0
		return true
	return false

func finish_turn(e: F) -> void:
	if e.done:
		return
	e.done = true
	e.tow = null
	e.started = false
	e.act = 0
	e.mv = 0
	e.qi = 0
	e.extra = false
	e.amb = 0
	if has(e, "again") and not e.fought and not e.dead:
		e.out = 0
		if not sum(e, "hide"):
			add_st(e, [["hide", 0, {hide = 1}]])
	e.fought = false
	if e.flip:
		e.ally = not e.ally
		e.flip = false
	for s in e.st.duplicate():
		if s.fresh:
			s.fresh = false
			continue
		if s.n:
			s.n -= 1
			if s.n <= 0:
				if s.v.has("own"):
					Haunt.leave(self, e)
				e.st.erase(s)
				if s.v.has("wild"):
					Hero.unhell(self, e)
				if s.v.has("mark") and s.by and not e.dead:
					hurt(e, attack(s.by) * s.v.mark, s.by, "метка")
	for k in e.cd.keys():
		e.cd[k] -= 2 if Hero.sea(self, e).get("fast", 0) else 1
		if e.cd[k] <= 0:
			e.cd.erase(k)
	if e.life:
		e.life -= 1
		if e.life <= 0 and not e.dead:
			men.erase(e)
			pop(e.c, "hide")

func new_round() -> void:
	round_ += 1
	Hero.new_round(self)
	if wolves and round_ >= 3:
		howl()
	for l in [fires, walls, gases]:
		for x in l.duplicate():
			x.n -= 1
			if x.n <= 0:
				l.erase(x)
				if is_same(l, fires):
					spark("smoke", x.c, Vector2(0, -6))
	traps = traps.filter(func(z): return z.got == null or not z.got.dead and z.got.c == z.c and z.got.st.size())
	for e in men:
		e.done = false
		e.par = []
		e.h.ev = 0
		e.h.ch = 0
	for t in fallen.duplicate():
		if t.rise:
			t.rise.n -= 1
			if t.rise.n <= 0:
				if not t.rise.need or men.any(func(q): return q.by == t and q.id == "skelet"):
					revive(t, t.rise.hp)
					t.done = false
				else:
					t.rise = {}
					float_(t, "не встал: нет его Скелета")

func settle() -> void:
	for e in men:
		if has(e, "sneak") and not e.out and not sum(e, "hide"):
			add_st(e, [["hide", 0, {hide = 1}]])
		if not cover.has(e.c):
			drop(e, "leaf")
		elif not sum(e, "hide") and e.u.range > 1 and not e.fought and (has(e, "ambush") or men.any(func(a): return not foe(a, e) and has(a, "ambushAll"))):
			add_st(e, [["leaf", 0, {hide = 1}]])

## камере: где боец, через что пройдёт и куда ударит. Говорится сразу, чтобы она проехала один раз
func sight(e: F, a: Dictionary) -> void:
	if fast or a.t in ["skip", "auto"]:
		return
	var l: Array = [e.c]
	if a.has("c") and a.c != e.c:
		l.append_array(path(route(e), a.c))
	if a.has("at"):
		l.append(a.at)
	elif a.get("q"):
		l.append(a.q.c)
	look = {e = e, l = l}
func turn(e: F) -> void:
	cur = e
	look = {}
	if guards(e) and not e.ward and wards(e).size():  # рядом никого не было, теперь есть
		pledge(e, wards(e)[0])
	e.turns += 1
	hist.append([e, e.turns])
	if e.ill:
		finish_turn(e)
		return
	var lost: bool = await upkeep(e)
	if e.dead:
		await wait(500)
		return
	if lost:
		await wait(600)
		finish_turn(e)
		return
	if sunk(e):
		await climb(e)
		if not e.dead:
			finish_turn(e)
		return
	avoid = {}
	chaining = false
	if Haunt.busy(self, e):  # дух держит чужое тело: своего хода у него сейчас нет
		await wait(700)
		finish_turn(e)
		return
	if e.leap:
		await leap_now(e)
		if not e.dead:
			finish_turn(e)
	if e.dead or e.done:
		return
	if e.windup:
		var w: Dictionary = e.windup
		e.windup = {}
		e.used["_go"] = 1
		await perform(e, w.A, who(w.c), w.c)
		e.used.erase("_go")
		finish_turn(e)
		return
	for a in near(e, "dread", true):
		var d = arr(a, "dread")
		if d.size() > 3 and e.u.tier <= d[2] and not brave(e) and randf() < d[3]:
			var w = route(e)
			var l = w.keys().filter(func(c): return not w[c].busy)
			l.sort_custom(func(x, y): return dist(x, a.c) > dist(y, a.c))
			if l.size():
				await walk(e, path(w, l[0]))
			finish_turn(e)
			return
	var own = e.st.any(func(s): return s.v.has("own"))
	var pup = e.st.any(func(s): return s.v.has("puppet") and s.n > 0)
	var tn: F = null
	for s in e.st:
		if s.v.has("taunt") and s.by and not s.by.dead:
			tn = s.by
	if (own or pup) and not sum(e, "wild"):
		e.flip = true
		e.ally = not e.ally
		say("%s бьёт своих" % e.name)
	if sum(e, "wild"):  # демон собой не владеет
		tn = Hero.rage(self, e)
		if tn and not foe(tn, e):
			e.flip = true
			e.ally = not e.ally
	if tn and foe(tn, e):
		if not sum(e, "wild"):
			pass
		await force(e, tn)
		if not e.dead:
			finish_turn(e)
	if tn and e.done or e.dead:
		return
	if Bosses.on(e):
		await Bosses.before(self, e)
		if e.dead or ended:
			check()
			return
	var guard := 0
	while not e.dead and not ended and guard < 6:
		guard += 1
		check()
		if ended:
			return
		if e.chain:
			e.chain = false
			chaining = true
			e.act = 1
			e.mv = mini(1, moves(e))
			if human(e) and prey_near(e).size():
				say("Выберите следующего врага")
		if chaining and (e.act <= 0 or prey_near(e).is_empty()):  # бить некого: второй раз просто так не ходит
			chaining = false
			e.act = 0
			e.mv = 0
		if e.act <= 0 and e.mv <= 0:
			if e.again:
				e.again = false
				e.act = 1
				e.mv = moves(e)
				float_(e, "ещё ход", D.GOLD)
			else:
				break
		var a: Dictionary
		if human(e) and (e.act > 0 or e.mv > 0):
			if e.act <= 0 and route(e).size() < 2:
				break
			waiting = true
			avoid = {}
			way = route(e)
			a = await chosen
			waiting = false
			arc = {}
			guard = 0
			if ended:
				return
			if a.t == "auto":
				continue
			if chaining and a.t == "move":
				say("Это ход на удар: выберите врага рядом")
				continue
		else:
			await wait(120)
			a = think(e)
			if chaining and a.t != "hit":
				break
		sight(e, a)
		match a.t:
			"skip":
				break
			"toss":
				var q: F = e.tow
				e.tow = null
				e.act = 0
				await face(e, signi(a.c.x - e.c.x))
				play(e, "attack_side")
				noise("miss_whoosh@.7")
				await wait(220)
				slide(q, a.c, 300.0, e)
				say("%s бросает врага %s" % [e.name, {water = "в воду", lava = "в лаву", bog = "в топь"}[pit()]])
				await wait(420)
				if not e.dead:
					play(e, "idle")
			"leave":
				if a.c == e.c or await walk(e, path(route(e), a.c)):
					await leave(e)
					check()
					return
			"move":
				var w = route(e)
				if w.has(a.c) and not w[a.c].busy:
					await walk(e, path(w, a.c))
					if a.has("ran"):  # отбежал: назад в этот ход не лезет
						e.mv = 0
					if human(e) and e.act > 0 and not can_do(e):
						break
			"swap":
				if trade_no(e, a.q, route(e)) == "":
					await swap_with(e, a.q)
					if human(e) and not e.dead and e.act > 0 and e.mv <= 0 and not can_do(e):
						break
			"hit":
				if a.c != e.c:
					if not await walk(e, path(route(e), a.c)):
						continue
			"use":
				if a.c != e.c:
					if not await walk(e, path(route(e), a.c)):
						continue
		if e.dead:
			return
		if a.t == "hit" and (a.has("at") or not a.q.dead) and can_hit(e):
			await perform(e, {}, a.q, a.get("at", a.q.c if a.q else e.c))
		if a.t == "use":
			var q: F = a.get("q")
			var t: Vector2i = a.get("at", q.c if q else e.c)
			if a.has("cell"):
				e.h.pick = a
			if a.A.has("dash") and q:
				var l: Variant = lane(e.c, q.c)
				if l != null and l.size():
					await walk(e, l, true)
			if not e.dead and blocked(e, a.A, q) == "":
				await perform(e, a.A, q, t)
			elif human(e):  # пока шёл, что-то изменилось: ход остаётся у игрока
				say(blocked(e, a.A, q))
			else:
				e.act = 0
		check()
	if not e.dead and not ended:
		if Bosses.on(e):
			await Bosses.after(self, e)
		finish_turn(e)

## может ли боец сделать что-то ещё, кроме пропуска
func can_do(e: F) -> bool:
	return e.mv > 0 or e.c in exits and way_out(e, route(e)).x >= 0 or targets(e).size() > 0  # встал на тропу последним шагом: ход ждёт, уйдёт ли он
func targets(e: F) -> Array:
	var w = route(e)
	var l: Array = []
	if can_hit(e):
		for q in men:
			if foe(q, e) and not hidden(q, e) and hit_from(e, q, w) != null:
				l.append(q)
	for A in acts(e):
		if blocked(e, A) == "":
			if on_self(A) or A.has("trap") or spun(e, A).size():
				l.append(e)
			elif spins(A):
				continue
			else:
				for q in pool(e, A):
					if blocked(e, A, q) == "" and spot(e, A, q.c, w) != null:
						l.append(q)
	return l

## кого добивший достанет с места или за один шаг
func prey_near(e: F) -> Array:
	var w := route(e, mini(1, e.mv))
	return men.filter(func(q): return foe(q, e) and not hidden(q, e) and hit_from(e, q, w) != null) if can_hit(e) else []

func leap_now(e: F) -> void:
	var L: Dictionary = e.leap
	e.leap = {}
	await wait(250)
	e.hop = clk
	e.used["_go"] = 1
	for q in men.duplicate():
		if foe(q, e) and dist(q.c, e.c) <= L.r and not q.dead:
			hit_on(e, q, {flat = 40, low = 15, area = 1})
	e.used.erase("_go")
	shake_t = clk
	noise("giant")
	await wait(350)

func force(e: F, q: F) -> void:
	var w = route(e)
	var c: Variant = hit_from(e, q, w)
	if c != null and can_hit(e):
		if c == e.c or await walk(e, path(w, c)):
			await perform(e, {}, q, q.c)
		elif not e.dead:
			await walk(e, path(w, toward(e, q, w)))
func toward(e: F, q: F, w: Dictionary) -> Vector2i:
	var l = w.keys().filter(func(c): return not w[c].busy or c == e.c)
	# сколько шагов до цели в обход камней и воды
	var far = {q.c: 0}
	var st = [q.c]
	var i := 0
	while i < st.size():
		var o: Vector2i = st[i]
		i += 1
		for d in WAYS:
			var c = o + d
			if not far.has(c) and inside(c) and not iced(c):
				far[c] = far[o] + 1
				st.append(c)
	var score = func(c: Vector2i) -> float: return far.get(c, 99) * 10.0 + w[c].n * 0.2 + flat(c).distance_to(flat(q.c)) * 0.01 - (4.0 if cover.has(c) else 0.0) + (6.0 if pools.has(c) else 0.0) + peril.get(c, 0.0) * 60.0
	l.sort_custom(func(a, b): return score.call(a) < score.call(b))
	return l[0] if l.size() else e.c

# ================================================================ ход без игрока
func worth(e: F, x: F, o: Dictionary) -> float:
	if x.ill:
		return 0.1
	var g := guard_for(e, x, o) if foe(x, e) else null
	if g:  # удар достанется защитнику
		return worth(e, g, o.merged({inn = share(g)})) * 0.8
	var r = calc(e, x, o)
	var d = (r[0] + r[1]) / 2.0
	var v = minf(d, x.hp) / x.mx + d / 200.0 + (0.7 if d >= x.hp else 0.0) + (0.12 if x.u.range > 1 else 0.0)
	return v if foe(x, e) else -1.4 * v

## клетка в пределах хода, откуда удар вокруг себя заденет больше всего врагов; count — сколько заденет из клетки
func crowd(e: F, w: Dictionary, count: Callable) -> Variant:
	var b: Variant = null
	var bs := 0.0
	for c in w:
		if w[c].busy:
			continue
		var n: int = count.call(c)
		var s: float = n - peril.get(c, 0.0) * 9.0 - 0.02 * dist(c, e.c)
		if n and s > bs:
			bs = s
			b = c
	return b

func think(e: F) -> Dictionary:
	Mind.look(self, e)
	var a := decide(e)
	peril = {}
	return a
func decide(e: F) -> Dictionary:
	var w = route(e)
	var best = {t = "skip", s = 0.0}
	if e.tow and e.act > 0 and toss_cells(e).size():
		return {t = "toss", c = toss_cells(e)[0]}
	var foes = men.filter(func(q): return foe(q, e) and not hidden(q, e))
	var only: F = null
	for s in e.st:
		if s.v.has("only") and s.by and not s.by.dead:
			only = s.by
	if e.act > 0:
		if can_hit(e):
			for q in foes:
				if only and q != only:
					continue
				var c: Variant = hit_from(e, q, w)
				if c == null:
					continue
				var z_ := Mind.drag(self, e, {}, q, w, c) if has(e, "shove") else {c = c, v = 0.0}
				c = z_.c
				var s = worth(e, q, {x = 1.0, strike = 1}) + 0.05 + randf() * 0.04 + z_.v
				if loops(e, {}):
					s = -1.0
					var l_ := w.keys().filter(func(z): return not w[z].busy and dist(z, q.c) <= e.u.range and not screened(z, q.c))
					l_.shuffle()
					for z in [c] + l_.slice(0, 5):
						var s_ := loop_worth(e, z, q.c) + 0.05 + randf() * 0.04
						if s_ > s:
							s = s_
							c = z
				if e.u.range > 1 and c == e.c and min_foe(e.c, e) == 1:
					s *= 0.9
				s += Mind.lure(self, e, {}, q, c, s)
				if s > best.s:
					best = {t = "hit", q = q, c = c, s = s}
		for A in acts(e):
			if blocked(e, A):
				continue
			var R: Dictionary = A.R
			if R.has("pw"):
				var z_ := Hero.plan(self, e, A, w)
				if z_.get("s", 0.0) > best.s:
					best = z_
				continue
			if A.has("trap"):
				if randf() < 0.75:
					var l = ring(e.c, int(A.r)).filter(func(c): return vacant(c) and trap_at(c).is_empty())
					l.sort_custom(func(a, b): return min_foe(a, e) < min_foe(b, e))
					if l.size() and best.s < 0.45:
						best = {t = "use", A = A, at = Mind.trap_cell(self, e, l), c = e.c, s = 0.45}
				continue
			if on_self(A):
				var s := 0.0
				var close = min_foe(e.c, e)
				if A.has("summon") or R.has("eat"):
					s = 0.6
				elif R.has("ill") or R.has("illAll"):
					s = 0.5 if close <= 4 else 0.2
				elif R.has("leap"):
					s = 0.35 * foes.filter(func(q): return dist(q.c, e.c) <= A.r).size()
				elif R.has("cleanse"):
					s = 0.3 * men.filter(func(q): return not foe(q, e) and q.st.any(func(z): return z.v.has("stun") or z.v.has("skip"))).size()
				elif R.has("shuffle"):
					s = 0.02
				elif R.has("heal"):
					for q in men:
						if not foe(q, e) and dist(q.c, e.c) <= A.r:
							s += minf(R.heal, 1.0 - float(q.hp) / q.mx) * 1.8
					s = s if s > 0.25 else 0.0
				elif A.aim == "around":
					s = 0.13 * men.filter(func(q): return not foe(q, e) and dist(q.c, e.c) <= A.r and not q.st.any(func(z): return z.i == (R.st[0][0] if R.has("st") else ""))).size() if close <= 5 else 0.0
				else:
					s = 0.3 if close <= 4 and not e.st.any(func(z): return z.i == "shield") else 0.02
				if s > best.s:
					best = {t = "use", A = A, c = e.c, s = s}
				continue
			var hub: Variant = null  # удар вокруг себя: откуда он заденет больше всего врагов
			var marks := pool(e, A)
			if A.aim == "around" and not A.has("ally") and not only:
				hub = crowd(e, w, func(z): return scope(e, A, z, null, z).foes.size())
				marks = scope(e, A, hub, null, hub).foes.slice(0, 1) if hub != null else []
			for q in marks:
				if only and q != only and not A.has("ally") or blocked(e, A, q):
					continue
				var c: Variant = hub if hub != null else spot(e, A, q.c, w)
				if c == null:
					continue
				var s := 0.0
				if R.has("grave") or R.has("raise") or q.dead:
					s = 0.8
				elif R.has("heal"):
					s = minf(R.heal, 1.0 - float(q.hp) / q.mx) * 2.2
				elif R.has("tame") or R.has("turn") or R.has("leave"):
					s = 1.2 + q.u.tier * 0.2
				elif R.has("swap"):
					s = 0.01
				elif A.has("ally"):
					s = Mind.aid(self, e, A, q)
				else:
					var g = scope(e, A, c, q, q.c)
					for x in g.foes:
						if R.has("flat"):
							s += worth(e, x, {flat = R.flat, x = 1.0, half = R.get("half", 0), area = 1})
						elif R.has("x"):
							var v_ := worth(e, x, {x = R.x, strike = R.get("strike", 0), area = 1})
							s += v_ * (1 + maxi(0, int(A.get("cnt", 1)) - g.foes.size()) if x == q and v_ < 0.7 else 1)  # лишние стрелы летят в ту же цель
						if foe(x, e) and R.has("st"):
							for z in R.st:
								if not x.st.any(func(y): return y.i == z[0]):
									s += 0.4 if z[2].has("stun") or z[2].has("puppet") or z[2].has("own") else 0.22
						if R.has("order") or R.has("later") or R.has("strip") and not R.has("x"):
							s += 0.12 if x.st.size() else 0.03
						if R.has("ace") or R.has("mimic"):
							s += 0.5
					if A.has("wall"):
						s = 0.3
					if R.has("x") and (R.has("push") or R.has("pull") or R.has("strip")):  # при равном уроне толчок лучше простого удара
						s += 0.1
					if R.has("drain"):
						s += 0.5 * (1.0 - float(e.hp) / e.mx)
					if (R.has("pull") or R.has("push")) and hub == null:
						var z := Mind.drag(self, e, A, q, w, c)
						c = z.c
						s += z.v
					s += Mind.lure(self, e, A, q, c, s)
				if s > best.s:
					best = {t = "use", A = A, q = q, c = c, s = s}
	if e.wise and e.mv > 0 and not chaining:
		var z := Mind.flee(self, e, w, best)
		if z.size():
			return z
	if best.s > 0.0:
		return best
	var post := Mind.post(self, e, w)  # защитник из связки не бросает своего стрелка
	if post.size():
		return post
	if e.mv > 0 and foes.size() and not e.fought:
		foes.sort_custom(func(a, b): return dist(a.c, e.c) < dist(b.c, e.c))
		var c = toward(e, foes[0], w)
		if c != e.c:
			return {t = "move", c = c}
	if e.mv > 0 and foes.is_empty() and not e.fought:  # никого не видно: ищет
		var z := F.new()
		z.c = closest(Vector2i(COLS + randi_range(-3, 3), randi_range(ROWS / 2, ROWS - 2) if not e.ally else randi_range(1, ROWS / 2)), 8)
		var c = toward(e, z, w)
		if z.c.x >= 0 and c != e.c:
			return {t = "move", c = c}
	if e.mv > 0 and e.fought and has(e, "skirm") and foes.size():
		var l = w.keys().filter(func(c): return not w[c].busy)
		l.sort_custom(func(a, b): return min_foe(a, e) > min_foe(b, e))
		if l[0] != e.c:
			return {t = "move", c = l[0]}
	return {t = "skip"}

# ================================================================ рисование поля (координаты поля, увеличение задаёт узел)
var all: Array = []  # все клетки поля
var _way: Variant = null  # для какого хода посчитаны go и red
var go: Array = []
var own: Array = []  # клетки своих, с кем можно поменяться местами
var red: Array = []
var sharp := {}  # клетки, где враг держит пики: рисуются оранжевым, и о них говорит строка внизу
const LITTLE := 0.86  # во сколько раз мельче рисуются бойцы в долине великанов
func _draw() -> void:
	if fast:
		return
	D.little = LITTLE if Field.KIND.get(ground_plan.get("kind", ""), {}).has("vale") else 1.0
	_paint()
	D.little = 1.0
func _paint() -> void:
	fx_load()
	var hexa = func(c: Vector2i, n: String, col: Color) -> void: D.spr(self, n, xy(c).x - 31, xy(c).y - 36 - roundf(rise(c)), 1.0, col)
	if all.is_empty():
		for y in ROWS:
			for x in COLS * 2:
				var c = Vector2i(x, y)
				if inside(c) and not stones.has(c) and (not pools.has(c) or pit() == "bog"):
					all.append(c)
	zone(all, Color(0, 0, 0, 0), Color(0.02, 0.04, 0.09, 0.26), Color(0.02, 0.04, 0.09, 0.26), 0.0)
	var pulse = 0.5 + 0.5 * sin(clk / 260.0)
	for f in fires:
		fx_at(self, "scorch", loop_at("scorch", hash(f.c)), xy(f.c) + Vector2(0, 3), Color(1, 1, 1, clampf((clk - f.t) / 200.0, 0, 1)))
	if waiting and cur:
		if arc.size():
			var k_ := fposmod(clk / 1500.0, 1.0) * 2
			var way_ := loop_cells(arc.c, arc.t)
			zone(ring(arc.c, arc.r).filter(func(c): return c != arc.c and not screened(arc.c, c) and not stones.has(c)), Color(0.3, 0.6, 1.0, 0.10), Color(0.72, 0.90, 1.0, 0.14), Color(0.66, 0.90, 1.0, 0.5), 0.2)
			zone(way_.map(func(z): return z[0]), Color(1.0, 0.62, 0.12, 0.26 + 0.08 * pulse), Color(1, 0.8, 0.4, 0.5), Color(1, 0.8, 0.35, 0.95), 0.3)
			zone(arc.l.map(func(h): return h.q.c), Color(1.0, 0.16, 0.12, 0.40 + 0.14 * pulse), Color(1, 0.5, 0.4, 0.7), Color(1, 0.5, 0.42, 1.0), 0.34)
			for i in 41:
				var z := loop_at_(xy(arc.c), xy(arc.t), i / 20.0).round()
				draw_rect(Rect2(z - Vector2(3, 3), Vector2(6, 6)), Color("120e1c"))
				draw_rect(Rect2(z - Vector2(2, 2), Vector2(4, 4)), Color("ffe9a8") if i <= 20 else Color("8fe0ff"))
			draw_set_transform(loop_at_(xy(arc.c), xy(arc.t), k_), clk * 0.02)
			D.frame(self, cur.id, "arrow", 0, Vector2.ZERO, 1.0)
			draw_set_transform(Vector2.ZERO)
			if arc.c != cur.c:
				hexa.call(arc.c, "hex_thick", Color(1, 0.85, 0.35, 0.9))
		elif pick_cells.size():
			zone(pick_cells, Color(1, 0.85, 0.3, 0.24 + 0.12 * pulse), Color(1, 0.9, 0.5, 0.45), Color(1, 0.92, 0.55, 0.95), 0.3)
		else:
			if not is_same(_way, way):  # считается один раз за ожидание, а не каждый кадр
				_way = way
				go = way.keys().filter(func(c): return not way[c].busy or c == cur.c)
				own = partners(cur, way).map(func(q): return q.c) if cur.ally and not auto else []
				red = men.filter(func(q): return foe(q, cur) and not hidden(q, cur) and hit_from(cur, q, way) != null).map(func(q): return q.c)
			if go.size() > 1 and not chaining:
				zone(go, Color(0.22, 0.58, 1.0, 0.20 + 0.04 * pulse), Color(0.72, 0.90, 1.0, 0.24), Color(0.66, 0.90, 1.0, 0.95), 0.28)
			if own.size() and not chaining:  # с этими своими можно поменяться местами
				zone(own, Color(0.35, 1.0, 0.75, 0.22 + 0.08 * pulse), Color(0.7, 1.0, 0.9, 0.4), Color(0.55, 1.0, 0.82, 0.95), 0.3)
			if can_hit(cur):
				zone(red, Color(1.0, 0.22, 0.18, 0.24 + 0.08 * pulse + (0.14 + 0.1 * pulse if chaining else 0.0)), Color(1, 0.55, 0.45, 0.6), Color(1, 0.5, 0.42, 0.95), 0.3)
			if cur.tow and cur.act > 0:  # куда забросить пойманного
				zone(toss_cells(cur), Color(1.0, 0.62, 0.12, 0.30 + 0.14 * pulse), Color(1, 0.8, 0.4, 0.6), Color(1, 0.78, 0.3, 1.0), 0.35)
			if cur.ally and not auto:
				sharp = {}  # пики: сюда лучше не соваться, а своего пикинёра видно, что он держит
				for q in men:
					if foe(q, cur) and not unseen(q):
						for c in pikes(q, cur):
							sharp[c] = 1
				for z in [[pikes(cur, null), Color(1.0, 0.8, 0.35)], [sharp.keys(), Color(1.0, 0.45, 0.15)]]:
					zone(z[0], Color(z[1], 0.10 + 0.05 * pulse), Color(z[1], 0.25), Color(z[1], 0.7), 0.2)
					for c in z[0]:
						if who(c) == null:
							D.ab_icon(self, "spikes", flat(c).x, flat(c).y, 1.5, Color(1, 1, 1, 0.9))
			if cur.ally and not auto:  # чем полезна клетка: щит — укрытие, стрелка — высота
				for c in cover.keys() + high.keys():
					if who(c) == null:
						D.ico(self, "def" if cover.has(c) else "up", flat(c).x, xy(c).y - (4 if cover.has(c) else 2), 0.7, Color(1, 1, 1, 0.95 if way.has(c) else 0.45))
	Hero.halos(self)
	for e in men:
		if e.windup:
			var g = scope(e, e.windup.A, e.c, who(e.windup.c), e.windup.c)
			for c in g.cells:
				hexa.call(c, "hex_fill", Color(1, 0.2, 0.15, 0.2 + 0.18 * pulse))
	Bosses.under(self)
	doors(pulse)
	if cur and not cur.dead and not ended and not cur.gone and not unseen(cur):
		D.spr(self, "hex_thick", pos_of(cur).x - 31, pos_of(cur).y - 36, 1.0, Color(1, 0.85, 0.35, 0.65 + 0.35 * pulse) if cur.ally else Color(1, 0.4, 0.3, 0.8))
	if asking:  # выбор: кого прикроет защитник
		D.spr(self, "hex_thick", pos_of(asking).x - 31, pos_of(asking).y - 36, 1.0, Color(1, 0.85, 0.35, 0.65 + 0.35 * pulse))
		zone(wards(asking).map(func(x): return x.c), Color(0.3, 0.9, 1.0, 0.25 + 0.2 * pulse), Color(0.7, 1, 1, 0.6), Color(0.6, 1.0, 1.0, 1.0), 0.35)
	for g in fx:
		if g.kind == "cells" and clk >= g.t:
			for c in g.cells:
				hexa.call(c, "hex_fill", Color(g.col, 0.45 * (1 - (clk - g.t) / g.ms)))
	if rew:
		rew.under()
	# всё, что стоит на поле, по рядам
	var L: Array = []
	for c in stones:
		L.append([xy(c).y, "stone", c])
	for c in cover:
		L.append([flat(c).y + 13, "wood", c])
	for w in walls:
		L.append([xy(w.c).y, "wall", w])
	for z in traps:
		if seen_trap(z):
			L.append([xy(z.c).y - 1 if z.got == null else xy(z.c).y + 1, "trap", z])
	Hero.zones(self, L)
	for e in fallen:
		L.append([xy(e.c).y - 20, "dead", e])
	for e in men:
		L.append([pos_of(e).y, "man", e])
	for f in fires:  # огонь на клетке горит позади того, кто на ней стоит
		L.append([xy(f.c).y - 12, "fire", f])
	for g in gases:  # половина облака позади бойца, половина у ног
		L.append([xy(g.c).y - 6, "gas", g])
		L.append([xy(g.c).y + 7, "gas2", g])
	for g in fx:
		if g.kind == "plume":
			L.append([maxf(g.p0.y, g.p1.y) + 40, "plume", g])
		elif g.kind == "breath":
			for c in g.cells:
				L.append([xy(c).y - 3, "breath", [g, c]])
		elif g.kind in ["god", "boom", "pop", "leave", "off", "one", "dunk", "chips", "pillar", "thorns", "angel", "brand", "spores", "gong", "magic", "sign", "clods", "crit", "beast", "bird", "drakelet", "fall", "saw", "snip", "aim", "ghost", "glint", "hover", "holy", "shout", "haunt", "rec", "prop", "fly", "eagle", "sea", "snake", "storm", "grav", "hay", "boss"]:
			L.append([xy(g.c).y + g.get("z", 2.0) if g.has("c") else 9999.0, "fx", g])
			if g.get("fire", false) or g.kind == "pop" and blob(g.icon):  # взрыв позади бойца, лицо видно
				L.append([xy(g.c).y - 1, "blast", g])
	L.sort_custom(func(a, b): return a[0] < b[0])
	for q in L:
		match q[1]:
			"stone":
				var p = flat(q[2])
				var n: String = stones[q[2]]
				var see := 1.0  # высокое не закрывает того, кто стоит позади
				if D.things[n][3] > 62:
					for o in [Vector2i(1, -1), Vector2i(-1, -1)]:
						if who(q[2] + o):
							see = 0.62
				if n != "hay" or not Hay.stack(self, q[2], p + Vector2(0, 15), see):
					D.field_at(self, n, p.x, p.y + 15, 1.0, Color(1, 1, 1, see))
			"wood":
				var p = flat(q[2])
				D.field_at(self, cover[q[2]], p.x, p.y + 27)
			"wall":
				var p = xy(q[2].c)
				if q[2].has("look"):
					Hero.block(self, q[2])
				elif q[2].id != "" and D.units[q[2].id].sp.an.has("b" + q[2].key):
					ice(p)
				else:
					if q[2].id != "":
						ice(p)
					else:
						D.land_at(self, "rock4", p.x, p.y + 6, 2.6)
			"trap":
				trap_pic(q[2])
			"zone":
				Hero.paint(self, q[2])
			"dead":
				corpse(q[2])
			"man":
				man(q[2])
			"fx":
				effect(q[2])
			"fire":
				hearth(q[2])
			"blast":
				var g: Dictionary = q[2]
				var n = blob(g.get("icon", "fire"))
				if clk >= g.t:
					fx_at(self, n, int((clk - g.t) * fxd[n].fps / 1000.0), xy(g.c) - Vector2(0, 22), Color.WHITE, false)
			"gas", "gas2":
				var c: Vector2i = q[2].c
				fx_at(self, q[1], loop_at(q[1], hash(c)), xy(c) + Vector2(0, -7 if q[1] == "gas" else 12), Color(1, 1, 1, 0.95 if q[1] == "gas" else 0.72))
				if q[1] == "gas2":
					bubbles(xy(c), hash(c), 3, 23, 26)
			"plume":
				plume(q[2].p0 - Vector2(0, 17), q[2].p1, clk - q[2].t, q[2].ice)
			"breath":
				blow(q[2][0], q[2][1])
	for e in men:
		if e.tow and not shots.any(func(s): return s.get("kind", "") == "rope"):
			leash(e, e.tow)
	Haunt.strings(self)
	for s in shots:
		missile(s)
	for e in men:
		under(e)
	shots = shots.filter(func(s): return clk < s.t + s.ms + s.get("back", 0.0))
	Bosses.over(self)
	if rew:
		rew.over()
	fx = fx.filter(func(g): return clk < g.t + g.ms)
	floats = floats.filter(func(f): return clk < f.t + 1100)

const VERT: Array[Vector2] = [Vector2(0, -36), Vector2(31, -18), Vector2(31, 18), Vector2(0, 36), Vector2(-31, 18), Vector2(-31, -18)]
const SIDE: Array[Vector2i] = [Vector2i(1, -1), Vector2i(2, 0), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(-2, 0), Vector2i(-1, -1)]
var shapes := {}
static var HEXA := PackedVector2Array([Vector2(0, -36), Vector2(31, -18), Vector2(31, 18), Vector2(0, 36), Vector2(-31, 18), Vector2(-31, -18)])
## область из клеток: общие стороны рисуются один раз и тонко, край области ярко
func zone(cells: Array, fill: Color, inner: Color, edge: Color, halo: float) -> void:
	if cells.is_empty():
		return
	var key := cells.hash()
	if not shapes.has(key):
		if shapes.size() > 60:
			shapes.clear()
		var set := {}
		for c in cells:
			set[c] = 1
		var a_ = PackedVector2Array()
		var b_ = PackedVector2Array()
		for c in cells:
			var p = flat(c)
			for i in 6:
				var there: bool = set.has(c + SIDE[i])
				if there and i > 2:
					continue
				(a_ if there else b_).append_array([p + VERT[i], p + VERT[(i + 1) % 6]])
		var pt := PackedVector2Array()  # все клетки одной сеткой треугольников
		var ix := PackedInt32Array()
		for c in cells:
			for i in range(1, 5):
				ix.append_array([pt.size(), pt.size() + i, pt.size() + i + 1])
			for v in HEXA:
				pt.append(flat(c) + v)
		shapes[key] = [a_, b_, pt, ix]
	var a: PackedVector2Array = shapes[key][0]
	var b: PackedVector2Array = shapes[key][1]
	if fill.a > 0:
		RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), shapes[key][3], shapes[key][2], PackedColorArray([fill]))
	if a.size():
		draw_multiline(a, inner, 1.5)
	if b.size():
		if halo > 0:
			draw_multiline(b, Color(edge, edge.a * halo), 7.0)
			draw_multiline(b, Color(0.03, 0.05, 0.12, 0.55), 4.5)
		draw_multiline(b, edge, 2.5 if halo > 0 else 1.5)

## тропа, по которой уходят: следы сапог и два огонька по сторонам. Светятся, когда боец успевает уйти
static var t_steps: Texture2D
func door_at(c: Vector2i) -> Vector2:
	return flat(c) + Vector2(0, 47)
func doors(pulse: float) -> void:
	if exits.is_empty() and shut.is_empty():
		return
	if t_steps == null:
		t_steps = load("res://art/steps.png")
	var can := Vector2i(-1, -1)
	if waiting and cur and pick_cells.is_empty():
		can = way_out(cur, way)
	for c in shut:  # тропа перекрыта: следы погасли, поперёк красный крест
		var p := door_at(c)
		draw_texture(t_steps, (p - t_steps.get_size() / 2).round(), Color(0.62, 0.36, 0.34, 0.5))
		for k in [-1, 1]:
			for i in range(-4, 5):
				draw_rect(Rect2((p + Vector2(i * 3 - 2, i * k * 2 - 2)).round(), Vector2(5, 4)), Color(0.05, 0.03, 0.06, 0.9))
		for k in [-1, 1]:
			for i in range(-4, 5):
				draw_rect(Rect2((p + Vector2(i * 3 - 1, i * k * 2 - 1)).round(), Vector2(3, 2)), Color("e0503c"))
	for c in exits:
		var p := door_at(c)
		var on: bool = can.x >= 0
		if on:
			draw_set_transform(p + Vector2(0, -2), 0, Vector2(1, 0.55))
			draw_circle(Vector2.ZERO, 30, Color(1.0, 0.72, 0.28, 0.16 + 0.10 * pulse))
			draw_circle(Vector2.ZERO, 20, Color(1.0, 0.80, 0.40, 0.14 + 0.10 * pulse))
			draw_set_transform(Vector2.ZERO)
		draw_texture(t_steps, (p - t_steps.get_size() / 2).round() + Vector2(0, roundf(2 * pulse) if on else 0.0), Color(1.0, 0.90, 0.62, 0.95) if on else Color(0.62, 0.60, 0.66, 0.55))

func man(e: F) -> void:
	e.vis = move_toward(e.vis, 0.0 if unseen(e) else 1.0, 0.09)
	if e.vis <= 0:
		return
	var p = (pos_of(e) - Vector2(0, rise(e.c) - (Grav.low(self, e.c, pos_of(e)) if sags.size() else 0.0))).round()
	var k: float = e.u.sp.scale
	if e == parting and Parting.draw(self, e, p, k, Color.WHITE):
		return
	var a := 1.0
	var i := 0
	var an = e.an
	var A: Array = e.u.sp.anims.get(anim_key(an), [9, 0, 0, 0])
	var n: int = e.u.sp.an[an].size() if e.u.sp.an.has(an) else 1
	var deep := 0.0  # стоит в воде по пояс, в топи по колено
	if pools.has(e.c) and not afloat(e) and clk - e.mt > e.mms * 0.8:
		deep = (9.0 if pit() == "bog" else 19.0) * k
	elif zones.size() and not afloat(e) and Hero.flooded(self, e.c, 520):  # разлив по щиколотку
		deep = 8.0 * k
	if deep:
		ripple(p, k, 1)
		D.cut = p.y + 3
		p.y += deep
	else:
		draw_set_transform(p, 0, Vector2(1, 0.42))
		draw_circle(Vector2(0, 0), 19 * k * small(e), Color(0.03, 0.05, 0.08, 0.38 * e.vis))
		draw_set_transform(Vector2.ZERO)
	p.y -= roundf(Hero.high(self, e) + Bosses.soar(self, e))
	if e.h.has("away") and clk > e.h.away.x and clk < e.h.away.y:  # его рисует сама способность
		return
	var t = clk - e.t0
	if e.froze >= 0:
		t = (e.froze + 0.5) * 1000.0 / A[0]
		p.x += 1 if int(clk / 45.0) % 2 else -1
	if e.pause > 0:
		var z = e.pause_at * 1000.0 / A[0]
		if t > z:
			t = maxf(z + 1, t - e.pause)
	i = int(t * A[0] / 1000.0)
	if e.h.has("bare") and (e.h.bare[3] != e.t0 or t > e.h.bare[1] + 2 * e.h.bare[2]):
		e.h.erase("bare")
	if e.hold and an == "walk":
		i = i % n
	elif e.h.has("bare") and t >= e.h.bare[0]:
		if t < e.h.bare[1]:
			an = "bare"
			i = int((t - e.h.bare[0]) * e.u.sp.anims.bare[0] / 1000.0) % int(e.u.sp.an.bare.size())
		else:  # первые кадры броска задом наперёд: наклонился за камнем и выпрямился с ним
			i = 1 if t < e.h.bare[1] + e.h.bare[2] else 0
	elif an == "rush" and e.h.has("rush"):  # встал на дыбы, скачет, тормозит
		var ru: Vector2 = e.h.rush
		i = mini(2, int(3 * t / ru.x)) if t < ru.x else 3 + int((t - ru.x) / 75.0) % 4 if t < ru.x + ru.y else 7 + int((t - ru.x - ru.y) / 120.0)
		if i >= n:
			i = 0
			an = "idle"
	elif i >= n:
		an = "idle"
	# огненное кольцо в листе Пироманта нарисовано столбиками: берём его замах, а кольцо рисуем сами
	var halo := -1.0
	if an.begins_with("cpiromant") or e.id == "piromant" and (an == "skill" or an.begins_with("c_")):
		halo = clampf((t * A[0] / 1000.0 - 2.5) / 3.0, 0, 1)
		var z: int = e.u.sp.an.attack_side.size()
		i = mini(z - 1, i * z / n)
		an = "attack_side"
	var h = clk - e.hop
	if h >= 0 and h < 230:
		p.y -= sin(h / 230.0 * PI) * 9
	if sum(e, "hide"):
		a = 0.5
	a *= e.vis
	if clk - e.born < 250:
		a *= clampf((clk - e.born) / 250.0, 0, 1)
	var col = Color(e.tint, a) if not e.ill else Color(0.75, 0.8, 1.2, 0.65 * a)
	var hot := false
	var sick := false
	for s in e.st:
		hot = hot or s.v.has("burn")
		sick = sick or s.v.has("pct") or s.v.has("flat") or s.i == "poison"
	if sick:
		col = Color(col.r * 0.74, col.g * 1.05, col.b * 0.62, col.a)
		fx_at(self, "puddle", loop_at("puddle", e.uid), p + Vector2(0, 2), Color(1, 1, 1, a))
	if hot:  # тёплые отблески на самом бойце
		var w = 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.013 + e.uid) * sin(Time.get_ticks_msec() * 0.0071 + e.uid * 2)
		col = Color(col.r * (1.12 + 0.22 * w), col.g * (0.94 + 0.08 * w), col.b * (0.80 - 0.10 * w), col.a)
		for q in [["fire_n", -15, -3], ["fire_n", 14, -5], ["fire_s", -17, -22], ["fire_s", 17, -26]]:
			fx_at(self, q[0], loop_at(q[0], e.uid * 3 + q[1]), p + Vector2(q[1], q[2]) * k, Color(1, 1, 1, a))
	if e.h.get("icy", 0.0) > clk:
		col = Color(0.62, 0.92, 1.45, a)
	elif e.h.get("stony", 0.0) > clk or e.st.any(func(s): return s.i == "stone"):
		col = Color(0.62, 0.62, 0.62, a)
	if clk - e.hit < 110:
		col = Color(2.2, 1.5, 1.4, a)
	if rew and rew.on(e):
		rew.trail(e, k)
		col = Color(col.r * 0.72, col.g * 0.9, col.b * 1.35, col.a)
	if halo > 0:
		wreath(p, halo, -1)
	Haunt.glow(self, e, an, i, p, k)
	if Haunt.away(self, e, an, p, k, col) or Haunt.toy(self, e, an, p, k, col):
		pass
	elif clk > e.flew.x and clk < e.flew.y and an != "walk" and not an.begins_with("death") and Crit.alone(self, e, p, k, col):
		pass
	elif an == "idle":
		var rake: Array = Hay.idle(self, e) if e.u.sp.an.has("rake") else []
		if rake.size():
			D.frame(self, e.id, "rake", rake[0], p, k, rake[1] < 0, col)
		else:
			D.idle(self, look_id(e), p, k, e.f < 0, col, e.seed)
	elif an == "stab" and e.h.has("tilt"):  # наискосок копьё смотрит на врага
		var z: Array = e.h.tilt
		draw_set_transform(p - Vector2(0, 24), z[0] * clampf((clk - z[1]) / (z[2] * 0.4), 0, 1) * clampf((z[2] * 1.6 - clk + z[1]) / (z[2] * 0.35), 0, 1))
		D.frame(self, e.id, an, i, Vector2(0, 24), k, e.f < 0, col)
		draw_set_transform(Vector2.ZERO)
	else:
		D.frame(self, look_id(e), an, i, p, k, e.f < 0, col)
	Haunt.eyes(self, e, an, p, k)
	D.cut = 1e9
	for s in e.st:  # рунный камешек великана-шамана висит над головой
		if s.i == "ward" and not e.dead:
			var u := clampf((clk - s.t) / 260.0, 0, 1)
			D.ab_icon(self, "ward", p.x, p.y + minf(-46.0, e.u.sp.fr[e.u.sp.an.idle[0]][5] * k) - 9 - 16 * (1 - u) + 2 * sin(clk / 420.0 + e.uid), 0.95, Color(1, 1, 1, u * a))
	if deep:
		p.y -= deep
		ripple(p, k, 2)
	if halo > 0:
		wreath(p, halo, 1)
	if hot:  # перед бойцом огонь только у ног и по бокам, лицо открыто
		for q in [["fire_s", -9, 3], ["fire_s", 10, 2], ["fire_s", 1, 5]]:
			fx_at(self, q[0], loop_at(q[0], e.uid * 5 + q[1]), p + Vector2(q[1], q[2]) * k, Color(1, 1, 1, a))
	if sick:
		for q in [[-13, -21], [12, -16]]:
			var u = Time.get_ticks_msec() / 1000.0 + e.uid * 0.7 + q[0] * 0.13
			if fposmod(u, 1.7) < 0.78:
				fx_at(self, "drip", int(fposmod(u, 1.7) * 9), p + Vector2(q[0], q[1]) * k, Color(1, 1, 1, a))
		bubbles(p, e.uid, 4, 17 * k, 44 * k)

## круги на воде вокруг того, кто в ней стоит: 1 позади, 2 перед ним
func ripple(p: Vector2, k: float, part: int) -> void:
	if pit() == "water":  # кромка пены, дрожащее отражение и расходящиеся круги
		fx_load()
		var s := k * 0.95
		draw_set_transform((p + Vector2(0, 3)).round(), 0, Vector2(s, s))
		fx_at(self, "mag_wadeb" if part == 1 else "mag_wade", int(Time.get_ticks_msec() / 140.0) + int(p.x / 31), Vector2.ZERO)
		draw_set_transform(Vector2.ZERO)
		return
	var c: Color = {water = Color("bfe9ff"), lava = Color("ffd06a"), bog = Color("a9b56a")}[pit()]
	for i in 2:
		var u := fposmod(Time.get_ticks_msec() / 1400.0 + i * 0.5, 1.0)
		var w := (15 + 13 * u) * k
		var l := PackedVector2Array()
		for j in 13:
			var a := j * PI / 12 + (PI if part == 1 else 0.0)
			l.append((p + Vector2(cos(a) * w, 1 + sin(a) * w * 0.4)).round())
		draw_polyline(l, Color(c, 0.75 * (1 - u)), 2.0)

func corpse(e: F) -> void:
	var t = clk - e.dt
	if pools.has(e.c) and pit() != "bog":  # ушёл на дно
		if t < 1100:
			D.cut = xy(e.c).y + 3
			D.frame(self, e.id, "hurt", 0, xy(e.c) + Vector2(0, 19 + t * 0.045), e.u.sp.scale, e.f < 0, Color(e.tint, 1 - t / 1100))
			D.cut = 1e9
			ripple(xy(e.c), D.bulk(e.u.sp), 2)
		return
	var n: int = e.u.sp.an.death.size()
	D.frame(self, e.id, "death", mini(n - 1, int(t * e.u.sp.anims.death[0] / 1000.0)), xy(e.c), e.u.sp.scale, e.f < 0, Color(e.tint, 1.0 if t < 1800 else 0.55))
	if e.rise:
		D.ab_icon(self, "skull", xy(e.c).x, xy(e.c).y - 44, 1.4)

func under(e: F) -> void:
	if e.vis < 0.6 or e == parting:
		return
	var p = pos_of(e).round()
	if e.ward and not e.ward.dead and beside(e, e.ward) and stand.is_empty() and e.ward.vis > 0.6:  # щиток между защитником и подопечным
		var m = ((p + pos_of(e.ward)) / 2).round()
		D.ico(self, "def", m.x, m.y + 6, 0.7)
	var w := 38.0
	var h = clampf(float(e.hp) / e.mx, 0, 1)
	draw_rect(Rect2(p.x - w / 2 - 1, p.y + 4, w + 2, 7), D.INK)
	draw_rect(Rect2(p.x - w / 2, p.y + 5, w, 5), Color("4a2a2e"))
	var col = (Color("6fc46a") if h > 0.35 else Color("d9b23c")) if e.ally else (Color("9a62ff") if h > 0.35 else Color("d08cf0")) if e.third else (Color("e0604e") if h > 0.35 else Color("d98a3c"))
	draw_rect(Rect2(p.x - w / 2, p.y + 5, maxf(1, w * h), 5), col)
	draw_rect(Rect2(p.x - w / 2, p.y + 5, maxf(1, w * h), 1), col.lightened(0.35))
	var o: Dictionary = hurts.get(e, {})
	if o.size() and o.hi > 0:  # столько снимет удар: светлое точно, полупрозрачное может быть
		var u := 0.5 + 0.5 * sin(clk / 170.0)
		var x1 := roundf(w * clampf(float(e.hp - o.lo) / e.mx, 0, 1))
		var x2 := roundf(w * clampf(float(e.hp - o.hi) / e.mx, 0, 1))
		draw_rect(Rect2(p.x - w / 2 + x1, p.y + 5, maxf(1, w * h - x1), 5), Color("fff2c0").lerp(Color("ffb648"), u))
		draw_rect(Rect2(p.x - w / 2 + x2, p.y + 5, x1 - x2, 5), Color(1.0, 0.85, 0.5, 0.30 + 0.25 * u))

## круг бумеранга вокруг бойца (в две клетки) или над местом (near)
func circle(s: Dictionary, k: float) -> Vector2:
	var u := clampf((k * s.ms - 100) / maxf(1, s.ms - 200), 0, 1) if not s.has("near") else k
	var a: float = (u * TAU * s.turns - PI * 0.5) * s.f
	if s.f < 0:
		a += PI
	var q: Vector2 = s.mid + Vector2(cos(a) * (40 if s.has("near") else 114), sin(a) * (18 if s.has("near") else HR * 1.95))
	var z := minf(k * s.ms / 100.0, (1 - k) * s.ms / 100.0)
	return q if z >= 1 else (s.p0 if k < 0.5 else s.p1).lerp(q, z)
## кнут и аркан: вылетает из руки, щёлкает или захлёстывает и возвращается
const CATCH := 230.0  # петля падает и затягивается
## аркан: петля раскрывается в полёте, падает на цель, затягивается у пояса и едет вместе с ней до самого конца
func lasso(s: Dictionary) -> void:
	var t: float = clk - s.t
	if t < 0 or t > s.ms + s.back:
		return
	var dark := Color("120e1c")
	var c := Color(s.col[1])
	var q: F = s.q
	var body: Vector2 = pos_of(q) if q else s.p1 + Vector2(0, 26)
	var over := body - Vector2(0, 58)  # над головой
	var belt := body - Vector2(0, 19)
	var p: Vector2
	var w := 17.0
	var sag := 0.0
	var wave := 0.0
	var on: bool = t >= s.ms
	if not on:
		var k: float = clampf(t / s.ms, 0.05, 1)
		p = s.p0.lerp(over, k) - Vector2(0, 40 * k * (1 - k))
		w = 9 + 12 * k
		wave = 22 * (1 - k)
	else:
		var u: float = (t - s.ms) / CATCH
		p = over.lerp(belt, minf(1, u * 2))
		w = 21.0 if u < 0.5 else lerpf(21, 13, minf(1, (u - 0.5) * 2))
		sag = 14 * (1 - minf(1, u))
		if u > 1 and u < 1.35:
			wave = 3 * sin(t * 0.09) * (1.35 - u) * 3  # верёвка дрожит от рывка
	var left: float = clampf((s.ms + s.back - t) / 130, 0, 1)  # в конце петля спадает
	if on and left < 1:
		p = s.p0.lerp(p, left)
		w *= 0.6
	var from: Vector2 = s.p0
	var edge := p - Vector2(signf(p.x - from.x) * w * 0.9, 0)
	var n: Vector2 = (edge - from).orthogonal().normalized()
	var l := PackedVector2Array()
	for i in 17:
		var z := i / 16.0
		l.append((from.lerp(edge, z) + n * sin(z * PI * (1.6 if not on else 3.0)) * wave + Vector2(0, sin(z * PI) * sag)).round())
	draw_polyline(l, dark, 5)
	draw_polyline(l, c, 2.5)
	var half: bool = on and left >= 1 and t - s.ms > CATCH * 0.2 and q != null  # дальняя сторона петли за спиной
	var r := PackedVector2Array()
	for i in 21:
		var a := i * (PI if half else TAU) / 20
		r.append((p + Vector2(cos(a) * w, sin(a) * w * 0.45)).round())
	draw_polyline(r, dark, 5.5)
	draw_polyline(r, c, 3)
	if half and w < 15:
		draw_rect(Rect2((edge - Vector2(4, 4)).round(), Vector2(8, 8)), dark)
		draw_rect(Rect2((edge - Vector2(2, 2)).round(), Vector2(5, 5)), c)
## натянутая верёвка между всадником и пойманным врагом
func leash(e: F, q: F) -> void:
	var c := Color(e.u.sp.get("fly", {}).get("c", ["", "c9a26a"])[1])
	var a := pos_of(e) + Vector2(12 * e.f, -34)
	var b := pos_of(q) - Vector2(0, 19)
	var l := PackedVector2Array()
	for i in 11:
		l.append((a.lerp(b, i / 10.0) + Vector2(0, sin(i / 10.0 * PI) * 5)).round())
	draw_polyline(l, Color("120e1c"), 5)
	draw_polyline(l, c, 2.5)
	var r := PackedVector2Array()
	for i in 15:
		r.append((b + Vector2(cos(i * PI / 14) * 13, sin(i * PI / 14) * 6)).round())
	draw_polyline(r, Color("120e1c"), 5.5)
	draw_polyline(r, c, 3)
func rope(s: Dictionary) -> void:
	var t: float = clk - s.t
	if t < 0 or t > s.ms + s.back:
		return
	var out: bool = t < s.ms
	var k: float = t / s.ms if out else 1.0 - maxf(0, t - s.ms - 50) / (s.back - 50)
	k = clampf(k, 0.05, 1)
	var p: Vector2 = s.p0.lerp(s.p1, k)
	var n: Vector2 = (s.p1 - s.p0).orthogonal().normalized() * (1.0 if s.p1.x >= s.p0.x else -1.0)
	var l := PackedVector2Array()
	for i in 17:
		var u := i / 16.0
		l.append((s.p0.lerp(p, u) + n * sin(u * PI * (1.6 if out else 1.0)) * (26.0 * (1 - k) if out else 0.0) + Vector2(0, sin(u * PI) * (3.0 if out else 16.0 * (1 - k)))).round())
	var dark := Color("120e1c")
	var c := Color(s.col[1])
	var thick := 2.0 if s.loop else 3.0
	draw_polyline(l, dark, thick + 2)
	if not s.loop:
		draw_polyline(l.slice(0, 8), dark, 6.0)
		draw_polyline(l.slice(0, 8), c, 3.5)
	draw_polyline(l, c, thick - 0.5)
	if s.loop:
		var w: float = 13.0 if out else 10.0
		var r := PackedVector2Array()
		for i in 21:
			r.append((p + Vector2(cos(i * TAU / 20) * w, sin(i * TAU / 20) * w * 0.45)).round())
		draw_polyline(r, dark, 4.5)
		draw_polyline(r, c, 2.0)
	elif absf(t - s.ms) < 70:  # щелчок
		for i in 8:
			var v := Vector2.from_angle(i * TAU / 8 + 0.3)
			draw_line(p + v * 4, p + v * (13 if i % 2 == 0 else 8), Color("fff2c0"), 2.0)
func missile(s: Dictionary) -> void:
	var k: float = (clk - s.t) / s.ms
	if s.get("kind", "") == "rope" and s.loop:
		lasso(s)
		return
	if s.get("kind", "") == "rope":
		rope(s)
		return
	if k < 0 or k >= 1:
		return
	if s.get("kind", "") == "toss":
		Magic.thrown(self, s, k)
		return
	var p: Vector2 = s.p0.lerp(s.p1, k) - Vector2(0, 4 * k * (1 - k) * s.h)
	if s.get("bow", 0.0):  # бумеранг: туда одной дугой, назад другой
		p += (s.p1 - s.p0).orthogonal() * sin(PI * k) * s.bow * (1.0 if s.p1.x >= s.p0.x else -1.0)
	elif s.get("kind", "") == "loop":
		p = loop_at_(s.a, s.b, k * 2)
		p = p.lerp(s.p0, clampf(1 - k * 9, 0, 1)) if k < 0.5 else p.lerp(s.p1, clampf(1 - (1 - k) * 9, 0, 1))
		for i in 5:  # след в воздухе
			var z := maxf(0, k - 0.012 * (i + 1))
			draw_circle(loop_at_(s.a, s.b, z * 2), 5.0 - i * 0.7, Color(1, 0.96, 0.8, 0.22 - i * 0.04))
	elif s.get("kind", "") == "ring":
		p = circle(s, k)
		if s.burn:
			for i in 5:
				fx_at(self, "fire_s", loop_at("fire_s", i * 3), circle(s, maxf(0, k - 0.02 * (i + 1))) + Vector2(0, 8), Color(1, 1, 1, 0.9 - i * 0.15))
	var d: Vector2 = s.p1 - s.p0 - Vector2(0, 4 * (1 - 2 * k) * s.h)
	if s.beam:
		var c: Color = {gold = Color("ffc94a"), aqua = Color("4fe3d8"), ice = Color("8fd0ff")}.get(s.beam[0], Color.WHITE)
		draw_line(s.p0, p, Color(c, 0.75), s.beam[1])
		draw_line(s.p0, p, Color.WHITE, maxf(1, s.beam[1] * 0.35))
	if s.h or s.get("kind", "") in ["back", "ring", "loop"]:
		draw_set_transform((s.p0.lerp(s.p1, k) if s.h else p) + Vector2(0, 26), 0, Vector2(1, 0.4))
		draw_circle(Vector2.ZERO, 9, Color(0, 0, 0, 0.3))
		draw_set_transform(Vector2.ZERO)
	var a: float = (clk * 0.026 if s.get("kind", "") in ["back", "ring", "loop", "spin"] else k * 14.0) if s.spin else d.angle()
	if s.get("kind", "") == "blade":  # след света за клинком
		var v := d.normalized()
		for q in [[46.0, 5.0, 0.16], [30.0, 3.0, 0.35], [16.0, 1.5, 0.8]]:
			draw_line(p - v * minf(q[0], p.distance_to(s.p0)), p, Color(0.80, 0.92, 1.0, q[2] * minf(1, (1 - k) * 5)), q[1])
	if s.an == "" and s.elem == "":
		return  # копьё достаёт через клетку само, ничего не летит
	if s.elem:  # сгусток огня, яда или чар с рваным хвостом
		draw_set_transform(p.round(), d.angle(), Vector2(1, -1 if absf(d.angle()) > PI / 2 else 1))
		fx_at(self, s.elem, loop_at(s.elem, int(s.t)), Vector2.ZERO)
		draw_set_transform(Vector2.ZERO)
		return
	var cr: Dictionary = s.get("crit", {})
	if cr.has("trail"):
		for i in 9:
			var z := maxf(0, k - 0.022 * (i + 1))
			var o: Vector2 = s.p0.lerp(s.p1, z) - Vector2(0, 4 * z * (1 - z) * s.h) if s.get("kind", "") != "loop" else loop_at_(s.a, s.b, z * 2)
			if cr.has("fire") and i % 2 == 0:
				fx_at(self, "fire_n" if i < 5 else "fire_s", int(clk / 70.0) + i, o + Vector2(0, 10), Color(1, 1, 1, 1 - i * 0.1))
			else:
				var r_: float = (7.0 - i * 0.7) * cr.get("big", 1.2)
				draw_rect(Rect2((o - Vector2(r_, r_) / 2).round(), Vector2(r_, r_).round()), Color(Color(cr.trail), 0.75 - i * 0.075))
	if cr.has("pic"):
		fx_at(self, cr.pic, int(clk / 60.0), p)
		return
	var z_: float = cr.get("big", 1.0)
	draw_set_transform(p, a, Vector2(1, -1 if not s.spin and absf(a) > PI / 2 else 1) * z_)
	D.frame(self, s.id, s.an, 0, Vector2.ZERO, D.units[s.id].sp.scale if s.an != "arrow" else 1.0)
	draw_set_transform(Vector2.ZERO)

func effect(g: Dictionary) -> void:
	var t: float = clk - g.t
	if t < 0:
		return
	match g.kind:
		"boss":
			Bosses.draw(self, g)
		"god":
			Gods.draw(self, g)
		"crit", "beast", "bird", "drakelet", "fall", "saw", "snip", "aim", "ghost", "glint", "hover":
			Crit.draw(self, g)
		"holy":
			Holy.draw(self, g)
		"rec", "prop", "fly", "eagle", "sea", "snake":
			Hero.draw(self, g)
		"storm":
			Storm.draw(self, g)
		"grav":
			Grav.draw(self, g)
		"hay":
			Hay.draw(self, g)
		"shout":
			Mind.bubble(self, pos_of(g.e), g.s, t / g.ms, 84.0 if D.bulk(g.e.u.sp) > 1 else 62.0, COLS * HW + 31)
		"haunt":
			Haunt.draw(self, g, t)
		"boom" when g.fire:  # взрыв и огонь у ног вместо нарисованного в листе бойца
			var p = xy(g.c)
			var u = t / g.ms
			var n = "fire_m" if u > 0.12 and u < 0.7 else "fire_s"
			if t > 90 and u < 0.92:
				for q in [[-19, -6], [18, -8], [-3, 3]]:
					var m: String = n if q[1] < 0 else "fire_s"
					fx_at(self, m, loop_at(m, hash(g.c) + q[0]), p + Vector2(q[0], q[1]))
		"boom":
			D.frame(self, g.id, g.an, mini(9, int(g.from + t / g.k)), xy(g.c), D.units[g.id].sp.scale, g.f < 0)
		"clods":  # комья земли летят от удара вверх и в стороны
			var u: float = t / g.ms
			var o := (flat(g.c) - flat(g.o)).normalized() * 16.0
			for i in 9:
				var r := hash(g.c) + i * 37
				var v := o * (0.6 + r % 5 * 0.25) + Vector2(r % 23 - 11, -34 - r % 31) * float(g.k)
				var p: Vector2 = (flat(g.c) + Vector2(r % 41 - 20, r % 17 - 8) + v * u * 1.5 + Vector2(0, 78 * u * u)).round()
				var z := 6 if i % 4 == 0 else 4 if i % 2 else 3
				var a_ := 1 - u * u * u
				draw_rect(Rect2(p + Vector2(-1, 1), Vector2(z + 2, z)), Color(0.14, 0.09, 0.08, a_))
				draw_rect(Rect2(p + Vector2(1, 0), Vector2(z - 1, z)), Color(Color("6b4c32") if i % 3 else Color("8a6844"), a_))
				draw_rect(Rect2(p + Vector2(1, 0), Vector2(z - 2, 1)), Color(Color("b08a5c"), a_))
			Magic.disc(self, flat(g.c), 14 + 20 * u, Color(0.72, 0.62, 0.48, 0.28 * (1 - u)), 0.5)
		"dunk":  # всплеск воды или лавы
			var u: float = t / g.ms
			var p = flat(g.c)
			for i in 12:
				var v := Vector2.from_angle(-PI * (0.08 + 0.076 * i)) * (18 + i * 31 % 17)
				var q: Vector2 = (p + v * Vector2(1.0, 1.5) * u * 1.5 + Vector2(0, 62 * u * u)).round()
				var z := 5 if i % 3 == 0 else 3
				var c := (Color("ff8a2a") if i % 2 else Color("ffe08a")) if g.hot else (Color("6fc4f0") if i % 2 else Color("e8faff")) if pit() == "water" else (Color("6f7a3a") if i % 2 else Color("4a4526"))
				draw_rect(Rect2(q - Vector2(1, 1), Vector2(z + 2, z + 2)), Color(0.04, 0.06, 0.12, 0.7 * (1 - u)))
				draw_rect(Rect2(q, Vector2(z, z)), Color(c, 1 - u * u))
		"chips":  # камень разбился: крошки и пыль
			var u: float = t / g.ms
			for i in 7:
				var v := Vector2.from_angle(-PI * (0.12 + 0.127 * i)) * (12 + i * 37 % 11)
				var p: Vector2 = (g.p + v * u * 1.6 + Vector2(0, 34 * u * u)).round()
				var z := 4 if i % 3 == 0 else 3
				draw_rect(Rect2(p - Vector2(1, 1), Vector2(z + 2, z + 2)), Color(0.07, 0.07, 0.12, 1 - u * u))
				draw_rect(Rect2(p, Vector2(z, z)), Color(0.62, 0.66, 0.74, 1 - u * u))
		"pillar":  # столб света сверху
			var p = xy(g.c)
			var u: float = t / g.ms
			var w: float = roundf(20 * (minf(1, u * 6) if u < 0.55 else maxf(0, 1 - (u - 0.55) / 0.4)))
			for q in [[w + 8, 0.16], [w, 0.3], [w * 0.5, 0.5]]:
				draw_rect(Rect2(p.x - roundf(q[0]), p.y - 190, roundf(q[0]) * 2, 190), Color(1.0, 0.86, 0.45, q[1]))
			Magic.disc(self, p, w + 12, Color(1.0, 0.9, 0.55, 0.4 if w > 0 else 0.0))
			for i in 9:
				var f := fposmod(u * 1.4 + i * 0.137, 1.0)
				var r := 4 if i % 3 == 0 else 2
				draw_rect(Rect2((p + Vector2((i * 17 % 38) - 19, -8 - 90 * f)).round(), Vector2(r, r)), Color(1, 0.97, 0.8, (1 - f) * float(w > 0)))
		"angel":  # ангел спускается над целью и вонзает меч света. Кадры: art/angel.py
			var p = xy(g.c)
			var a := minf(1, minf(t / 250.0, (g.ms - t) / 300.0))
			for q in [[30.0, 0.10], [20.0, 0.14], [10.0, 0.2]]:
				draw_rect(Rect2(p.x - q[0], p.y - 210, q[0] * 2, 210), Color(1.0, 0.88, 0.5, q[1] * a))
			Magic.disc(self, p, 32, Color(1.0, 0.9, 0.55, 0.32 * a))
			fx_at(self, "angel", int(t * fxd["angel"].fps / 1000.0), p, Color.WHITE, false)
		"brand":  # горящее клеймо Инквизитора. Кадры: art/brand.py
			var p = xy(g.c)
			Magic.disc(self, p, 30, Color(1.0, 0.5, 0.15, 0.3 * minf(1, minf(t / 250.0, (g.ms - t) / 300.0))))
			fx_at(self, g.n, int(t * fxd[g.n].at.size() / g.ms), p, Color.WHITE, false)  # brand_s: у простого Инквизитора огонь меньше
		"spores":  # грибочек лопнул: облачко спор
			var u: float = t / g.ms
			for i in 14:
				var r := i * 53 % 17
				var a := i * 2.4
				var q: Vector2 = g.p + Vector2(cos(a) * (6 + r * 1.7), sin(a) * (4 + r) - 16 * u) * minf(1, u * 3.5)
				var z := roundf((5 + r % 5) * (1 - u * 0.6))
				var c := Color("b7d84a") if i % 3 else Color("e8f29a")
				draw_rect(Rect2((q - Vector2(z, z) / 2 - Vector2(1, 1)).round(), Vector2(z + 2, z + 2)), Color(0.10, 0.16, 0.08, 0.7 * (1 - u)))
				draw_rect(Rect2((q - Vector2(z, z) / 2).round(), Vector2(z, z)), Color(c, 1 - u * u))
			if u < 0.5:
				for i in 5:
					var q: Vector2 = g.p + Vector2(i * 9 - 18, -30 * u + 90 * u * u - i % 2 * 5)
					draw_rect(Rect2(q.round() - Vector2(1, 1), Vector2(6, 5)), Color("140e18"))
					draw_rect(Rect2(q.round(), Vector2(4, 3)), Color("d8413c") if i % 2 else Color("ece0c4"))
		"gong":
			Magic.gong(self, xy(g.c), g.o, t, g.k, g.wide)
		"thorns":  # из земли вырываются колючие побеги
			var p = xy(g.c)
			var u: float = t / g.ms
			var h: float = minf(1, u * 5) if u < 0.7 else maxf(0, 1 - (u - 0.7) / 0.3)
			for q in [[-20, 34, -9, -5], [18, 38, 10, -4], [-9, 26, -13, 4], [9, 30, 12, 5], [0, 44, 3, -7]]:
				var a = (p + Vector2(q[0], q[3])).round()
				var b = (a + Vector2(q[2], -q[1]) * h).round()
				var m = ((a + b) / 2 - Vector2(q[2] * 0.7, 0) * h).round()
				for z in [[Color("0e1a16"), 4.0], [Color("2f7a34"), 2.0]]:
					draw_colored_polygon(PackedVector2Array([a + Vector2(-z[1] - 1, 1), m + Vector2(-z[1], 0), b + Vector2(0, -z[1]), m + Vector2(z[1], 0), a + Vector2(z[1] + 1, 1)]), z[0]) if h > 0.15 else null
				if h > 0.6:
					for s in [-1, 1]:
						draw_line(m + Vector2(s * 2, 2 * s), m + Vector2(s * 8, -4 + 2 * s), Color("0e1a16"), 4.0)
						draw_line(m + Vector2(s * 2, 2 * s), m + Vector2(s * 7, -3 + 2 * s), Color("8fd05a"), 2.0)
		"magic":
			Magic.draw(self, g.m, xy(g.c), xy(g.o), t / g.ms, g.one, g.get("f", 1))
		"sign":  # только значок, без кольца
			var k: float = t / g.ms
			var p = xy(g.c)
			D.ab_icon(self, g.icon, p.x, p.y - 48 - 14 * k, 1.4, Color(1, 1, 1, minf(1, (1 - k) * 2)))
		"one":  # одна картинка по кадрам
			fx_at(self, g.n, int(t * fxd[g.n].fps / 1000.0), xy(g.c) + g.o, Color.WHITE, false)
		"pop":
			var p = xy(g.c)
			var k: float = t / g.ms
			if blob(g.icon):
				D.ab_icon(self, g.icon, p.x, p.y - 44 - 12 * k, 1.6, Color(1, 1, 1, minf(1, (1 - k) * 2)))
				return
			Magic.ring(self, p, 10 + 26 * k, Color(g.col, (1 - k) * 0.9), 4.0, 0.5)
			for i in 7:
				var a = i * TAU / 7 + 0.4
				var o = Vector2(cos(a) * (8 + 26 * k), sin(a) * (5 + 14 * k) - 24 * k)
				draw_rect(Rect2((p + o - Vector2(2, 2)).round(), Vector2(4, 4)), Color(g.col, 1 - k))
			D.ab_icon(self, g.icon, p.x, p.y - 34 - 16 * k, 1.6, Color(1, 1, 1, minf(1, (1 - k) * 2)))
		"off":  # уходит по тропе вниз
			var u: float = t / g.ms
			D.frame(self, g.e.id, "walk", int(t / 90) % g.e.u.sp.an.walk.size(), xy(g.e.c) + Vector2(0, 62 * u), g.e.u.sp.scale, g.e.f < 0, Color(1, 1, 1, clampf((1 - u) * 1.8, 0, 1)))
		"leave":
			D.frame(self, g.e.id, "walk", int(t / 90) % g.e.u.sp.an.walk.size(), xy(g.e.c) + Vector2(-g.e.f * t * 0.05, 0), g.e.u.sp.scale, g.e.f > 0, Color(1, 1, 1, 1 - t / g.ms))

## кадры огня, яда и льда: art/fx.png, рисует tools/flame.py
const BLASTS := ["charodey", "ogneduv", "piromant", "povelitel_plameni", "ognennyy_drakon", "s_shut_ogneglotatel"]
static var fxt: Texture2D
static var fxd := {}
static func fx_load() -> void:
	if fxt == null:
		fxt = load("res://art/fx.png")
		fxd = D.js("fx.json").merged(D.js("props.json"))
## кадр i картинки n, точка опоры в p. Берётся и с других экранов: Battle.fx_at(узел, "fire_s", Battle.loop_at("fire_s", 3), p)
static func fx_at(ci: CanvasItem, n: String, i: int, p: Vector2, col := Color.WHITE, loop := true) -> void:
	fx_load()
	var m: Dictionary = fxd[n]
	if i < 0 or i >= m.at.size() and not loop:
		return
	var q: Array = m.at[i % m.at.size()]
	ci.draw_texture_rect_region(fxt if not m.has("p") else Hero.sheet(m), Rect2(roundf(p.x) - m.x, roundf(p.y) - m.y, m.w, m.h), Rect2(q[0], q[1], m.w, m.h), col)
## кадр петли; у каждого огонька свой s, поэтому рядом они не мигают разом
static func loop_at(n: String, s: int) -> int:
	fx_load()
	return int(Time.get_ticks_msec() / 1000.0 * fxd[n].fps * (0.88 + absi(s * 7919) % 25 * 0.01)) + absi(s * 31) % 8

## чем стреляет: огонь — огненным шаром, чары без своей картинки — сгустком. Горшки, ракеты и стрелы летят сами
func orb(e: F, S: Dictionary, an: String, thrown: bool) -> String:
	if not thrown and e.u.snd[0] != "rocket" and not S.is_empty() and S.R.get("st", []).any(func(z): return z[2].has("burn")):
		return "ball"
	if not thrown and e.u.snd[0] == "firebolt" and not (e.id.begins_with("hero_mag") and an == "arrow"):  # у облика мага свой снаряд
		return "ball"
	return "spell" if an == "" and e.u.kind == "magic" else ""
## кольцо огня расходится от ног: side -1 — дальняя половина, 1 — ближняя
func wreath(p: Vector2, k: float, side: int) -> void:
	for j in 14:
		var z = j / 14.0 * TAU + 0.2
		if signf(sin(z)) == side:
			var n = "fire_m" if k > 0.5 and j % 3 == 0 else "fire_n" if k > 0.3 else "fire_s"
			fx_at(self, n, loop_at(n, j * 5), p + Vector2(cos(z) * 72, sin(z) * 40 - 4) * k)
func blob(icon: String) -> String:
	return "burst" if icon in ["fire", "firering", "firerain"] else "splash" if icon in ["poison", "plague", "curse", "gas"] else ""
func hearth(f: Dictionary) -> void:
	var p = xy(f.c)
	var s = hash(f.c)
	var young: bool = clk - f.t < 180
	for q in [["fire_m", -13, -5], ["fire_n", 15, -7], ["fire_n", 2, 4]]:
		var n: String = "fire_s" if young else q[0]
		fx_at(self, n, loop_at(n, s + q[1]), p + Vector2(q[1], q[2]))
	var u = fposmod(Time.get_ticks_msec() / 1000.0 + s % 13 * 0.31, 2.6)
	if u < 0.88:
		fx_at(self, "smoke", int(u * 9), p + Vector2(-6 + s % 13, -26))
## дыхание дракона: клубы вылетают из пасти один за другим, растут и остывают. Те же формулы на странице: battle.js, plume
const PLUME := {ice = [Color("ffffff"), Color("dff6ff"), Color("a6e0fb"), Color("6db9ec"), Color("4a86cc")], fire = [Color("fff6c8"), Color("ffd257"), Color("ff8f2b"), Color("dc4226"), Color("74222c")]}
func puff(p: Vector2, r: float, c: Color) -> void:
	for q in [Vector2(1, 0.45), Vector2(0.8, 0.8), Vector2(0.45, 1)]:
		draw_rect(Rect2((p - q * r).round(), (q * r * 2).round().max(Vector2.ONE)), c)
func plume(a: Vector2, b: Vector2, t: float, ice_: bool) -> void:
	var C: Array = PLUME.ice if ice_ else PLUME.fire
	var L := maxf(1, a.distance_to(b))
	var d := (b - a) / L
	for i in 84:
		var u := (t - i / 84.0 * 430) / 380
		if u <= 0 or u >= 1:
			continue
		var g := fposmod(i * 0.618, 1.0)
		var h := fposmod(i * 0.377, 1.0)
		var far := L * u * (1.3 - 0.3 * u) * (0.86 + 0.2 * h)
		var side := (g - 0.5) * (5 + L * 0.34 * u)
		var r := (3.4 + (6 + 3 * h) * minf(1, u * 1.5)) * ((1 - u) / 0.28 if u > 0.72 else 1.0)
		var p := a + Vector2(d.x * far - d.y * side, d.y * far + d.x * side * 0.8 - (0.0 if ice_ else 9 * u * u))
		if i % 6 == 5:
			puff(p + Vector2(-d.y * r * 1.5, d.x * r * 1.5 - 4), 1.2, C[0])
		else:
			var n := mini(4, int(u * 3.6 + h * 1.5))
			puff(p, r, C[n])
			if n and r > 3.5:
				puff(p - Vector2(0.2, 0.28) * r, r * 0.5, C[n - 1])
## иней на земле: белая корка с искрами, без торчащих кристаллов
func rime(p: Vector2, s: float, k: float) -> void:
	for i in 15:
		var a := i * 2.4 + s
		var r := (0.2 + 0.8 * fposmod(i * 0.618, 1.0)) * 22 * k
		draw_rect(Rect2((p + Vector2(cos(a) * r, 3 + sin(a) * r * 0.42)).round() - Vector2(4 - i % 3, 1), Vector2(8 - i % 3 * 2, 3 - i % 2)), PLUME.ice[2 - i % 3])
	for i in 4:
		var u := fposmod(clk / 900 + i * 0.27, 1.0)
		if k * (1 - u) > 0.3:
			var q := (p + Vector2((fposmod(i * 0.618, 1.0) - 0.5) * 34, -2 - 16 * u)).round()
			draw_rect(Rect2(q - Vector2(1, 0), Vector2(3, 1)), Color.WHITE)
			draw_rect(Rect2(q - Vector2(0, 1), Vector2(1, 3)), Color.WHITE)
func blow(g: Dictionary, c: Vector2i) -> void:
	var t: float = clk - g.t
	var u = t - dist(c, g.p) * 90
	if u <= 0:
		return
	var k = minf(1, u / 200) * minf(1, (g.ms - t) / 250)
	if g.ice:
		rime(xy(c), hash(c) % 7, k)
		return
	var n = "fire_l" if k > 0.75 else "fire_m" if k > 0.4 else "fire_s"
	for q in [[-11, -4], [13, -7]]:
		fx_at(self, n, loop_at(n, hash(c) + q[0]), xy(c) + Vector2(q[0], q[1]))
	n = "fire_n" if k > 0.6 else "fire_s"
	fx_at(self, n, loop_at(n, hash(c)), xy(c) + Vector2(1, 6))
func ice(p: Vector2, k := 1.0) -> void:
	fx_at(self, "ice", 4 if k >= 1 else int(k * 4), p + Vector2(0, 4))
## пузыри яда всплывают и лопаются
func bubbles(p: Vector2, s: int, n: int, wide: float, high_: float) -> void:
	for i in n:
		var u = Time.get_ticks_msec() / 1500.0 + i / float(n) + absi(s * 37 % 100) * 0.01
		var k = u - floorf(u)
		var x = (absi(hash(int(floorf(u)) * 7 + i * 131 + s)) % 200 / 100.0 - 1) * wide
		fx_at(self, "bubble", int(k * 7), p + Vector2(x + 2 * sin(k * 9 + i), -6 - high_ * k))
func trap_pic(z: Dictionary) -> void:
	var m: Dictionary = D.traps
	var n = 0 if z.got == null else mini(int(m.frames) - 1, 1 + int((clk - z.t) * m.fps / 1000.0))
	var p = xy(z.c)
	draw_texture_rect_region(D.t_trap, Rect2(p.x - m.anchor[0], p.y - m.anchor[1], m.w, m.h), Rect2(n * m.w, m.rows.find(z.kind) * m.h, m.w, m.h), Color(1, 1, 1, 0.75 if z.hid and z.got == null else 1.0))
