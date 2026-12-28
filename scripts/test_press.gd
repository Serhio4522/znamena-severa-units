extends Node
## Каждая способность «по нажатию» нажимается в настоящем бою так, как это делает игрок: значок внизу, потом цель, потом клетка.
## bash tools/run.sh --press [часть] [частей] [начало имени бойца: hero_, lov_ …]
var main: Node

func until(ok: Callable, sec: float) -> bool:
	var t := Time.get_ticks_msec()
	while not ok.call():
		if Time.get_ticks_msec() - t > sec * 1000:
			return false
		await get_tree().process_frame
	return true
func state(b) -> String:
	return str([b.men.map(func(q): return [q.uid, q.hp, q.c, q.st.map(func(s): return s.i), q.h.get("soak", 0), q.qi, q.id]), b.zones.size(), b.walls.size(), b.fallen.size(), b.traps.size(), b.gases.size(), b.fires.size(), b.gold])
func put(b, q, c: Vector2i) -> void:
	q.c = c
	q.at = b.xy(c)
	q.mt = -1
	q.born = -9999

## снимок боя: --press look файл.png свои,через,запятую враги поле [зерно]. Первый из своих ходит и стоит в середине
func look(a: Array) -> void:
	S.opt.sound = false
	S.fresh("hero_paladin", false, 12)
	S.opt.near = a.size() < 8
	main.battle(Array(a[3].split(",")).map(func(k): return S.man(k)), Array(a[4].get_slice("+", 0).split(",")), {field = a[5], seed = int(a[6]) if a.size() > 6 else 5, wing = Array(a[4].get_slice("+", 1).split(",")) if "+" in a[4] else []}, func(_w, _b): pass)
	var b: Battle = main.bt
	for q in b.men:
		q.qi = 9 if q == b.men[0] else 0
	await until(func(): return b.waiting, 20)
	var o := Vector2i(b.COLS, b.ROWS / 2)
	var n := [0, 0]
	for q in b.men:
		if q.by == null and b.wing.is_empty():
			var k := int(q.ally)
			var z: Array = ([[-3, -3], [1, -3], [3, -1], [-4, -2], [0, -4], [4, -4]] if k == 0 else [[0, 0], [-3, 1], [3, 1], [1, 3], [-2, 2], [4, 2]])[n[k] % 6]
			var c := o + Vector2i(z[0], z[1])
			n[k] += 1
			q.c = Vector2i(-50, -50 - q.uid * 2)
			put(b, q, b.closest(Vector2i(c.x + ((c.x + c.y) & 1), c.y), 8))
		q.vis = 1.0
	b.way = b.route(b.cur)
	main.okey = ""
	await get_tree().create_timer(1.2).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(a[2])
	get_tree().quit()

func run(a: Array) -> void:
	if a[1] == "look":
		await look(a)
		return
	if a[1] == "siege":
		siege(int(a[2]), int(a[3]))
		get_tree().quit()
		return
	if a[1] == "wounds":
		wounds()
		get_tree().quit()
		return
	if a[1] == "exit":
		await leave_check(int(a[2]), int(a[3]), a[4] if a.size() > 4 else "")
		return
	if a[1] == "engine":
		await engine_check(int(a[2]), int(a[3]))
		return
	if a[1] == "trio":
		await trio_check(a[2], a[3] if a.size() > 3 else "")
		return
	if a[1] == "card":
		await card(a[2])
		return
	var part := int(a[1])
	var parts := int(a[2])
	var pre: String = a[3] if a.size() > 3 else "hero_"
	S.opt.sound = false
	var L: Array = []
	var seen := {}
	for id in D.units:
		if id.begins_with(pre) and D.units[id].tree != "old" and D.units[id].branch != "machine":
			for A in D.units[id].ab:
				var k: String = A.get("rk", A.n)
				if A.R.m == "act" and not seen.has(k):
					seen[k] = 1
					L.append([id, A, k])
	var bad := 0
	var n := 0
	for i in L.size():
		if i % parts == part:
			n += 1
			var s: String = await press(L[i][0], L[i][1])
			if s:
				bad += 1
				print("НЕ РАБОТАЕТ ", L[i][2], " (", D.units[L[i][0]].name, "): ", s)
	print("часть %d: нажато %d из %d, не работает %d" % [part, n, L.size(), bad])
	get_tree().quit()

