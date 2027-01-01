extends Node
## Проверка способностей главных героев. bash tools/run.sh --hero [часть] [частей]: каждая срабатывает и что-то меняет.
## GD="--resolution 470x1016" bash tools/run.sh --hero shots папка/ [часть] [частей] [слово из названия]: снимки каждой в бою
var main: Node

func run(a: Array) -> void:
	if a[1] == "shots":
		await shots(a)
	elif a[1] == "ride":
		ride()
	elif a[1] == "water":
		await water(a[2], a[3])
	elif a[1] == "demon":
		demon()
	elif a[1] == "back":
		await back(a[2])
	elif a[1] == "gpu":
		await gpu()
	elif a[1] == "cost":
		await cost(a[2], a[3])
	elif a[1] == "tape":
		await tape(a[2])
	elif a[1] == "hay":
		await hay(a)
	elif a[1] == "giantshots":
		await shots(a)
	elif a[1] == "giants":
		giants()
	elif a[1] == "grow":
		await grow(a[2])
	else:
		checks(int(a[1]), int(a[2]))
	get_tree().quit()

func list() -> Array:
	var l: Array = []
	var seen := {}
	for id in D.units:
		if id.begins_with("hero_"):
			for A in D.units[id].ab:
				if A.R.get("pw", "") and not seen.has(A.rk):
					seen[A.rk] = 1
					l.append([id, A])
	return l
func place(b, l: Array) -> void:
	for q in l:
		q[0].c = q[1]
		q[0].at = b.xy(q[1])
		q[0].mt = -1
		q[0].born = -9999
func state(b) -> Array:
	return b.men.map(func(e): return [e.uid, e.hp, e.c, e.st.map(func(s): return s.i), e.h.get("soak", 0), e.qi]) + [b.zones.size(), b.walls.size(), b.fallen.size()]
func board(id: String) -> Array:
	var b := Battle.new()
	b.fast = true
	b.ground_plan = {kind = "meadow", w = 7, h = 12, stones = {}, pools = {}, cover = {}, high = {}}
	b.setup([id, "op_opolchenets", "luchnik", "skelet"], ["volk", "op_latnik", "luchnik", "skelet_voin", "velikan"], 5)
	var m: Array = b.men.filter(func(q): return q.ally and q.by == null)
	var f: Array = b.men.filter(func(q): return not q.ally)
	var e = b.men.filter(func(q): return q.id == id)[0]
	m.erase(e)
	place(b, [[e, Vector2i(6, 6)], [m[0], Vector2i(4, 6)], [m[1], Vector2i(5, 7)], [m[2], Vector2i(8, 8)], [f[0], Vector2i(7, 5)], [f[1], Vector2i(8, 4)], [f[2], Vector2i(5, 3)], [f[3], Vector2i(8, 6)], [f[4], Vector2i(10, 2)]])
	for q in b.men:
		q.hp = roundi(q.mx * 0.6)
	b.cur = e
	e.act = 1
	e.mv = 4
	return [b, e, m, f]

func checks(part: int, parts: int) -> void:
	var L := list()
	var bad := 0
	for i in L.size():
		if i % parts != part:
			continue
		var id: String = L[i][0]
		var A: Dictionary = L[i][1]
		var Z := board(id)
		var b = Z[0]
		var e = Z[1]
		if A.R.m == "pass":
			var hp: Array = b.men.map(func(q): return q.hp)
			for q in Z[3] + Z[2]:
				b.hit_on(e, q, {x = 1.0, strike = 1}) if b.foe(q, e) else b.upkeep(q)
				if not q.dead and b.foe(q, e):
					b.hit_on(q, e, {x = 0.2, strike = 1})
				Hero.passed(b, q)
				b.upkeep(q)
			b.die(Z[3][4], e) if not Z[3][4].dead else null
			b.die(Z[2][0], Z[3][3])
			b.die(e, Z[3][3])
			b.new_round()
			b.new_round()
			b.free()
			continue
		if A.R.pw in ["ghost", "raise", "raiseally"]:
			b.die(Z[2][0], null)
		if A.R.pw == "golem" and A.R.has("merge"):
			for k in 2:
				b.spawn("skelet", Vector2i(3, 7), true, 0, e)
		if A.R.pw == "soulburst":
			e.souls = 3
		if A.R.pw == "shed":
			e.h.bones = 8
		if A.R.pw == "stepback":
			e.h.past = {c = Vector2i(2, 8), hp = e.mx, t = 0.0}
		if A.R.pw == "rewind":
			b.new_round()
			Hero.mark(b, e)
			e.act = 1
			Z[3][0].hp -= 5
			place(b, [[Z[3][0], Vector2i(9, 7)]])
		if A.R.pw == "gift":
			Z[2][0].cd.x = 1
		var q = null
		if A.aim != "self":
			if A.aim == "blow":
				q = Z[3][0]
				if A.has("dash"):
					place(b, [[Z[3][0], Vector2i(3, 3)], [Z[3][2], Vector2i(2, 2)], [e, Vector2i(6, 6)]])
			else:
				q = Z[3][1]
		var why: String = b.blocked(e, A, q)
		var c0 = b.route(e)
		var ok_spot: bool = q == null or b.spot(e, A, q.c, c0) != null
		var fc: Dictionary = load("res://scripts/forecast.gd").of(b, e, A, q, e.c, q.c if q else e.c)
		if Hero.wants(A):
			var l: Array = Hero.cells(b, e, A, q)
			if l.is_empty():
				print("НЕТ КЛЕТОК ", A.rk)
			else:
				e.h.pick = {cell = l[-1], cell2 = l[0]}
				if A.R.has("mass"):  # прыжок прямо на врага: его должно оттолкнуть
					e.h.pick.cell = l.filter(func(c): return b.who(c) != null)[0]
		var was := state(b)
		var hp := {}
		for z in b.men:
			hp[z] = z.hp
		b.perform(e, A, q, q.c if q else e.c)
		var now := state(b)
		var hurt: Array = hp.keys().filter(func(z): return z.hp < hp[z]).map(func(z): return ("%s −%d" if not b.foe(z, e) else "%s -%d") % [z.id, hp[z] - z.hp])
		if why or not ok_spot or str(was) == str(now):
			bad += 1
			print("ПУСТО ", A.rk, " | ", why, " | место ", ok_spot)
		if not fc.is_empty() and hurt.is_empty():
			print("ОБЕЩАЛ УРОН ", A.rk, " ", fc.size())
		print(A.rk, ": ", ", ".join(hurt), " | обещано ", fc.keys().map(func(z): return "%s %d-%d" % [z.id, fc[z].lo, fc[z].hi]))
		for k in 3:
			for z in b.men.duplicate():
				if not z.dead:
					z.act = 1
					b.upkeep(z)
					b.finish_turn(z)
			b.new_round()
		var ai: Dictionary = Hero.plan(b, e, A, b.route(e)) if not e.dead and b.blocked(e, A) == "" else {}
		b.free()
	print("часть %d: способностей %d, пустых %d" % [part, L.size(), bad])

## облик демона держится ровно столько ходов, сколько обещано, и проходит сам: --hero demon
func demon() -> void:
	for n in 40:
		var b := Battle.new()
		b.fast = true
		b.ground_plan = {kind = "meadow", w = 7, h = 12, stones = {}, pools = {}, cover = {}, high = {}}
		b.setup(["hero_mag_sosud_demona", "op_latnik", "velikan", "luchnik"], ["ub_nindzya", "op_latnik", "vedun", "skelet_voin", "velikan"].slice(0, 2 + n % 4), n)
		var e = b.men.filter(func(q): return q.id == "hero_mag_sosud_demona")[0]
		for q in b.men:
			q.mx *= 30
			q.hp = q.mx
		b.cur = e
		e.act = 1
		var A: Dictionary = e.u.ab.filter(func(z): return z.n == "Облик демона")[0]
		b.perform(e, A, e, e.c)
		b.finish_turn(e)
		var mine: bool = e.ally
		var k := 0
		while k < 9 and e.h.has("form") and not e.dead:
			k += 1
			b.new_round()
			for q in b.order():
				if not q.dead:
					b.turn(q)
		print("демон был в облике ходов: ", k, " жив ", not e.dead, " сторона та же ", e.ally == mine, " ", e.id, " бьёт с ", e.u.range)
		b.free()