func press(id: String, A: Dictionary) -> String:
	S.fresh("hero_paladin", false, 12)
	main.battle([id, "op_opolchenets", "luchnik", "skelet"].map(func(k): return S.man(k)), ["volk", "op_latnik", "uchenik_kolduna", "skelet_voin", "velikan"], {field = "meadow", seed = 5, size = [7, 12]}, func(_w, _b): pass)
	var b: Battle = main.bt
	b.speed = 6.0
	var R: Dictionary = A.R
	var e: Battle.F = b.men.filter(func(q): return q.id == id and q.ally)[0]
	for d in [b.stones, b.cover, b.high, b.pools]:
		d.clear()
	for q in b.men:
		q.qi = 9 if q == e else 0
	if not await until(func(): return b.waiting and b.cur == e, 20):
		return "ход не настал"
	var m: Array = b.men.filter(func(q): return q.ally and q.by == null and q != e)
	var f: Array = b.men.filter(func(q): return not q.ally)
	for q in b.men:
		put(b, q, Vector2i(-50, -50 - q.uid * 2))
	var z := [[e, 6, 6], [m[0], 4, 6], [m[1], 5, 7], [m[2], 8, 8], [f[0], 7, 5], [f[1], 8, 4], [f[2], 5, 3], [f[3], 8, 6], [f[4], 3, 3]]
	if R.has("mage"):
		z[4][1] = 5
		z[4][2] = 3
		z[6][1] = 7
		z[6][2] = 5
	for q in z:
		put(b, q[0], Vector2i(q[1], q[2]))
	for q in b.men:
		q.vis = 1.0
		q.hp = roundi(q.mx * (0.3 if R.has("weakTo") or R.has("tame") or R.has("merc") else 0.6))
	if R.has("grave") or R.has("raise") or R.get("pw", "") in ["ghost", "raise", "raiseally"]:
		b.die(m[0], null)
	match R.get("pw", ""):
		"soulburst": e.souls = 3
		"shed": e.h.bones = 8
		"stepback": e.h.past = {c = Vector2i(2, 8), hp = e.mx, t = 0.0}
		"gift": m[0].cd.x = 1
		"rewind":
			b.new_round()
			Hero.mark(b, e)
			e.act = 1
			f[0].hp -= 5
		"golem":
			if R.has("merge"):
				for k in 2:
					b.spawn("skelet", Vector2i(3, 7), true, 0, e)
	e.mv = 4
	e.act = 1
	b.way = b.route(e)
	main.okey = ""
	main.sel_A = {}
	main.cam.live = false
	await get_tree().process_frame
	var was := state(b)
	main.pick_ability(A)
	if main.sel_A != A:
		return "значок не выбирается: " + str(b.note) + " | " + b.blocked(e, A)
	var l: Array = main.opts.filter(func(o): return o.A == A and not o.why)
	if l.is_empty():
		return "целей нет: " + str(main.opts.filter(func(o): return o.A == A).map(func(o): return o.why))
	main.battle_tap(main.scr_of(b.pos_of(l[0].q) - Vector2(0, 20)))
	for k in 6:
		await get_tree().process_frame
		if not b.waiting or state(b) != was:
			break
		if b.pick_cells.size():
			main.battle_tap(main.scr_of(b.xy(b.pick_cells[0])))
		elif b.arc.size():
			main.battle_tap(main.scr_of(b.xy(b.arc.t)))
	if b.waiting and state(b) == was and e.act == 1:
		return "нажатие не сработало: «%s»" % main.hint_.get("s", b.note)
	await until(func(): return b.waiting or b.ended or b.cur != e, 12)
	if state(b) == was and R.get("pw", "") == "" and not R.has("windup") and not R.has("leap"):
		return "ничего не изменилось"
	return ""

var bad_ := 0
func ok(t: bool, s: String) -> void:
	if not t:
		bad_ += 1
		print("ПЛОХО: ", s)