func shots(a: Array) -> void:
	var big: bool = a[1] == "giantshots"  # шаманы и мамонты: у каждой способности последний, кто ею владеет
	var L := (tall() if big else list()).filter(func(z): return z[1].R.m == "act" and (a.size() < 6 or z[1].get("rk", "").contains(a[5]) or z[0].contains(a[5]) or D.units[z[0]].tree == a[5]))
	var part := int(a[3])
	var parts := int(a[4])
	Engine.max_fps = 60
	for i in L.size():
		if i % parts != part:
			continue
		var id: String = L[i][0]
		var A: Dictionary = L[i][1]
		S.fresh("hero_paladin", false, 12)
		main.battle([id, "op_opolchenets", "luchnik", "skelet"].map(func(k): return S.man(k)), ["volk", "op_latnik", "luchnik", "skelet_voin", "velikan"], {field = "meadow", seed = 5, title = "Бой"}, func(_w, _b): pass)
		await get_tree().create_timer(0.7).timeout
		var b = main.bt
		b.auto = false
		for k in ["stones", "cover", "pools", "high"]:
			b[k].clear()
		b.all = []
		var e = b.men.filter(func(q): return q.id == id)[0]
		var m: Array = b.men.filter(func(q): return q.ally and q != e and q.by == null)
		var f: Array = b.men.filter(func(q): return not q.ally)
		var o := Vector2i(b.COLS - 6 + (b.COLS & 1), b.ROWS / 2 - 6 + (b.ROWS / 2 & 1))
		place(b, [[e, Vector2i(6, 6) + o], [m[0], Vector2i(4, 6) + o], [m[1], Vector2i(5, 7) + o], [m[2], Vector2i(8, 8) + o], [f[0], Vector2i(7, 5) + o], [f[1], Vector2i(8, 4) + o], [f[2], Vector2i(5, 3) + o], [f[3], Vector2i(8, 6) + o], [f[4], Vector2i(10, 2) + o]])
		e.f = 1
		b.cur = e
		e.act = 1
		for q in b.men:
			q.vis = 1.0
			q.hp = roundi(q.mx * 0.7)
		if A.R.get("pw", "") in ["ghost", "raise", "raiseally"]:
			b.die(m[0], null)
			await get_tree().create_timer(0.5).timeout
		if A.R.get("pw", "") == "golem" and A.R.has("merge"):
			for k in 2:
				b.spawn("skelet", Vector2i(3, 7) + o, true, 0, e)
		e.souls = 3
		e.h.bones = 8
		e.h.past = {c = Vector2i(2, 8) + o, hp = e.mx, t = 0.0}
		b.snaps = {e: [{t = 0.0, z = {f[0]: {c = Vector2i(9, 7) + o, hp = 20, st = []}}}]}
		var q = null if A.aim == "self" else f[0] if A.aim == "blow" else f[1]
		if Hero.wants(A):
			var l: Array = Hero.cells(b, e, A, q)
			if l.size():
				l.sort_custom(func(x, y): return Battle.dist(x, e.c) < Battle.dist(y, e.c))
				e.h.pick = {cell = l[mini(3, l.size() - 1)], cell2 = l[-1]}
		if big:
			q = null if A.aim == "around" or A.has("me") else m[0] if A.has("ally") else f[1] if A.R.get("pw", "") in ["snow", "charge"] else f[0]
			if A.has("dash"):
				place(b, [[f[0], Vector2i(9, 7) + o]])
			m[0].done = A.R.get("pw", "") == "encore"
			if A.R.get("pw", "") == "flip":  # бросок виден только на том, кто пережил удар
				q = f[1]
				place(b, [[f[0], Vector2i(3, 5) + o], [f[1], Vector2i(8, 6) + o], [m[0], Vector2i(9, 9) + o]])
				q.hp = q.mx
		if big and Hero.wants(A) and q:
			var l: Array = Hero.cells(b, e, A, q)
			if l.size():
				e.h.pick = {cell = l[l.size() / 2]}
		b.speed = 0.6
		b.perform(e, A, q, q.c if q else e.c)
		var t0: float = b.clk
		var im: Array = []
		var next := 250.0
		while im.size() < 8 and is_instance_valid(b):
			await RenderingServer.frame_post_draw
			if b.clk - t0 >= next:
				var s := get_viewport().get_texture().get_image()
				var k: float = s.get_width() / get_viewport().get_visible_rect().size.x
				var p: Vector2 = b.get_global_transform_with_canvas() * b.xy(Vector2i(6, 5) + o) * k
				var z: float = b.get_global_transform_with_canvas().get_scale().x * k
				im.append(s.get_region(Rect2i(int(p.x - 190 * z), int(p.y - 210 * z), int(380 * z), int(380 * z)).intersection(Rect2i(Vector2i.ZERO, s.get_size()))))
				next += 230.0
		var w: int = im[0].get_width()
		var h: int = im[0].get_height()
		var out := Image.create(w * 4, h * 2, false, im[0].get_format())
		for k in im.size():
			out.blit_rect(im[k], Rect2i(0, 0, w, h), Vector2i(k % 4 * w, k / 4 * h))
		out.save_png(a[2] + "%03d_%s.png" % [i, A.R.get("pw", "") if not big else id])
		print("%03d %s" % [i, A.n])

## прокачка героя по случайной ветке, его окно и старое сохранение
func grow(dir: String) -> void:
	for h in ["hero_mag", "hero_paladin", "hero_luchnik", "hero_skelet"]:
		S.fresh(h, false, 12)
		var f: Dictionary = S.hero()
		main.sel = S.g.squad.find(f)
		for k in 6:
			var ks: Array = D.kids_of(f.id)
			main.go("up")
			main.up_pick = ks[0] if ks.size() else ""
			await get_tree().create_timer(0.35).timeout
			get_viewport().get_texture().get_image().save_png(dir + "%s_%d_up.png" % [h, k])
			main.go("squad")
			main.sel = S.g.squad.find(f)
			await get_tree().create_timer(0.35).timeout
			get_viewport().get_texture().get_image().save_png(dir + "%s_%d_sq.png" % [h, k])
			if ks.is_empty():
				break
			print(h, " ", k, ": ", ks, " опыт ", S.need(f.id))
			f.xp = 999
			S.promote(f, ks.pick_random())
	S.fresh("hero_paladin", false, 12)
	S.hero().id = "hero_paladin_3"
	S.hero().xp = 1
	S.save()
	print("старое сохранение: ", S.load_game(), " ", S.hero().id, " опыт ", S.hero().xp, " ОЗ ", S.hero().hp, "/", S.hero().max)

## маги воды на реке и на лугу, демоны: --hero water папка/ [river|swamp|meadow|demon]
func water(dir: String, kind: String) -> void:
	Engine.max_fps = 60
	var demon := kind == "demon"
	var stab := kind == "stab"
	S.fresh("hero_paladin", false, 12)
	main.battle(["lov_titanov" if stab else "hero_mag_sosud_demona" if demon else "hero_mag_okean", "op_opolchenets", "hero_mag_zemletryaseniya", "hero_mag_prilivy"].map(func(k): return S.man(k)), ["volk", "op_latnik", "luchnik", "skelet_voin", "velikan"], {field = "meadow" if demon or stab else kind, seed = 5, title = "Бой"}, func(_r): pass)
	await get_tree().create_timer(0.8).timeout
	var b = main.bt
	b.auto = false
	b.all = []
	var e = b.men.filter(func(q): return q.id == ("lov_titanov" if stab else "hero_mag_sosud_demona" if demon else "hero_mag_okean"))[0]
	var p = b.men.filter(func(q): return q.id == "hero_mag_prilivy")[0]
	var m: Array = b.men.filter(func(q): return q.ally and q != e and q != p)
	var f: Array = b.men.filter(func(q): return not q.ally)
	var o := Vector2i(b.COLS, b.ROWS / 2)
	var spot := func(c: Vector2i) -> Vector2i: return b.closest(Vector2i(c.x + ((c.x + c.y) & 1), c.y), 4)
	for q in b.men:
		q.c = Vector2i(-50, -50 - q.uid * 2)
	for z in [[e, 0, 2], [p, -3, 3], [m[0], 2, 3], [m[1], -2, 4], [f[0], 0, -2], [f[1], 3, -2], [f[2], -3, -3], [f[3], -2, -2], [f[4], 2, -4]]:
		place(b, [[z[0], spot.call(o + Vector2i(z[1], z[2]))]])
	for q in b.men:
		q.vis = 1.0
		q.f = 1 if q.ally else -1
		q.hp = roundi(q.mx * 0.8)
	b.cur = e
	b.speed = 0.7
	var ab := func(q, n: String) -> Dictionary: return q.u.ab.filter(func(A): return A.n == n)[0]
	var jobs: Array
	if demon:
		jobs = [["облик", e, ab.call(e, "Облик демона"), null, 6, 260.0], ["ярость", e, {}, null, 6, 260.0]]
	elif stab:
		for z in [[f[0], 0], [f[1], -1], [f[2], 1]]:
			place(b, [[z[0], e.c + Vector2i(2, 0) if z[1] == 0 else e.c + Vector2i(1, z[1])]])
		jobs = [["сбоку", e, {}, f[0], 8, 90.0], ["вверх", e, {}, f[1], 8, 90.0], ["вниз", e, {}, f[2], 8, 90.0]]
	else:
		jobs = [["хлыст", e, {}, f[0], 8, 170.0], ["хлыст2", p, {}, f[3], 8, 170.0], ["разлив", e, ab.call(e, "Разлив"), null, 8, 260.0], ["хлыст3", p, {}, f[0], 8, 170.0], ["волна", e, ab.call(e, "Великая волна"), f[0], 8, 220.0], ["молот", m[1], {}, f[2], 8, 120.0], ["вода", p, ab.call(p, "Живая вода"), null, 8, 240.0]]
	for j in jobs:
		b.cur = j[1]
		j[1].act = 1
		j[1].mv = 4
		print(j[0], " было: ", b.men.map(func(q): return "%s%d" % [q.id.substr(0, 9), q.hp]))
		if j[0] == "ярость":
			j[1].done = false
			b.turn(j[1])
		else:
			b.perform(j[1], j[2], j[3], j[3].c if j[3] else j[1].c)
		var t0: float = b.clk
		var im: Array = []
		var next := 300.0
		while im.size() < j[4]:
			await RenderingServer.frame_post_draw
			if b.clk - t0 >= next:
				var s := get_viewport().get_texture().get_image()
				im.append(s.get_region(Rect2i(0, int(s.get_height() * 0.14), s.get_width(), int(s.get_height() * 0.62))))
				next += j[5]
		var w: int = im[0].get_width()
		var h: int = im[0].get_height()
		var out := Image.create(w * 4, h * ceili(im.size() / 4.0), false, im[0].get_format())
		for k in im.size():
			out.blit_rect(im[k], Rect2i(0, 0, w, h), Vector2i(k % 4 * w, k / 4 * h))
		out.save_png(dir + kind + "_" + str(jobs.find(j)) + ".png")
		await get_tree().create_timer(1.6).timeout
		print(j[0], " стало: ", b.men.map(func(q): return "%s%d" % [q.id.substr(0, 9), q.hp]), " облик ", e.id, " ход ", b.moves(e))

## лента ходов: провести пальцем влево и вправо, потом подождать, пока вернётся сама. bash tools/run.sh --hero tape папка/
func tape(dir: String) -> void:
	S.fresh("hero_paladin", false, 12)
	main.battle(["hero_paladin", "op_opolchenets", "luchnik", "skelet"].map(func(k): return S.man(k)), ["volk", "op_latnik", "luchnik", "skelet_voin"], {field = "meadow", seed = 5, title = "Бой"}, func(_r): pass)
	await get_tree().create_timer(2.5).timeout
	var shot := func(n: String) -> void:
		var s := get_viewport().get_texture().get_image()
		s.get_region(Rect2i(0, 0, s.get_width(), int(s.get_height() * 0.16))).save_png(dir + "tape_" + n + ".png")
	var w := Vector2(get_viewport().get_visible_rect().size)
	var r: Dictionary = main.hits.filter(func(h): return h.get("scroll", "") == "tape")[0]
	var y: float = (main.get_global_transform_with_canvas() * r.r.get_center()).y
	shot.call("0")
	for v in [-1, 1]:
		var p := Vector2(w.x / 2 - v * w.x * 0.3, y)
		var q := InputEventMouseButton.new()
		q.button_index = MOUSE_BUTTON_LEFT
		q.pressed = true
		q.position = p
		Input.parse_input_event(q)
		for i in 12:
			await get_tree().process_frame
			var m := InputEventMouseMotion.new()
			m.button_mask = MOUSE_BUTTON_MASK_LEFT
			m.relative = Vector2(v * w.x * 0.05, 0)
			p += m.relative
			m.position = p
			Input.parse_input_event(m)
		await get_tree().create_timer(0.1).timeout
		shot.call("left" if v < 0 else "right")
		q = q.duplicate()
		q.pressed = false
		q.position = p
		Input.parse_input_event(q)
		print("сдвиг ", main.tape_o if "tape_o" in main else "?")
		await get_tree().create_timer(5.2).timeout
	shot.call("back")