## бой на троих без картинки. w — третий отряд сбоку, hf и hw — раны охраны и злодея
func three(a: Array, g: Array, w: Array, field: String, sd: int, hf := [], hw := [], wolves := 0) -> Battle:
	var x = Battle.new()
	add_child(x)
	x.fast = true
	x.wing = w
	x.wolves = wolves
	x.ground_plan = Field.plan(field, sd, a.size(), g.size() + w.size())
	x.setup(a, g, sd)
	x.enlist(g, hf, w.size() > 0)
	x.enlist(w, hw)
	x.set_meta("hurt", x.men.filter(func(e): return not e.ally and e.hp < e.mx).size())
	x.over.connect(func(r): x.set_meta("win", r))
	x.start()
	ok(x.has_meta("win"), "бой не кончился %s %s %s" % [a, g, w])
	return x
## siege часть частей: тройные бои случайных отрядов, потом осада на карте от начала до конца
func siege(part: int, parts: int) -> void:
	S.opt.sound = false
	var ids: Array = D.units.keys().filter(func(i): return i != "katapulta" and D.units[i].tier in [1, 2, 3] and D.units[i].tree != "old")
	var W := {"герой": 0, "злодей": 0, "охрана": 0}
	var t0 := Time.get_ticks_msec()
	var n := 0
	var rounds := 0
	while Time.get_ticks_msec() - t0 < 30000:
		n += 1
		var sd: int = n * parts + part + 1
		seed(sd)
		var mk := func(k: int) -> Array:
			var l := []
			for i in k:
				l.append(ids.pick_random())
			return l
		var a: Array = mk.call(randi_range(3, 8))
		var g: Array = mk.call(randi_range(3, 8))
		var w: Array = mk.call(randi_range(3, 8))
		var x := three(a, g, w, "siege" if n % 2 else "ssiege", sd)
		rounds += x.round_
		for e in x.men:
			ok(x.inside(e.c), "боец за краем поля")
		var left := [0, 0]
		for e in x.men:
			if not e.ally and not e.dead and not e.ill and e.life == 0:
				left[int(e.third)] += 1
		if x.get_meta("win", false):
			W["герой"] += 1
			ok(left == [0, 0], "победа, а враги живы %s" % [left])
		else:
			W["охрана" if left[1] > left[0] else "злодей"] += 1
			ok(left != [0, 0], "поражение, а врагов нет")
		x.queue_free()
		remove_child(x)
	print("тройных боёв ", n, ", сильнее оказались ", W, ", кругов в среднем %.1f" % (float(rounds) / n))
	# волки
	var y := three(["op_latnik", "op_latnik", "op_latnik", "luchnik"], ["op_latnik", "op_latnik", "op_latnik"], [], "forest", 5, [], [], 3)
	ok(y.men.any(func(e): return e.third and e.id == "volk") or y.fallen.any(func(e): return e.third) or y.round_ < 3, "волки не пришли")
	print("волки: кругов ", y.round_)
	y.queue_free()
	# ---- карта
	for sd in [part * 10 + 1, part * 10 + 2, part * 10 + 3]:
		S.fresh("hero_paladin", false, sd)
		var c: int = range(S.map.nodes.size()).filter(func(i): return S.map.nodes[i].kind == "castle" and S.g.places[i].guard.size() and S.g.places[i].owner == 0).front() if S.map.nodes.size() else -1
		var v: Dictionary = S.g.foes.filter(func(q): return not q.get("boss")).front()
		var p: Dictionary = S.g.places[c]
		v.army = [v.army[0], "op_latnik", "op_latnik", "op_shchitnik", "op_shchitnik", "luchnik", "luchnik", "op_latnik"]
		v.node = c
		v.next = -1
		v.at = []
		v.erase("siege")
		S.foe_comes(v)
		ok(v.get("siege", false) and p.owner == 0, "осада не началась")
		ok(S.besieger(c) == v, "осаждающий не найден")
		S.chase.think(v)
		ok(v.at.is_empty(), "бросил осаду")
		var g0: Dictionary = S.g.duplicate(true)
		for i in 60:  # без героя
			S.pass_time(0.03)
			if not S.g.foes.any(func(q): return q.get("siege") and q.node == c):
				break
		ok(not v.get("siege", false), "осада не кончилась")
		ok(p.owner == v.k + 2 or S.quiet(c), "замок ничей")
		ok(S.worn(v) < 0.99, "злодей взял замок без ран")
		print("карта ", sd, ": замок у ", "злодея" if p.owner == v.k + 2 else "охраны", ", здоровья у злодея %.2f" % S.worn(v))
		# с героем: проиграли
		S.g = g0
		v = S.besieger(c)
		p = S.g.places[c]
		var x := three([S.man("kr_krestyanin")], p.guard, v.army, "siege", sd, S.hurt(p), S.hurt(v))
		main.siege_end(x.get_meta("win", false), x, v, c)
		ok(not v.get("siege", false), "осада осталась после боя")
		ok(p.owner == v.k + 2 or p.guard.size() > 0, "замок пуст после боя")
		print("  после поражения: ", "злодей" if p.owner == v.k + 2 else "охрана", ", злодей %d %.2f" % [v.army.size(), S.worn(v)], ", охрана %d %.2f" % [p.guard.size(), S.worn(p)])
		x.queue_free()
		main.modal = {}
		# победили
		S.g = g0.duplicate(true)
		v = S.besieger(c)
		if v.size():
			p = S.g.places[c]
			var z := three(["op_bastion", "op_bastion", "op_bastion", "op_bastion", "snayper", "snayper", "op_bastion", "snayper"], ["kr_krestyanin"], ["kr_krestyanin"], "siege", sd)
			main.siege_end(true, z, v, c)
			ok(p.owner == 1 and not v.alive, "победа, а замок не наш")
			z.queue_free()
		main.modal = {}
	print("плохо ", bad_)