## настоящий бой: автобой до нужного хода мага, потом «Откат времени». Печатает, кто где был и куда вернулся. --hero back папка/
func back(dir: String) -> void:
	S.fresh("hero_paladin", false, 12)
	main.battle(["hero_mag_minuvshee", "op_latnik", "op_opolchenets", "luchnik", "medved"].map(func(k): return S.man(k)), ["volk", "op_latnik", "luchnik", "op_latnik", "velikan"], {field = "meadow", seed = 5, title = "Бой"}, func(_r): pass)
	await get_tree().create_timer(0.3).timeout
	var b = main.bt
	var e = b.men.filter(func(q): return q.id == "hero_mag_minuvshee")[0]
	for q in b.men:
		q.mx *= 4
		q.hp = q.mx
	b.auto = true
	b.speed = 2.0
	var A: Dictionary = e.u.ab.filter(func(z): return z.R.get("pw", "") == "rewind")[0]
	e.cd[A.n] = 99
	while not (e.turns >= 4 and b.cur == e) and not e.dead and not b.ended:
		var l: Array = b.order()
		if e.turns == 3 and b.cur != e and (l.is_empty() or l[0] == e):  # следующий ход мага: дальше решает проверка
			b.auto = false
		await get_tree().process_frame
	print("дождались: ходов мага ", e.turns, " круг ", b.round_, " жив ", not e.dead)
	b.auto = false
	b.speed = 1.0
	while not b.waiting:
		await get_tree().process_frame
	e.cd.erase(A.n)
	var Z: Dictionary = b.snaps[e][0].z
	print("ход мага ", e.turns, ", снимков боя ", b.rew.l.size(), ", причина отказа: «", b.blocked(e, A, null), "»")
	for q in b.men:
		print("  сейчас ", q.id, " ", q.c, " ОЗ ", q.hp, "  было ", Z[q].c if Z.has(q) else "-", " ", Z[q].hp if Z.has(q) else "-")
	b.chosen.emit({t = "use", A = A, q = null, c = e.c})
	var t0: float = b.clk
	for i in 10:
		while b.clk < t0 + 250 + i * 290:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(dir + "back_%d.png" % i)
	while b.cur == e and not b.waiting:  # до того, как походит кто-то ещё
		await get_tree().process_frame
	for q in b.men:
		if Z.has(q):
			print("  стало ", q.id, " ", q.c, " ОЗ ", q.hp, "  ", "верно" if q.c == Z[q].c and q.hp == Z[q].hp and q.at == b.xy(q.c) else "НЕ ТАК")

## сколько вода отнимает у видеокарты: мс на кадр воды и самый долгий кадр игры. bash tools/run.sh --hero gpu (с окном)
func gpu() -> void:
	S.fresh("hero_paladin", false, 12)
	main.battle(["hero_mag_okean", "op_opolchenets", "luchnik", "skelet"].map(func(k): return S.man(k)), ["volk", "op_latnik", "luchnik", "skelet_voin", "velikan"], {field = "meadow", seed = 5, title = "Бой"}, func(_r): pass)
	await get_tree().create_timer(2.0).timeout
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var b = main.bt
	var e = b.men.filter(func(q): return q.id == "hero_mag_okean")[0]
	for d in [Vector2(1, 0), Vector2(0, -1), Vector2(0, 1), Vector2(0.86, -0.5), null]:
		if d:
			Sea.wave(b, b.xy(e.c), d, 300.0)
		else:
			Sea.geyser(b, b.xy(e.c), 1100.0, 120.0)
		var s = b.get_children().filter(func(q): return q is Sea)[-1]
		var out: Array = []
		for w in [0.45, 1.0, 1.7]:  # поднимается, катится, рушится
			while b.clk - s.t0 < w * 1000 * (0.6 if d == null else 1.0):
				await get_tree().process_frame
			s.set_process(false)
			b.running = false
			var ms: Array = []
			for v in [null, s.view, s.bed]:
				var more: Array = []
				if v:
					v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
					for q in v.get_children().filter(func(q): return q is ColorRect and q.visible):
						for k in 59:  # 60 слоёв одной и той же воды: иначе на быстрой видеокарте цена не видна
							more.append(q.duplicate())
							v.add_child(more[-1])
				for k in 10:
					await RenderingServer.frame_post_draw
				var t := Time.get_ticks_usec()
				for k in 20:
					await RenderingServer.frame_post_draw
				ms.append((Time.get_ticks_usec() - t) / 20000.0)
				if v:
					v.render_target_update_mode = SubViewport.UPDATE_DISABLED
				for q in more:
					q.free()
			out.append("волна %.3f след %.3f" % [(ms[1] - ms[0]) / 60, (ms[2] - ms[0]) / 60])
			b.running = true
			s.set_process(true)
		print("куда ", d, " полотно ", s.view.size, " ", s.bed.size, ": ", " | ", " | ".join(out))
		while is_instance_valid(s):
			await get_tree().process_frame

## сколько мс занимает кадр игры, пока идёт способность: обычный кадр, средний и пять худших. --hero cost кто способность (с окном)
func cost(id: String, name_: String) -> void:
	S.fresh("hero_paladin", false, 12)
	main.battle([id, "op_opolchenets", "luchnik", "skelet"].map(func(k): return S.man(k)), ["volk", "op_latnik", "luchnik", "skelet_voin", "velikan"], {field = "meadow", seed = 5, title = "Бой"}, func(_r): pass)
	await get_tree().create_timer(3.0).timeout
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var b = main.bt
	var e = b.men.filter(func(q): return q.id == id)[0]
	var f: Array = b.men.filter(func(q): return not q.ally)
	var o: Vector2i = e.c
	for i in f.size():
		f[i].mx *= 9
		f[i].hp = f[i].mx
	place(b, [[f[0], b.closest(o + Vector2i(0, -2), 4)], [f[1], b.closest(o + Vector2i(2, -4), 4)]])
	b.cur = e
	e.act = 1
	var A: Dictionary = e.u.ab.filter(func(z): return z.n == name_)[0]
	for go_ in 2:
		var run := func(ms: float) -> Array:
			var l: Array = []
			var t0: float = b.clk
			var t := Time.get_ticks_usec()
			while b.clk < t0 + ms:
				await get_tree().process_frame
				var n := Time.get_ticks_usec()
				l.append([(n - t) / 1000.0, int(b.clk - t0)])
				t = n
			return l
		var calm: Array = await run.call(1000.0)
		b.perform(e, A, null if A.aim == "self" else f[0], e.c if A.aim == "self" else f[0].c)
		var l: Array = await run.call(3600.0)
		var mean := func(x: Array) -> float: return x.reduce(func(m, q): return m + q[0], 0.0) / x.size()
		var bad := l.duplicate()
		bad.sort_custom(func(x, y): return x[0] > y[0])
		print(name_, " раз ", go_ + 1, ": обычный кадр %.2f, при способности %.2f, худшие " % [mean.call(calm), mean.call(l)], bad.slice(0, 5).map(func(q): return "%.1f на %d" % q))
		e.used.clear()
		e.cd.clear()
		e.act = 1

## Крестьянин и стог: --hero hay папка/ (картинки, если есть окно). Кнопка, три броска, пустой стог, ход компьютера
func hay(a: Array) -> void:
	S.fresh("hero_paladin", false, 12)
	main.battle([S.man("kr_krestyanin")], ["op_latnik", "kr_krestyanin"], {field = "meadow", seed = 5, title = "Бой"}, func(_a, _b): pass)
	await get_tree().create_timer(0.4).timeout
	var b = main.bt
	b.ended = true
	b.auto = false
	for k in ["stones", "cover", "pools", "high"]:
		b[k].clear()
	var e = b.men.filter(func(m): return m.ally)[0]
	var f: Array = b.men.filter(func(m): return not m.ally)
	place(b, [[e, Vector2i(5, 5)], [f[0], Vector2i(9, 5)], [f[1], Vector2i(9, 9)]])
	e.f = 1
	for m in b.men:
		m.mx = 500
		m.hp = 500
		m.vis = 1.0
	print("без стога кнопок: ", b.acts(e).size())
	b.stones[Vector2i(3, 5)] = "hay"
	Hay.setup(b)
	var A: Dictionary = b.acts(e)[0]
	var pics: bool = DisplayServer.get_name() != "headless"
	for i in 4:
		e.act = 1
		e.mv = 0
		var w: Dictionary = b.route(e)
		print("бросок %d: кнопок %d, место %s, осталось %d, ОЗ врага %d, промах %.2f" % [i + 1, b.acts(e).size(), b.spot(e, A, f[0].c, w), Hay.left(b, Vector2i(3, 5)), f[0].hp, b.sum(f[0], "blind")])
		if b.acts(e).is_empty():
			break
		await b.perform(e, A, f[0], f[0].c)
	b.hay.clear()
	b.stones[Vector2i(8, 8)] = "hay"
	f[1].act = 1
	f[1].mv = 3
	var ai: Dictionary = Hero.plan(b, f[1], f[1].u.ab[0], b.route(f[1])) if b.acts(f[1]).size() else {}
	print("компьютер: ", "кинет, оценка %.2f, с клетки %s" % [ai.s, ai.c] if ai.size() else "не хочет")
	if pics:
		var im: Array = []
		var t0: float = b.clk
		while im.size() < 6 and b.clk - t0 < 16000:
			await RenderingServer.frame_post_draw
			var r: Array = Hay.idle(b, e)
			if r.size() and r[0] in [1, 3, 4, 5, 6, 8] and (im.is_empty() or im[-1][0] != r[0]):
				var s := get_viewport().get_texture().get_image()
				var z: float = b.get_global_transform_with_canvas().get_scale().x * s.get_width() / get_viewport().get_visible_rect().size.x
				var p: Vector2 = b.get_global_transform_with_canvas() * b.xy(Vector2i(4, 5)) * s.get_width() / get_viewport().get_visible_rect().size.x
				im.append([r[0], s.get_region(Rect2i(int(p.x - 80 * z), int(p.y - 110 * z), int(160 * z), int(140 * z)))])
		if im.size():
			var out := Image.create(im[0][1].get_width() * im.size(), im[0][1].get_height(), false, im[0][1].get_format())
			for i in im.size():
				out.blit_rect(im[i][1], Rect2i(Vector2i.ZERO, im[i][1].get_size()), Vector2i(i * im[0][1].get_width(), 0))
			out.save_png(a[2] + "rake.png")