## раны врагов после проигранного боя, лечение, нападение у церкви, опыт Подмастерья
func wounds() -> void:
	S.opt.sound = false
	S.fresh("hero_paladin", false, 12)
	main.open_map()
	var i: int = range(S.map.nodes.size()).filter(func(q): return S.map.nodes[q].kind == "castle" and S.g.places[q].guard.size() > 1 and S.g.places[q].owner == 0).front()
	var p: Dictionary = S.g.places[i]
	var n0: int = p.guard.size()
	var x := three([S.man("op_latnik"), S.man("luchnik")], p.guard, [], "court", 5)
	main.place_end(false, x, i)
	main.modal = {}
	var w0: float = S.worn(p)
	ok(p.guard.size() < n0 or w0 < 0.99, "охрана цела после боя")
	S.pass_time(0.5)
	var w1: float = S.worn(p)
	print("охрана: было ", n0, ", осталось ", p.guard.size(), ", здоровья %.2f, через полдня %.2f" % [w0, w1])
	ok(w1 >= w0, "раны не лечатся")
	var y := three([S.man("op_latnik")], p.guard, [], "court", 5, S.hurt(p))
	ok(w1 >= 0.99 or y.get_meta("hurt") > 0, "в новом бою охрана целая")
	var v: Dictionary = S.g.foes[0]
	v.erase("siege")
	x = three([S.man("op_latnik"), S.man("luchnik")], v.army, [], "forest", 6)
	main.foe_end(false, x, v)
	main.modal = {}
	w0 = S.worn(v)
	var c: int = range(S.map.nodes.size()).filter(func(q): return S.map.nodes[q].kind == "cross").front()
	v.node = c
	v.next = -1
	v.wait = 9.0
	S.mend(1.0)
	w1 = S.worn(v)
	c = range(S.map.nodes.size()).filter(func(q): return S.map.nodes[q].kind in S.REST).front()
	S.g.places[c].owner = v.k + 2
	v.node = c
	v.hurt = v.army.map(func(_q): return 0.1)
	S.mend(1.0)
	print("злодей: после боя %.2f, день в пути %.2f, день в своём замке с 0.10 до %.2f" % [w0, w1, S.worn(v)])
	ok(w1 - w0 < 0.1 and S.worn(v) > 0.8, "лечение не то")
	# злодей у церкви, герой внутри
	c = range(S.map.nodes.size()).filter(func(q): return S.map.nodes[q].kind == "church").front()
	S.g.places[c].guard = []
	S.g.places[c].owner = 1
	S.stand(c)
	v.at = [S.map.nodes[c].p.x + 60, S.map.nodes[c].p.y]
	S.look_around()
	ok(main.near_foe() == v, "у церкви не напасть")
	print("опыт: ", S.need_to("op_molotoboec" if D.units.has("op_molotoboec") else "op_latnik", "op_latnik"), "  ", D.units.values().filter(func(u): return u.has("xin") and u.xin).map(func(u): return [u.name, u.xin]))
	print("плохо ", bad_)