## всадники: с какого расстояния работает рывок и где конь встаёт, если за врагом вода, топь или камень
func ride() -> void:
	var bad := 0
	for z in list():
		var A: Dictionary = z[1]
		if A.R.get("pw", "") != "charge":
			continue
		for kind in ["meadow", "river", "swamp"]:
			var out: Array = []
			for d in range(1, 8):
				var Z := board(z[0])
				var b: Battle = Z[0]
				var e: Battle.F = Z[1]
				var q: Battle.F = Z[3][1]
				var w: Battle.F = Z[3][4]
				for x in b.men:
					if x != e and x != q and x != w:
						place(b, [[x, Vector2i(x.uid % 7 * 2, 0)]])
				b.ground_plan.kind = kind
				place(b, [[e, Vector2i(1, 7)], [q, Vector2i(1 + d * 1, 7 - d)], [w, Vector2i(13, 1)]])
				if kind != "meadow":
					for k in 7:
						for c in [Vector2i(2 + d + k, 6 - d - k), Vector2i(1 + d + 2 * k + 2, 7 - d)]:
							if b.inside(c) and c != w.c:
								b.pools[c] = 1
				e.mv = 0
				var way := b.route(e)
				if b.spot(e, A, q.c, way) == null:
					out.append("%d нельзя" % d)
					b.free()
					continue
				var hp := q.hp
				var l: Variant = b.lane(e.c, q.c)
				if l != null and l.size():
					b.walk(e, l, true)
				b.perform(e, A, q, q.c)
				var wet: bool = b.pools.has(e.c)
				bad += int(wet)
				out.append("%d −%d%s" % [d, hp - q.hp, " В ВОДЕ" if wet else " за врага" if e.c.y < 7 - d else ""])
				b.free()
			print(z[0].trim_prefix("hero_"), " ", kind, ": ", ", ".join(out))
	print("встали в воду или топь: ", bad)

## шаманы и мамонты: --hero giants — каждая способность в деле, числа до и после
func giants() -> void:
	var bad := 0
	for id in D.units:
		if not D.units[id].tree in ["elder", "mammoth", "gods"]:
			continue
		for A in D.units[id].ab:
			var Z := board(id)
			var b = Z[0]
			var e = Z[1]
			var m: Array = Z[2]
			var f: Array = Z[3]
			b.fallen.clear()
			for z in b.men:
				z.hp = roundi(z.mx * 0.5)
				z.st = []
			if A.R.m == "pass" or A.R.m == "hit" and D.units[id].tree == "gods":
				var t0 := "%s" % A.n
				if D.units[id].tree == "gods":
					t0 += " " + await silent(b, e, A, m, f)
				if A.R.has("cover"):
					place(b, [[e, Vector2i(6, 6)], [m[0], Vector2i(4, 6)], [m[1], Vector2i(5, 7)], [m[2], Vector2i(5, 5)], [f[2], Vector2i(12, 6)]])
					var got := []
					for z in m:
						var h0: int = z.hp
						b.hit_on(f[2], z, {strike = 1, x = 1.0})
						got.append("%s %s −%d" % [z.id, "закрыт" if b.bulwark(f[2], z) else "открыт", h0 - z.hp])
					t0 += " стрела по стоящим сзади: %s" % [got]
				elif A.R.has("iron"):
					t0 += " меч %s чары %s" % [b.calc(f[1], e, {strike = 1}), b.calc(f[1], e, {strike = 1, flat = 50})]
				elif A.R.has("breaker"):
					t0 += " по щитнику %s" % [b.calc(e, f[1], {strike = 1})]
				print(id, " | ", t0)
				b.free()
				continue
			var q = f[1]
			if A.aim == "around" or A.has("me"):
				q = null
			elif A.has("ally"):
				q = m[0]
				m[0].done = A.R.get("pw", "") == "encore"
				m[1].st = [{i = "poison", n = 2, v = {flat = 5}, by = f[0], t = 0.0, fresh = false}]
				m[0].st = m[1].st.duplicate()
			elif A.R.get("pw", "") == "charge":
				place(b, [[e, Vector2i(2, 6)], [f[1], Vector2i(6, 6)], [f[2], Vector2i(8, 6)], [m[0], Vector2i(3, 9)], [m[1], Vector2i(5, 9)], [f[0], Vector2i(9, 3)], [f[3], Vector2i(3, 3)]])
			elif A.R.get("pw", "") in ["flip", "gust"] or D.units[id].tree == "gods" and A.aim == "blow":
				place(b, [[f[1], Vector2i(8, 6)], [f[0], Vector2i(7, 5)], [f[2], Vector2i(9, 3)], [f[3], Vector2i(3, 5)], [m[0], Vector2i(4, 10)], [m[1], Vector2i(8, 10)]])
			var why: String = b.blocked(e, A, q)
			var at_: Variant = null if q == null else b.spot(e, A, q.c, b.route(e))
			var fc: Dictionary = load("res://scripts/forecast.gd").of(b, e, A, q, e.c, q.c if q else e.c)
			var was := {}
			for z in b.men:
				was[z] = [z.hp, z.c]
			b.perform(e, A, q, q.c if q else e.c)
			var l := []
			for z in was:
				if z.hp != was[z][0] or z.c != was[z][1] or z.st.size():
					l.append("%s%s %+d %s %s%s" % ["" if b.foe(z, e) else "свой ", z.id, z.hp - was[z][0], "" if z.c == was[z][1] else "%s→%s" % [was[z][1], z.c], z.st.map(func(s): return [s.i, s.n, s.v]), " ходит снова" if A.R.get("pw", "") == "encore" and z == q and not z.done else ""])
			if why != "" or q and at_ == null or l.is_empty() and A.R.get("pw", "") != "snow":
				bad += 1
				print("НЕ СРАБОТАЛО ", id, " ", A.n, " ", why, " ", at_)
			print(id, " | ", A.n, " | ", "; ".join(l), " | обещано ", fc.keys().map(func(z): return "%s %d-%d" % [z.id, fc[z].lo, fc[z].hi]), " cd ", e.cd)
			if A.R.get("pw", "") == "snow":
				for k in 3:
					for z in f:
						if not z.dead and b.dist(z.c, q.c) <= int(A.area):
							var h0: int = z.hp
							var lost: bool = await b.upkeep(z)
							print("   ход ", k + 1, " ", z.id, " −", h0 - z.hp, " осталось ходить ", z.mv, " пропуск ", lost)
							b.finish_turn(z)
					b.new_round()
			b.free()
	await later_gods()
	print("великаны, ошибок ", bad)
## то, что работает у богов само: что стало с врагом
func silent(b, e, A: Dictionary, m: Array, f: Array) -> String:
	var q = f[1]
	q.hp = q.mx
	if A.R.has("halt"):
		place(b, [[e, Vector2i(6, 6)], [q, Vector2i(8, 6)], [f[0], Vector2i(12, 10)], [f[2], Vector2i(12, 2)], [f[3], Vector2i(13, 7)], [f[4], Vector2i(1, 1)]])
		return "остановил %s −%d, второй раз %s, волк вдали %s" % [b.Gods.halt(b, q), q.mx - q.hp, b.Gods.halt(b, q), b.Gods.halt(b, f[0])]
	if A.R.has("goldblood"):
		var d0: float = b.armor(e)
		e.hp = int(e.mx * 0.3)
		place(b, [[q, Vector2i(8, 6)]])
		b.hit_on(q, e, {strike = 1, x = 1.0})
		return "броня %s→%s, ударивший −%d" % [d0, b.armor(e), q.mx - q.hp]
	if A.R.has("dazzle"):
		place(b, [[q, Vector2i(8, 6)]])
		var n := 0
		for i in 400:
			e.hp = e.mx
			b.round_ += 1
			n += int(b.hit_on(q, e, {strike = 1, x = 1.0}) <= 0)
		return "мимо %d%%" % (n / 4)
	if A.R.has("execute"):
		q.hp = int(q.mx * 0.15)
		b.on_hit(e, q, 0, 5)
		return "добит %s" % q.dead
	b.on_hit(e, q, 0, 5)
	return "яд %s" % [q.st.map(func(s): return [s.i, s.n, s.v])]
## отложенное у богов: час, молния, латы, раскол камня, щит
func later_gods() -> void:
	var Z := board("golos_roka")
	var b = Z[0]
	var f: Array = Z[3]
	var q = f[1]
	for z in f:
		z.hp = z.mx
	b.add_st(q, [["mark", 3, {bell = 85, crowd = 40}]], Z[1])
	await b.upkeep(q)
	print("час: ", f.map(func(z): return "%s −%d" % [z.id, z.mx - z.hp]), " метка осталась ", b.sum(q, "bell") > 0)
	b.free()
	Z = board("kuyushchiy_molnii")
	b = Z[0]
	f = Z[3]
	b.add_st(Z[2][0], [["up", 2, {zap = 35}]], Z[1])
	place(b, [[f[0], Vector2i(8, 4)], [f[1], Vector2i(9, 5)], [Z[2][0], Vector2i(7, 3)]])
	var h: int = f[1].hp
	b.on_hit(Z[2][0], f[0], 0, 5)
	print("молния: сосед −", h - f[1].hp)
	b.add_st(Z[2][1], [["shield", 2, {soak = 1, soakhp = 70}]], Z[1])
	h = Z[2][1].hp
	b.hurt(Z[2][1], 50, f[0], "")
	print("латы: −", h - Z[2][1].hp, " осталось ", Z[2][1].h.get("soak", 0))
	var c0: Array = b.calc(Z[1], f[1], {x = 1.0, flat = 80, shatter = 120})
	b.add_st(f[1], [["stone", 1, {stun = 1, inn = -0.5, keep = 1}]], Z[1])
	print("стрела: ", c0, " по камню ", b.calc(Z[1], f[1], {x = 1.0, flat = 80, shatter = 120}))
	b.free()
func tall() -> Array:
	var l := {}
	for id in D.units:
		if D.units[id].tree in ["elder", "mammoth", "gods"]:
			for A in D.units[id].ab:
				l[A.n] = [id, A]
	return l.values()