## снимок окна осады на карте
func card(f: String) -> void:
	S.opt.sound = false
	S.fresh("hero_paladin", false, 12)
	main.open_map()
	var c: int = range(S.map.nodes.size()).filter(func(i): return S.map.nodes[i].kind == "castle" and S.g.places[i].guard.size() and S.g.places[i].owner == 0).front()
	var v: Dictionary = S.g.foes[1]
	v.army = [v.army[0], "op_latnik", "op_latnik", "op_shchitnik", "luchnik"]
	v.node = c
	v.next = -1
	v.at = []
	S.foe_comes(v)
	S.stand(c)
	main.meet(v)
	await get_tree().create_timer(1.0).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(f)
	get_tree().quit()

## уход с поля настоящими нажатиями: --press exit часть частей [папка/ для снимков]. На каждом поле герой уходит сам: пальцем по следам, шаг за шагом
func finger(p: Vector2) -> void:
	for down in [true, false]:
		var e = InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = down
		e.position = p + Vector2(main.OX, 0)
		main._input(e)
		await get_tree().create_timer(0.03).timeout
	await get_tree().process_frame
func leave_check(part: int, parts: int, pics := "") -> void:
	S.opt.sound = false
	var r := {ушёл = 0, всего = 0, закрыто = 0, "следы не видны" = 0}
	var i := 0
	for kind in Field.KIND:
		for how in ["тропа", "последним шагом", "враг рядом", "догнали"]:
			i += 1
			if i % parts != part:
				continue
			S.fresh("hero_paladin", false, 12)
			S.opt.near = i % 3 != 0
			S.opt.speed = 2.0
			main.battle(["hero_paladin", "op_shchitnik"].map(func(k): return S.man(k)), ["op_opolchenets", "op_opolchenets"], {field = kind, seed = i, flee = how != "догнали"}, func(_w, _b): pass)
			var b: Battle = main.bt
			var h: Battle.F = b.men[0]
			var z: Battle.F = b.men.filter(func(q): return not q.ally)[0]
			for q in b.men:
				q.hp = 9000
				q.mx = 9000
			await until(func(): return b.waiting, 20)
			while b.cur != h:
				b.chosen.emit({t = "skip"})
				await get_tree().process_frame
				await until(func(): return b.waiting, 20)
			var ex: Array = b.exits + b.shut
			if how in ["последним шагом", "враг рядом"]:  # встаёт на тропу ровно последним шагом
				var c := Vector2i(-1, -1)
				for q in b.route(z, 40):
					if b.dist(q, ex[0]) == 2 and b.vacant(q):
						c = q
				if c.x >= 0:
					put(b, h, c)
					h.mv = 9
					h.mv = b.route(h).get(ex[0], {n = 2}).n
				if how == "враг рядом":
					put(b, z, b.closest(ex[0] + Vector2i(1, -1), 2))
				b.way = b.route(h)
				await get_tree().create_timer(0.1).timeout
				if how == "последним шагом" and c.x >= 0:
					b.chosen.emit({t = "move", c = ex[0]})
					await until(func(): return b.waiting, 20)
					if b.cur != h:
						print("ХОД КОНЧИЛСЯ САМ ", kind)
			r["всего"] += 1
			var t0 := Time.get_ticks_msec()
			var n := 0
			while not h.left and Time.get_ticks_msec() - t0 < 25000 and n < 24:
				await until(func(): return b.waiting or b.ended or h.left, 20)
				if b.ended or h.left:
					break
				if b.cur != h:
					b.chosen.emit({t = "skip"})
					await get_tree().process_frame
					continue
				await get_tree().create_timer(0.35).timeout
				var p: Vector2 = main.scr_of(b.door_at(ex[0]))
				var room: Rect2 = main.cam.room()
				room.position.x -= main.OX
				if not room.has_point(p):  # игрок двигает поле пальцем вниз, к тропе
					if h.c in ex:
						r["следы не видны"] += 1
						print("СЛЕДОВ НЕ ВИДНО ", kind, " ", how, " ", p, room)
					main.cam.go(b.door_at(ex[0]))
					await get_tree().create_timer(0.6).timeout
					p = main.scr_of(b.door_at(ex[0]))
					if not room.has_point(p):
						r["следы не видны"] += 1
						print("ДО СЛЕДОВ НЕ ДОЕХАТЬ ", kind, " ", how, " ", p, room)
				if pics and n == 0 and i % 7 == 0:
					await RenderingServer.frame_post_draw
					get_viewport().get_texture().get_image().save_png("%sexit_%s_%d.png" % [pics, kind, i])
				await finger(p)
				if how == "догнали":
					break
				await finger(p)
				if "Шаги кончились" in main.toast and b.waiting and b.cur == h:
					b.chosen.emit({t = "skip"})
				n += 1
			if how == "догнали":
				var ok: bool = not h.left and "не уйти" in main.toast
				r["закрыто"] += int(ok)
				if not ok:
					print("ПЛОХО ", kind, " догнали: ", main.toast)
			else:
				await until(func(): return h.left, 6)
				r["ушёл"] += int(h.left)
				if not h.left:
					print("ПЛОХО ", kind, " ", how, ": ", main.toast, " ", h.c, " ", ex, " шагов ", h.mv)
	print("уход с поля: ", r)
	get_tree().quit()

## тройной бой из креатива: --press trio siege|field|wolves [папка/ для снимков]. Кнопка на карте, выбор, автобой до конца, карта после боя та же
func by_text(s: String) -> bool:
	for q in main.hits:
		if q.get("s", "") == s:
			return true
	return false
func shoot(pics: String, n: String) -> void:
	if pics:
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(pics + n + ".png")
func trio_check(how: String, pics := "") -> void:
	S.opt.sound = false
	S.opt.near = false
	S.fresh("hero_paladin", true, 12)
	for i in ["hero_paladin_natisk", "ce_rytsar_ordena", "luchnik", "piromant", "op_latnik"]:
		S.add(i)
	main.modal = {}
	main.open_map()
	await get_tree().create_timer(1.0).timeout
	await shoot(pics, "trio_map")
	await finger(Vector2(main.W - 60, main.TOP + 62))
	await get_tree().create_timer(0.4).timeout
	print("окно по нажатию: ", main.modal.get("title", "НЕТ"))
	await shoot(pics, "trio_ask")
	var was: String = JSON.stringify([S.g.squad, S.g.foes, S.g.places, S.g.node, S.g.gold])
	main.trio(how)
	var b: Battle = main.bt
	await until(func(): return b.waiting, 30)
	await get_tree().create_timer(0.8).timeout
	await shoot(pics, "trio_" + how)
	var side := func(e): return "мы" if e.ally else "третьи" if e.third else "вторые"
	var n := {}
	for e in b.men:
		n[side.call(e)] = n.get(side.call(e), 0) + 1
	print(how, " стороны: ", n, " поле ", main.btitle)
	b.auto = true
	b.speed = 12.0
	b.chosen.emit({t = "auto"})
	var hits := {}
	var hp := {}
	var t0 := Time.get_ticks_msec()
	while not b.ended and Time.get_ticks_msec() - t0 < 80000:
		await get_tree().process_frame
		for e in b.men + b.fallen:
			if hp.has(e.uid) and e.hp < hp[e.uid] and b.cur and not is_same(b.cur, e):
				var k: String = side.call(b.cur) + " бьют: " + side.call(e)
				hits[k] = hits.get(k, 0) + 1
			hp[e.uid] = e.hp
	await get_tree().create_timer(1.0).timeout
	print(how, " конец ", b.ended, ", кругов ", b.round_, " ", hits)
	print(how, " итог: ", main.modal.get("title", "НЕТ"), " | ", str(main.modal.get("text", "")).replace("\n", "; "))
	await shoot(pics, "trio_end_" + how)
	main.back_to_map()
	print(how, " карта та же: ", was == JSON.stringify([S.g.squad, S.g.foes, S.g.places, S.g.node, S.g.gold]))
	get_tree().quit()

## катапульта: Инженер ставит её сам, в свой ход она стреляет настоящим нажатием (открыто и через преграду) и катится: --press engine часть частей
func engine_check(part: int, parts: int) -> void:
	S.opt.sound = false
	S.opt.near = false
	var r := {полей = 0, "сразу есть цель" = 0, "может ходить" = 0, выстрел = 0, "через преграду" = 0, проехала = 0}
	var i := 0
	for kind in Field.KIND:
		i += 1
		if i % parts != part:
			continue
		S.fresh("hero_paladin", false, 12)
		main.battle(["kr_inzhener", "op_shchitnik"].map(func(k): return S.man(k)), ["op_opolchenets", "op_opolchenets"], {field = kind, seed = i}, func(_w, _b): pass)
		var b: Battle = main.bt
		for q in b.men:
			q.hp = 9000
			q.mx = 9000
		var eng: Battle.F = b.men[0]
		var foe: Battle.F = b.men.filter(func(q): return not q.ally)[0]
		var kat: Battle.F = null
		r["полей"] += 1
		for step in 60:
			await until(func(): return b.waiting or b.ended, 20)
			if b.ended or kat and b.cur == kat:
				break
			if b.cur == eng and kat == null:
				b.chosen.emit({t = "use", A = D.units.kr_inzhener.ab.filter(func(A): return A.has("summon"))[0], q = null, c = eng.c})
				await get_tree().create_timer(1.5).timeout
				for q in b.men:
					if q.id == "katapulta":
						kat = q
						q.hp = 9000
						q.mx = 9000
			else:
				b.chosen.emit({t = "skip"})
				await get_tree().process_frame
		if kat == null or b.cur != kat:
			print("НЕ ДОЖДАЛИСЬ КАТАПУЛЬТЫ ", kind)
			continue
		r["сразу есть цель"] += int(b.targets(kat).size() > 0)
		r["может ходить"] += int(b.way.size() > 1)
		if b.way.size() > 1:
			var c0 := kat.c
			await get_tree().create_timer(0.4).timeout
			main.cam.go(b.pos_of(kat))
			await get_tree().create_timer(0.6).timeout
			for c in b.way:
				if c != kat.c and not b.way[c].busy:
					await finger(main.scr_of(b.xy(c)))
					break
			await get_tree().create_timer(1.6).timeout
			r["проехала"] += int(kat.c != c0)
		for wall in 2:
			b.stones.clear()
			b.pools.clear()
			var at := Vector2i(-1, -1)
			for c in b.ring(kat.c, 4):
				if b.dist(c, kat.c) >= 3 and b.vacant(c) and b.lane(kat.c, c) != null and (at.x < 0 or b.dist(c, kat.c) * 100 - c.y > b.dist(at, kat.c) * 100 - at.y):  # повыше, чтобы не попасть под кнопки
					at = c
			if at.x < 0:
				print("НЕТ МЕСТА ", kind)
				break
			put(b, foe, at)
			if wall:
				b.stones[b.lane(kat.c, at)[1]] = "barrels"
			for step in 40:  # ждём, когда катапульта снова сможет стрелять
				await until(func(): return b.waiting or b.ended, 20)
				if b.ended or b.cur == kat and kat.act > 0:
					break
				b.chosen.emit({t = "skip"})
				await get_tree().process_frame
			put(b, foe, at)
			b.way = b.route(kat)
			main.okey = ""
			await get_tree().create_timer(0.4).timeout
			main.cam.go(b.pos_of(foe))
			await get_tree().create_timer(0.6).timeout
			var hp := foe.hp
			var p: Vector2 = main.scr_of(b.pos_of(foe)) - Vector2(0, 12)
			for n in 2:
				if b.waiting and b.cur == kat:
					await finger(p)
					await get_tree().create_timer(0.5).timeout
			await until(func(): return foe.hp < hp, 4)
			if foe.hp < hp:
				r["через преграду" if wall else "выстрел"] += 1
			else:
				print("НЕ ВЫСТРЕЛИЛА ", kind, " преграда ", wall, ": ", main.toast, " цели ", b.targets(kat).size(), " место ", kat.c, foe.c, " палец ", p, " поле ", main.cam.room(), " окно ", main.modal.get("title", ""), " подсказка ", main.hint_.keys(), " ждёт ", b.waiting and b.cur == kat, " кнопки под пальцем ", main.hits.filter(func(h): return h.r.has_point(p)).map(func(h): return h.r))
	print("катапульта: ", r)
	get_tree().quit()
