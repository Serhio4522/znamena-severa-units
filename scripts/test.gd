extends Node
## Проверка без окна: сотни боёв всеми бойцами. bash tools/run.sh --test [часть] [всего частей]

var main: Node

func run(a: Array) -> void:
	S.SAVE = "user://test%s.json" % OS.get_process_id()
	S.SETS = "user://test_set%s.json" % OS.get_process_id()
	S.opt.music = false
	if a[0] == "--duel":
		var du = preload("res://scripts/duel.gd").new()
		add_child(du)
		du.run(a)
	elif a[0] == "--test":
		go(int(a[1]), int(a[2]))
		get_tree().quit()
	elif a[0] == "--hero":  # способности главных героев: scripts/test_hero.gd
		var th = load("res://scripts/test_hero.gd").new()
		th.main = main
		add_child(th)
		await th.run(a)
		clean()
	elif a[0] == "--press":  # каждая способность пальцем: scripts/test_press.gd
		var tp = load("res://scripts/test_press.gd").new()
		tp.main = main
		add_child(tp)
		tp.run(a)
	elif a[0] == "--rules":  # ум и связки врагов: scripts/test_rules.gd
		var t = load("res://scripts/test_rules.gd").new()
		t.main = main
		add_child(t)
		await t.run(a)
	elif a[0] == "--old":
		await old_save(a[1])
		clean()
	elif a[0] == "--fog":
		fog_checks()
		clean()
	elif a[0] == "--decor":
		decor_checks(int(a[1]))
		clean()
	elif a[0] == "--lord":
		lord_checks(int(a[1]))
		clean()
	elif a[0] == "--road":
		road_checks(int(a[1]), int(a[2]) if a.size() > 2 else 12)
		clean()
	elif a[0] == "--lords":
		lords(int(a[1]) if a.size() > 1 else 1, int(a[2]) if a.size() > 2 else 6)
		get_tree().quit()
	elif a[0] == "--villain":
		if a[1] == "1":
			await own_checks()
		villain_checks(int(a[1]), int(a[2]))
		clean()
	elif a[0] == "--potion":
		await potion_checks()
		clean()
	elif a[0] == "--chase":
		chase_checks(int(a[1]), int(a[2]))
		clean()
	elif a[0] == "--pass":
		pass_checks(int(a[1]), int(a[2]))
		clean()
	elif a[0] == "--held":
		held_checks(int(a[1]), int(a[2]))
		clean()
	elif a[0] == "--vale":  # врата на картах с..по, переход туда и обратно, сохранение: --vale 0 60
		vale_checks(int(a[1]), int(a[2]))
		clean()
	elif a[0] == "--door":  # обычный поход от начала до долины пешком и с боем: --door 0..3, --door old, --door файл.json
		await door_trip(a[1])
		clean()
	elif a[0] == "--nooks":  # пройти к каждому потайному месту и взять награду: --nooks 3
		await nook_trip(int(a[1]))
		clean()
	elif a[0] == "--maps":  # фигуры карт, потайные места, дороги: --maps 0 20 [папка/ — туда картинки карт целиком]
		await map_checks(int(a[1]), int(a[2]), a[3] if a.size() > 3 else "")
		get_tree().quit()
	elif a[0] == "--alike":  # больше двух одинаковых в отряде: --alike 0 12
		Snd.mute = true
		var n := 0
		var bad := 0
		for sd in range(int(a[1]), int(a[2])):
			seed(sd)
			S.fresh(main.HERO.values()[sd % 4][1], false, sd + 1)
			for r in 4:
				for i in S.map.nodes.size():
					var l: Array = S.g.places[i].guard if r == 0 else S.guard(S.map.nodes[i].kind, i)
					if S.map.nodes[i].kind in ["dragon", "hydra"] or l.is_empty():
						continue
					n += 1
					if l.any(func(id): return l.count(id) > 2):
						bad += 1
						print(S.map.nodes[i].kind, " ", l)
		print("отрядов ", n, ", с тремя одинаковыми ", bad)
		clean()
	elif a[0] == "--trip":
		await trip(int(a[1]), a.size() > 2)
		clean()
	elif a[0] == "--monkey":
		await monkey(int(a[1]))
		clean()
	elif a[0] == "--click":
		await clicks(int(a[1]))
		clean()
	elif a[0] == "--harm":
		harm_checks(int(a[1]))
		clean()
	elif a[0] == "--taps":
		await tap_checks()
		clean()
	elif a[0] == "--ui":
		await ui_checks()
		clean()
	elif a[0] == "--gold":
		gold_checks()
		clean()
	elif a[0] == "--part":  # сцены ухода: --part gates|dragon|hydra [папка/]
		await part_checks(a[1], a[2] if a.size() > 2 else "")
		clean()
	elif a[0] == "--saves":
		await slot_checks(a[1] if a.size() > 1 else "")
		clean()
	elif a[0] == "--teach":
		await teach_checks(a[1] if a.size() > 1 else "")
		clean()
	elif a[0] == "--shots":
		await shots(a[1])
		get_tree().quit()

## три места под походы и сложность
func slot_checks(to: String) -> void:
	dir = to
	S.opt.teach = false
	main.creative = false
	for i in 3:  # файлы прошлых проверок с тем же номером
		if FileAccess.file_exists(S.slot(i)):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(S.slot(i)))
	for i in 3:
		main.hero_i = i
		main.level = i
		main.go("hero")
		main.ask_run()
		ok("поход %d записан в %s" % [i + 1, S.SAVE], FileAccess.file_exists(S.slot(i)) and S.SAVE == S.slot(i) and main.scr == "map")
		S.g.gold = 100 + i
		S.g.day = 5 + i * 7
		main.to_menu()
	main.carry_on()
	ok("три похода: открылся выбор", main.scr == "saves" and main.saves.all(func(d): return d.has("id")))
	if dir:
		await snap("saves", 0.6)
	main.play_slot(1)
	ok("второй поход открылся своим", S.g.gold == 101 and S.g.day == 12 and int(S.g.hard) == 1 and main.scr == "map")
	main.to_menu()
	main.hero_i = 3
	main.go("hero")
	main.ask_run()
	ok("мест нет: спрашивает, какой заменить", main.scr == "saves" and main.swap)
	if dir:
		await snap("swap", 0.6)
	main.replace(2)
	ok("сперва вопрос", main.modal.size() > 0)
	if dir:
		await snap("swap_ask", 0.9)
	main.modal.btns[0][1].call()
	ok("третий заменён, первые два целы", S.SAVE == S.slot(2) and S.g.day == 1 and S.slots()[0].gold == 100 and S.slots()[1].gold == 101)
	main.to_menu()
	main.carry_on()
	main.wipe(0)
	main.modal.btns[0][1].call()
	ok("первый стёрт, остальные на месте", not FileAccess.file_exists(S.slot(0)) and FileAccess.file_exists(S.slot(1)) and FileAccess.file_exists(S.slot(2)))
	if dir:
		await snap("saves2", 0.6)
	FileAccess.open(S.slot(0), FileAccess.WRITE).store_string("{сломано")
	main.carry_on()
	ok("битая запись не роняет список", main.saves[0].has("bad"))
	main.erase_slot(0)
	var p := [0.0, 0.0, 0.0]
	for h in 3:
		for sd in 2:
			seed(sd)
			S.fresh("hero_paladin", false, 100 + sd, 2, h)
			for pl in S.g.places:
				p[h] += S.power(pl.guard)
	print("  сила всей охраны по сложности: ", p.map(func(v): return roundi(v / 2)))
	ok("лёгкая слабее обычной, тяжёлая сильнее", p[0] < p[1] * 0.93 and p[2] > p[1] * 1.06)
	print("  размер одного сохранения сейчас: ", FileAccess.get_file_as_bytes(S.SAVE).size(), " байт")
	print("сохранения, ошибок ", bad)

## обучение: идём по подсказкам, как новичок. Нажимаем туда, куда просят, и смотрим, что каждая показалась
func teach_checks(to: String) -> void:
	dir = to
	S.opt.teach = true
	main.creative = false
	main.hero_i = 1
	main.go("hero")
	var T = main.Teach
	var was := []
	var from: String = OS.get_cmdline_user_args()[2] if OS.get_cmdline_user_args().size() > 2 else ""
	if from:  # с середины: всё прежнее уже видели
		main.begin_run()
		for q in T.steps():
			if q.id == from:
				break
			was.append(q.id)
			S.g.teach[q.id] = 1
	var idle := 0
	for n in 6000:
		await get_tree().process_frame
		await get_tree().process_frame
		if T.cur.is_empty():
			idle += 1
			if idle < 40:
				continue
			idle = 0
			print("…", was.back(), " ", main.scr, " ", main.modal.get("title", ""))
			var left: Array = T.steps().filter(func(q): return not was.has(q.id)).map(func(q): return q.id)
			if left.is_empty() or not await teach_push(left):
				print("не показаны: ", left)
				break
			continue
		idle = 0
		var id: String = T.cur.id
		if not id in was:
			was.append(id)
			if dir:
				await snap("%02d_%s" % [was.size(), id], 0.15)
		T.since -= 1000
		if T.cur.get("id") != id:
			continue
		var p: Vector2 = T.hole(main, T.cur).get_center() if T.cur.get("act") else main.marks["Понятно"].get_center()
		var h = main.find(p)
		if h == null or not h.fn.is_valid():  # рамка вокруг нескольких кнопок: берём первую
			for q in main.hits:
				if q.fn.is_valid() and T.cur.get("act") and T.hole(main, T.cur).has_point(q.r.get_center()):
					h = q
					break
		if h == null or not h.fn.is_valid():
			print("ОШИБКА: «", id, "» некуда нажать ", p)
			break
		h.fn.call()
		await get_tree().process_frame
		await get_tree().process_frame
		if T.cur.get("id") == id:
			print("ОШИБКА: «", id, "» не уходит после нажатия")
			break
	print("показано шагов: ", was.size(), " ", was)
## подсказок на экране нет: делаем то, после чего появится следующая
func teach_push(left: Array) -> bool:
	var k: String = left[0]
	if main.bt and main.scr == "battle":
		if main.modal:
			main.modal.btns[0][1].call()
			return true
		for e in main.bt.men:
			if k in ["b6", "b7", "b8"] and e.ally:
				e.turns = 3
		if k.begins_with("b"):
			if main.bt.waiting:
				main.skip_ask()
			return true
		main.bt.auto = true
		main.bt.speed = 8
		for e in main.bt.men:
			if not e.ally:
				e.hp = 1
		if main.bt.waiting:
			main.bt.chosen.emit({t = "auto"})
		return true
	if main.modal:
		main.modal.btns[0][1].call()
		return true
	match k:
		"p3", "p4", "p5", "m7", "p6":
			main.go("map")
			if k == "p4":
				main.place = range(S.map.nodes.size()).filter(func(i): return S.GOODS.has(S.map.nodes[i].kind))[0]
			elif k == "p5":
				main.place = range(S.map.nodes.size()).filter(func(i): return S.map.nodes[i].kind == "mill")[0]
			S.g.places[main.place].guard = []
			main.go("place")
			if k in ["m7", "p6"]:
				main.go("map")
		"m8", "f1":
			var i: int = range(S.map.nodes.size()).filter(func(q): return S.g.places[q].guard.size() and S.map.nodes[q].kind in ["mill", "field", "village", "tower", "mine", "graves"])[0]
			S.g.places[i].guard = ["volk", "volk"]
			S.stand(i)
			S.scout(i)
			S.own_look(i)
			main.place = i
			main.go("map" if k == "m8" else "place")
			main.world.pick = i
		"f2":
			main.world.pick = -1
			main.guard_ask(main.place, "Шайка", "Развилку заняли и дальше не пускают.")
		"b1":
			main.modal = {}
			main.fight_place(main.place)
		"m9", "m10":
			main.modal = {}
			main.world.pick = -1
			S.g.wins = 1
			for f in S.g.squad:
				f.xp = 50
			S.g.squad[0].xp = 0
			main.sel = 0
			main.go("map")
		"s10", "s11", "u1", "u2", "u3", "u4":
			main.go("squad" if k[0] == "s" else "up")
		"g1":
			main.go("goals")
		"r2":
			main.modal = {title = "Поражение", text = "Отряд разбит.", btns = [["Дальше", func(): main.modal = {}, "red"]]}
		"m11", "m12", "m13", "m14", "m15":
			main.go("map")
			main.world.pick = -1
			if k == "m11":
				S.g.foes[0].at = [S.hero_pos().x + 60, S.hero_pos().y]
			elif k == "m12":
				S.g.squad[0].hp = 3
			elif k == "m13":
				S.g.squad[1].hp = 0
			elif k == "m14":
				S.g.tod = 0.8
			else:
				S.g.squad[2].id = "snayper"
		"b5", "b6", "b7", "b8":
			S.g.squad[1] = S.man("piromant")
			S.g.squad[0].hp = S.g.squad[0].max
			S.g.places[main.place].guard = ["volk", "volk"]
			main.fight_place(main.place)
		_:
			return false
	return true

## хозяина не добить: бой кончается на последнем очке, потом сцена, и её не пропустить
func part_checks(kind: String, to: String) -> void:
	dir = to
	S.fresh("hero_paladin", true)
	for id in ["nesokrushimy", "goliaf", "hero_mag"]:
		S.g.squad.append(S.man(id))
	S.rows()
	var i := -1
	for n in S.map.nodes.size():
		if S.map.nodes[n].kind == kind:
			i = n
	S.g.at = [S.map.nodes[i].p.x, S.map.nodes[i].p.y + 60]
	S.reveal(S.map.nodes[i].p, 400)
	main.open_map()
	await get_tree().process_frame
	main.fight_place(i)
	var b: Battle = main.bt
	await get_tree().create_timer(1.5).timeout
	var e = b.men.filter(func(q): return q.h.has("lord"))[0]
	b.auto = true
	b.hurt(e, e.hp + 500, b.men.filter(func(q): return q.ally)[0])
	await get_tree().create_timer(2.5).timeout  # первый облик пал, поднялся второй
	if b.parting != e:
		b.hurt(e, e.hp + 500, b.men.filter(func(q): return q.ally)[0])
	if b.waiting:
		b.chosen.emit({t = "auto"})
	print("хозяин ", e.id, " осз ", e.hp, " погиб ", e.dead)
	if e.hp != 1 or e.dead or b.parting != e:
		print("ОШИБКА: хозяина добили")
	var t := Time.get_ticks_msec()
	var k := 0
	while main.modal.is_empty() and Time.get_ticks_msec() - t < 40000:
		if main.scr == "parting" and main.hits.size():
			print("ОШИБКА: на сцене есть кнопки")
		main.key(KEY_ESCAPE, false, KEY_Q)
		if to and (b.ended or main.scr == "parting"):
			await snap("%s_%02d" % [kind, k], 0.3)
			k += 1
		await get_tree().process_frame
	print("бой кончен, экран ", main.scr, ", окно «", main.modal.get("title", ""), "» через ", (Time.get_ticks_msec() - t) / 1000.0)
	print(main.modal.get("text", "").left(200), " кнопки ", main.modal.btns.map(func(q): return q[0]))
	main.modal.btns[0][1].call()
	await get_tree().process_frame
	await get_tree().process_frame
	t = Time.get_ticks_msec()
	while main.world.leaving() and Time.get_ticks_msec() - t < 15000:
		main.key(KEY_Q, false, KEY_Q)
		if main.scr != "map" or main.hits.size():
			print("ОШИБКА: сцену на карте можно пропустить ", main.scr, " ", main.hits.size())
			break
		await get_tree().process_frame
	print("сцена на карте ", (Time.get_ticks_msec() - t) / 1000.0, " с, экран ", main.scr, ", врата открыты ", S.door_open())

func snap(name: String, sec := 0.35) -> void:
	await get_tree().create_timer(sec).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir + name + ".png")

var dir := ""

## снимки всех экранов: bash tools/run.sh --shots папка/ [какие]
func shots(d: String) -> void:
	dir = d
	Snd.mute = true
	seed(4)
	var which: String = OS.get_cmdline_user_args()[2] if OS.get_cmdline_user_args().size() > 2 else "menu"
	call("shot_" + which)
	await done_

signal done_

func shot_menu() -> void:
	await snap("menu", 0.6)
	for s in ["hero", "settings", "about", "setup"]:
		main.go(s)
		await snap(s)
	main.catalog("Кого взять?", "setup", func(_i): pass)
	main.kat.branch = "archer"
	main.kat.pick = "snayper"
	await snap("cat")
	main.unit_info("snayper")
	await snap("unit")
	done_.emit()

## Долина великанов: --shots папка/ vale — врата на Севере, вся долина кусками и целиком
func shot_vale() -> void:
	pass
	main.trial(false)
	S.g.clear = true
	main.world.cam = S.map.nodes[S.gates()].p
	main.follow = false
	await snap("vale_n", 1.5)
	main.trial(true)
	pass
	S.g.clear = true
	main.follow = false
	for id in ["gates", "house", "pen", "j3", "castle", "stars", "cave", "circle", "arena", "forge", "market", "icecastle", "throne", "olymp"]:
		if id == "olymp":
			S.clear_boss(S.map.boss)
			S.stand(S.map.boss)
			main.world.refresh()
		main.world.cam = S.map.nodes[S.spot(id)].p - Vector2(0, 60)
		await snap("vale_" + id, 0.7)
	main.world.zoom = 0.30
	for i in 3:
		main.world.cam = Vector2(750, 600 + 1100 * i)
		await snap("vale_all%d" % i, 0.7)
	done_.emit()

## врата у каждого края: закрыты, открыты, герой под сводом, вид из долины; лёд и граница моря с лесом. --shots папка/ exits
func shot_exits() -> void:
	for sd in [1, 5, 9]:
		S.fresh("hero_paladin", false, sd)
		main.go("map")
		main.world.build(S.map, main.pixel)
		main.follow = false
		S.g.clear = true
		var e: int = S.map.exit
		S.other_map()
		main.world.zoom = 0.6
		main.world.cam = S.map.nodes[S.gates()].p + S.side() * 150
		await snap("ex%d_shut" % e, 1.2)
		S.clear_boss(S.gates())
		S.stand(S.gates())
		main.world.refresh()
		main.world.cam = S.hero_pos() + S.side() * 200
		await snap("ex%d_open" % e, 0.6)
		main.follow = true
		main.through()
		for k in 400:
			main.walk_map(0.05)
			if S.vale() and S.hero_pos().distance_to(S.map.nodes[S.gates()].p) < 22:
				break
		main.world.zoom = 0.9
		await snap("ex%d_arch" % e, 0.8)
		for k in 30:
			main.walk_map(0.05)
		main.world.zoom = 0.6
		await snap("ex%d_vale" % e, 0.8)
	S.fresh("hero_paladin", true, 5)
	main.go("map")
	main.world.build(S.map, main.pixel)
	main.follow = false
	main.world.zoom = 0.9
	for q in [["ice", Vector2(1000, 90)], ["ice2", Vector2(560, 130)]]:
		main.world.cam = q[1]
		await snap(q[0], 1.0)
	S.fresh("hero_paladin", true, 1)
	main.world.build(S.map, main.pixel)
	main.world.cam = Vector2(1600, 1060)
	await snap("sea", 1.0)
	done_.emit()

## Творчество: карта целиком и окошки героев в каталоге. --shots папка/ craft
func shot_craft() -> void:
	S.fresh("hero_paladin", true, 5)
	main.go("map")
	main.world.build(S.map, main.pixel)
	S.other_map()
	await snap("cr_hero", 1.0)
	main.overlook()
	await snap("cr_map", 1.0)
	S.clear_boss(S.gates())
	S.travel()
	main.world.build(S.map, main.pixel)
	await snap("cr_vale", 1.0)
	main.overlook()
	main.catalog("Кого взять?", "squad", func(_i): pass)
	await snap("cr_cat", 0.3)
	for h in main.HERO.values():
		main.kat.branch = h[1]
		main.kat.pick = h[1] if h[1] != "hero_mag" else "hero_mag_vrata"
		main.scroll.erase("cat")
		await snap("cr_" + h[1], 0.3)
	done_.emit()
## потайные места: издалека, вблизи и их экраны. --shots папка/ nooks, в долине — nooksv
func shot_nooksv() -> void:
	nooks_(true)
func shot_nooks() -> void:
	nooks_(false)
func nooks_(v: bool) -> void:
	S.fresh("hero_paladin", false, 9)
	if v:
		S.clear_boss(S.gates())
		S.stand(S.gates())
		S.travel()
	main.go("map")
	main.world.build(S.map, main.pixel)
	main.follow = false
	var l: Array = range(S.map.nodes.size()).filter(func(i): return S.map.nodes[i].has("secret"))
	var i0: int = l[0]
	S.set_hero(S.map.nodes[i0].mouth) if S.has_method("set_hero") else S.stand(i0)
	S.g.clear = true
	main.world.zoom = 0.55
	for i in l:
		main.world.cam = (S.map.nodes[i].p + S.map.nodes[i].mouth) / 2
		await snap("nk%d_%s" % [int(v), S.map.nodes[i].kind], 0.8)
	for i in l:
		S.stand(i)
		if S.STRONG.has(S.map.nodes[i].kind):
			S.g.places[i].guard = []
		main.place = i
		main.go("place")
		await snap("np%d_%s" % [int(v), S.map.nodes[i].kind], 0.5)
	done_.emit()

## врата: страж держит проход, потом герой переходит пешком туда и обратно. --shots папка/ gates
func shot_gates() -> void:
	main.trial(false)
	main.world.zoom = 0.62
	await until(func(): return main.world.yon != null, 12)
	await snap("g0_guard", 1.5)
	main.world.zoom = 0.4
	await snap("g1_far", 0.7)
	main.world.zoom = 0.62
	S.clear_boss(S.gates())
	main.open_map()
	S.stand(S.gates())
	S.look_around()
	await snap("g2_open", 1.2)
	main.through()
	for i in 60:
		await main.get_tree().process_frame
		if S.vale():
			break
	await snap("g3_step", 0.05)
	await snap("g4_in", 1.5)
	await snap("g5_valley", 3.0)
	main.through()
	var n := 0
	while S.vale() and n < 900:
		n += 1
		await main.get_tree().process_frame
	print("назад ", not S.vale(), " ", S.hero_pos())
	await snap("g6_back", 0.05)
	await snap("g7_home", 2.5)
	done_.emit()

## проход за троном: обычный поход, герой идёт сквозь гору к лестнице. --shots папка/ summit
func shot_summit() -> void:
	S.fresh("hero_paladin", false, 21)
	S.clear_boss(S.gates())
	S.travel()
	S.g.clear = true
	for p in S.g.places:
		p.guard = []
	S.g.packs = []
	S.clear_boss(S.map.boss)
	S.stand(S.map.boss)
	main.open_map()
	main.world.zoom = 0.9
	await snap("s0", 1.5)
	main.start_walk(S.spot("olymp"))
	for i in 5:
		await snap("s%d" % (i + 1), 0.35)
	var n := 0
	while S.trail.size() and n < 900:
		n += 1
		await main.get_tree().process_frame
	print("у лестницы ", S.map.nodes[S.g.node].kind, " ", main.scr)
	await snap("s6", 0.5)
	main.go("map")
	main.follow = false
	main.world.cam = Vector2(750, 2850)
	await snap("s7", 0.7)
	done_.emit()

## обычный поход: врата в «Целях» и на карте. --shots папка/ sign
func shot_sign() -> void:
	S.fresh("hero_paladin", false, 21)
	main.open_map()
	await snap("n0_start", 1.5)
	main.go("goals")
	await snap("n1_goals", 0.6)
	for h in main.hits:
		if h.fn.is_valid() and h.r.has_point(Vector2(262, main.TOP + 42 + 10 + 28 + 40)):
			h.fn.call()
	await until(func(): return main.world.yon != null, 12)
	await snap("n2_gate", 1.2)
	S.clear_boss(S.gates())
	S.stand(S.gates())
	main.enter(S.gates())
	await snap("n3_enter", 0.8)
	main.go("goals")
	await snap("n4_done", 0.6)
	done_.emit()

func shot_valeui() -> void:
	main.go("menu")
	await snap("vm_menu")
	main.creative = true
	main.go("hero")
	await snap("vm_creative")
	main.creative = false
	main.go("hero")
	await snap("vm_plain")
	pass
	main.go("menu")
	await snap("vu_0menu", 0.6)
	main.trial_ask()
	await snap("vu_1ask", 1.5)
	main.trial(true)
	pass
	await snap("vu_2map", 1.0)
	main.go("goals")
	await snap("vu_3goals")
	var k := 4
	for id in ["gates", "market", "house", "castle", "throne"]:
		main.go("map")
		main.modal = {}
		main.enter(S.spot(id))
		await snap("vu_%d%s" % [k, id], 0.5)
		k += 1
	for id in ["castle", "pen"]:  # свои места: кого там нанимают
		S.clear_boss(S.spot(id))
		S.g.places[S.spot(id)].owner = 1
		main.go("map")
		main.enter(S.spot(id))
		await snap("vh_" + id, 0.5)
	for b in [["elder", "golos_voyny"], ["mammoth", "groza_ushchelya"], ["gods", "starshaya_pryakha"], ["boss", "skovanny_vozhak"]]:
		main.catalog("Кого взять?", "setup", func(_i): pass)
		main.kat.branch = b[0]
		main.kat.pick = b[1]
		await snap("vh_cat_" + b[0], 0.6)
		main.unit_info(b[1])
		await snap("vh_info_" + b[0], 0.8)
		main.modal = {}
	main.go("map")
	S.clear_boss(S.spot("throne"))
	main.enter(S.spot("throne"))
	await snap("vu_%dopen" % k, 0.5)
	main.go("map")
	S.g.places[S.spot("throne")].guard = S.Vale.THRONE.duplicate()
	S.g.places[S.spot("throne")].done = false
	main.fight_place(S.spot("throne"))
	await snap("vu_%dbattle" % (k + 1), 2.5)
	main.kat.branch = "boss"
	main.unit_info("skovanny_vozhak")
	await snap("vu_12info", 0.8)
	done_.emit()

func shot_map() -> void:
	S.fresh("hero_luchnik", false, 77)
	main.open_map()
	await snap("map", 0.8)
	var n: int = S.map.adj[S.g.node][0][0]
	main.world.pick = n
	main.world.route = Array(S.plan(S.map.nodes[n].p, n))
	await snap("map_pick")
	S.g.clear = true
	main.world.zoom = 0.36
	main.world.cam = Vector2(750, 700)
	main.follow = false
	main.world.pick = -1
	main.world.route = []
	await snap("map_far")
	main.world.zoom = 0.62
	main.world.cam = Vector2(750, 420)
	await snap("map_north")
	S.g.clear = false
	S.g.tod = 0.8
	main.follow = true
	main.world.cam = S.hero_pos()
	await snap("map_night")
	S.g.tod = 0.2
	for i in S.map.nodes.size():
		if S.map.nodes[i].kind == "cross" and main.hostile(i):
			S.g.node = i
			main.meet_band(i)
			break
	await snap("band")
	main.modal = {}
	S.g.node = S.map.start
	main.enter(S.map.start)
	await snap("place")
	for i in S.map.nodes.size():
		if S.map.nodes[i].kind == "castle" and S.g.places[i].guard.size():
			S.g.node = i
			main.place = i
			break
	await snap("place_foe")
	done_.emit()

## обводка вокруг каждого вида места: rings
func shot_rings() -> void:
	S.fresh("hero_luchnik", false, 77)
	main.open_map()
	S.g.clear = true
	main.follow = false
	var seen: Array = []
	for i in S.map.nodes.size():
		var k: String = S.map.nodes[i].kind
		if k in seen or k == "cross":
			continue
		seen.append(k)
		main.world.zoom = 1.0
		main.world.cam = S.map.nodes[i].p
		main.world.pick = i
		await snap("ring_" + k, 0.25)
	done_.emit()

## следы на карте: tracks — путь выбран, потом герой идёт. Второй раз по снегу
func shot_tracks() -> void:
	for snow in 2:
		S.fresh("hero_luchnik", false, 77)
		main.open_map()
		S.g.clear = true
		if snow:
			for i in S.map.nodes.size():
				if S.map.snowy(S.map.nodes[i].p) and S.map.adj[i].size() and S.map.nodes[i].kind != "dragon":
					S.g.node = i
					break
		main.follow = true
		main.world.cam = S.hero_pos()
		var n: int = S.map.adj[S.g.node][0][0]
		main.world.pick = n
		main.world.route = Array(S.plan(S.map.nodes[n].p, n))
		await snap("walk%d_a" % snow, 0.4)
		main.set_out(S.map.nodes[n].p, n)
		for k in 3:
			await snap("walk%d_%d" % [snow, k], 0.9)
	done_.emit()

func shot_squad() -> void:
	S.fresh("hero_luchnik", false, 77)
	main.open_map()
	for i in ["ce_paladin", "gadyuka", "goliaf", "op_shchitnik", "s_shut_fantom"]:
		S.add(i)
	S.g.squad[0].xp = 12
	S.g.squad[2].hp = 0
	S.g.items = {heal = 3, might = 1, rise = 0}
	S.g.bag = {}
	for id in S.Items.ITEMS:
		S.g.bag[id] = 1
	S.g.squad[4].items = ["spear", "tower", "plume"]
	main.go("squad")
	await snap("squad")
	main.sel = 4
	await snap("squad2")
	main.sel = 0
	main.go("up")
	await snap("up")
	main.sel = 1
	main.go("up")
	await snap("up2")
	main.go("goals")
	await snap("goals")
	main.loot = ["potion_rise", "it_plate"]
	S.g.squad[1].xp = 500
	S.g.squad[1].hp = 20
	var b := Battle.new()
	b.ground_plan = {w = 8, h = 8}
	for i in 4:
		b.add_man(S.g.squad[i].id, Vector2i(i * 2, 2), true, S.g.squad[i])
	main.result(true, b, ["Золото: +64", "Найдено: Зелье воскрешения", "Найдена вещь: Латный нагрудник", "Готовы к повышению: 1"], [["На карту", main.back_to_map, "green", "map"]])
	await snap("won")
	main.modal = {}
	b.free()
	S.fresh("hero_mag", true, 5)
	main.open_map()
	main.go("squad")
	await snap("creative")
	done_.emit()

## вид карты без тумана: --shots папка/ land 77,5 — вся карта, Драконья гора, лес у героя, скорость рисования
func shot_land() -> void:
	var u = OS.get_cmdline_user_args()
	var vp = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	for q in (u[3] if u.size() > 3 else "77").split(","):
		var t0 = Time.get_ticks_msec()
		S.fresh("hero_paladin", false, int(q))
		var t1 = Time.get_ticks_msec()
		main.open_map()
		var n := {}
		for p in S.map.props:
			var k: String = p[0].rstrip("0123456789")
			n[k] = n.get(k, 0) + 1
		print("зерно ", q, ": карта ", t1 - t0, " мс, показ ", Time.get_ticks_msec() - t1, " мс, предметов ", S.map.props.size(), " ", n)
		S.g.clear = true
		main.follow = false
		main.ui.visible = false
		main.world.zoom = 0.213
		main.world.cam = Vector2(750, 1140)
		await snap("land_%s_all" % q, 0.4)
		main.world.zoom = 0.62
		for p in S.map.nodes:
			if p.kind == "dragon":
				main.world.cam = p.p + Vector2(0, -40)
				await snap("land_%s_dragon" % q, 0.4)
				main.world.zoom = 1.6
				main.world.cam = p.p + Vector2(20, -50)
				await snap("land_%s_close" % q, 0.4)
				main.world.zoom = 0.62
		main.follow = true
		main.world.cam = S.hero_pos()
		await snap("land_%s_home" % q, 0.4)
		var m := 0
		for p in S.map.props:  # герой за деревом и за горой
			var b = Vector2(p[1] + 6, p[2] - (46 if "peak" in p[0] else 20))
			if (m == 0 and "pine" in p[0] or m == 1 and "peak" in p[0]) and p[2] > 700 and S.ground.open(b):
				main.follow = false
				S.g.at = [b.x, b.y]
				main.world.cam = b
				main.world.zoom = 1.6
				await snap("land_%s_behind%d" % [q, m], 0.4)
				m += 1
		main.world.zoom = 0.62
		var cpu := 0.0
		var gpu := 0.0
		var t2 = Time.get_ticks_usec()
		for i in 60:
			await get_tree().process_frame
			cpu += RenderingServer.viewport_get_measured_render_time_cpu(vp) / 60
			gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp) / 60
		print("  рисование кадра: процессор %.2f мс, видеокарта %.2f мс, вызовов %d, кадр целиком %.2f мс" % [cpu, gpu, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), (Time.get_ticks_usec() - t2) / 60000.0])
	main.ui.visible = true
	for k in ["dragon", "lair"]:  # как эти места выглядят на своей странице
		for i in S.map.nodes.size():
			if S.map.nodes[i].kind == k:
				S.g.node = i
				S.g.at = []
				main.enter(i)
				await snap("land_place_" + k, 0.6)
				main.modal = {}
				main.go("map")
	done_.emit()

## мелочь на карте: не лежит ли на горах, домах, воде и тропинках. По картинкам точка в точку: --decor 24
func decor_checks(n: int) -> void:
	var sheet: Image = load("res://art/land.png").get_image()
	sheet.decompress()
	var solid = func(q: Array, x: int, y: int) -> bool:
		var a: Array = D.land[q[0]]
		var u = Vector2((x - q[1]) / q[3] + a[4], (y - q[2]) / q[3] + a[5])
		return u.x >= 0 and u.y >= 0 and u.x < a[2] and u.y < a[3] and sheet.get_pixel(a[0] + int(u.x), a[1] + int(u.y)).a > 0.8
	var bad := {}
	var all := 0
	var drowned := {}
	for sd in range(1, n + 1):
		var m = MapGen.new(sd, false, true, 3)
		var big: Array = []
		for i in m.nodes.size():
			if m.nodes[i].kind != "cross":
				big.append([m.look(i, 0), m.nodes[i].p.x, m.nodes[i].p.y + 18, 1.0])
		for q in m.props:
			if "peak" in q[0]:
				big.append(q)
			var k0: String = q[0].rstrip("0123456789")
			if not k0 in ["reed", "lily", "shoal"]:
				var wet: int = m.wet_(Vector2(q[1], q[2]))
				if wet > 150:
					drowned[k0] = drowned.get(k0, 0) + 1
		for q in m.props:
			var t: String = q[0].rstrip("0123456789")
			if not t in ["tuft", "stuft", "flower", "rock", "bush", "fbush", "stump", "log", "mush", "sign", "reed", "lily", "shoal"]:
				continue
			all += 1
			var a: Array = D.land[q[0]]
			var box = Rect2(q[1] - a[4] * q[3], q[2] - a[5] * q[3], a[2] * q[3], a[3] * q[3])
			var hit := ""
			for y in range(int(box.position.y), int(box.end.y) + 1, 2):
				for x in range(int(box.position.x), int(box.end.x) + 1, 2):
					if hit == "" and solid.call(q, x, y):
						if not t in ["reed", "lily", "shoal"] and m.at(Vector2(x, y), 0) > 128:
							hit = "вода"
						var k = (int(y / 4.0) * m.mw + int(x / 4.0)) * 4
						if k >= 0 and k < m.paths.size() and m.paths[k + 1] > 90 and m.paths[k] > 90:
							hit = "тропа"
						for g in big:
							if absf(g[1] - x) < 150 and absf(g[2] - y) < 190 and solid.call(g, x, y):
								hit = "гора" if "peak" in g[0] else "дом"
			if hit:
				bad[t + " " + hit] = bad.get(t + " " + hit, 0) + 1
	print("карт ", n, ", мелочи ", all, ", не на месте: ", bad if bad else "ничего")
	print("на воде: ", drowned)

## вода и мосты карты крупно, по три кадра: --shots папка/ water 77
func shot_water() -> void:
	var u = OS.get_cmdline_user_args()
	S.fresh("hero_paladin", false, int(u[3]))
	main.open_map()
	S.g.clear = true
	main.follow = false
	main.ui.visible = false
	var l: Array = S.map.bridges.map(func(b): return b[0])
	for k in 3:  # самое мокрое место подальше от моста: озеро, река, озеро в снегу
		var b = Vector2.ZERO
		var bv := -1.0
		for i in 400:
			var p = Vector2(randf_range(150, 1350), randf_range(150, 2100))
			var v := 0.0
			for z in 24:
				v += S.map.at(p + Vector2.from_angle(z * TAU / 24) * (30 + z % 3 * 30), 0)
			if v > bv and l.all(func(q): return q.distance_to(p) > 260) and (k != 1) == (absf(p.y - S.map.ry(p.x)) > 160) and (k < 2 or S.map.snowy(p)):
				bv = v
				b = p
		l.append(b)
	for i in l.size():
		main.world.cam = l[i]
		main.world.zoom = 1.6
		for z in (3 if i >= l.size() - 3 else 1):
			await snap("w_%d_%d" % [i, z], 2.4)
	main.world.zoom = 0.62
	for i in l.size():
		main.world.cam = l[i]
		await snap("w_%d_far" % i, 0.3)
	print("мостов ", l.size() - 3)
	done_.emit()

## удары и способности по кадрам: --shots папка/ acts pa_pastukh,pa_gradoboy:2 (номер способности с единицы, без номера простой удар)
func shot_acts() -> void:
	var u = OS.get_cmdline_user_args()
	S.opt.near = false
	S.opt.sound = false
	for k in u[3].split(","):
		var id: String = k.get_slice(":", 0)
		var no := int(k.get_slice(":", 1)) if ":" in k else 0
		main.battle([S.man(id)], ["skelet", "skelet", "skelet"], {field = "meadow", seed = 5, title = "Бой"}, func(_a, _b): pass)
		await get_tree().create_timer(0.2).timeout
		var bt = main.bt
		bt.ended = true
		bt.stones.clear()
		bt.cover.clear()
		bt.pools.clear()
		bt.high.clear()
		var e = bt.men.filter(func(m): return m.ally)[0]
		var A: Dictionary = e.u.ab[no - 1] if no else {}
		var r: int = maxi(1, int(A.get("r", e.u.range))) if no else e.u.range
		var c := Vector2i(3 if r > 1 else 4, 3)
		if c.x % 2 != c.y % 2:
			c.x += 1
		e.c = c
		var q: Array = bt.men.filter(func(m): return not m.ally)
		var n := clampi(r, 1, 3)
		q[0].c = c + Vector2i(n * 2, 0)
		q[1].c = c + Vector2i(n * 2 - 1, 1)
		q[2].c = c + Vector2i(n * 2 - 1, -1)
		if k.count(":") > 1:  # третье число: с какой стороны цель, 0 справа и дальше по кругу
			q[0].c = c + [Vector2i(2, 0), Vector2i(1, -1), Vector2i(-1, -1), Vector2i(-2, 0), Vector2i(-1, 1), Vector2i(1, 1)][int(k.get_slice(":", 2))]
			q[1].c = Vector2i(c.x % 2, 0) + Vector2i(0, c.y % 2)
			q[2].c = q[1].c + Vector2i(2, 0)
			if no and A.aim == "around":  # бьёт по кругу: враги с трёх сторон
				q[1].c = c + Vector2i(-1, -1)
				q[2].c = c + Vector2i(-1, 1)
		if no and A.R.get("pw", "") == "hay":
			bt.stones[c + Vector2i(-2, 0)] = "hay"
			Hay.setup(bt)
		for m in bt.men:
			m.hp = 900
			m.mx = 900
			m.at = bt.xy(m.c)
			m.mt = -1
			m.born = -9999
		bt.auto = false
		bt.speed = 0.4
		await get_tree().create_timer(0.3).timeout
		bt.perform(e, A, q[0], e.c if no and bt.on_self(A) else q[0].c)
		var l: Array = []
		var t0: float = bt.clk
		var next := 0.0
		while l.size() < 21:
			await RenderingServer.frame_post_draw
			if bt.clk - t0 >= next:
				var im = get_viewport().get_texture().get_image()
				var f: float = im.get_width() / get_viewport().get_visible_rect().size.x
				var p: Vector2 = bt.get_global_transform_with_canvas() * bt.xy(c) * f
				var z: float = bt.get_global_transform_with_canvas().get_scale().x * f
				l.append(im.get_region(Rect2i(int(p.x - 130 * z), int(p.y - 150 * z), int(340 * z), int(230 * z)).intersection(Rect2i(Vector2i.ZERO, im.get_size()))))
				next += 85
		var w: int = l[0].get_width()
		var h: int = l[0].get_height()
		var out := Image.create(w * 7, h * 3, false, l[0].get_format())
		for i in l.size():
			out.blit_rect(l[i], Rect2i(0, 0, w, h), Vector2i(i % 7 * w, i / 7 * h))
		out.save_png(dir + "a_" + k.replace(":", "_") + ".png")
	done_.emit()

## поля боя по списку, по нескольку кадров, чтобы видеть движение: --shots папка/ kinds bridge,swamp 3
func shot_kinds() -> void:
	var u = OS.get_cmdline_user_args()
	S.opt.sound = false
	for k in u[3].split(","):
		main.battle(["hero_paladin", "kr_krestyanin", "pa_pastukh"].map(func(i): return S.man(i)), ["skelet", "volk"], {field = k, seed = int(u[4]) if u.size() > 4 else 3, title = "Бой"}, func(_a, _b): pass)
		for i in 60:
			await get_tree().create_timer(0.1).timeout
			if main.bt.waiting:
				break
		for i in 3:
			await snap("k_%s%d" % [k, i], 0.8)
	done_.emit()

## прокачка: один, два, три пути, замок, вершина, креатив
func shot_up() -> void:
	for cr in [false, true]:
		S.fresh("hero_luchnik", cr, 77)
		main.open_map()
		for i in ["luchnik", "kr_oborvanets", "pa_pastukh", "pa_shestovik", "volk", "ce_poslushnik", "skelet", "torgovets", "lyubitel_stavok", "pa_metatel_bumeranga", "gadyuka", "molodoy_drakon", "op_shchitnik"]:
			if D.units.has(i):
				S.add(i)
		for i in range(1 if cr else 0, S.g.squad.size()):
			S.g.squad[i].xp = i * 11
			main.sel = i
			main.up_pick = ""
			main.go("up")
			await snap(("cr_" if cr else "up_") + "%02d_%s" % [i, S.g.squad[i].id])
			if cr and i > 2:
				break
	done_.emit()

## победа над главным злодеем в походе: проверка конца игры и экрана итогов
func shot_boss() -> void:
	S.fresh("hero_luchnik", true, 9)
	main.open_map()
	for i in ["ce_svyatitel", "ce_magistr_ordena", "goliaf", "povelitel_plameni", "gadyuka", "nesokrushimy", "op_knyazhiy_griden", "korol_lesa", "vzroslyy_drakon"]:
		S.add(i)
	S.g.squad[1].camp = true
	S.g.squad[2].camp = true
	main.quick = true
	main.fight_foe(S.g.foes[0])
	await snap("boss", 0.6)
	print("выигран: ", S.g.won, ", главный злодей жив: ", S.g.foes[0].alive, ", ", main.modal.title)
	main.modal.btns[0][1].call()
	await snap("boss_after", 0.4)
	done_.emit()

## зелье силы: карточка до и после, нижняя плашка и карточка в бою
func shot_might() -> void:
	S.opt.sound = false
	S.fresh("hero_paladin", false, 12)
	S.g.items = {heal = 2, might = 3, rise = 1}
	main.open_map()
	main.go("squad")
	main.sel = 1
	await snap("mi_before", 0.4)
	main.give("might", S.g.squad[1])
	await snap("mi_drunk", 0.4)
	await snap("mi_after", 1.8)
	for f in S.g.squad:
		f.might = 1
	main.battle(S.alive(), ["volk", "volk"], {field = "vale", seed = 5, title = "Бой", gold = 0}, func(_w, _b): pass)
	for z in 60:
		await get_tree().create_timer(0.1).timeout
		if main.bt.waiting:
			break
	await snap("mi_battle", 0.4)
	done_.emit()

## поля боя долины: --shots папка/ vfields0 [зерно]
func shot_vfields0() -> void: shot_vfields(0)
func shot_vfields1() -> void: shot_vfields(1)
func shot_vfields2() -> void: shot_vfields(2)
func shot_vfields(part: int) -> void:
	S.opt.sound = false
	var ks: Array = Field.KIND.keys().filter(func(k): return Field.KIND[k].has("vale"))
	var homes := {vcamp = "v_house", varena = "v_arena", vforge = "v_forge", vquarry = "v_quarry", vstones = "v_circle", vbones = "v_fallen", vcave = "v_cave"}
	for i in ks.size():
		if i % 3 != part:
			continue
		var k: String = ks[i]
		var sd: int = (int(OS.get_cmdline_user_args()[3]) if OS.get_cmdline_user_args().size() > 3 else 1) * 100 + i
		main.battle(["hero_paladin", "op_shchitnik", "snayper", "piromant", "ce_tselitel"].map(func(q): return S.man(q)), [["velikan", "gruda_myshts", "velikan_shaman"], ["mamont", "velikan", "zemlekrushitel"]][i % 2], {field = k, seed = sd, title = Field.KIND[k].name, house = homes.get(k, ""), gold = 0}, func(_w, _b): pass)
		for z in 60:
			await get_tree().create_timer(0.1).timeout
			if main.bt.waiting:
				break
		if OS.get_cmdline_user_args().size() > 4:  # всё поле целиком
			main.cam.toggle()
		await snap("v_" + k, 0.9)
	done_.emit()

func shot_fields0() -> void: shot_fields(0)

func shot_fields1() -> void: shot_fields(1)

func shot_fields2() -> void: shot_fields(2)

func shot_fields(part: int) -> void:
	S.opt.sound = false
	for k in Field.KIND:
		if Field.KIND.keys().find(k) % 3 != part:
			continue
		main.fight.me = ["luchnik", "op_shchitnik", "snayper", "piromant", "ce_tselitel", "volk"].slice(0, 4 + hash(k) % 3)
		main.fight.foe = S.FOES[hash(k) % 4].army.slice(0, 6)
		main.fight.kind = main.WHERE.find(k)
		if OS.get_cmdline_user_args().size() > 3:  # другой вид тех же мест
			seed(int(OS.get_cmdline_user_args()[3]) * 100 + hash(k) % 97)
		main.start_free()
		for i in 60:
			await get_tree().create_timer(0.1).timeout
			if main.bt.waiting:
				break
		await snap("f_" + k, 0.3)
	done_.emit()

func shot_road() -> void:
	S.fresh("hero_paladin", false, 77)
	main.world.build(S.map, main.pixel)
	main.go("map")
	main.follow = true
	var e: Dictionary = S.map.edges.filter(func(q): return S.map.start in [q.a, q.b])[0]
	main.walk_to(S.map.along(e.a, e.b, e.len * 0.55))
	await snap("road1", 0.5)
	await snap("road2", 4.5)
	done_.emit()

func shot_sizes() -> void:
	for q in [["crypt", [5, 6]], ["court", [9, 9]], ["cliff", [9, 7]], ["cave", [6, 12]], ["forest", [8, 11]]]:
		main.battle(["hero_paladin", "kr_krestyanin", "pa_pastukh"].map(func(i): return S.man(i)), ["skelet", "skelet"], {field = q[0], size = q[1], seed = 11, title = "Бой"}, func(_a, _b): pass)
		for i in 60:
			await get_tree().create_timer(0.1).timeout
			if main.bt.waiting:
				break
		await snap("z_" + q[0], 0.3)
	print("кадров в секунду ", Engine.get_frames_per_second())
	done_.emit()

func shot_battle() -> void:
	main.fight.me = ["luchnik", "op_shchitnik", "snayper", "piromant", "goliaf", "ce_tselitel", "gadyuka", "ub_assasin"]
	main.fight.foe = S.FOES[0].army.duplicate()
	main.start_free()
	await snap("b1", 1.6)
	main.bt.auto = true
	if main.bt.waiting:
		main.bt.chosen.emit({t = "auto"})
	for i in 7:
		await snap("b%d" % (i + 2), 2.4)
	main.bt.auto = false
	await snap("b9", 4.0)
	if main.bt and main.bt.cur:
		main.info = main.bt.cur
	await snap("b10", 0.3)
	done_.emit()

func go(part := 0, parts := 1) -> void:
	Snd.mute = true
	var ids: Array = D.units.keys().filter(func(i): return i != "katapulta")
	var res := {}
	var t0 = Time.get_ticks_msec()
	var n := 0
	var rounds := 0
	seed(part * 77 + 5)
	for i in ids.size():
		if i % parts != part:
			continue
		var id: String = ids[i]
		for k in 2:
			var tier: int = maxi(0, D.units[id].tier)
			var same: Array = ids.filter(func(q): return absi(D.units[q].tier - tier) <= 1)
			var a: Array = [id, id if k else same.pick_random(), same.pick_random(), same.pick_random(), "skelet"]
			var b: Array = [same.pick_random(), same.pick_random(), same.pick_random(), same.pick_random(), "volk"]
			var x = Battle.new()
			add_child(x)
			x.fast = true
			x.gold = 300
			var out := []
			x.over.connect(func(w): out.append(w))
			var ks: Array = Field.KIND.keys()
			var sz: Array = [[], [5, 6], [], [9, 9], []][(i + k) % 5]
			x.ground_plan = Field.plan(ks[(i * 2 + k) % ks.size()], i * 3 + k + 1, a.size(), b.size(), i % 9 == 0, sz)
			x.setup(a, b, i * 3 + k + 1)
			x.start()
			if out.is_empty():
				print("НЕ КОНЧИЛСЯ ", a, b)
			n += 1
			rounds += x.round_
			for e in x.men + x.fallen:
				for u in e.used:
					res[u] = res.get(u, 0) + 1
			x.free()
	print("боёв ", n, ", кругов в среднем ", rounds / maxi(1, n), ", мс на бой ", (Time.get_ticks_msec() - t0) / maxi(1, n))

## старое сохранение (копия): загрузить, открыть карту, пройти и сохранить снова
func old_save(f: String) -> void:
	Snd.mute = true
	DirAccess.copy_absolute(f, ProjectSettings.globalize_path(S.SAVE))
	print("загружено: ", S.load_game(), ", день ", S.g.day, ", отряд ", S.g.squad.size(), ", место ", S.g.node, " из ", S.map.nodes.size(), ", мест в сохранении ", S.g.places.size())
	for i in S.g.places.size():
		if S.lord(i):
			print("  ", S.map.nodes[i].name, ": ", S.g.places[i].guard)
	main.open_map()
	await get_tree().create_timer(0.5).timeout
	var a: Vector2 = S.hero_pos()
	var near: Array = S.map.adj[S.g.node]
	print("стоит: ", S.map.nodes[S.g.node].name, " ", S.map.nodes[S.g.node].kind, ", дорог ", near.size())
	main.start_walk(near[0][0] if near.size() else S.map.start)
	await get_tree().create_timer(1.5).timeout
	print("идёт: ", roundi(S.hero_pos().distance_to(a)), ", экран ", main.scr)
	S.save()
	print("ещё раз: ", S.load_game())

func clean() -> void:
	for f in [S.slot(0), S.slot(1), S.slot(2), S.SETS]:
		if FileAccess.file_exists(f):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(f))
	get_tree().quit()

## остановка в любой точке тропинки, горы не на дороге, сила врагов у начала
func road_checks(from: int, count := 12) -> void:
	Snd.mute = true
	var tiers := {}
	var pw := {}
	var stops := 0
	var tries := 0
	for sd in range(from, from + count):
		S.fresh("hero_paladin", false, sd * 17 + 3)
		main.world.build(S.map, main.pixel)
		main.go("map")
		for p in S.map.props:
			if "peak" in p[0]:
				var a: Array = D.land[p[0]]
				for j in 8:
					for i in range(-3, 4):
						var u = 0.12 + 0.88 * j / 7.0
						var q = Vector2(p[1] + i / 3.0 * a[2] * p[3] / 2 * u, p[2] - a[5] * p[3] + a[3] * p[3] * j / 7.0)
						if S.map.at(q, 1) > 60:
							print("ГОРА НА ТРОПИНКЕ ", sd, " ", p)
		for i in S.map.nodes.size():
			for id in S.g.places[i].guard:
				var h: int = mini(8, S.map.hops(i))
				tiers.get_or_add(h, {}).get_or_add(D.units[id].tier, 0)
				tiers[h][D.units[id].tier] += 1
			if S.g.places[i].guard.size():
				pw.get_or_add(mini(8, S.map.hops(i)), []).append(S.power(S.g.places[i].guard))
		for v in S.g.foes:
			v.alive = false
		for p in S.g.places:
			p.guard = []
		seed(sd)
		for t in 14:
			var goal := Vector2.INF
			var to := -1
			if t < 10:  # открытая земля и тропинки поровну
				for q in 200:
					var p = main.spot(Vector2(randf() * S.map.W, randf() * S.map.H))
					if p != Vector2.INF and p.distance_to(S.hero_pos()) > 60 and S.ground.road(p) == (t % 2 == 0):
						goal = p
						break
				if goal == Vector2.INF:
					continue
				main.walk_to(goal)
				if randf() < 0.3:  # на ходу передумали
					for i in 9:
						main.walk_map(0.05)
					main.unpick()
					goal = S.hero_pos()
			else:
				var l: Array = range(S.map.nodes.size()).filter(func(i): return S.known(i) and (S.out() or i != S.g.node))
				to = l.pick_random()
				goal = S.map.nodes[to].p
				main.start_walk(to)
			tries += 1
			var k := 0
			while k < 4000 and S.trail.size():
				main.walk_map(0.05)
				_solid(sd)
				k += 1
			if main.modal.has("at") or main.modal.has("foe"):  # за день на развилку пришла новая шайка
				main.modal = {}
				tries -= 1
				continue
			main.modal = {}
			main.go("map")
			if S.hero_pos().distance_to(goal) > 12 or to >= 0 and (S.g.node != to or S.out()):
				print("НЕ ТАМ ", sd, " ", t, " ", goal, " ", S.hero_pos(), " ", S.g.node, " шагов ", k)
			else:
				stops += 1
			if t % 4 == 0:
				var h = S.hero_pos()
				S.save()
				S.load_game()
				if S.hero_pos().distance_to(h) > 1:
					print("СОХРАНЕНИЕ СДВИНУЛО ", sd)
	print("остановок верно ", stops, " из ", tries)
	for h in range(1, 9):
		if pw.has(h):
			print("переходов ", h, ": тиры ", tiers[h], " сила ", int(pw[h].min()), "-", int(pw[h].reduce(func(a, b): return a + b) / pw[h].size()), "-", int(pw[h].max()))
	S.fresh("hero_paladin", false, 5)
	print("сила отряда в начале ", int(S.power(S.alive())))

## герой не должен стоять в воде, в дереве и на горе. Проверка не смотрит на клетки, только на саму карту
func _solid(sd: int, p := Vector2.INF) -> void:
	if p == Vector2.INF:
		p = S.hero_pos()
	var e = S.map.near_road(p)
	if e.d < 18 or S.map.nodes.any(func(n): return n.p.distance_to(p) < 34):
		return
	if S.map.at(p, 0) > 125:
		print("В ВОДЕ ", sd, " ", p)
	for q in S.map.props:
		if absf(q[2] - p.y) < 90 and absf(q[1] - p.x) < 70 and D.land.has(q[0]):
			var a: Array = D.land[q[0]]
			if "peak" in q[0]:
				var up = (q[2] + (a[3] - a[5]) * q[3] - p.y) / (a[3] * q[3])
				if up > 0 and up < 0.7 and absf(p.x - q[1] - (a[2] * 0.5 - a[4]) * q[3]) < a[2] * q[3] * 0.5 * (1 - up) - 8:
					print("НА ГОРЕ ", sd, " ", p, " ", q, " клетка ", S.ground.at(p), " от дороги ", e.d)
			elif a[3] > 24 and Vector2(q[1], q[2]).distance_to(p) < 5:
				print("В ДЕРЕВЕ ", sd, " ", p, " ", q)

## в своих и зачищенных местах драться не с кем: нажимаем на странице места всё подряд
func own_checks() -> void:
	Snd.mute = true
	main.quick = true
	var n := 0
	for rich in [true, false]:
		S.fresh("hero_paladin", rich, 12)
		main.open_map()
		for v in S.g.foes:
			v.alive = false
		for i in S.map.nodes.size():
			var k: String = S.map.nodes[i].kind
			if k == "cross":
				continue
			main.clear_place(i, [])
			for y in [0, 250, 600]:
				for b in 40:
					main.modal = {}
					main.enter(i)
					main.scroll["place"] = float(y)
					await get_tree().process_frame
					await get_tree().process_frame
					var l: Array = main.hits.filter(func(q): return q.fn.is_valid())
					if b >= l.size():
						break
					l[b].fn.call()
					n += 1
					if S.vale():  # нажали «Войти в долину»: возвращаемся
						S.travel()
					if main.scr == "battle" or S.hostile(i) or main.modal.get("btns", []).any(func(q): return "бой" in q[0].to_lower() or "сраз" in q[0].to_lower()):
						print("БОЙ СО СВОИМИ ", k, " креатив ", rich)
						return
		for i in S.map.nodes.size():  # и за девять дней там никто сам не заводится
			S.g.places[i].quiet = 0.0
		for d in 180:
			S.pass_time(0.05)
		for i in S.map.nodes.size():
			if S.map.nodes[i].kind != "cross" and S.hostile(i):
				print("САМ ЗАВЁЛСЯ ", S.map.nodes[i].kind)
		# настоящий враг отбивает рудник
		var m: int = range(S.map.nodes.size()).filter(func(i): return S.map.nodes[i].kind == "mine")[0]
		var v: Dictionary = S.g.foes[1]
		v.alive = true
		v.node = S.map.adj[m][0][0]
		v.next = m
		v.pos = S.map.edge(v.node, m).len - 5
		S.stand(S.map.start)
		S.pass_time(0.05)
		main.place = m
		print("рудник отбит врагом: ", S.hostile(m), ", держит ", S.g.places[m].owner, ", помечен ", S.g.places[m].get("lost", false))
	print("свои места: нажатий ", n, ", боёв 0")

## злодей в замке, в логове, на развилке и в поле: что остаётся после победы. --villain 1 12
## как растут и захватывают злодеи, если герой игрока растёт в обычном темпе: --lords 1 6
func lords(from: int, n: int) -> void:
	Snd.mute = true
	var forms := {}
	for sd in range(from, from + n):
		var h: String = ["hero_paladin", "hero_skelet", "hero_mag", "hero_luchnik"][sd % 4]
		seed(sd)
		S.fresh(h, false, sd)
		main.world.build(S.map, main.pixel)
		S.g.calm = 999.0
		var all: int = S.map.nodes.filter(func(q): return S.INCOME.has(q.kind)).size()
		print("поход ", sd, " за ", h, ", мест с доходом ", all, ", злодеи ", S.g.foes.map(func(v): return S.title(v)))
		var line := ""
		for d in 50:
			if d % 9 == 8:  # отряд игрока: раз в девять дней ступень, раз в четыре дня новый боец
				for f in S.g.squad:
					var k: Array = D.kids_of(f.id)
					if k.size():
						f.id = k.pick_random()
						f.max = D.units[f.id].hp
						f.hp = f.max
			if d % 4 == 3 and S.g.squad.size() < 8:
				S.g.squad.append(S.man(["luchnik", "op_opolchenets", "kr_krestyanin"].pick_random()))
			S.g.gold = 500
			for i in 40:
				S.pass_time(0.025)
			if d in [2, 5, 9, 14, 21, 30, 40, 49]:
				line += "  день %d, игрок %d:" % [S.g.day, S.power(S.g.squad)]
				for v in S.g.foes:
					line += " %s т%d x%d сила %d мест %d;" % [S.title(v), D.units[v.army[0]].tier, v.army.size(), S.power(v.army), S.g.places.filter(func(p): return p.owner == v.k + 2).size()]
				line += "\n"
		print(line)
		for v in S.g.foes:
			forms[S.title(v)] = forms.get(S.title(v), 0) + 1
	print("кем стали: ", forms)

func villain_checks(from: int, n: int) -> void:
	Snd.mute = true
	main.quick = true
	var r := {}
	for sd in range(from, from + n):
		for how in ["castle", "lair", "cross", "road", "gang"]:
			seed(sd)
			S.fresh("hero_luchnik", true, sd)
			main.open_map()
			for i in ["ce_svyatitel", "ce_magistr_ordena", "goliaf", "povelitel_plameni", "gadyuka", "nesokrushimy", "op_knyazhiy_griden"]:
				S.add(i)
			var v: Dictionary = S.g.foes[1]
			for o in S.g.foes:
				o.alive = o == v and how != "gang"
			var l: Array = range(S.map.nodes.size()).filter(func(i): return S.map.nodes[i].kind == (how if how in ["castle", "lair"] else "cross") and i != S.map.boss)
			var i: int = l[0]
			if how in ["cross", "gang"]:
				S.g.places[i].guard = ["volk", "volk"]
			var to: int = S.map.adj[i][0][0]
			v.node = i
			v.next = to if how == "road" else -1
			v.pos = S.map.edge(i, to).len / 2 if how == "road" else 0.0
			v.wait = 99.0
			v.rest = 99.0  # тут проверяется итог боя, а не погоня
			var spot: Vector2 = S.map.nodes[i].p if how == "gang" else S.foe_pos(v)
			var guards: Array = S.g.places.map(func(p): return p.guard.duplicate())
			S.track.clear()
			S.tread(S.map.along(i, to, S.watch(i).y + 40) if how != "road" else S.map.along(i, to, v.pos - 75))
			main.set_out(spot, -1 if how == "road" else i)
			var k := 0
			while S.trail.size() and not main.modal and main.scr == "map" and k < 900:
				main.walk_map(0.05)
				k += 1
			var name: String = main.modal.get("title", "экран " + main.scr)
			var right: bool = name == ("Шайка" if how == "gang" else S.title(v))
			if not right:
				print("НЕ ТОТ БОЙ ", sd, " ", how, " ", name)
				continue
			if how != "gang":  # отступить можно, и герой уходит с глаз долой
				main.modal.btns[1][1].call()
				k = 0
				while S.trail.size() and not main.modal and k < 900:
					main.walk_map(0.05)
					k += 1
				if main.modal or how != "road" and S.hero_pos().distance_to(spot) < S.watch(i).y:
					print("НЕ УШЁЛ ОТ ЗЛОДЕЯ ", sd, " ", how)
				main.modal = {}
				main.set_out(spot, -1 if how == "road" else i)  # и вернуться
				k = 0
				while S.trail.size() and not main.modal and main.scr == "map" and k < 900:
					main.walk_map(0.05)
					k += 1
				if main.modal.get("title", "") != S.title(v):
					# сразу после отступления злодей не нападает, а по дороге могла заметить соседняя деревня
					main.modal = {}
					main.go("map")
					S.tread(S.map.along(i, to, 100.0 if how != "road" else S.map.edge(i, to).len / 2 - 60))
					main.meet(v)
			main.modal.btns[0][1].call()
			if main.modal.title != "Победа!":
				print("не победили ", sd, " ", how)
				continue
			main.modal.btns[0][1].call()
			var ok := true
			if how in ["castle", "lair"]:
				ok = not S.hostile(i) and S.g.node == i and main.scr == "place" and (how == "lair" or S.g.places[i].owner == 1)
			elif how == "road":  # гарнизоны вокруг те же
				for q in guards.size():
					if S.map.nodes[q].kind != "cross" and S.g.places[q].guard != guards[q]:
						ok = false
			if not ok:
				print("МЕСТО НЕ ТАК ", sd, " ", how)
			main.modal = {}
			main.go("map")
			# пять дней (после шайки три) на этом месте никого
			for o in S.g.foes:
				o.alive = not is_same(o, v)
				o.wait = 0.1
			var near: Array = range(S.map.nodes.size()).filter(func(q): return S.map.nodes[q].p.distance_to(spot) < (120 if how == "gang" else 230) and S.quiet(q))
			var stop: float = S.g.day + S.g.tod + (2.9 if how == "gang" else 4.9)
			for o in S.g.foes:  # оживлённые проверкой не должны уже стоять тут
				o.alive = o.alive and not o.node in near and not o.next in near
			S.stand(S.map.start)
			while S.g.day + S.g.tod < stop:
				S.pass_time(0.02)
				for q in near:
					if S.map.nodes[q].kind == "cross" and S.hostile(q) or S.g.foes.any(func(o): return o.alive and o.next < 0 and o.node == q):
						if ok:
							print("ЗАНЯТО ", sd, " ", how, " ", S.map.nodes[q].kind, " охрана ", S.hostile(q), " день ", S.g.day + S.g.tod, " тихо до ", S.g.places[q].quiet)
						ok = false
				for q in S.g.foes:
					if q.alive and q.next < 0 and S.map.nodes[q.node].kind == "cross" and S.hostile(q.node):
						print("ДВОЕ НА РАЗВИЛКЕ ", sd)
						ok = false
			if not ok:
				print("ПЛОХО ", sd, " ", how)
			r[how] = r.get(how, 0) + int(ok)
	print("злодеи: верно из ", n, ": ", r)

## нажать на экране «Отряд» то, что лежит под точкой
func tap_(p: Vector2) -> void:
	for down in [true, false]:
		var e = InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = down
		e.position = p + Vector2(main.OX, 0)
		main._input(e)
	await get_tree().process_frame
	await get_tree().process_frame

func rows() -> Array:
	return main.hits.filter(func(q): return q.r.size == Vector2(96, 38))

## зелья нажатием под бойцом: лечение, сила, оживить
func potion_checks() -> void:
	Snd.mute = true
	S.fresh("hero_paladin", false, 12)
	S.g.items = {heal = 2, might = 1, rise = 1}
	S.g.squad[1].hp = 0
	S.g.squad[2].hp = 5
	main.open_map()
	main.go("squad")
	main.sel = 1
	await frames()
	await tap_(rows()[2].r.get_center())
	print("поднят: ОЗ ", S.g.squad[1].hp, " из ", S.g.squad[1].max, ", зелий осталось ", S.g.items.rise, ", экран ", main.scr)
	main.sel = 2
	await frames()
	await tap_(rows()[0].r.get_center())
	print("раненый: ОЗ ", S.g.squad[2].hp, " из ", S.g.squad[2].max, ", осталось ", S.g.items.heal)
	S.g.squad[2].hp = S.g.squad[2].max
	await frames()
	await tap_(rows()[0].r.get_center())
	print("здоровому не тратится: ", S.g.items.heal == 1)
	await tap_(rows()[1].r.get_center())
	await tap_(rows()[1].r.get_center())
	print("сила: ", S.g.squad[2].might, ", осталось ", S.g.items.might)
	# в церкви можно купить прямо отсюда
	for i in S.map.nodes.size():
		if S.map.nodes[i].kind == "church":
			S.g.places[i].guard = []
			S.stand(i)
			break
	S.g.squad[1].hp = 0
	S.g.gold = 100
	main.sel = 1
	await frames()
	await tap_(rows()[2].r.get_center())
	await tap_(rows()[2].r.get_center())
	print("купили и подняли: ОЗ ", S.g.squad[1].hp, ", золото ", S.g.gold)
	S.save()
	print("сохранение: ", S.load_game(), " ", S.g.items)

## меню бойца: --shots папка/ heal
func shot_heal() -> void:
	S.fresh("hero_paladin", false, 12)
	main.open_map()
	await snap("tabs", 0.6)
	for i in ["ce_paladin", "op_shchitnik", "luchnik", "ce_lekar"]:
		S.add(i)
	S.g.items = {heal = 3, might = 1, rise = 2}
	S.g.squad[1].hp = 0
	S.g.squad[3].hp = 40
	S.g.squad[5].hp = 0
	main.go("squad")
	main.sel = 4
	await snap("healthy", 0.5)
	main.sel = 3
	await snap("wounded")
	main.give("heal", S.g.squad[3])
	await snap("healing", 0.5)
	main.sel = 1
	await snap("fallen", 1.5)
	S.g.items = {heal = 0, might = 0, rise = 0}
	await snap("fallen_none")
	main.sel = 4
	await snap("healthy_none")
	S.g.squad[4].hp = 20
	for i in S.map.nodes.size():
		if S.map.nodes[i].kind == "church":
			S.g.places[i].guard = []
			S.stand(i)
			break
	await snap("wounded_shop")
	var m: int = range(S.map.nodes.size()).filter(func(i): return S.map.nodes[i].kind == "mine")[0]
	S.g.creative = true
	main.clear_place(m, [])
	main.enter(m)
	await snap("mine_own", 0.5)
	S.g.creative = false
	S.g.places[m].merge({owner = 3, lost = true, guard = S.guard("mine", m)}, true)
	main.place = m
	await snap("mine_lost")
	done_.emit()

## враги на карте: погоня, бегство, чужой ход в карточке: --shots папка/ hunt
func shot_hunt() -> void:
	S.fresh("hero_paladin", false, 12)
	main.world.build(S.map, main.pixel)
	S.g.foes[0].alive = false
	S.g.clear = true
	main.go("map")
	var c: Array = range(S.map.nodes.size()).filter(func(i): return S.map.nodes[i].kind == "cross" and S.map.nodes[i].r <= 3)
	for p in S.g.places:
		p.guard = []
	var v: Dictionary = S.g.foes[1]
	v.node = c[0]
	v.wait = 9.0
	S.g.foes[2].alive = false
	var to: int = S.map.adj[c[0]][0][0]
	S.tread(S.map.along(c[0], to, 225))
	S.g.packs = [{home = c[-1], army = ["ub_nayomnik", "luchnik"], at = [S.hero_pos().x + 120, S.hero_pos().y + 40], mode = "", rest = 0.0}]
	S.g.packs[0].at = [S.ground.near(S.hero_pos() + Vector2(-60, 130), 90).x, S.ground.near(S.hero_pos() + Vector2(-60, 130), 90).y]
	S.g.calm = 0.0
	main.world.cam = S.hero_pos()
	main.set_out(S.map.along(c[0], to, 330), -1)
	await snap("hunt", 0.45)
	main.unpick()
	main.foe_card(v)
	await snap("hunt_card")
	main.modal = {}
	if S.g.packs.size():
		main.foe_card(S.g.packs[0])
	await snap("flee_card")
	main.modal = {}
	main.go("squad")
	await snap("speed")
	main.speed_info()
	await snap("speed_info")
	done_.emit()

## быстрота отрядов, бегство слабых, погоня сильных: --chase 1 10
func chase_checks(from: int, n: int) -> void:
	Snd.mute = true
	# 1. один и тот же путь разными отрядами
	S.fresh("hero_paladin", false, 12)
	main.world.build(S.map, main.pixel)
	main.go("map")
	S.g.foes = []
	for p in S.g.places:
		p.guard = []
	var ends: Array = range(S.map.nodes.size())
	ends.sort_custom(func(a, b): return S.map.nodes[a].p.distance_to(S.map.nodes[S.map.start].p) > S.map.nodes[b].p.distance_to(S.map.nodes[S.map.start].p))
	for i in ends:
		S.g.chart.append(i)
	for q in [["начальный", ["hero_paladin", "kr_krestyanin", "pa_pastukh"]], ["великаны", ["hero_paladin", "goliaf", "kostolom", "velikan", "gruda_myshts", "velikan"]], ["конница", ["hero_luchnik", "pa_konnyy_luchnik", "pa_arkanshchik", "pa_konnyy_zagonshchik", "pa_master_arkana"]], ["разный", ["hero_luchnik", "op_shchitnik", "luchnik", "ce_lekar", "kr_kuznets", "volk"]]]:
		S.g.squad = q[1].map(func(i): return S.man(i))
		S.stand(S.map.start)
		S.g.packs = []
		var t0: float = S.time()
		main.start_walk(ends[0])
		var k := 0
		while main.scr == "map" and k < 9000 and S.trail.size():
			for p in S.g.places:
				p.guard = []
			main.walk_map(0.05)
			k += 1
		print("%s: ход %s ×%.2f, дошёл %s за %.1f с, дней %.2f" % [q[0], S.Chase.word(S.pace()), S.pace(), S.g.node == ends[0], k * 0.05, S.time() - t0])
		main.modal = {}
		main.go("map")
	# 2 и 3. слабая шайка убегает, сильный злодей гонится
	var r := {шаек = 0, убежало = 0, поймано = 0, погонь = 0, догнали = 0, оторвался = 0, укрылся = 0}
	for sd in range(from, from + n):
		for how in ["flee", "hunt", "hide"]:
			S.fresh("hero_paladin", false, sd)
			seed(sd * 7)
			S.g.foes = S.g.foes.slice(0, 2)
			S.g.foes[0].alive = false
			for p in S.g.places:
				p.guard = []
			var c: Array = range(S.map.nodes.size()).filter(func(i): return S.map.nodes[i].kind == "cross" and S.map.nodes[i].r <= 3)
			if c.is_empty():
				continue
			var i: int = c[0]
			var v: Dictionary = S.g.foes[1]
			var e: Array = S.map.adj[i][0]
			S.stand(S.map.start)
			S.track.clear()
			if how == "flee":
				v.alive = false
				S.g.places[i].guard = ["ub_nayomnik", "luchnik"]
				S.g.squad = ["hero_paladin", "op_shchitnik", "op_shchitnik", "luchnik", "luchnik"].map(func(q): return S.man(q))
				S.tread(S.map.along(i, e[0], minf(S.map.edge(i, e[0]).len * 0.9, 240)))
			else:
				v.node = i
				v.next = -1
				v.wait = 9.0
				v.army = S.FOES[v.k].army.duplicate()  # взрослый злодей, иначе гнаться некому
				S.tread(S.map.along(i, e[0], minf(S.map.edge(i, e[0]).len * 0.9, 220)))
				if how == "hunt" and sd % 2:  # быстрый отряд уходит, медленный нет
					S.g.squad = ["hero_luchnik", "pa_konnyy_luchnik"].map(func(q): return S.man(q))
			S.g.calm = 0.0
			S.g.tod = 0.1
			main.modal = {}
			main.go("map")
			var h0: Vector2 = S.hero_pos()
			var began := false
			var k := 0
			var end := ""
			while k < 700 and end == "":
				if how == "flee":
					if S.g.packs.size() and main.prey.is_empty():
						main.follow_foe(S.g.packs[0])
					elif S.g.packs.is_empty():
						main.set_out(S.map.nodes[i].p, i)
				elif how == "hide" and v.mode == "hunt" and k > 20:
					S.stand(S.map.start)  # у своих
				elif S.trail.is_empty():
					main.set_out(S.map.nodes[S.map.start].p if how == "hunt" else h0 + Vector2(0, 60), -1)
				main.walk_map(0.05)
				if how == "hide" and not S.out():
					S.pass_time(0.01)
				k += 1
				for q in S.enemies():
					if q.at.size():
						if S.ground.near(S.foe_pos(q), 9) == Vector2.INF:
							print("ВРАГ НЕ ТАМ ", sd, " ", S.foe_pos(q))
						_solid(sd, S.foe_pos(q))
				began = began or v.mode == "hunt" or S.g.packs.size() > 0
				if main.modal:
					end = "встреча"
				elif how == "flee" and S.g.packs.size() and not S.sees(S.foe_pos(S.g.packs[0])):
					end = "скрылась"
				elif began and (how != "flee" and v.mode == "" or how == "flee" and (S.g.packs.is_empty() or S.g.packs[0].mode == "")):
					end = "конец"
			main.modal = {}
			if how == "flee":
				r["шаек"] += 1
				r["дней погони за шайкой"] = r.get("дней погони за шайкой", 0.0) + k * 0.05 * 0.14 / n
				r["поймано" if end == "встреча" else "убежало"] += 1
				if not began:
					print("НЕ УБЕГАЛА ", sd)
			elif not began:
				print("НЕ ПОГНАЛСЯ ", sd, " ", how, " герой вначале ", h0, " теперь ", S.hero_pos(), " злодей ", S.foe_pos(v), " ", v.mode, " силы ", S.power(v.army), " и ", S.power(S.alive()), " шагов ", k, " видно ", S.sees(S.foe_pos(v)))
			else:
				r["погонь"] += 1
				r["догнали" if end == "встреча" else "укрылся" if how == "hide" else "оторвался"] += 1
			if end == "":
				print("НЕ КОНЧИЛОСЬ ", sd, " ", how, " ", v.mode, " ", began, " ", S.g.packs, " герой ", S.hero_pos(), " путь ", S.trail.size(), " развилка ", S.map.nodes[i].p, " старт ", S.map.nodes[S.map.start].p, " дней ", S.time())
	print(r)
	# уходим от сильного злодея прямо прочь: великаны, обычный отряд, конница
	for q in [["великаны", ["hero_paladin", "velikan"]], ["обычные", ["hero_luchnik", "luchnik"]], ["конница", ["hero_luchnik", "pa_konnyy_luchnik", "pa_master_arkana"]]]:
		var u := [0, 0, 0]
		for sd in range(from, from + n):
			S.fresh("hero_paladin", false, sd)
			seed(sd)
			for p in S.g.places:
				p.guard = []
			for v in S.g.foes:
				v.alive = v.k == 1
			S.g.squad = q[1].map(func(i): return S.man(i))
			var v: Dictionary = S.g.foes[1]
			v.army = v.army + v.army  # заведомо сильнее
			var c: Array = range(S.map.nodes.size()).filter(func(i): return not S.map.adj[i].is_empty() and S.map.nodes[i].r <= 3)
			c.sort_custom(func(a, b): return int(S.map.nodes[a].kind == "cross") > int(S.map.nodes[b].kind == "cross"))
			v.node = c[0]
			v.wait = 9.0
			var vp: Vector2 = S.map.nodes[c[0]].p
			var best: Array = []
			for i in S.map.nodes.size():
				var e: Array = S.map.adj[c[0]][0]
				var hp: Vector2 = S.map.along(c[0], e[0], minf(S.map.edge(c[0], e[0]).len * 0.9, 170))
				var w: PackedVector2Array = S.ground.path(hp, S.map.nodes[i].p, [[vp, 160.0, 20.0]])
				var near := INF
				for z in w:
					near = minf(near, z.distance_to(vp))
				if w.size() > 1 and near > hp.distance_to(vp) - 25 and (best.is_empty() or S.ground.cost(w) > best[0]):
					best = [S.ground.cost(w), hp, w]
			if best.is_empty():
				continue
			S.tread(best[1])
			S.track.clear()
			S.g.calm = 0.0
			S.g.tod = 0.1
			main.modal = {}
			main.go("map")
			S.trail = best[2].slice(1)
			var began := false
			var k := 0
			while k < 900 and S.trail.size() and not main.modal and not (began and v.mode == ""):
				main.walk_map(0.05)
				began = began or v.mode == "hunt"
				k += 1
			u[0 if main.modal else 1 if began else 2] += 1
			main.modal = {}
		print("прочь от злодея, ", q[0], ": догнали ", u[0], ", ушли ", u[1], ", не гнался ", u[2])
	# сохранение посреди погони: враг там же, но успокоился, и есть передышка
	S.fresh("hero_paladin", false, from)
	S.g.calm = 0.0
	var f0: Dictionary = S.g.foes[1]
	S.tread(S.map.along(S.map.start, S.map.adj[S.map.start][0][0], 150))
	f0.at = [S.hero_pos().x + 5, S.hero_pos().y]
	f0.mode = "hunt"
	S.g.packs = [{home = S.map.nodes.size() - 1, army = ["volk", "volk"], at = [S.hero_pos().x, S.hero_pos().y - 90], mode = "flee", rest = 0.0, since = 0.0}]
	S.save()
	var ok0: bool = S.load_game()
	print("загрузка: ", ok0, ", злодей на месте ", S.foe_pos(S.g.foes[1]).distance_to(S.hero_pos()) < 6, ", шайка ", S.g.packs.size(), " ", S.g.packs[0].mode == "" and S.g.foes[1].mode == "", ", передышка %.2f дня" % (S.g.calm - S.time()))
	for k in 60:
		S.pass_time(0.05)
	print("через 3 дня: злодей ", S.g.foes[1].at, " ", S.g.foes[1].mode, ", шаек в пути ", S.g.packs.size())
	# 4. обычный поход: ходим наугад, от всех отступаем. Не наступают ли друг на друга и часто ли нападают
	var gaps: Array = []
	var early := 0
	for sd in range(from, from + n):
		S.fresh("hero_paladin", false, sd)
		seed(sd)
		main.world.build(S.map, main.pixel)
		main.modal = {}
		main.go("map")
		var last := -9.0
		for k in 5000:
			if S.trail.is_empty():
				for q in 60:
					var p = main.spot(S.hero_pos() + Vector2.from_angle(randf() * TAU) * randf_range(120, 420))
					if p != Vector2.INF:
						main.set_out(p, -1)
						if S.trail.size():
							break
			main.walk_map(0.05)
			var l: Array = S.enemies()
			for a in l.size():
				if l[a].at.size():
					_solid(sd, S.foe_pos(l[a]))
					if S.ground.near(S.foe_pos(l[a]), 9) == Vector2.INF:
						print("ЗАКРЫТО ", sd, " шаг ", k, " ", S.title(l[a]), " ", l[a].mode, " ", l[a].at, " впереди ", S.chase.paths.get(S.chase.key(l[a])), " герой ", S.hero_pos())
				for b in a:
					if S.foe_pos(l[a]).distance_to(S.foe_pos(l[b])) < 24:
						print("ДРУГ НА ДРУГЕ ", sd, " ", S.title(l[a]), " ", S.title(l[b]))
			if main.scr == "place":
				main.back_off(main.place) if S.hostile(main.place) else main.go("map")
			elif main.modal:
				if main.modal.has("foe"):
					if main.modal.foe.mode == "hunt":
						gaps.append(S.time() - last)
						early += int(S.time() < 2.0)
					last = S.time()
					main.retreat(main.modal.foe)
				elif main.modal.has("at"):
					main.back_off(main.modal.at)
				main.modal = {}
	gaps.sort()
	print("прогулки: догнали и напали ", gaps.size(), " за ", n, " походов, в первый день ", early, ", самое скорое нападение после прошлой встречи через ", gaps[0] if gaps.size() else -1, " дня")

## идём мимо замков и городов: где остановили, где заметили, отступление, привал, поражение посреди поля: --pass 1 40
func pass_checks(from: int, n: int) -> void:
	Snd.mute = true
	var r := {мимо = 0, ворота = 0, заметили = 0, отступили = 0, поле_сохранилось = 0}
	for sd in range(from, from + n):
		S.fresh("hero_paladin", false, sd)
		main.world.build(S.map, main.pixel)
		seed(sd)
		for v in S.g.foes:
			v.alive = false
		for i in S.map.nodes.size():
			if not S.map.nodes[i].kind in ["castle", "town"]:
				continue
			main.modal = {}
			main.go("map")
			S.g.tod = 0.2
			var ends: Array = S.map.adj[i].map(func(e): return S.map.along(i, e[0], S.watch(i).y + 50))
			S.stand(S.map.start)
			S.track.clear()
			S.tread(ends[0])
			S.look_around()
			main.set_out(ends[1], -1)
			var k := 0
			while S.trail.size() and k < 3000:
				main.walk_map(0.05)
				_solid(sd)
				k += 1
				if main.modal or main.scr != "map":
					break
			if main.scr == "map" and not main.modal:
				r["мимо"] += 1
				var h = S.hero_pos()
				S.save()
				S.load_game()
				r["поле_сохранилось"] += int(S.hero_pos().distance_to(h) < 1 and S.out())
				for v in S.g.foes:
					v.alive = false
				main.sleep_(0.25)
				if S.hero_pos().distance_to(h) > 1:
					print("ПРИВАЛ СДВИНУЛ ", sd)
				continue
			if main.modal.has("foe"):  # по дороге догнал отряд
				var foe: Dictionary = main.modal.foe
				main.modal = {}
				main.retreat(foe)
				k = 0
				while S.trail.size() and k < 3000 and not main.modal:
					main.walk_map(0.05)
					k += 1
				r["от отряда"] = r.get("от отряда", 0) + 1
				if main.modal or S.hero_pos().distance_to(S.foe_pos(foe)) < 90:
					print("НЕ УШЁЛ ОТ ОТРЯДА ", sd, " ", S.hero_pos().distance_to(S.foe_pos(foe)), " ", main.modal.get("title", ""))
				main.modal = {}
				continue
			var at: int = main.place if main.scr == "place" else main.modal.at
			r["ворота" if main.scr == "place" else "заметили"] += 1
			main.modal = {}
			main.back_off(at)
			k = 0
			while S.trail.size() and k < 3000 and not main.modal:
				main.walk_map(0.05)
				k += 1
			if main.scr == "map" and not main.modal and S.hero_pos().distance_to(S.map.nodes[at].p) > S.watch(at).y and S.ground.open(S.hero_pos()):
				r["отступили"] += 1
			else:
				print("  стоит ", S.hero_pos(), " открыто ", S.ground.open(S.hero_pos()), " рядом ", S.ground.near(S.hero_pos(), 30), " дорог отсюда ", range(S.map.nodes.size()).filter(func(z): return S.ground.path(S.hero_pos(), S.ground.near(S.map.nodes[z].p, 90)).size() > 1).size(), " из ", S.map.nodes.size())
				print("НЕ ОТСТУПИЛ ", sd, " ", at, " ", main.scr, " ", S.hero_pos().distance_to(S.map.nodes[at].p), " круг ", S.watch(at).y, " окно ", main.modal.get("title", ""), " охрана ", S.g.places[at].guard.size())
			main.lose(null)
			if S.out() or S.trail.size() or S.g.node != S.map.start:
				print("НЕ ДОМА ", sd)
	print(r)

## враги держат почти все места, первый бой всегда по силам, замок бывает можно обойти: --held 1 100
func held_checks(from: int, n: int) -> void:
	Snd.mute = true
	var cnt := {}
	var held := {}
	var free_ := 0
	var safe := 0.0
	var win := 0
	var bad := 0
	var by := [0, 0]
	var maps := 0
	var land := 0.0
	var t_map := 0
	var t_ground := 0
	var t_path := 0
	var paths := 0
	var slow := 0
	for sd in range(from, from + n):
		seed(sd)
		var t0 = Time.get_ticks_usec()
		var m = MapGen.new(sd, false, true, 2)
		t_map += Time.get_ticks_usec() - t0
		t0 = Time.get_ticks_usec()
		var gr = S.Ground.new(m)
		t_ground += Time.get_ticks_usec() - t0
		S.fresh(main.HERO.values()[sd % 4][1], false, sd)
		land += S.ground.cell.count(1) / float(S.ground.cell.size())
		for i in S.map.nodes.size():
			var k: String = S.map.nodes[i].kind
			cnt[k] = cnt.get(k, 0) + 1
			held[k] = held.get(k, 0) + int(S.hostile(i))
			t0 = Time.get_ticks_usec()
			var l = S.ground.path(S.map.nodes[S.map.start].p, S.map.nodes[i].p)
			t_path += Time.get_ticks_usec() - t0
			slow = maxi(slow, Time.get_ticks_usec() - t0)
			paths += 1
			if i != S.map.start and l.size() < 2:
				print("НЕ ДОЙТИ ", sd, " ", i)
		var near: Array = S.reach()
		safe += near.filter(func(i): return not S.hostile(i)).size() / float(S.map.nodes.size())
		# первый бой: берём самого слабого врага, до которого можно дойти, и дерёмся по-настоящему, без найма
		var l: Array = near.filter(S.hostile)
		l.sort_custom(func(a, b): return S.power(S.g.places[a].guard) < S.power(S.g.places[b].guard))
		if l.is_empty() or strong(S.g.places[l[0]].guard) > 0.85:
			bad += 1
			print("НЕТ БОЯ ПО СИЛАМ ", sd)
		else:
			var x = Battle.new()
			add_child(x)
			x.fast = true
			x.gold = 100
			var out := []
			x.over.connect(func(w): out.append(w))
			x.ground_plan = Field.plan("forest", sd, 3, S.g.places[l[0]].guard.size(), false, [])
			x.setup(S.alive(), S.g.places[l[0]].guard, sd)
			x.start()
			win += int(out.size() and out[0])
			x.free()
		# обход: с одной стороны замка или города на другую, не попадаясь охране
		var any := false
		for i in S.map.nodes.size():
			if not S.map.nodes[i].kind in ["castle", "town"] or not S.hostile(i):
				continue
			var r: Vector2 = S.watch(i)
			var c: Vector2 = S.map.nodes[i].p
			var ends: Array = S.map.adj[i].map(func(e): return S.map.along(i, e[0], r.y + 30))
			for a in ends.size():
				for b in a:
					var w: PackedVector2Array = S.ground.path(ends[a], ends[b], [[c, r.x + 8, 40.0], [c, r.y + 8, 3.0]])
					var ok: bool = S.ground.cost(w) < 1100
					for q in range(1, w.size()):
						if Geometry2D.get_closest_point_to_segment(c, w[q - 1], w[q]).distance_to(c) < r.x:
							ok = false
					by[0] += int(ok)
					by[1] += 1
					any = any or ok
		maps += int(any)
	for k in cnt:
		if k != "cross":
			print("  ", MapGen.KINDS[k][0], ": под охраной ", held[k], " из ", cnt[k])
	print("карт ", n, ", первого боя нет на ", bad, ", выиграно первых боёв ", win, ", без боя доступно мест ", roundi(safe / n * 100), "%, открытой земли ", roundi(land / n * 100), "%")
	print("замок или город обходится: ", by[0], " из ", by[1], " дорог мимо, хоть один на ", maps, " картах из ", n)
	print("мс: карта ", t_map / n / 1000, ", клетки ", t_ground / n / 1000, ", путь в среднем ", t_path / paths / 1000.0, ", самый долгий ", slow / 1000.0)

func fog_checks() -> void:
	Snd.mute = true
	for sd in [1, 7, 42, 77, 111, 2026]:
		S.fresh("hero_paladin", false, sd)
		var a: int = S.g.node
		assert(S.g.chart.size() > 1 and S.g.chart.size() < S.map.nodes.size())
		assert(S.fog.size() == S.FW * S.FH)
		var unknown: Array = range(S.map.nodes.size()).filter(func(i): return not S.known(i))
		assert(not unknown.is_empty())
		for i in unknown:
			main.start_walk(i)
			assert(S.trail.is_empty())
		for e in S.map.adj[a]:
			assert(S.known(e[0]))
			assert(S.plan(S.map.nodes[e[0]].p, e[0]).size() >= 2)
		var b: int = S.map.adj[a][0][0]
		S.g.node = b
		S.scout(b)
		var chart = S.g.chart.duplicate()
		var seen = S.g.seen.duplicate()
		var memory = S.fog.duplicate()
		S.save()
		assert(S.load_game())
		assert(S.g.chart == chart and S.g.seen == seen and S.fog == memory)
		S.g.clear = true
		assert(S.known(unknown[0]) and S.sees(S.map.nodes[unknown[0]].p))
		S.g.clear = false
		print("FOG PASS seed ", sd, " chart ", chart.size(), "/", S.map.nodes.size())

func strong(l: Array) -> float:
	return S.power(l) / maxf(1.0, S.power(S.alive()))

## новая форма карт: всё ли достижимо, сухо ли под местами, на месте ли потайные места и не видно ли их с дороги
func map_checks(from: int, to: int, dir: String) -> void:
	Snd.mute = true
	var bad := 0
	var kinds := {}
	var sides := [0, 0, 0, 0]
	var few := 0
	var n_ := 0
	var ms := [0, 0]
	var cross_ := [0, 0, 0]
	for sd in range(from, to):
		for v in [false, true]:
			var t := Time.get_ticks_msec()
			var m = MapGen.new(sd + 1, v, true, 2)
			ms[int(v)] += Time.get_ticks_msec() - t
			if not v:
				cross_[1] += m.nodes.filter(func(q): return q.kind == "cross").size()
				cross_[2] += m.nodes.size()
				cross_[0] += MapGen.new(sd + 1, false, true).nodes.filter(func(q): return q.kind == "cross").size()
			var g := S.Ground.new(m, v)
			var who := "%s %d (%s, край %d): " % ["долина" if v else "Север", sd + 1, m.coast.kind, m.exit]
			if not v:
				kinds[m.coast.kind] = kinds.get(m.coast.kind, 0) + 1
				sides[m.exit] += 1
				if m.nodes[m.start].p.distance_to(m.post) < 900:
					print(who, "врата слишком близко к деревне: ", roundi(m.nodes[m.start].p.distance_to(m.post)))
					bad += 1
			var at: Vector2 = m.door[2] if v else m.nodes[m.start].p
			var gate: int = range(m.nodes.size()).filter(func(i): return m.nodes[i].kind == "gates")[0]
			if g.path(m.nodes[gate].p + Vector2(0, -60 if v else 46), m.door[2]).size() > 1 and not v and m.exit == 0 and g.path(m.nodes[gate].p + Vector2(0, 46), m.door[2])[-1].distance_to(m.door[2]) < 12:
				print(who, "врата пропускают без боя")
				bad += 1
			g.unlock(m)
			if not v:
				var wet := 0
				var where := Vector2.ZERO
				for e in m.edges:
					for q in e.pts:
						if int(-m.land(q)) > wet:  # вода начинается в 32 точках за краем суши
							wet = int(-m.land(q))
							where = q
				if wet > 0:
					print(who, "дорога заходит в море на ", wet, " ", where, " берега ", m.coast.side(where.y, 0), " ", m.coast.side(where.y, 1))
					bad += 1
			var secrets := 0
			for i in m.nodes.size():
				var q: Dictionary = m.nodes[i]
				if q.kind == "olymp":
					continue
				var w := g.path(at, q.p)
				if w.size() < 2 and i != m.start or w.size() and w[-1].distance_to(q.p) > 45:
					print(who, "не дойти: ", q.kind, " ", q.name, " ", q.p)
					bad += 1
				if m.land(q.p) < 30 and q.kind != "gates":
					print(who, "место за краем карты: ", q.kind, " ", q.p)
					bad += 1
				if q.has("secret"):
					secrets += 1
					if m.near_road(q.p).p.distance_to(q.p) < 110:
						print(who, "потайное место у дороги: ", q.name)
						bad += 1
			if g.path(at, m.door[2]).size() < 2 and not v:
				print(who, "во врата не пройти")
				bad += 1
			n_ += 1
			few += int(secrets < 6)
			if secrets < 4:
				print(who, "потайных мест всего ", secrets)
				bad += 1
			if dir:
				await map_picture(sd + 1, v, dir)
	print("перекрёстков на карте Севера: новая ", cross_[1] / maxi(1, to - from), ", прежняя ", cross_[0] / maxi(1, to - from), "; узлов ", cross_[2] / maxi(1, to - from))
	print("карт ", n_, ", ошибок ", bad, ", фигуры ", kinds, ", врата вверху/справа/внизу/слева ", sides, ", меньше шести потайных мест на ", few, "; мс: Север ", ms[0] / maxi(1, to - from), ", долина ", ms[1] / maxi(1, to - from))
## карта целиком одной картинкой, вдвое меньше
func map_picture(sd: int, v: bool, dir: String) -> void:
	S.fresh("hero_paladin", true, sd)
	if v:
		S.travel()
	main.scr = "map"
	main.world.build(S.map, main.pixel)
	main.world.show()
	for k in 90:
		await get_tree().process_frame
	var im := Image.create(S.map.W, S.map.H, false, Image.FORMAT_RGBA8)
	var y := 0
	for b in [main.world.bake, main.world.bake2]:
		var p: Image = b.get_texture().get_image()
		if p.get_width() > 10:
			p.convert(Image.FORMAT_RGB8)  # прозрачность тут лишняя
			p.convert(Image.FORMAT_RGBA8)
			im.blit_rect(p, Rect2i(0, 0, p.get_width(), p.get_height()), Vector2i(0, y))
			y += p.get_height()
	var atlas: Image = D.t_land.get_image()
	if atlas.is_compressed():
		atlas.decompress()
	atlas.convert(Image.FORMAT_RGBA8)
	var l: Array = S.map.props.map(func(q): return [q[2], q[0], q[1], q[2]])
	for i in S.map.nodes.size():
		if S.map.nodes[i].kind != "cross":
			var q: Dictionary = S.map.nodes[i]
			l.append([q.p.y + 12, main.world.art(i), q.p.x, q.p.y + 18])
	for q in S.map.extra:
		l.append([q[2] + 12, q[0], q[1], q[2] + 18])
	l.sort_custom(func(a, b): return a[0] < b[0])
	for q in l:
		if D.land.has(q[1]):
			var a: Array = D.land[q[1]]
			im.blend_rect(atlas, Rect2i(a[0], a[1], a[2], a[3]), Vector2i(int(q[2] - a[4]), int(q[3] - a[5])))
	for i in S.map.nodes.size():
		var q: Dictionary = S.map.nodes[i]
		var c := Color.RED if i == S.map.start else Color.MAGENTA if q.has("secret") else Color.YELLOW if q.kind == "gates" else Color.WHITE
		if q.kind != "cross":
			im.fill_rect(Rect2i(int(q.p.x) - 9, int(q.p.y) + 22, 18, 18), c)
	im.resize(S.map.W / 3, S.map.H / 3, Image.INTERPOLATE_BILINEAR)
	im.save_png(dir + "map_%s_%02d.png" % ["v" if v else "n", sd])

## бот проходит поход сам, без показа
func vale_checks(from: int, to: int) -> void:
	Snd.mute = true
	pass
	var bad := 0
	for sd in range(from, to):
		for form in [0, 1, 2]:
			var m = MapGen.new(sd + 1, false, true, form)
			var g1 := S.Ground.new(m, false)  # пока страж жив, прохода нет нигде
			var top_ := 0
			for x in range(0, 0 if m.exit else m.W, 10):
				top_ += int(g1.open(Vector2(x + 5, 5)))
			if top_:
				print("ВРАТА МОЖНО ОБОЙТИ ", sd + 1)
				bad += 1
			g1.unlock(m)
			if g1.path(m.nodes[m.start].p, m.door[2]).size() < 2 or g1.path(m.nodes[m.start].p, m.door[2])[-1].distance_to(m.door[2]) > 12:
				print("ЧЕРЕЗ ВРАТА НЕ ПРОЙТИ ", sd + 1)
				bad += 1
			var mv = MapGen.new(sd + 1, true, true, form)
			var g2 := S.Ground.new(mv)
			for x in range(0, mv.W, 10):
				for y in [mv.H - 120, mv.H - 65, mv.H - 25]:
					if (mv.cold.x >= 0 or absf(x + 5 - mv.W / 2.0) > 30) and g2.open(Vector2(x + 5, y)):
						print("ДЫРА В СТЕНЕ ДОЛИНЫ ", sd + 1, " ", x, " ", y)
						bad += 1
			var peak_: Vector2 = mv.nodes[S.spot("olymp")].p
			if g2.path(mv.door[2], peak_).size() > 1 and g2.path(mv.door[2], peak_)[-1].distance_to(peak_) < 40:
				print("К ОЛИМПУ МОЖНО МИМО ВОЖАКА ", sd + 1)
				bad += 1
			g2.unlock(mv)
			var up_ := g2.path(mv.door[2], peak_)
			if up_.size() < 2 or up_[-1].distance_to(peak_) > 40:
				print("ЗА ТРОН НЕ ПРОЙТИ ", sd + 1)
				bad += 1
			if g2.path(mv.door[2], mv.nodes[S.spot("j1")].p).size() < 2:
				print("ИЗ ВРАТ НЕ ВЫЙТИ ", sd + 1)
				bad += 1
			if not m.nodes.any(func(n): return n.kind == "gates"):
				print("НЕТ ВРАТ ", sd + 1)
				bad += 1
	S.fresh("hero_paladin", from % 2 == 0, from + 1)
	S.g.places[S.map.start].owner = 1
	var gate: int = S.gates()
	var foes: int = S.g.foes.size()
	for i in S.map.nodes.size():
		for id in S.g.places[i].guard:
			if S.g.places[i].guard.count(id) > 2 and S.map.nodes[i].kind != "dragon":
				print("ОДИНАКОВЫЕ ", S.map.nodes[i].name, " ", S.g.places[i].guard)
				bad += 1
				break
	var t_ := Time.get_ticks_msec()
	MapGen.new(from + 1, true, true, 2)
	var t1_ := Time.get_ticks_msec()
	MapGen.new(from + 1, false, true, 2)
	print("карта долины %d мс, Севера %d мс" % [t1_ - t_, Time.get_ticks_msec() - t1_])
	print("страж ", S.g.places[gate].guard, " сила ", S.power(S.g.places[gate].guard))
	S.clear_boss(gate)
	S.stand(gate)
	S.travel()
	if not S.vale() or S.map.nodes[S.g.node].kind != "gates" or S.g.places.size() != S.map.nodes.size():
		print("ДОЛИНА НЕ ОТКРЫЛАСЬ")
		bad += 1
	for i in S.map.nodes.size():
		var n: Dictionary = S.map.nodes[i]
		if n.kind == "olymp":
			continue
		if n.kind != "cross" and i != S.g.node and S.ground.path(S.map.nodes[S.g.node].p, n.p).is_empty():
			print("НЕ ДОЙТИ: ", n.name)
			bad += 1
		if from == 0 and S.held(i):
			print(n.r, " ", n.name, " ", S.power(S.g.places[i].guard), " ", S.g.places[i].guard)
	S.g.places[2].owner = 1
	var inc: int = S.income()
	S.save()
	S.load_game()
	if not S.vale() or S.g.places[2].owner != 1 or S.income() != inc or S.map.nodes[S.g.node].kind != "gates":
		print("СОХРАНЕНИЕ В ДОЛИНЕ СЛОМАНО")
		bad += 1
	S.travel()
	if S.vale() or S.g.node != gate or S.g.foes.size() != foes or S.income() != inc or not S.g.places[gate].done:
		print("НАЗАД ВЕРНУЛОСЬ НЕ ТО ", S.g.node, " ", gate, " ", S.income(), " ", inc)
		bad += 1
	S.travel()
	if S.g.places[2].owner != 1:
		print("ДОЛИНА ЗАБЫЛА ЗАХВАТ")
		bad += 1
	S.g.no_gates = true  # поход из пробной сборки, где врата были у всех: герой должен вернуться на Север целым
	S.save()
	if not S.load_game() or S.vale() or S.map.nodes.any(func(n): return n.kind == "gates") or S.g.places.size() != S.map.nodes.size() or S.g.foes.size() != foes or int(S.g.node) >= S.map.nodes.size():
		print("СТАРЫЙ ПОХОД ИЗ ДОЛИНЫ НЕ ОТКРЫЛСЯ")
		bad += 1
	S.next_day() if S.has_method("next_day") else S.save()
	print("долина ", from, "..", to, " ошибок ", bad)
func door_trip(what: String) -> void:
	Snd.mute = true
	main.quick = true
	var bad := []
	if what.ends_with(".json"):  # чужое сохранение: только копия
		FileAccess.open(S.SAVE, FileAccess.WRITE).store_string(FileAccess.get_file_as_string(what))
		if not S.load_game():
			bad.append("НЕ ОТКРЫЛОСЬ")
		main.open_map()
		print("открыто: долина ", S.vale(), ", креатив ", S.g.creative, ", место ", S.map.nodes[S.g.node].name)
		if S.vale():
			main.through()
			await door_walk()
			if S.vale():
				bad.append("ИЗ ДОЛИНЫ НЕ ВЫЙТИ")
			print("на Севере: ", not S.vale(), ", врата взяты ", S.g.places[S.gates()].done)
	else:
		var sd := int(what) if what.is_valid_int() else 7
		seed(sd)
		S.fresh(main.HERO.values()[sd % 4][1], false, sd + 1, 0 if what == "old" else 1 if what == "1" else 3)
		if what == "old":  # поход из версии до 1.9.19: врат на карте не было
			S.g.places.resize(MapGen.new(S.g.seed, false, false).nodes.size())
			S.g.erase("valley")
			S.g.fog = Marshalls.raw_to_base64(S.fog)
			FileAccess.open(S.SAVE, FileAccess.WRITE).store_string(JSON.stringify(S.g))
			if not S.load_game():
				bad.append("НЕ ОТКРЫЛОСЬ")
		main.open_map()
	var gate: int = S.gates()
	if S.map.nodes[gate].kind != "gates":
		bad.append("НЕТ ВРАТ")
	elif S.hostile(gate):
		main.through()
		if S.trail.size():
			bad.append("МИМО СТРАЖА")
		for id in ["zemlekrushitel", "nesokrushimy", "goliaf", "vechny_strazh", "kostolom", "syn_gor", "otets_plemeni"]:
			if D.units.has(id) and S.g.squad.size() < 9:
				S.g.squad.append(S.man(id))
		if not S.known(gate):
			bad.append("ВРАТА НЕ ОТМЕЧЕНЫ")
		print("врата разведаны ", S.known(gate), ", день ", S.g.day)
		for t in 60:
			if S.g.places[gate].done:
				break
			main.go("map")
			main.start_walk(gate)
			await door_walk()
			S.heal_all(1.0)
			if t > 56:
				print("  стоит: ", main.scr, " ", S.hero_pos(), " ", main.place, " ", main.modal.get("title", ""), " ", main.modal.keys(), " враги ", S.enemies().map(func(v): return [v.army[0], v.get("alive"), v.get("mode")]), " живых ", S.alive().size(), " путь ", S.trail.size())
			if main.scr == "place" and main.place != gate:  # остановила чужая охрана: считаем, что её прошли
				S.g.places[main.place].guard = []
			if main.scr == "place" and main.place == gate:
				while S.alive().size() < 9:
					S.g.squad.append(S.man(["goliaf", "nesokrushimy", "syn_gor", "kostolom"].pick_random()))
				main.fight_place(gate)
				print("бой у врат: ", main.modal.get("title", "?"))
				main.modal.btns[0][1].call()
				main.modal = {}
				S.heal_all(1.0)
				for f in S.g.squad:
					f.hp = f.max
		if not S.g.places[gate].done:
			bad.append("СТРАЖ НЕ ПОБЕЖДЁН")
	if bad.is_empty():
		main.go("map")
		main.start_walk(gate)
		await door_walk()
		main.enter(gate)
		await get_tree().process_frame
		main.go("map")
		main.through()
		await door_walk()
		if not S.vale():
			bad.append("ВО ВРАТА НЕ ВОЙТИ")
		S.save()
		if not S.load_game() or not S.vale():
			bad.append("СОХРАНЕНИЕ В ДОЛИНЕ НЕ ОТКРЫЛОСЬ")
		if bad.is_empty() and what != "old":  # и обратно
			main.open_map()
			main.start_walk(S.gates())
			await door_walk()
			main.enter(S.gates())
			main.go("map")
			main.through()
			await door_walk()
			if S.vale():
				bad.append("ИЗ ДОЛИНЫ НЕ ВЫЙТИ")
			elif S.hero_pos().distance_to(S.map.nodes[S.gates()].p) > 160:
				bad.append("ВЫШЕЛ НЕ У ВРАТ %s" % S.hero_pos())
	print("вход в долину ", what, ": в долине ", S.vale(), ", креатив ", S.g.creative, ", ошибок ", bad.size(), " ", bad)
## потайные места от края лаза до награды: --nooks 3
func nook_trip(sd: int) -> void:
	Snd.mute = true
	main.quick = true
	var bad := []
	S.fresh("hero_paladin", false, sd + 1)
	var bag_ := func() -> int: return S.g.bag.values().reduce(func(a, b): return a + b, 0)
	for v in [false, true]:
		if v:
			S.clear_boss(S.gates())
			S.stand(S.gates())
			S.travel()
		main.open_map()
		while S.g.squad.size() < 9:
			S.g.squad.append(S.man(["goliaf", "nesokrushimy", "syn_gor", "kostolom"].pick_random()))
		for i in S.map.nodes.size():
			var n: Dictionary = S.map.nodes[i]
			if not n.has("secret"):
				continue
			var pl: Dictionary = S.g.places[i]
			if S.known(i) and not v:
				bad.append(n.name + ": уже известно")
			S.stand(n.by)
			for t in 5:  # по дороге могли остановить
				main.go("map")
				main.set_out(n.mouth, -1)
				await door_walk()
				if S.hero_pos().distance_to(n.mouth) < 20:
					break
				if main.scr == "place":
					S.g.places[main.place].guard = []
			if not pl.get("hint", false) and not S.known(i):
				bad.append("%s: лаз не замечен, до него %d, экран %s %s" % [n.name, n.mouth.distance_to(S.hero_pos()), main.scr, S.map.nodes[main.place].name])
			main.go("map")
			for t in 5:  # и внутри тоже
				main.go("map")
				main.set_out(n.p + Vector2(0, 14), -1)
				await door_walk()
				if S.known(i) or main.scr == "place" and main.place == i:
					break
				if main.scr == "place":
					S.g.places[main.place].guard = []
			if not S.known(i):
				bad.append("%s: не найдено, герой %s место %s" % [n.name, S.hero_pos(), n.p])
			for f in S.g.squad:
				f.hp = f.max
			main.enter(i)
			var gold: int = S.g.gold
			var xp: int = S.g.squad[0].xp
			var bag: int = bag_.call()
			if n.kind in ["den", "cairn"]:
				if not S.hostile(i):
					bad.append(n.name + ": охраны нет")
				var who: Array = pl.guard.duplicate()
				for t in 6:
					if S.took(i):
						break
					for f in S.g.squad:
						f.hp = f.max
					main.fight_place(i)
					main.modal.btns[0][1].call()
					main.modal = {}
				print("  ", n.name, ": охрана ", who, ", золото +", S.g.gold - gold, ", вещей +", bag_.call() - bag)
				if not S.took(i) or bag_.call() <= bag:
					bad.append(n.name + ": награды нет")
			elif n.kind == "nook":
				S.goods(i)
				if pl.goods.size() != 5:
					bad.append("в лавке вещей %d" % pl.goods.size())
				print("  ", n.name, ": ", pl.goods.map(func(z): return [S.Items.ITEMS[z].n, main.cost(z)]))
			else:
				main.call({hollow = "find_", hermit = "lesson", ring = "circle"}[n.kind], i)
				print("  ", n.name, ": золото +", S.g.gold - gold, ", вещей +", bag_.call() - bag, ", опыт +", S.g.squad[0].xp - xp, ", сила ", S.g.squad[0].might)
				main.modal = {}
			main.go("map")
		S.save()
		if not S.load_game():
			bad.append("СОХРАНЕНИЕ НЕ ОТКРЫЛОСЬ")
	print("потайные места ", sd, ": ошибок ", bad.size(), " ", bad)
## дойти до конца пути; встречных обходим
func door_walk() -> void:
	var n := 0
	while (S.trail.size() or main.modal) and n < 4000 and main.scr == "map":
		n += 1
		if main.modal:
			if main.modal.has("at") and S.map.nodes[int(main.modal.at)].has("secret"):
				main.modal = {}
				return
			if main.modal.has("at") and int(main.modal.at) != S.gates():
				S.g.places[main.modal.at].guard = []
			elif main.modal.has("at") and S.hostile(S.gates()):
				main.enter(S.gates())
				main.modal = {}
				return
			main.modal = {}
			S.g.packs = []
			for v in S.g.foes:
				v.alive = false
		main.walk_map(0.1)
		if n % 40 == 0:
			await get_tree().process_frame

func trip(sd: int, creative := false) -> void:
	Snd.mute = true
	seed(sd)
	main.quick = true
	S.fresh(main.HERO.values()[sd % 4][1], creative, sd)
	main.open_map()
	var t0 = Time.get_ticks_msec()
	var lost := 0
	var seen := 0
	var line := ""
	var idle := 0
	var turn := 0
	while Time.get_ticks_msec() - t0 < 22000 and not S.g.won and S.g.day < 90:
		turn += 1
		for f in S.g.squad:
			while S.ready_up(f):
				var k = D.kids_of(f.id).filter(func(i): return S.allowed(i) == "")
				if k.is_empty():
					break
				k.sort_custom(func(a, b): return S.power([a]) > S.power([b]))
				main.up_pick = k[0]
				main.promote(f)
		main.go("map")
		var best := -1
		var bs := 1e9
		var near = S.reach().filter(S.known)
		# Spend earned potions and take calculated risks once the economy is stable.
		for f in S.g.squad:
			if S.g.items.rise > 0 and f.hp <= 0 and S.alive().size() < 8:
				main.give("rise", f)
				f.camp = false
			if S.g.items.heal > 0 and f.hp > 0 and f.hp < f.max * 0.45:
				main.give("heal", f)
		var hurt = S.alive().any(func(f): return f.hp < f.max * 0.7)
		var risk := 0.65
		if S.g.day >= 10 and S.alive().size() >= 5:
			risk = 0.88
		if S.g.day >= 25 and S.alive().size() >= 6 and S.g.gold >= 200:
			risk = 1.08
		for i in S.map.nodes.size():
			if not hurt and main.hostile(i) and i != S.g.node and strong(S.g.places[i].guard) < risk and i in near:
				var v = strong(S.g.places[i].guard) + S.map.nodes[i].p.distance_to(S.hero_pos()) / 4000.0 - (0.30 if S.INCOME.has(S.map.nodes[i].kind) else 0.0)
				if v < bs:
					bs = v
					best = i
		for i in S.map.nodes.size():
			if (hurt or S.alive().size() < 8 and S.g.gold > 60 and randf() < 0.4) and S.map.nodes[i].kind in ["village", "town", "tavern", "castle"] and not main.hostile(i) and i in near:
				var v = S.map.nodes[i].p.distance_to(S.hero_pos()) / 4000.0 - 3.0
				if v < bs:
					bs = v
					best = i
		# Prefer claiming unguarded income sites; a real campaign needs income.
		if not hurt:
			for i in near:
				if S.INCOME.has(S.map.nodes[i].kind) and not main.hostile(i) and S.g.places[i].owner != 1:
					var v = S.map.nodes[i].p.distance_to(S.hero_pos()) / 4000.0 - 4.0
					if v < bs:
						bs = v
						best = i
		var target: Dictionary = {}
		for v in S.g.foes:
			if v.alive and S.sees(S.foe_pos(v)) and S.foe_home(v) >= 0 and v.node != S.g.node and v.node in near and strong(v.army) < risk:
				target = v
		if target and not hurt and bs > -3.0:
			best = target.node
		if not hurt and (best < 0 or (S.g.wins >= 8 and S.power(S.alive()) > 600 and bs > -3.0 and target.is_empty())):
			var frontier: Array = near.filter(func(i): return i != S.g.node and not main.hostile(i) and (not S.scouted(i) or S.map.adj[i].any(func(e): return not S.known(e[0]))))
			frontier.sort_custom(func(a, b): return (S.map.nodes[a].r * 500.0 + S.map.nodes[a].p.distance_to(S.hero_pos())) < (S.map.nodes[b].r * 500.0 + S.map.nodes[b].p.distance_to(S.hero_pos())))
			if frontier.size():
				best = frontier[0]
		if best < 0:
			idle += 1
			main.sleep_(0.25)
			main.modal = {}
			continue
		if best == S.g.node and not main.hostile(best) and not S.out():
			main.enter(best)
		else:
			main.start_walk(best)
		var steps := 0
		while S.trail.size() and steps < 3000 and main.scr == "map" and not main.modal:
			main.walk_map(0.1)
			steps += 1
		if steps >= 3000:
			print("ЗАВИС В ПУТИ ", sd)
			break
		if main.modal and main.modal.has("btns") and main.scr == "map":
			var brave: bool = not hurt and strong(S.g.places[main.modal.at].guard if main.modal.has("at") else main.modal.foe.army) < risk
			main.modal.btns[0 if brave else mini(1, main.modal.btns.size() - 1)][1].call()
			seen += 1
			if not brave and main.scr != "battle":
				while S.trail.size() and not main.modal:
					main.walk_map(0.1)
				main.modal = {}
				S.pass_time(0.5)
		if main.scr == "place":
			if main.hostile(main.place):
				if not hurt and strong(S.g.places[main.place].guard) < risk:
					main.fight_place(main.place)
				else:
					main.back_off(main.place)
					while S.trail.size() and not main.modal:
						main.walk_map(0.1)
			else:
				if S.INCOME.has(S.map.nodes[main.place].kind) and S.g.places[main.place].owner != 1:
					main.capture(main.place)
				for i in range(S.stock(main.place).size() - 1, -1, -1):
					if S.alive().size() < 8 and S.price(S.stock(main.place)[i]) <= S.g.gold - S.wages() * 2 and (S.g.gold > 120 or S.income() >= S.wages() + D.units[S.stock(main.place)[i]].pay - 2):
						S.hire(main.place, i)
				if S.g.gold >= 40 and S.g.squad.any(func(f): return f.hp <= 0) and S.map.nodes[main.place].kind != "village":
					var f = S.g.squad.filter(func(q): return q.hp <= 0)[0]
					if S.can(S.POTIONS.rise[2]):
						S.pay(S.POTIONS.rise[2])
						f.hp = f.max / 2
				if hurt:
					var lodging = S.map.nodes[main.place].kind in ["village", "town", "tavern", "castle"]
					var fee = 0 if S.g.places[main.place].owner == 1 else 12
					if lodging and S.can(fee):
						S.pay(fee)
						main.sleep_(1.0)
					else:
						main.sleep_(0.25)
		while S.g.squad.size() > 9 and S.g.squad.any(func(f): return f.hp <= 0 and not f.hero):
			S.g.squad.erase(S.g.squad.filter(func(f): return f.hp <= 0 and not f.hero)[0])
		for f in S.g.squad:
			f.camp = f.hp <= 0 and not f.hero
		if main.scr == "battle":
			if main.modal.title != "Победа!":
				lost += 1
			main.modal.btns[0][1].call()
		main.modal = {}
		if main.scr != "map":
			main.go("map")
		if S.g.day % 15 == 0 and not line.ends_with("д%d " % S.g.day):
			line += "%s[%d зол, сила %d, тир %d, %d поб] д%d " % ["", S.g.gold, S.power(S.alive()), S.g.squad.map(func(f): return D.units[f.id].tier).max(), S.g.wins, S.g.day]
		if randi() % 6 == 0:
			await get_tree().process_frame
	S.save()
	var before = JSON.stringify(S.g).length()
	var ok = S.load_game()
	print("поход ", sd, ": ходов ", turn, ", дней ", S.g.day, ", побед ", S.g.wins, ", поражений ", lost, ", встреч ", seen, ", выигран ", S.g.won, ", врагов живо ", S.g.foes.filter(func(v): return v.alive).size(), ", спал ", idle, ", замков и пр. ", S.g.places.filter(func(p): return p.owner == 1).size(), ", отряд ", S.g.squad.size(), ", сохранение ", ok, " ", absi(before - JSON.stringify(S.g).length()), "\n   ", line)

## случайные нажатия по всему, что есть на экране
func monkey(sd: int) -> void:
	Snd.mute = true
	seed(sd)
	main.quick = sd % 2 == 0
	var t0 = Time.get_ticks_msec()
	var been := {}
	var n := 0
	while Time.get_ticks_msec() - t0 < 22000:
		await get_tree().process_frame
		if "fight" in OS.get_cmdline_user_args() and main.scr != "battle":  # только бой
			main.modal = {}
			main.battle(["luchnik", "op_shchitnik", "piromant", "pa_pastukh"].map(func(i): return S.man(i)), ["skelet_voin", "volk", "luchnik"], {field = Field.KIND.keys().pick_random(), seed = n, size = [7, 11], title = "Бой"}, func(_a, _b): main.go("menu"))
			await get_tree().process_frame
		been[main.scr] = been.get(main.scr, 0) + 1
		var h: Array = main.hits.filter(func(q): return q.fn.is_valid())
		var p = Vector2(randf() * main.W, randf() * main.H)
		if h.size() and randf() < 0.8:
			p = h.pick_random().r.get_center()
		if p.distance_to(Vector2(21, 24)) < 30 and randf() < 0.6:
			continue
		if main.scr == "menu" and randf() < 0.02:
			main.creative = sd % 3 == 0
		for down in [true, false]:
			var e = InputEventMouseButton.new()
			e.button_index = MOUSE_BUTTON_LEFT
			e.pressed = down
			e.position = p + Vector2(main.OX, 0)
			main._input(e)
		n += 1
	print("обезьянка ", sd, ": нажатий ", n, ", экраны ", been)

## настоящие щелчки мышью: дойти до места, войти в бой и ударить. bash tools/run.sh --click [номер карты]
func click(p: Vector2) -> void:
	for down in [true, false]:
		var e = InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = down
		e.position = get_viewport().get_final_transform() * p
		e.global_position = e.position
		Input.parse_input_event(e)
		await get_tree().process_frame
		await get_tree().process_frame

func press(k: Key, sec := 0.0) -> void:
	for down in [true, false]:
		var e = InputEventKey.new()
		e.keycode = k
		e.physical_keycode = k
		e.pressed = down
		Input.parse_input_event(e)
		await get_tree().process_frame
		if down and sec > 0:
			await get_tree().create_timer(sec).timeout
	await get_tree().process_frame

## нажать кнопку, в которую сейчас попадает точка интерфейса
func ui_click(p: Vector2) -> void:
	await click(p + Vector2(main.OX, 0))

func clicks(sd: int) -> void:
	Snd.mute = true
	seed(sd)
	S.fresh("hero_paladin", true, sd)
	for i in ["ce_paladin", "goliaf", "piromant"]:
		S.add(i)
	main.open_map()
	await get_tree().create_timer(0.4).timeout
	var from: Vector2 = S.hero_pos()
	# 1. щелчок по соседнему месту, второй щелчок ведёт туда
	var to: int = S.map.adj[S.g.node][0][0]
	main.follow = false
	main.world.cam = S.map.nodes[to].p
	await get_tree().create_timer(0.1).timeout
	await click(main.world.to_screen(S.map.nodes[to].p))
	print("место выбрано: ", main.world.pick == to, " или герой уже идёт: ", S.trail.size() > 0)
	if S.trail.is_empty() and main.world.pick == to:
		await click(main.world.to_screen(S.map.nodes[to].p))
	await get_tree().create_timer(0.5).timeout
	print("герой идёт: ", S.hero_pos().distance_to(from) > 40)
	# 2. карта тянется мышью и отпускается
	var t0 = Time.get_ticks_msec()
	while main.scr == "map" and main.modal.is_empty() and Time.get_ticks_msec() - t0 < 9000 and S.trail.size():
		await get_tree().process_frame
	print("дошёл: экран ", main.scr, ", окно ", main.modal.get("title", "нет"))
	main.go("map")
	# 3. клавиши: идти, пока держим
	main.steered = false
	S.stand(S.g.node)
	for k in [KEY_W, KEY_D, KEY_A, KEY_S]:
		if main.scr != "map" or main.modal:
			break
		var a: Vector2 = S.hero_pos()
		await press(k, 0.6)
		print("клавиша ", OS.get_keycode_string(k), ": сдвиг ", roundi(S.hero_pos().distance_to(a)))
	# 3б. щелчок по тропинке: дойти и встать; щелчок в стороне: остановиться на ходу
	main.modal = {}
	main.go("map")
	S.stand(S.map.start)
	for p in S.g.places:
		if p.owner == 0:
			p.eyed_guard = p.guard
			p.guard = []
	var ed: Dictionary = S.map.edges.filter(func(q): return S.map.start in [q.a, q.b])[-1]
	for part in [0.5, 0.35]:
		var goal: Vector2 = S.map.along(ed.a, ed.b, ed.len * part)
		main.follow = false
		main.world.cam = goal
		await get_tree().create_timer(0.15).timeout
		await click(main.world.to_screen(goal))
		t0 = Time.get_ticks_msec()
		while main.modal.is_empty() and S.trail.size() and Time.get_ticks_msec() - t0 < 6000:
			await get_tree().process_frame
		print("щелчок по тропинке: стоит ", S.trail.is_empty(), ", промах ", roundi(S.hero_pos().distance_to(goal)))
	# 3в. щелчок по траве; кнопка «Стоять» на ходу
	for part in 2:
		var goal := Vector2.INF
		for q in 4000:
			var p: Vector2 = S.hero_pos() + Vector2(randf_range(-240, 240), randf_range(-240, 240))
			if S.ground.at(p) == 1 and p.distance_to(S.hero_pos()) > 140 and main.spot(p) == p and range(S.map.nodes.size()).all(func(i): return S.map.nodes[i].p.distance_to(p) > 80):
				goal = p
				break
		main.follow = false
		main.world.cam = goal
		await get_tree().create_timer(0.15).timeout
		await click(main.world.to_screen(goal))
		t0 = Time.get_ticks_msec()
		while main.modal.is_empty() and S.trail.size() and Time.get_ticks_msec() - t0 < 9000:
			await get_tree().process_frame
			if part and Time.get_ticks_msec() - t0 > 400:
				await ui_click(Vector2(160, main.H - main.BOT - 58 - 26))
				break
		print("щелчок по траве" + (" и «Стоять»" if part else "") + ": стоит ", S.trail.is_empty(), ", до цели ", roundi(S.hero_pos().distance_to(goal)))
	for p in S.g.places:
		if p.has("eyed_guard"):
			p.guard = p.eyed_guard
	# 4. бой: место с охраной, кнопка «В бой», удары щелчками
	main.modal = {}
	for i in S.map.nodes.size():
		if S.map.nodes[i].kind in ["castle", "mine", "graves"] and main.hostile(i):
			S.stand(i)
			main.go("map")
			main.enter(i)
			break
	await get_tree().create_timer(0.3).timeout
	await press(KEY_ENTER)
	print("бой с клавиатуры: ", main.scr == "battle", " экран ", main.scr, " место ", main.place, " охрана ", S.g.places[main.place].guard, " окно ", main.modal.get("title", "нет"), " кнопка ", main.main_fn)
	if main.scr != "battle":
		return
	t0 = Time.get_ticks_msec()
	var hits := 0
	var moves := 0
	main.bt.speed = 4.0
	while main.scr == "battle" and main.modal.is_empty() and Time.get_ticks_msec() - t0 < 26000:
		await get_tree().process_frame
		if not (main.bt and main.bt.waiting):
			continue
		var e = main.bt.cur
		var foes: Array = main.bt.men.filter(func(q): return main.bt.foe(q, e) and not q.dead)
		var can: Array = foes.filter(func(q): return main.bt.can_hit(e) and main.bt.hit_from(e, q, main.bt.way) != null)
		if can.size():
			hits += 1
			await ui_click(main.scr_of(main.bt.pos_of(can[0]) - Vector2(0, 8)))
		else:
			var l: Array = main.bt.way.keys().filter(func(c): return not main.bt.way[c].busy)
			l.sort_custom(func(a, b): return a.y < b.y)
			if l.size() and randf() < 0.8:
				moves += 1
				await ui_click(main.scr_of(main.bt.xy(l[0]) - Vector2(0, 4)))
			else:
				await press(KEY_SPACE)
		if main.info:
			main.info = null
	print("ходов щелчками ", moves, ", ударов ", hits, ", итог: ", main.modal.get("title", "бой не закончен"))

## прогулка с туманом: что видно после пяти переходов, и широкое окно
func shot_walk() -> void:
	S.fresh("hero_paladin", false, 12)
	main.open_map()
	# к дальней точке по траве
	var far := Vector2.INF
	for q in 9000:
		var p: Vector2 = S.hero_pos() + Vector2(randf_range(-260, 260), randf_range(-300, 60))
		if S.ground.at(p) == 1 and p.distance_to(S.hero_pos()) > 200 and main.spot(p) == p and range(S.map.nodes.size()).all(func(i): return S.map.nodes[i].p.distance_to(p) > 90):
			far = p
			break
	main.walk_to(far)
	await snap("g0", 0.3)
	await snap("g1", 1.2)
	main.unpick()
	S.g.clear = true
	# мимо замка: путь в обход
	for i in S.map.nodes.size():
		if S.map.nodes[i].kind in ["castle", "town"] and S.hostile(i) and S.map.adj[i].size() > 1:
			var e: Array = S.map.adj[i].map(func(q): return S.map.along(i, q[0], S.watch(i).y + 60))
			S.tread(e[0])
			main.go("map")
			main.world.cam = S.map.nodes[i].p
			main.follow = false
			main.set_out(e[-1], -1)
			main.follow = false
			var on = main.world.walking
			await snap("pass%d" % i, 0.05)
			main.unpick()
	main.follow = true
	S.stand(S.map.start)
	for i in S.map.nodes.size():
		if S.map.nodes[i].kind in ["castle", "town"]:
			main.meet_guard(i)
			break
	await snap("noticed", 0.3)
	main.modal = {}
	S.g.clear = false
	S.fresh("hero_skelet", false, 12)
	main.open_map()
	await snap("w0", 0.6)
	for i in 6:
		var l: Array = S.map.adj[S.g.node].map(func(e): return e[0]).filter(func(n): return S.map.nodes[n].r <= S.map.nodes[S.g.node].r)
		S.g.node = l.pick_random() if l.size() else S.map.adj[S.g.node][0][0]
		S.scout(S.g.node)
	main.world.cam = S.hero_pos()
	await snap("w1", 0.6)
	main.world.zoom = 0.4
	await snap("w2", 0.5)
	main.world.zoom = 0.62
	for i in S.map.nodes.size():
		if S.map.nodes[i].kind == "dungeon":
			S.g.node = i
			S.scout(i)
			break
	S.g.places[S.g.node].guard = []
	S.g.places[S.g.node].owner = 0
	main.follow = true
	await snap("w3", 1.2)
	main.fight.me = ["hero_paladin", "hero_mag", "hero_luchnik", "hero_skelet"]
	main.fight.foe = ["volk", "skelet_voin", "ogonyok", "op_shchitnik", "molodoy_drakon"]
	main.start_free()
	await snap("w4", 2.0)
	done_.emit()


# ================================================================ экраны отряда, лавки и прокачки
var bad := 0

## побег по тропе, невидимки и аркан: --shots папка/ away. Печатает, что вышло
func shot_away() -> void:
	S.opt.sound = false
	var res := {}
	main.battle(["hero_paladin", "op_kopeyshchik", "pa_master_arkana", "luchnik", "ub_ten"].map(func(i): return S.man(i)), ["ub_nochnoy", "ub_ten", "skelet", "volk"], {field = "forest", seed = 5, title = "Бой"}, func(w, b): res.win = w; res.fled = b.fled; res.left = b.left_list.map(func(e): return [e.name, e.hp]); res.dead = b.fallen.filter(func(e): return e.ally).size())
	var b: Battle = main.bt
	await snap("away0", 1.2)
	var t0 := Time.get_ticks_msec()
	var first := true
	while not b.ended and Time.get_ticks_msec() - t0 < 40000:
		await get_tree().process_frame
		if not b.waiting:
			continue
		var e: Battle.F = b.cur
		if first:
			first = false
			await snap("away1", 0.3)
			print("невидимок не видно: ", b.men.filter(func(q): return b.unseen(q)).map(func(q): return q.u.name), " выходы ", b.exits, " поле ", Battle.COLS, "x", Battle.ROWS)
		var c := b.way_out(e, b.way)
		if c.x >= 0:
			if S.opt.get("x", 0) == 0:
				S.opt.x = 1
				await snap("away2", 0.3)
			main.step_out(e)
			main.step_out(e)
		else:
			var z = Battle.F.new()
			z.c = b.exits[0]
			b.chosen.emit({t = "move", c = b.toward(e, z, b.way)})
			await get_tree().process_frame
			if b.waiting and b.cur == e:
				b.chosen.emit({t = "skip"})
	S.opt.erase("x")
	await snap("away3", 1.4)
	print("итог ", res)
	# аркан: притянуть и увести за собой через свой капкан
	main.battle(["pa_master_arkana", "hero_paladin"].map(func(i): return S.man(i)), ["op_opolchenets", "luchnik"], {field = "meadow", seed = 5, title = "Бой"}, func(_w, _b): pass)
	b = main.bt
	while not (b.waiting and b.cur.id == "pa_master_arkana"):
		await get_tree().process_frame
		if b.waiting and b.cur.id != "pa_master_arkana":
			b.chosen.emit({t = "skip"})
	var m: Battle.F = b.cur
	var q: Battle.F = b.men.filter(func(x): return not x.ally)[0]
	q.c = b.closest(m.c + Vector2i(1, -3), 2)
	q.at = b.xy(q.c)
	b.way = b.route(m)
	var A: Dictionary = b.acts(m)[0]
	A.R.tow = 1
	b.chosen.emit({t = "use", A = A, q = q, c = m.c})
	while not (b.waiting and b.cur == m and m.tow):
		await get_tree().process_frame
		if b.waiting and b.cur != m:
			break
	print("на аркане: ", m.tow.name if m.tow else "никого", " ходов ", m.mv)
	await snap("tow1", 0.2)
	var to := b.closest(m.c + Vector2i(-6, 0), 3)
	b.lay(m, m.c + Vector2i(-2, 0), {trap = "kapkan", n = "Капкан", R = {trap = {dmg = 20}}}) if D.traps.rows.has("kapkan") else null
	b.chosen.emit({t = "move", c = to if b.way.has(to) else b.way.keys()[-1]})
	await snap("tow2", 0.35)
	await snap("tow3", 0.5)
	print("враг теперь ", q.c, " хозяин ", m.c, " ОЗ врага ", q.hp, "/", q.mx)
	done_.emit()

## сколько мс процессора уходит на кадр боя: --shots папка/ speed
func shot_speed() -> void:
	S.opt.sound = false
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	main.battle(["hero_paladin", "op_kopeyshchik", "pa_master_arkana", "luchnik", "ub_ten", "ce_tselitel", "piromant", "kr_viking"].map(func(i): return S.man(i)), ["skelet", "volk", "medved", "op_latnik", "luchnik", "skelet_luchnik", "ogonyok", "kaban"], {field = "forest", seed = 5, title = "Бой"}, func(_w, _b): pass)
	var b: Battle = main.bt
	while not b.waiting:
		await get_tree().process_frame
	for mode in ["всё", "без бойцов", "без поля", "без надписей", "пусто"]:
		b.visible = not mode in ["без бойцов", "пусто"]
		main.show_field(not mode in ["без поля", "пусто"])
		main.ui.visible = not mode in ["без надписей", "пусто"]
		for i in 40:
			await get_tree().process_frame
		var t0 := Time.get_ticks_usec()
		var c := 0.0
		for i in 200:
			await get_tree().process_frame
			c += RenderingServer.get_frame_setup_time_cpu()
		print("%-14s кадр %.2f мс, вызовов рисования %d" % [mode, (Time.get_ticks_usec() - t0) / 200000.0, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
	done_.emit()

## враг в воде, лаве и топи: --shots папка/ dunk
func shot_dunk() -> void:
	S.opt.sound = false
	for kind in ["bridge", "lava", "swamp"]:
		var b: Battle
		for sd in range(1, 30):
			main.battle(["op_tarashchik" if D.units.has("op_tarashchik") else "op_taranshchik", "pa_master_arkana"].map(func(i): return S.man(i)), ["op_latnik", "kr_viking"], {field = kind, seed = sd, title = "Бой"}, func(_w, _b): pass)
			b = main.bt
			if b.pools.size():
				break
		while not b.waiting:
			await get_tree().process_frame
		var m: Battle.F = b.men.filter(func(x): return x.id == "pa_master_arkana")[0]
		var l: Array = b.men.filter(func(x): return not x.ally)
		var w: Vector2i = b.pools.keys()[0]
		for c in b.pools:
			if b.closest(c, 1).x >= 0:
				w = c
		l[0].c = b.closest(w, 2)
		l[0].at = b.xy(l[0].c)
		m.c = b.closest(l[0].c, 2)
		m.at = b.xy(m.c)
		m.tow = l[0]
		b.cur = m
		m.act = 1
		m.mv = 4
		b.way = b.route(m)
		await snap("dunk_%s0" % kind, 0.3)
		print(kind, " низина ", b.pit(), " забросить можно в ", b.toss_cells(m).size())
		m.tow = null
		b.slide(l[0], w, 300.0, m)
		await snap("dunk_%s1" % kind, 0.5)
		await snap("dunk_%s2" % kind, 1.0)
		print("  ОЗ ", l[0].hp, "/", l[0].mx, " тонет ", b.sunk(l[0]), " вязнет ", b.bogged(l[0]))
		var t0 := Time.get_ticks_msec()
		b.auto = true
		b.chosen.emit({t = "skip"})
		while b.pools.has(l[0].c) and not l[0].dead and Time.get_ticks_msec() - t0 < 9000:
			await get_tree().process_frame
		print("  выбрался за ", Time.get_ticks_msec() - t0, " мс, теперь ", l[0].c, " ОЗ ", l[0].hp)
		b.auto = false
	done_.emit()

## дракон сидит, улетает и селится в логове; клеймо инквизитора: --shots папка/ drake
func shot_drake() -> void:
	S.opt.sound = false
	S.fresh("hero_luchnik", false, 77)
	main.open_map()
	S.g.clear = true
	main.follow = false
	var i: int = range(S.map.nodes.size()).filter(func(q): return S.map.nodes[q].kind == "dragon")[0]
	main.world.zoom = 1.0
	main.world.cam = S.map.nodes[i].p - Vector2(60, 60)
	await snap("drake0", 0.6)
	var L := []
	main.clear_place(i, L)
	print(L, S.g.drake)
	for k in 4:
		await snap("drake%d" % (k + 1), 1.1)
	while S.g.drake.off:
		await get_tree().process_frame
	await snap("drake5", 0.3)
	for k in 12:
		S.new_day()
	print("вернулся: ", S.g.drake, " ", S.g.places[S.g.drake.at].guard if S.g.drake.at >= 0 else "нет")
	if S.g.drake.at >= 0:
		main.world.cam = S.map.nodes[S.g.drake.at].p - Vector2(0, 40)
	await snap("drake6", 0.5)
	done_.emit()

## побеждённая гидра ныряет и уплывает: --shots папка/ hydive
func shot_hydive() -> void:
	S.opt.sound = false
	S.fresh("hero_luchnik", false, 77)
	main.open_map()
	S.g.clear = true
	main.follow = false
	var i: int = range(S.map.nodes.size()).filter(func(q): return S.map.nodes[q].kind == "hydra")[0]
	main.world.zoom = 1.0
	main.world.cam = S.map.nodes[i].p - Vector2(0, 40)
	await snap("hydive0", 0.4)
	var L := []
	main.clear_place(i, L)
	print(L, S.g.hydra)
	for k in 11:
		await snap("hydive%d" % (k + 1), 0.45)
	while S.g.hydra.off:
		await get_tree().process_frame
	print("ушла: ", S.g.hydra)
	done_.emit()

## огненное клеймо Великого инквизитора: --shots папка/ brand
func shot_brand() -> void:
	S.opt.sound = false
	main.battle(["ce_velikiy_inkvizitor"].map(func(q): return S.man(q)), ["op_latnik"], {field = "meadow", seed = 5, title = "Бой"}, func(_w, _b): pass)
	var b: Battle = main.bt
	while not b.waiting:
		await get_tree().process_frame
	var m: Battle.F = b.men.filter(func(x): return x.ally)[0]
	var o: Battle.F = b.men.filter(func(x): return not x.ally)[0]
	o.c = b.closest(m.c + Vector2i(1, -3), 2)
	o.at = b.xy(o.c)
	b.chosen.emit({t = "hit", q = o, c = m.c})
	await get_tree().create_timer(0.55).timeout
	for k in 7:
		await snap("brand%d" % k, 0.05)
	print("ОЗ цели ", o.hp, "/", o.mx)
	done_.emit()

func ok(what: String, v: bool) -> void:
	bad += int(not v)
	print("  " if v else "ПЛОХО: ", what)

func frames(n := 3) -> void:
	for i in n:
		await get_tree().process_frame

## настоящее касание: палец p0 -> p1. wait — подержать перед движением. shot — снимок на полпути
func swipe(p0: Vector2, p1: Vector2, wait := 0.0, shot := "") -> void:
	var k: Transform2D = get_viewport().get_final_transform()
	var o := Vector2(main.OX, 0)
	var last := k * (p0 + o)
	var e = InputEventScreenTouch.new()
	e.index = 0
	e.pressed = true
	e.position = last
	Input.parse_input_event(e)
	await frames()
	if wait > 0:
		await get_tree().create_timer(wait).timeout
	for i in range(1, 9):
		var m = InputEventScreenDrag.new()
		m.index = 0
		m.position = k * (p0.lerp(p1, i / 8.0) + o)
		m.relative = m.position - last
		last = m.position
		Input.parse_input_event(m)
		await frames(1)
	await frames(2)
	if shot:
		await snap(shot, 0.15)
	e = InputEventScreenTouch.new()
	e.index = 0
	e.pressed = false
	e.position = last
	Input.parse_input_event(e)
	await frames()

## середина ячейки отряда: ряд, номер. Лагерь — ряд 2
func cell_at(row: int, i: int) -> Vector2:
	if row == 2:
		return Vector2(225 + i % 2 * 44 + 20, main.TOP + 47 + 34 + i / 2 * 60 + 20)
	return Vector2(24 + i * 48 + 23, main.TOP + 47 + 22 + row * 67 + 23)

func find_grab(key: String, id: String, worn := false) -> Vector2:
	for q in main.hits:
		var g: Dictionary = q.get("grab", {})
		if g.get(key, "") is String and g.get(key, "") == id and (key != "item" or not g.of.is_empty() == worn):
			return q.r.get_center()
	return Vector2(-1, -1)

func who(row: int, i: int) -> String:
	return S.spots(row)[i].get("id", "")

func party(l: Array, gold := 300) -> void:
	S.fresh("hero_paladin", false, 12)
	S.g.gold = gold
	for i in l:
		S.add(i)
	for k in 2:  # ряды плотно слева: проверкам так проще целиться
		var q: Array = S.rows()[k]
		for i in q.size():
			q[i].col = i
	main.open_map()
	main.go("squad")

## перетаскивание, вещи, прокачка, лавка, поражение: bash tools/run.sh --ui
func ui_checks() -> void:
	Snd.mute = true
	main.quick = true
	party(["op_shchitnik", "luchnik", "ce_lekar"])
	S.g.bag = {sword = 1, ring = 2, axe = 1, boots = 1}
	await frames()
	print("ряды: ", S.rows().map(func(r): return r.map(func(f): return f.id)))
	# 1. пальцем: обмен внутри ряда, в другой ряд, в лагерь, обратно
	var a := who(0, 0)
	var b := who(0, 1)
	await swipe(cell_at(0, 0), cell_at(0, 1))
	ok("обмен в ряду пальцем", who(0, 0) == b and who(0, 1) == a)
	ok("бой получит тот же порядок", S.rows()[0].map(func(f): return f.id).slice(0, 2) == [b, a])
	a = who(0, 1)
	var c := who(1, 0)
	await swipe(cell_at(0, 1), cell_at(1, 0), 0.4)
	ok("подержать и поменять ряды", who(1, 0) == a and who(0, 1) == c)
	a = who(0, 2)
	await swipe(cell_at(0, 2), cell_at(2, 3))
	ok("в лагерь, в дальнюю пустую ячейку: там и встал", who(2, 3) == a and S.camp().size() == 1)
	await swipe(cell_at(2, 3), cell_at(1, 3))
	ok("из лагеря в дальнюю ячейку заднего ряда: там и встал", who(1, 3) == a and S.camp().is_empty())
	var bt_ := Battle.new()
	bt_.setup(S.alive(), ["kr_krestyanin"], 5)
	var xs: Array = bt_.men.filter(func(m): return m.ally and m.man.row == 1).map(func(m): return [m.man.col, m.c.x])
	xs.sort()
	ok("в бою стоят с теми же пустыми местами: %s" % [xs], xs.size() < 2 or absi((xs[-1][1] - xs[0][1]) - (xs[-1][0] - xs[0][0]) * 2) <= 2)
	bt_.free()
	var hole: int = S.spots(0).rfind({})
	await swipe(cell_at(1, 3), cell_at(0, hole))
	ok("в дальнюю пустую ячейку переднего ряда, на своём месте дыра", who(0, hole) == a and who(1, 3) == "")
	await swipe(cell_at(0, hole), cell_at(1, 3))
	var h := S.at(S.hero())
	var hr: int = S.hero().row
	await swipe(cell_at(hr, S.hero().col), cell_at(2, 0))
	ok("герой в лагерь не уходит", not S.hero().camp and S.at(S.hero()) == h)
	var was = S.g.squad.map(func(f): return f.name)
	await swipe(cell_at(0, 0), Vector2(160, main.H - 120))
	ok("мимо: ничего не изменилось", was == S.g.squad.map(func(f): return f.name))
	# 2. нажатие и долгое нажатие без движения просто выбирают
	await swipe(cell_at(1, 1), cell_at(1, 1))
	ok("нажатие выбирает", is_same(S.g.squad[main.sel], S.rows()[1][1]))
	await swipe(cell_at(0, 0), cell_at(0, 0), 0.5)
	ok("долгое нажатие тоже", is_same(S.g.squad[main.sel], S.rows()[0][0]))
	# 3. вещи
	var f: Dictionary = S.g.squad[main.sel]
	await swipe(find_grab("item", "sword"), cell_at(1, 0))
	ok("меч на бойца заднего ряда", "sword" in S.rows()[1][0].items and not S.g.bag.has("sword") and is_same(S.g.squad[main.sel], S.rows()[1][0]))
	main.sel = S.at(f)
	await frames()
	await ui_click(find_grab("item", "ring"))
	ok("первое нажатие только рассказывает", f.items.is_empty() and main.bag_pick.get("id") == "ring")
	await ui_click(find_grab("item", "ring"))
	ok("второе надевает", f.items == ["ring"] and S.g.bag.ring == 1)
	await ui_click(find_grab("item", "ring"))
	await ui_click(find_grab("item", "ring"))
	ok("второго такого же нельзя", f.items == ["ring"])
	await swipe(find_grab("item", "axe"), slot_at(1))
	ok("топор бросили на защиту, он сам лёг в оружие", "axe" in f.items and S.Items.worn(f.items, "weapon") == "axe")
	ok("числа: " + str(S.bonus(f)), S.bonus(f).hp == 18 and S.bonus(f).atk == 7 and S.bonus(f).ini == -1)
	await swipe(find_grab("item", "axe", true), find_grab("item", "boots"))
	ok("сняли в сумку перетаскиванием", not "axe" in f.items and S.g.bag.axe == 1)
	await swipe(find_grab("item", "ring", true), cell_at(1, 0))
	ok("с бойца на бойца", f.items.is_empty() and "ring" in S.rows()[1][0].items)
	await item_slots()
	kind_checks()
	await power_checks()
	await rise_taps()
	name_checks()
	# 4. зелье перетаскиванием на раненого
	S.g.squad[main.sel].hp = 5
	f = S.rows()[0][0]
	f.hp = 3
	S.g.items.heal = 2
	await frames()
	await swipe(find_grab("potion", "heal"), cell_at(0, 0))
	ok("зелье перетащили на раненого", f.hp > 3 and S.g.items.heal == 1)
	# 5. прокачка: одно нажатие выбирает, второе повышает, окон нет
	f = S.g.squad.filter(func(q): return q.id == "kr_krestyanin")[0]
	f.xp = 0
	main.sel = S.at(f)
	main.up_pick = ""
	main.go("up")
	await frames()
	var p := Vector2(90, 330)
	await ui_click(p)
	var k: String = main.up_pick
	ok("нажатие выбрало " + k + ", окна нет", k != "" and main.modal.is_empty() and f.id == "kr_krestyanin")
	await ui_click(p)
	ok("без опыта не повышает", f.id == "kr_krestyanin" and main.modal.is_empty())
	f.xp = 50
	await frames()
	await ui_click(p)
	ok("второе нажатие повышает: " + f.id, f.id == k)
	# 6. поражение: у героя 1 ОЗ, остальные мертвы, половина золота, одно зелье
	for rise in [0, 2]:
		party(["op_shchitnik", "luchnik"], 200)
		S.g.day = 5  # в первые три дня теряют только четверть
		S.g.items.rise = rise
		S.g.squad[1].items = ["sword"]
		S.shift(S.g.squad[2], true, 0, {})
		await frames()
		var v := {home = 0, army = ["ognennyy_drakon", "gidra"], mode = "", at = [S.hero_pos().x, S.hero_pos().y]}
		S.g.packs.append(v)
		main.fight_foe(v)
		await until(func(): return not main.modal.is_empty())
		ok("поражение: герой %d ОЗ, в строю живых %d, в лагере жив %s, золото %d, зелий %d, сумка %s" % [S.hero().hp, S.alive().size(), S.camp()[0].hp > 0, S.g.gold, S.g.items.rise, S.g.bag], main.modal.title == "Поражение" and S.hero().hp == 1 and S.alive().size() == 1 and S.g.gold == 100 and S.g.items.rise == maxi(1, rise) and S.g.bag.get("sword") == 1)
		main.modal.btns[0][1].call()
		await frames()
	# 7. содержание и купцы
	party(["op_shchitnik", "luchnik", "ce_lekar"])
	S.g.squad = S.g.squad.slice(0, 6)
	var l := []
	for i in 6:
		l.append("%d: %d" % [S.mouths(), S.wages()])
		S.add("op_strazhnik")
	print("содержание по числу бойцов: ", ", ".join(l))
	var w0 := S.income() - S.wages()
	S.g.squad[1] = S.man("kupets")
	print("купец вместо крестьянина: итог в день ", w0, " -> ", S.income() - S.wages())
	# 8. наём
	var worst := -1
	for sd in 6:
		S.fresh("hero_paladin", false, sd + 1)
		for d in 30:
			S.g.day = d * 4 + 1
			for i in S.map.nodes.size():
				for id in S.stock(i):
					worst = maxi(worst, D.units[id].tier)
					if not S.for_hire(id):
						ok("нанимается " + id, false)
	ok("в найме не выше тира %d" % worst, worst <= 1)
	fled_checks()
	save_checks()
	print("экраны: плохого ", bad)

func until(fn: Callable, sec := 20.0) -> void:
	var t0 = Time.get_ticks_msec()
	while not fn.call() and Time.get_ticks_msec() - t0 < sec * 1000:
		await get_tree().process_frame

## снимки новых экранов: --shots папка/ ui
func shot_ui() -> void:
	S.opt.met = {}
	for q in ["kr_viking", "op_gvardeets", "luchnik"]:  # этими ветками уже ходили
		var c: Variant = q
		while c:
			S.opt.met[c] = 1
			c = D.units[c].parent
	party(["op_shchitnik", "luchnik", "ce_lekar", "kupets", "ce_khramovnik"], 180)
	S.g.bag = {sword = 1, ring = 2, axe = 1, boots = 1, mail = 1, fang = 1, cloak = 3, helm = 1, gloves = 1, shield = 2}
	S.g.squad[3].items = ["sword", "shield", "ring"]
	for id in ["flame", "phoenix", "spikes", "b_claws", "vamp"]:
		S.g.bag[id] = 1
	S.g.squad[4].hp = 0
	S.g.squad[5].hp = 20
	S.g.squad[1].xp = 60
	S.g.items = {heal = 2, might = 0, rise = 1}
	main.sel = 3
	await snap("u_squad", 0.4)
	main.speed_info()
	await snap("u_speed")
	main.modal = {}
	main.slot_pick = "armor"
	S.g.squad[3].items = ["sword"]
	await snap("u_slot")
	main.slot_pick = ""
	main.bag_pick = {id = "mail", of = {}}
	S.g.squad[3].items = ["sword", "shield", "ring"]
	await snap("u_note")
	main.bag_pick = {id = "flame", of = {}}
	await snap("u_note2")
	S.g.squad[3] = S.man("volk")
	S.g.squad[3].items = ["b_claws"]
	main.bag_pick = {id = "sword", of = {}}
	await snap("u_wolf")
	S.g.squad[3] = S.man("op_shchitnik")
	main.bag_pick = {id = "boots", of = {}}
	main.say("Тихон теперь Юный викинг!")
	await snap("u_toast", 0.4)
	await swipe(cell_at(0, 0), cell_at(1, 1) + Vector2(4, 6), 0.0, "u_drag_swap")
	await swipe(cell_at(0, 1), cell_at(2, 2), 0.0, "u_drag_camp")
	await swipe(find_grab("item", "mail"), cell_at(0, 0), 0.3, "u_drag_item")
	for i in 4:
		S.add("op_strazhnik")
	await snap("u_crowd")
	main.pay_info()
	await snap("u_pay")
	main.modal = {}
	for k in ["church", "town", "castle", "tavern", "camp"]:
		for i in S.map.nodes.size():
			if S.map.nodes[i].kind == k:
				S.g.places[i].guard = []
				S.g.places[i].owner = 1 if k == "castle" else 0
				S.stand(i)
				main.enter(i)
				await snap("u_" + k, 0.4)
				if k == "town":
					main.ware(S.goods(i)[0], false)
					await snap("u_ware")
					main.modal = {}
					main.hire_info(0, S.stock(i)[0])
					await snap("u_hire")
				break
	for q in [["kr_krestyanin", 0], ["pa_pastukh", 1], ["torgovets", 1], ["ce_poslushnik", 2]]:
		S.g.squad[1] = S.man(q[0])
		S.g.squad[1].xp = 60 if q[1] else 3
		main.sel = 1
		main.up_pick = ""
		main.go("up")
		await frames()
		main.up_pick = D.kids_of(q[0])[mini(q[1], D.kids_of(q[0]).size() - 1)]
		await snap("u_up_" + q[0], 0.4)
	main.go("menu")
	await snap("u_menu", 0.5)
	done_.emit()

## место для вещи под бойцом: 0 оружие, 1 защита, 2 сувенир
func slot_at(i: int) -> Vector2:
	return Vector2(12 + i * 37 + 17, main.TOP + 47 + 197 + 98 + 17)

## три места: вещь ложится только на своё, занятое меняется
func item_slots() -> void:
	var keep: Dictionary = S.g.duplicate(true)
	var f: Dictionary = S.g.squad[main.sel]
	var o: Dictionary = S.g.squad.filter(func(q): return not is_same(q, f))[0]
	f.items = []
	o.items = ["shield", "axe"]
	S.g.bag = {sword = 1, dagger = 1, mail = 1, helm = 1, fang = 1}
	await frames()
	await ui_click(slot_at(1))
	ok("пустое место рассказывает о себе", main.slot_pick == "armor")
	await swipe(find_grab("item", "mail"), slot_at(1))
	await swipe(find_grab("item", "helm"), slot_at(1))
	ok("шлем сменил кольчугу", f.items == ["helm"] and S.g.bag.get("mail") == 1 and not S.g.bag.has("helm"))
	await ui_click(find_grab("item", "sword"))
	await ui_click(find_grab("item", "sword"))
	await ui_click(find_grab("item", "dagger"))
	await ui_click(find_grab("item", "dagger"))
	ok("нажатием: кинжал сменил меч", "dagger" in f.items and S.g.bag.get("sword") == 1)
	S.equip("shield", f, o)
	ok("с бойца на бойца: щит и шлем поменялись", "shield" in f.items and "helm" in o.items and not "helm" in f.items)
	var n := {}
	for id in S.Items.ITEMS:
		n[S.Items.ITEMS[id].slot] = n.get(S.Items.ITEMS[id].slot, 0) + 1
		if not D.ui.has("x_" + S.Items.icon(id)):
			ok("нет значка " + id, false)
	ok("вещей по местам: %s" % n, n.values().min() >= 6)
	S.g = keep
	main.sel = 0
	await frames()

## зверям, духам и машинам — свои вещи, людям — людские
func kind_checks() -> void:
	var keep: Dictionary = S.g.duplicate(true)
	S.add("volk")
	S.add("prizrak" if D.units.has("prizrak") else "ogonek")
	var w: Dictionary = S.g.squad[-2]
	var h: Dictionary = S.hero()
	S.g.bag = {sword = 1, b_claws = 1}
	ok("меч волку нельзя: «%s»" % S.equip_no("sword", w), S.equip_no("sword", w) != "" and not S.equip("sword", w))
	ok("когти герою нельзя: «%s»" % S.equip_no("b_claws", h), S.equip_no("b_claws", h) != "")
	ok("когти волку можно", S.equip("b_claws", w) and w.items == ["b_claws"])
	ok("меч на волке из старого похода уходит в сумку", S.Items.fit(["sword", "b_claws"], "volk") == [["b_claws"], ["sword"]])
	var n := {}
	for i in 400:
		n[S.Items.ITEMS[S.Items.roll(false, "", S.kinds())].get("who", "man")] = 1
	ok("в добыче вещи для всех, кто в отряде: %s" % [n.keys()], n.size() >= 2 and not n.has("machine"))
	var weak: Array = ["op_opolchenets", "luchnik"]
	var best := 0
	for i in 600:
		best = maxi(best, S.Items.rank(S.Items.roll(false, "", ["man"], S.spoils(weak))))
	ok("у слабого гарнизона нет чудесных и легендарных вещей: лучшая ступень %d" % best, best <= 2)
	var seen := {}
	for i in 3000:
		seen[S.Items.roll(false, "", ["man", "beast", "spirit", "machine"])] = 1
	ok("трофеев с боссов в лавках нет, остальное есть: %d из %d" % [seen.size(), S.Items.ITEMS.size()], not seen.keys().any(func(id): return S.Items.ITEMS[id].has("boss")) and seen.size() == S.Items.ITEMS.keys().filter(func(id): return not S.Items.ITEMS[id].has("boss")).size())
	ok("с босса падают только трофеи", range(200).all(func(_i): return S.Items.ITEMS[S.Items.roll(true, "", S.kinds())].has("boss")))
	ok("у сильного гарнизона легендарная бывает", S.spoils(["op_bastion", "op_palach", "op_griden", "op_gvardeets", "snayper", "ce_paladin"]) == 4)
	S.g = keep
	main.sel = 0
## сила каждой вещи в бою: стенд из двоих
func power_checks() -> void:
	var tested := []
	for id in S.Items.ITEMS:
		var it: Dictionary = S.Items.ITEMS[id]
		if not it.has("t"):
			continue
		var who_: String = {man = "op_strazhnik", beast = "volk", spirit = "prizrak", machine = "katapulta"}[it.get("who", "man")]
		if not D.units.has(who_):
			print("нет бойца ", who_)
			continue
		if it.has("range"):
			who_ = "luchnik" if who_ == "op_strazhnik" else who_
		var b := Battle.new()
		b.fast = true
		b.ground_plan = {w = 8, h = 8}
		var m: Dictionary = S.man(who_)
		m.items = [id]
		var e = b.add_man(who_, Vector2i(6, 4), true, m)
		var R: Dictionary = it.get("R", {})
		var foe_: String = "skelet" if R.has("smite") else "goliaf" if R.has("fell") else "op_strazhnik"
		var q = b.add_man(foe_, Vector2i(8, 4), false)
		var plain = b.add_man(who_, Vector2i(6, 4), true, S.man(who_))
		var good := true
		if R.has("st"):
			b.on_hit(e, q, 0, 5)
			good = q.st.any(func(s): return s.i == R.st[0][0]) or b.has(q, "undead")
		elif it.has("range"):
			good = b.reach_r(e) == b.reach_r(plain) + 1
		elif R.has("smite") or R.has("fell") or R.has("pierce"):
			good = b.calc(e, q, {x = 1.0, strike = 1})[1] > b.calc(plain, q, {x = 1.0, strike = 1})[1] + it.get("atk", 0) * 0.5
		elif R.has("spell") or R.has("windy"):
			var a = b.add_man("luchnik" if R.has("windy") else "uchenik" if D.units.has("uchenik") else "hero_mag", Vector2i(8, 4), false)
			good = b.calc(a, e, {x = 1.0, strike = 1})[1] < b.calc(a, plain, {x = 1.0, strike = 1})[1]
		elif R.has("mend"):
			e.hp = 5
			b.upkeep(e)
			good = e.hp > 5
		elif R.has("open"):
			good = b.sum(e, "block") > 0 and b.hit_on(q, e, {x = 1.0, strike = 1}) < 0 and b.sum(e, "block") == 0
		elif R.has("reborn"):
			b.men.erase(plain)
			b.die(e, q)
			good = e.rise.size() > 0
		elif R.has("thorns"):
			var hp: int = q.hp
			b.hit_on(q, e, {x = 1.0})
			good = q.hp < hp
		elif R.has("fireproof"):
			b.add_st(e, [["fire", 1, {burn = 1}]])
			var hp: int = e.hp
			b.upkeep(e)
			good = e.hp == hp
		elif R.has("anger"):
			e.hp = 1
			good = b.calc(e, q, {x = 1.0, strike = 1})[1] > b.calc(plain, q, {x = 1.0, strike = 1})[1] + it.get("atk", 0)
		else:
			for k in R:
				good = good and (b.arr(e, k) == R[k] if R[k] is Array else b.has(e, k) >= R[k])
		if not good:
			ok("вещь не работает: " + it.n, false)
		tested.append(id)
		b.free()
	ok("вещей со своей силой проверено: %d" % tested.size(), tested.size() >= 30)
	# обмен местами со своим
	var b := Battle.new()
	b.fast = true
	b.ground_plan = {w = 8, h = 8}
	var e = b.add_man("op_strazhnik", Vector2i(6, 4), true, S.man("op_strazhnik"))
	var q = b.add_man("op_strazhnik", Vector2i(8, 4), true, S.man("op_strazhnik"))
	b.add_man("op_strazhnik", Vector2i(1, 1), false)
	var mv: int = e.mv
	ok("можно поменяться с соседом", b.trade_no(e, q, b.route(e)) == "")
	await b.swap_with(e, q)
	ok("поменялись: шаг потратили оба", e.c == Vector2i(8, 4) and q.c == Vector2i(6, 4) and e.mv == mv - 1 and q.owe == 1)
	ok("можно и второй раз, пока есть шаги", b.trade_no(e, q, b.route(e)) == "" and e.mv > 0)
	b.upkeep(q)
	ok("у второго в его ход шагов меньше", q.mv == b.moves(q) - 1 and q.owe == 0)
	b.round_ = 2
	q.done = true
	b.upkeep(e)
	await b.swap_with(e, q)
	ok("можно и с тем, кто уже ходил: он отдаст шаг в следующий ход", e.c == Vector2i(6, 4) and q.c == Vector2i(8, 4) and q.owe == 1)
	b.free()

## стрелка над бойцом: нажатие ведёт в прокачку, после возврата он выбран
func rise_taps() -> void:
	var f: Dictionary = S.rows()[0][1]
	var g: Dictionary = S.rows()[0][0]
	f.xp = 500
	main.sel = S.at(g)
	main.risen = {}
	await frames()
	await ui_click(cell_at(0, 1))
	ok("нажатие на бойца со стрелкой открыло прокачку", main.scr == "up" and is_same(S.g.squad[main.sel], f))
	main.go_back()
	await frames()
	ok("назад: отряд, он выбран", main.scr == "squad" and is_same(S.g.squad[main.sel], f))
	await ui_click(cell_at(0, 1))
	ok("второе нажатие не уводит", main.scr == "squad")
	await ui_click(cell_at(0, 1) + Vector2(15, -16))
	ok("нажатие на саму стрелку уводит всегда", main.scr == "up")
	main.go_back()
	await frames()
	await ui_click(cell_at(0, 0))
	ok("без стрелки просто выбор", main.scr == "squad" and is_same(S.g.squad[main.sel], g))
	await swipe(cell_at(0, 1), cell_at(0, 1), 0.6)
	ok("подержать: выбрать без прокачки", main.scr == "squad" and is_same(S.g.squad[main.sel], f))
	main.sel = S.at(g)
	await swipe(cell_at(0, 1), cell_at(0, 0))
	ok("перетащили бойца со стрелкой", main.scr == "squad" and is_same(S.rows()[0][0], f))
	main.go("map")
	await frames()
	await ui_click(Vector2(91, main.H - main.BOT - 58 + 15))
	ok("стрелка на вкладке карты ведёт в прокачку", main.scr == "up" and is_same(S.g.squad[main.sel], f))
	main.go("map")
	var b := Battle.new()
	b.ground_plan = {w = 8, h = 8}
	b.add_man(g.id, Vector2i(0, 2), true, g)
	b.add_man(f.id, Vector2i(2, 2), true, f)
	main.loot = ["potion_heal"]
	main.result(true, b, ["Золото: +10"], [["На карту", main.back_to_map, "green", "map"]])
	await frames()
	await frames(50)  # свиток разворачивается, до этого нажатие только раскрывает его
	await get_tree().create_timer(0.8).timeout
	var up_: Array = main.hits.filter(func(q): return q.r.size.x == 50 and q.r.size.y == 50)
	print("ячеек со стрелкой: ", up_.map(func(q): return q.r), " экран ", main.scr, " окно ", main.modal.get("title", ""), " поднять можно ", main.can_rise(f))
	await ui_click(up_[-1].r.get_center() if up_.size() else Vector2.ZERO)
	print("после нажатия: экран ", main.scr, " окно ", main.modal.get("title", ""))
	ok("после боя нажатие на бойца со стрелкой ведёт в прокачку", main.scr == "up" and main.modal.is_empty() and is_same(S.g.squad[main.sel], f))
	b.free()
	f.xp = 0
	main.go("squad")
	await frames()

## имена по веткам, старые сохранения
func name_checks() -> void:
	var N = S.Names
	var wide := [0.0, ""]
	var long := [0.0, ""]
	for k in N.NAMES:
		for n in N.NAMES[k]:
			if D.width(n) > wide[0]:
				wide = [D.width(n), n]
	for id in D.units:
		if not D.units[id].tree in ["", "machine"]:
			for i in 20:
				var n: String = N.roll(id)
				if main.boldw(n) > long[0]:
					long = [main.boldw(n), n]
				if n.length() > N.MOST or not N.first(n) in N.NAMES[N.kind(id)]:
					ok("имя %s у %s" % [n, id], false)
	print("самое широкое имя ", wide, ", с прозвищем ", long)
	for id in ["kupets", "luchnik", "skelet", "ogonyok", "moroznyy_prizrak", "prizrak", "velikan", "uchenik_kolduna", "volk", "gidra", "molodoy_drakon", "s_shut_ulichny_shut", "ub_nayomnik", "kr_krestyanin", "kr_oborvanets", "op_opolchenets", "ce_poslushnik", "pa_pastukh", "pa_burya_stepi", "lov_zverolov", "hero_mag", "hero_skelet_3"]:
		print("  ", D.units[id].name, " (", N.kind(id), "): ", ", ".join(range(4).map(func(_i): return N.roll(id))))
	var g0: Dictionary = S.g
	var o: Dictionary = S.g.duplicate(true)
	o.erase("names")
	o.squad = [S.man("hero_skelet", true), S.man("pa_kochevnik"), S.man("kr_krestyanin"), S.man("ogonyok"), S.man("luchnik")]
	for i in 5:
		o.squad[i].name = ["Веда", "Ерёма Везучка", "Вася Сапог", "Мой Дух", "Ждан Меткий"][i]
	o.squad[1].items = ["shield", "mail", "helm"]
	o.squad[2].items = ["sword", "axe", "ring"]
	o.bag = {helm = 1}
	FileAccess.open(S.SAVE, FileAccess.WRITE).store_string(JSON.stringify(o))
	S.load_game()
	var l: Array = S.g.squad.map(func(f): return f.name)
	print("  старые имена: ", l)
	ok("чужие имена заменены, свои целы", N.first(l[0]) in N.NAMES.skeleton and N.first(l[1]) in N.NAMES.nomad and l[2] == "Вася Сапог" and l[3] == "Мой Дух" and l[4] == "Ждан Меткий")
	ok("лишние щиты и мечи в сумке: %s" % S.g.bag, S.g.squad[1].items == ["shield"] and S.g.squad[2].items == ["sword", "ring"] and S.g.bag == {"helm": 2, "mail": 1, "axe": 1})
	S.save()
	S.load_game()
	ok("второй раз имена не меняются", l == S.g.squad.map(func(f): return f.name))
	S.g = g0

## отряд ушёл с поля по одному: ушедшие живы, оставшиеся погибли, упавший герой приходит с 1 ОЗ
func fled_checks() -> void:
	for lost_hero in [false, true]:
		party(["op_shchitnik", "luchnik"], 200)
		S.g.items.rise = 0
		S.g.squad[1].items = ["sword"]
		var b := Battle.new()
		if b.get("fled") == null:
			print("бой ещё не умеет уходить с поля, пропускаю")
			b.free()
			return
		b.ground_plan = {w = 8, h = 8}
		b.gold = 200
		b.set("fled", true)
		for i in S.g.squad.size():
			var e = b.add_man(S.g.squad[i].id, Vector2i(i * 2, 2), true, S.g.squad[i])
			if i == 1 or i == 0 and lost_hero:  # не успел уйти
				continue
			e.hp = 7 + i
			e.set("left", true)
			b.men.erase(e)
			b.get("left_list").append(e)
		var v := {home = 0, army = ["volk"], mode = "", at = [S.hero_pos().x, S.hero_pos().y]}
		S.g.packs.append(v)
		S.g.day = 5
		main.foe_end(false, b, v)
		print("  ушли, герой ", "остался" if lost_hero else "ушёл", ": ОЗ ", S.g.squad.map(func(f): return f.hp), ", золото ", S.g.gold, ", зелий ", S.g.items.rise, ", «", main.modal.title, "»: ", main.modal.text.replace("\n", "; "))
		ok("ушедшие живы со своими ОЗ", S.g.squad[2].hp == 9 and S.g.squad[3].hp == 10 and S.g.squad[1].hp == 0 and S.g.bag.get("sword") == 1)
		ok("герой и золото", S.hero().hp == (1 if lost_hero else 7) and S.g.gold == (100 if lost_hero else 200) and S.g.items.rise == int(lost_hero))
		main.modal = {}
		b.free()

## поход из 1.9.6: нет вещей, рядов и сумки, в найме великан и второй тир
func save_checks() -> void:
	# злодей догнал, а игру закрыли: после загрузки бой всё равно впереди
	party(["luchnik"], 200)
	var foe: Dictionary = S.g.foes.filter(func(q): return q.alive)[0]
	foe.mode = "hunt"
	main.meet(foe)
	main.modal = {}
	main.resume()
	ok("догнавший злодей не отпускает и после загрузки", main.modal.get("btns", []).size() == 1 and not FileAccess.file_exists(S.SAVE + ".tmp"))
	main.modal = {}
	S.g.erase("caught")
	# герой пал в выигранном бою за тайник: находка ждёт
	var den: int = S.map.nodes.find_custom(func(n): return n.kind == "den")
	if den >= 0:
		S.g.places[den].done = true
		S.g.places[den].guard = []
		main.find_(den)
		ok("находку из тайника забрали потом", S.took(den) and main.modal.size() > 0)
		main.modal = {}
	party(["velikan", "luchnik", "ce_lekar", "op_shchitnik", "op_strazhnik", "kupets", "kr_kuznets"], 777)
	S.g.items = {heal = 5, might = 2, rise = 1}
	S.g.squad[4].xp = 9
	S.g.squad[4].hp = 11
	var i: int = range(S.map.nodes.size()).filter(func(q): return S.map.nodes[q].kind == "camp")[0]
	S.g.places[i].stock = ["velikan", "ce_tselitel", "ub_nayomnik"]
	S.g.places[i].day = S.g.day
	var o: Dictionary = S.g.duplicate(true)
	o.erase("bag")
	for f in o.squad:
		f.erase("items")
		f.erase("row")
	for p in o.places:
		p.erase("goods")
		p.erase("gday")
	var was: Array = o.squad.map(func(f): return [f.id, f.name, f.hp, f.xp, f.max, f.camp])
	FileAccess.open(S.SAVE, FileAccess.WRITE).store_string(JSON.stringify(o))
	var good := S.load_game()
	ok("старый поход открылся без потерь", good and S.g.squad.map(func(f): return [f.id, f.name, f.hp, f.xp, f.max, f.camp]) == was and S.g.gold == 777 and S.g.items == {"heal": 5, "might": 2, "rise": 1})
	var old: Dictionary = o.duplicate(true)  # до 1.9.10 Шут был нарисован другим, его бойцы звались иначе
	old.squad[1].id = "shut_fantom"
	old.squad[2].id = "shut_ulichnyy"
	old.squad[3].id = "oborvanets"
	FileAccess.open(S.SAVE, FileAccess.WRITE).store_string(JSON.stringify(old))
	ok("прежние шуты и Оборванец узнаны", S.load_game() and S.g.squad.slice(1, 4).map(func(f): return f.id) == ["s_shut_fantom", "s_shut_ulichny_shut", "kr_oborvanets"])
	FileAccess.open(S.SAVE, FileAccess.WRITE).store_string(JSON.stringify(o))
	S.load_game()
	ok("из найма ушли великан и второй тир", S.stock(i) == ["ub_nayomnik"])
	var r: Array = S.rows()
	ok("ряды розданы: %d и %d" % [r[0].size(), r[1].size()], r[0].size() + r[1].size() == S.front().size())

## телохранитель закрывает собой, Бастион держит стрелу, камень великана нет: --shots папка/ ward
func shot_ward() -> void:
	S.opt.sound = false
	main.battle(["op_gvardeets", "op_bastion", "luchnik", "ce_lekar"].map(func(i): return S.man(i)), ["kr_viking", "luchnik", "velikan" if D.units.has("velikan") else "goliaf"], {field = "meadow", seed = 5, title = "Бой"}, func(_w, _b): pass)
	var b: Battle = main.bt
	b.ask_ward = true
	b.stones.clear()
	b.cover.clear()
	b.high.clear()
	var by := {}
	for e in b.men:
		by[("" if e.ally else "x") + e.id] = e
	var put := func(e: Battle.F, c: Vector2i) -> void:
		e.c = c
		e.at = b.xy(c)
	var g: Battle.F = by.op_gvardeets
	put.call(g, Vector2i(6, 6))
	put.call(by.ce_lekar, Vector2i(4, 6))
	put.call(by.luchnik, Vector2i(8, 6))
	put.call(by.op_bastion, Vector2i(9, 5))
	put.call(by.xkr_viking, Vector2i(3, 5))
	put.call(by.xluchnik, Vector2i(10, 2))
	var giant: Battle.F = b.men.filter(func(e): return e.u.branch == "giant")[0]
	put.call(giant, Vector2i(11, 3))
	while b.asking == null:
		await get_tree().process_frame
	await snap("ward0", 0.3)
	b.ended = true
	main.battle_tap(main.scr_of(b.xy(by.op_bastion.c)))  # не тот боец: выбор остаётся
	print("мимо, всё ещё спрашивает: ", b.asking != null)
	main.battle_tap(main.scr_of(b.xy(by.ce_lekar.c)))
	await get_tree().create_timer(1.2).timeout
	print("подопечный: ", g.ward.u.name)
	b.ended = true
	var hp := func() -> Array: return [by.ce_lekar.hp, g.hp, by.luchnik.hp, by.op_bastion.hp]
	print("было ", hp.call())
	b.perform(by.xkr_viking, {}, by.ce_lekar, by.ce_lekar.c)
	await get_tree().create_timer(0.2).timeout
	for i in 9:
		await snap("ward%d" % (i + 1), 0.045)
	await get_tree().create_timer(1.0).timeout
	print("викинг бил лекаря ", hp.call())
	b.perform(by.xluchnik, {}, by.luchnik, by.luchnik.c)
	await get_tree().create_timer(0.75).timeout
	for i in 6:
		await snap("wall%d" % i, 0.05)
	await get_tree().create_timer(1.0).timeout
	print("стрела в лучника за Бастионом ", hp.call())
	b.perform(by.xluchnik, {}, by.ce_lekar, by.ce_lekar.c)
	await get_tree().create_timer(2.0).timeout
	print("стрела в лекаря ", hp.call())
	b.perform(giant, {}, by.luchnik, by.luchnik.c)
	await get_tree().create_timer(3.0).timeout
	print(giant.u.name, " в лучника за Бастионом ", hp.call())
	done_.emit()

## скорость: сколько видеокарта рисует кадр поля и карты. --shots папка/ perf, с третьим словом layers ещё и по слоям
func shot_perf() -> void:
	S.opt.sound = false
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	if "phone" in OS.get_cmdline_user_args():  # столько же точек, сколько на экране телефона
		get_window().borderless = true
		get_window().size = Vector2i(1080, 2340)
		await get_tree().create_timer(0.3).timeout
	print("точек ", get_viewport().get_texture().get_size())
	var vp = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var layers: bool = "layers" in OS.get_cmdline_user_args()
	var gauge = func(n := 150) -> Array:
		for i in 12:
			await get_tree().process_frame
		var c: Array = []
		var g: Array = []
		var t = Time.get_ticks_usec()
		for i in n:
			await get_tree().process_frame
			c.append(RenderingServer.viewport_get_measured_render_time_cpu(vp) + RenderingServer.get_frame_setup_time_cpu())
			g.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
		var all = (Time.get_ticks_usec() - t) / 1000.0 / n
		c.sort()
		g.sort()
		return [g[n / 2], c[n / 2], all]
	var sum := 0.0
	var kinds: Array = ["court", "hall", "meadow", "forest", "grave", "crypt", "cave", "cliff", "swamp", "bridge", "snow", "lava"]
	if "map" in OS.get_cmdline_user_args():
		kinds = []
	for k in kinds:
		main.battle(["hero_paladin", "kr_krestyanin", "pa_pastukh"].map(func(i): return S.man(i)), ["skelet", "volk"], {field = k, seed = 3, size = [7, 11], title = "Бой"}, func(_a, _b): pass)
		for i in 60:
			await get_tree().create_timer(0.1).timeout
			if main.bt.waiting:
				break
		var q: Array = await gauge.call()
		sum += q[0]
		var s = "%-8s видеокарта %.3f мс, процессор %.2f мс, кадр %.2f мс, вызовов %d" % [k, q[0], q[1], q[2], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)]
		if layers:
			var f: Field = main.fld
			for z in [["пол", f.bed], ["задник", f.back], ["перед", f.front], ["воздух", f.air], ["свет", f.glow], ["бой", main.bt], ["кнопки", main.ui]]:
				z[1].visible = false
				s += ", без «%s» %.3f" % [z[0], (await gauge.call(60))[0]]
				z[1].visible = true
		print(s)
	print("поле в среднем %.3f мс" % (sum / maxi(1, kinds.size())))
	S.fresh("hero_paladin", false, 77)
	main.open_map()
	var w: World = main.world
	for z in [["день", 0.3], ["ночь", 0.85]]:
		S.g.tod = z[1]
		var q: Array = await gauge.call()
		var s = "карта %s: видеокарта %.3f мс, процессор %.2f мс, кадр %.2f мс, вызовов %d" % [z[0], q[0], q[1], q[2], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)]
		if layers:
			for y in [["земля", w.ground], ["туман", w.mist], ["верх", w.top], ["низ", w.under], ["кнопки", main.ui]]:
				y[1].visible = false
				s += ", без «%s» %.3f" % [y[0], (await gauge.call(60))[0]]
				y[1].visible = true
			for y in w.strips:
				y.visible = false
			s += ", без леса %.3f" % (await gauge.call(60))[0]
			for y in w.strips:
				y.visible = true
		print(s)
		if layers:
			for y in [["_process", func(): w._process(0.0)], ["_top", func(): w.top.queue_redraw()], ["_under", func(): w.under.queue_redraw()], ["кнопки", func(): main.ui.queue_redraw()]]:
				w.set_process(false)
				main.set_process(false)
				var b0: float = 0.0
				for z2 in 2:
					var t0 = Time.get_ticks_usec()
					for i in 90:
						await get_tree().process_frame
						if z2:
							y[1].call()
					if z2:
						print("   %s: %.2f мс" % [y[0], (Time.get_ticks_usec() - t0) / 90000.0 - b0])
					else:
						b0 = (Time.get_ticks_usec() - t0) / 90000.0
				w.set_process(true)
				main.set_process(true)
	done_.emit()

## планы полей без показа: выходы в нижнем ряду, до них можно дойти, вода внутри сетки и с берегом: --shots папка/ plans
func shot_plans() -> void:
	var bad := 0
	for kind in Field.KIND:
		var ex := {}
		var wet := {}
		var size := {}
		var bank := {}
		for sd in range(1, 121):
			var L: Dictionary = Field.plan(kind, sd, 1 + sd % 8, 1 + (sd * 7) % 12)
			var dry = func(c: Vector2i) -> bool: return c.x >= 0 and c.x < L.w * 2 and c.y >= 0 and c.y < L.h and (c.x + c.y) % 2 == 0 and not L.stones.has(c) and not L.pools.has(c)
			var near = func(c: Vector2i) -> Array: return [Vector2i(2, 0), Vector2i(-2, 0), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)].map(func(d): return c + d)
			ex[L.exits.size()] = ex.get(L.exits.size(), 0) + 1
			wet[L.pools.size()] = wet.get(L.pools.size(), 0) + 1
			size["%dx%d" % [L.w, L.h]] = 1
			if L.exits.is_empty() or L.exits.size() > 4 or L.exits.any(func(c): return c.y != L.h - 1 or not dry.call(c)):
				bad += 1
				print("ВЫХОД ", kind, " ", sd, " ", L.exits)
				continue
			var seen := {L.exits[0]: 1}
			var q: Array = [L.exits[0]]
			while q.size():
				for c in near.call(q.pop_back()):
					if not seen.has(c) and dry.call(c):
						seen[c] = 1
						q.append(c)
			for c in L.exits:
				if not seen.has(c):
					bad += 1
					print("НЕ ДОЙТИ ", kind, " ", sd, " ", c)
			for y in L.h:
				for x in L.w * 2:
					if dry.call(Vector2i(x, y)) and not seen.has(Vector2i(x, y)):
						bad += 1
						print("ОСТРОВ ", kind, " ", sd, " ", Vector2i(x, y))
			for c in L.pools:
				if c.x < 0 or c.x >= L.w * 2 or c.y < 0 or c.y >= L.h or (c.x + c.y) % 2:
					bad += 1
					print("ВОДА ВНЕ ПОЛЯ ", kind, " ", sd, " ", c)
				var n: int = near.call(c).filter(func(d): return seen.has(d)).size()
				bank[mini(n, 1)] = bank.get(mini(n, 1), 0) + 1
		print("%-8s выходов %s, вода %s, у берега %s из %s, размеры %s" % [kind, ex, wet, bank.get(1, 0), bank.get(1, 0) + bank.get(0, 0), size.keys()])
	print("ошибок ", bad)
	done_.emit()

## места одного вида на карте и их экран: --shots папка/ spot gate 77
func shot_spot() -> void:
	var u = OS.get_cmdline_user_args()
	S.fresh("hero_paladin", false, int(u[4]) if u.size() > 4 else 77)
	main.open_map()
	S.g.clear = true
	main.modal = {}
	for i in S.map.nodes.size():
		if S.map.nodes[i].kind == u[3]:
			main.world.cam = S.map.nodes[i].p
			main.world.zoom = 1.0
			main.follow = false
			for k in 12:
				main.world.cam = S.map.nodes[i].p
				await get_tree().process_frame
			await snap("spot_" + u[3], 0.3)
			S.g.node = i
			S.g.at = []
			main.enter(i)
			await get_tree().create_timer(0.7).timeout
			await snap("spot_%s_in" % u[3], 0.3)
			break
	done_.emit()

## полёт бумеранга: показ пути, урон туда и обратно, вихрь: --shots папка/ loop
func shot_loop() -> void:
	S.opt.sound = false
	main.battle(["pa_metatel_bumeranga"].map(func(i): return S.man(i)), ["kr_viking", "kr_viking", "kr_viking", "kr_viking"], {field = "meadow", seed = 5, title = "Бой"}, func(_w, _b): pass)
	var b: Battle = main.bt
	b.stones.clear()
	b.cover.clear()
	b.high.clear()
	b.pools.clear()
	var e: Battle.F = b.men.filter(func(x): return x.ally)[0]
	var v: Array = b.men.filter(func(x): return not x.ally)
	var put := func(x: Battle.F, c: Vector2i) -> void:
		x.c = c
		x.at = b.xy(c)
		x.hp = 900
		x.mx = 900
	put.call(e, Vector2i(4, 6))
	put.call(v[0], Vector2i(10, 6))
	put.call(v[1], Vector2i(7, 5))
	put.call(v[2], Vector2i(7, 7))
	put.call(v[3], Vector2i(6, 6))
	for d in [Vector2i(2, 0), Vector2i(4, 0), Vector2i(6, 0), Vector2i(3, 1), Vector2i(3, 3), Vector2i(0, 2), Vector2i(1, 3)]:
		print("бросок ", d, ": ", b.loop_cells(Vector2i.ZERO + Vector2i(10, 6), Vector2i(10, 6) + d).map(func(z): return "%s@%.2f" % [z[0] - Vector2i(10, 6), z[1]]))
	while not b.waiting:
		if b.cur and not b.cur.ally:
			b.cur.act = 0
			b.cur.mv = 0
			b.cur.done = true
		await get_tree().process_frame
	put.call(e, Vector2i(4, 6))
	put.call(v[0], Vector2i(10, 6))
	put.call(v[1], Vector2i(7, 5))
	put.call(v[2], Vector2i(7, 7))
	put.call(v[3], Vector2i(6, 6))
	b.way = b.route(e)
	main.battle_tap(main.scr_of(b.xy(v[0].c)))
	print("примерка: ", b.arc.get("t"), " заденет ", b.arc.l.map(func(h): return "%s x%.1f k%.2f" % [h.q.c, h.x, h.k]))
	await snap("loop0", 0.5)
	main.battle_tap(main.scr_of(b.xy(Vector2i(9, 5))))
	await snap("loop1", 0.3)
	main.battle_tap(main.scr_of(b.xy(Vector2i(10, 6))))
	b.ended = false
	main.battle_tap(main.scr_of(b.xy(v[0].c)))
	while b.shots.is_empty():
		await get_tree().process_frame
	for i in 12:
		await snap("loop%d" % (i + 2), 0.02)
	await get_tree().create_timer(1.5).timeout
	print("урон: ", v.map(func(x): return 900 - x.hp))
	done_.emit()

## критический удар каждого: --shots папка/ crit id,id
func shot_crit() -> void:
	var u = OS.get_cmdline_user_args()
	S.opt.near = false
	S.opt.sound = false
	for k in u[3].split(","):
		var id: String = k.get_slice(":", 0)
		var no := int(k.get_slice(":", 1)) if ":" in k else 0
		main.battle([S.man(id)], ["skelet", "skelet", "skelet"], {field = u[5] if u.size() > 5 else "meadow", seed = 5, title = "Бой"}, func(_a, _b): pass)
		await get_tree().create_timer(0.2).timeout
		var bt = main.bt
		bt.ended = true
		bt.stones.clear()
		bt.cover.clear()
		bt.pools.clear()
		bt.high.clear()
		var e = bt.men.filter(func(m): return m.ally)[0]
		var A: Dictionary = e.u.ab[no - 1] if no else {}
		var r: int = maxi(1, int(A.get("r", e.u.range))) if no else e.u.range
		var c := Vector2i(3 if r > 1 else 4, 3)
		if c.x % 2 != c.y % 2:
			c.x += 1
		e.c = c
		var q: Array = bt.men.filter(func(m): return not m.ally)
		var n := clampi(r, 1, 3)
		q[0].c = c + Vector2i(n * 2, 0)
		q[1].c = c + Vector2i(n * 2 - 1, 1)
		q[2].c = c + Vector2i(n * 2 - 1, -1)
		if k.count(":") > 1:  # третье число: с какой стороны цель, 0 справа и дальше по кругу
			q[0].c = c + [Vector2i(2, 0), Vector2i(1, -1), Vector2i(-1, -1), Vector2i(-2, 0), Vector2i(-1, 1), Vector2i(1, 1)][int(k.get_slice(":", 2))]
			q[1].c = Vector2i(c.x % 2, 0) + Vector2i(0, c.y % 2)
			q[2].c = q[1].c + Vector2i(2, 0)
			if no and A.aim == "around":  # бьёт по кругу: враги с трёх сторон
				q[1].c = c + Vector2i(-1, -1)
				q[2].c = c + Vector2i(-1, 1)
		for m in bt.men:
			m.hp = 900
			m.mx = 900
			m.at = bt.xy(m.c)
			m.mt = -1
			m.born = -9999
		bt.auto = false
		bt.speed = 0.5
		bt.crit_all = u.size() < 5 or not u[4] in ["kick", "hit"]  # пятым словом all — весь крит с начала, hit — обычный удар, kick — второй обычный, шестым — поле
		bt.kick_all = u.size() > 4 and u[4] == "kick"
		await get_tree().create_timer(0.3).timeout
		bt.perform(e, A, q[0], e.c if no and bt.on_self(A) else q[0].c)
		var l: Array = []
		var t0: float = bt.clk
		var next: float = Crit.all()[Crit.key(id)].w + 90.0 if Crit.all().has(Crit.key(id)) and bt.crit_all else 90.0
		var long: bool = u.size() > 4 and u[4] == "all"  # весь крит с самого начала
		if long:
			next = 90.0
		while l.size() < 14:
			await RenderingServer.frame_post_draw
			if bt.clk - t0 >= next:
				var im = get_viewport().get_texture().get_image()
				var f: float = im.get_width() / get_viewport().get_visible_rect().size.x
				var p: Vector2 = bt.get_global_transform_with_canvas() * bt.xy(c) * f
				var z: float = bt.get_global_transform_with_canvas().get_scale().x * f
				l.append(im.get_region(Rect2i(int(p.x - 130 * z), int(p.y - 150 * z), int(340 * z), int(230 * z)).intersection(Rect2i(Vector2i.ZERO, im.get_size()))))
				next += 125 if long else 105
				if long:
					print("кадр ", roundi(bt.clk - t0))
		var w: int = l[0].get_width()
		var h: int = l[0].get_height()
		var out := Image.create(w * 7, h * 2, false, l[0].get_format())
		for i in l.size():
			out.blit_rect(l[i], Rect2i(0, 0, w, h), Vector2i(i % 7 * w, i / 7 * h))
		out.save_png(dir + "c_" + k.replace(":", "_") + ".png")
	done_.emit()

## золото: итог в день для отрядов разного размера, места на карте не в счёт. bash tools/run.sh --gold
## Отряд считается вместе с героем и купцами. Враг в бою примерно на пятую часть слабее отряда, лечение не вычитается
func gold_checks() -> void:
	Snd.mute = true
	seed(5)
	S.fresh("hero_paladin", false, 12)
	S.g.places.map(func(p): p.owner = 0)
	var rows_ := [["4 бойца", 4, 0], ["6 бойцов", 6, 0], ["6, из них 2 купца", 6, 2], ["8, из них 2 купца", 8, 2], ["6 и ещё 2 купца", 8, 2], ["8 и ещё 2 купца", 10, 2], ["8 бойцов", 8, 0]]
	var sum := {}
	print("отряд                 тир  доход  отряду  без боёв  добыча  бой раз в 2 дня")
	for q in rows_:
		sum[q[0]] = [0.0, 0.0]
		for t in [1, 2, 3]:
			var m := [0.0, 0.0, 0.0]
			var n := 120
			for k in n:
				S.g.squad = [S.man("hero_paladin_%d" % t, true)]
				for i in q[1] - 1:
					S.g.squad.append(S.man(_someone(t, i < q[2])))
				S.rows()
				var foes: Array = S.fit_army([_someone(t, false), _someone(t, false), _someone(t, false)], S.power(S.alive()) * 0.8, t)
				m[0] += S.income() / float(n)
				m[1] += S.wages() / float(n)
				m[2] += S.loot(foes) / n
			var idle: float = m[0] - m[1]
			print("%s %d %6d %7d %9d %7d %9d" % [q[0].rpad(22), t, m[0], m[1], roundi(idle), m[2], roundi(idle + m[2] / 2)])
			sum[q[0]][0] += idle / 3
			sum[q[0]][1] += (idle + m[2] / 2) / 3
	print("в среднем по тирам 1–3: ")
	for q in sum:
		print("  ", q.rpad(22), "без боёв %+d, бой раз в 2 дня %+d" % [roundi(sum[q][0]), roundi(sum[q][1])])
	ok("6 без купцов в плюсе при бое раз в 2 дня", sum["6 бойцов"][1] > 0)
	ok("6 с двумя купцами около нуля без боёв", absf(sum["6, из них 2 купца"][0]) <= 12)
	ok("8 с двумя купцами в минусе без боёв", sum["8, из них 2 купца"][0] < -5)
	ok("8 с двумя купцами в плюсе при бое раз в 2 дня", sum["8, из них 2 купца"][1] > 0)
	var near := {}  # сколько на самом деле дают места карты: переходов от деревни -> [сумма, сколько мест]
	for sd in 6:
		S.fresh("hero_paladin", false, sd + 1)
		for i in S.map.nodes.size():
			if S.g.places[i].guard.size():
				var h: int = mini(S.map.hops(i), 7)
				near[h] = [near.get(h, [0.0, 0])[0] + S.loot(S.g.places[i].guard), near.get(h, [0.0, 0])[1] + 1]
	var hs: Array = near.keys()
	hs.sort()
	print("добыча на карте по числу переходов от деревни: ", ", ".join(hs.map(func(h): return "%d: %d" % [h, near[h][0] / near[h][1]])))
	print("золото: плохого ", bad)
func _someone(t: int, trader: bool) -> String:
	return D.units.keys().filter(func(id): var u: Dictionary = D.units[id]; return u.tier == t and (u.tree == "merchant") == trader and not u.tree in ["hero", "giant", "beast", "skeleton", "spirit", ""] and not u.tag).pick_random()

## одни поля, без бойцов и клеток: --shots папка/ bare lava,snow 3,5
func shot_bare() -> void:
	var u = OS.get_cmdline_user_args()
	S.opt.sound = false
	var ks: Array = Array(u[3].split(",")) if u.size() > 3 and u[3] != "all" else Field.KIND.keys()
	for k in ks:
		for sd in (u[4] if u.size() > 4 else "3").split(","):
			main.battle(["hero_paladin", "pa_pastukh", "luchnik"].map(func(i): return S.man(i)), ["skelet", "volk"], {field = k, seed = int(sd), title = "Бой"}, func(_a, _b): pass)
			main.bt.visible = false
			main.ui.visible = false
			await snap("n_%s_%s" % [k, sd], 0.45)
	main.ui.visible = true
	done_.emit()

## хозяева мест на n картах: топь одна, доходит до неё дорога, ни на что не налезает; драконы бывают оба. --lord 60
func lord_checks(n: int) -> void:
	S.opt.sound = false
	var none := []
	var cut := []
	var hit := []
	var ices := 0
	var long := 0.0
	for sd in range(1, n + 1):
		var m = MapGen.new(sd, false, true, 2)
		ices += int(m.ice())
		var l: Array = m.nodes.filter(func(q): return q.kind == "hydra")
		if l.size() != 1:
			none.append(sd)
			continue
		var p: Vector2 = l[0].p
		var g = S.Ground.new(m)
		var w: PackedVector2Array = g.path(m.nodes[m.start].p, p)
		if w.size() < 2 or w[-1].distance_to(p) > 20:
			cut.append(sd)
		long = maxf(long, m.near_road(p).d)
		for q in m.nodes:
			if q.kind != "hydra" and q.p.distance_to(p + Vector2(0, -40)) < 100:
				hit.append([sd, q.name, "место"])
		for a in 24:  # тёмная вода не на дороге и не в реке
			var c = p + Vector2(0, -40) + Vector2.from_angle(a * TAU / 24) * Vector2(98, 38)
			if m.at(c, 0) > 118 or c.y < p.y - 20 and m.at(c, 1) > 90:
				hit.append([sd, "вода" if m.at(c, 0) > 118 else "дорога", c - p, m.at(c, 0), m.at(c, 1)])
				break
	# бои с хозяевами до конца, без показа: отряд четвёртого тира и отряд третьего
	seed(5)
	for id in S.Lair.LORD if n <= 40 else {}:
		var line := []
		for mine in [["ce_velikiy_inkvizitor", "vechny_strazh", "korol_lesa", "kr_inzhener", "goliaf", "ub_oko"], ["op_latnik", "kostolom", "eger", "piromant", "ce_svyashchennik", "ub_assasin"]]:
			var wins := 0
			var rounds := 0
			for k in 20:
				var x = Battle.new()
				add_child(x)
				x.fast = true
				var out := []
				x.over.connect(func(w): out.append(w))
				var foes: Array = (S.Vale.GATE.duplicate() if id == "strazh_vrat" else S.Vale.THRONE.duplicate() if id == "skovanny_vozhak" else S.Lair.pack("hydra" if id == "yadovitaya_gidra" else "dragon", id == "ledyanoy_drakon"))
				x.ground_plan = Field.plan(S.Lair.field(id), k + 1, mine.size(), foes.size())
				x.setup(mine.filter(func(q): return D.units.has(q)), foes, k + 1)
				S.Lair.crown(x, id)
				x.start()
				if out.is_empty():
					print("НЕ КОНЧИЛСЯ ", id, " ", k)
				wins += int(out.size() and out[0])
				rounds += x.round_
				x.free()
			line.append("побед %d из 20, кругов %.1f" % [wins, rounds / 20.0])
		print(id, ": отряд тира IV — ", line[0], "; тира III — ", line[1])
	# настоящий бой похода: награда, пустое место, дракон улетел
	main.quick = true
	for sd in [70, 71]:
		for kind in ["dragon", "hydra"]:
			S.fresh("hero_paladin", false, sd)
			S.g.squad = ["ce_velikiy_inkvizitor", "vechny_strazh", "korol_lesa", "goliaf", "goliaf", "ub_oko"].map(func(q): return S.man(q))
			S.g.squad[2].hero = true
			for f in S.g.squad:  # отряд очень крепкий: проверяем награду, а не силу
				f.max *= 4
				f.hp = f.max
			main.open_map()
			var i: int = range(S.map.nodes.size()).filter(func(q): return S.map.nodes[q].kind == kind)[0]
			S.stand(i)
			var was: int = S.g.gold
			main.fight_place(i)
			print(S.map.nodes[i].name, ", поле ", main.bt.ground_plan.kind, ", золото ", was, " -> ", S.g.gold, ": ", main.modal.get("title", ""), " | ", main.modal.get("text", "").replace("\n", " | "), " | хозяин на месте: ", S.lord(i) != "")
	main.quick = false
	print("карт ", n, ": ледяной дракон на ", ices, ", без топи ", none, ", не дойти ", cut, ", налезает ", hit, ", от дороги не дальше ", int(long))

## хозяева мест: гора и топь на карте, страница места, пустое место после победы: --shots папка/ lords
func shot_lords() -> void:
	S.opt.sound = false
	var want := {fire = 0, ice = 0}
	for sd in range(70, 200):
		var k := "ice" if MapGen.new(sd).ice() else "fire"
		if want[k] == 0:
			want[k] = sd
		if want.fire and want.ice:
			break
	for k in want:
		S.fresh("hero_luchnik", false, want[k])
		main.open_map()
		S.g.clear = true
		main.follow = false
		for i in S.map.nodes.size():
			var n: Dictionary = S.map.nodes[i]
			if not n.kind in ["dragon", "hydra"]:
				continue
			print(k, " зерно ", want[k], " ", n.name, " ряд ", n.r, " охрана ", S.g.places[i].guard, " ", S.threat(S.g.places[i].guard)[0])
			S.g.chart.append(i)
			S.g.seen.append(i)
			main.world.cam = n.p + Vector2(0, -40)
			main.world.zoom = 0.62
			await snap("lord_%s_%s" % [k, n.kind], 0.5)
			main.world.zoom = 1.6
			main.world.pick = i
			for z in 3:
				await snap("lord_%s_%s_close%d" % [k, n.kind, z], 0.45)
			main.world.pick = -1
			S.g.node = i
			main.enter(i)
			await snap("lord_%s_%s_page" % [k, n.kind], 0.5)
			main.go("map")
			main.clear_place(i, [])
			S.g.get("drake", {}).off = false
			await snap("lord_%s_%s_empty" % [k, n.kind], 0.5)
			main.enter(i)
			await snap("lord_%s_%s_page_empty" % [k, n.kind], 0.5)
			main.go("map")
	done_.emit()

## удары боссов по кадрам: --shots папка/ bossfilm [босс]
func shot_bossfilm() -> void:
	S.opt.sound = false
	var only := OS.get_cmdline_user_args()[3] if OS.get_cmdline_user_args().size() > 3 else ""
	for id in S.Lair.LORD:
		if only and id != only:
			continue
		var L: Array = S.Vale.GATE.duplicate() if id == "strazh_vrat" else S.Vale.THRONE.duplicate() if id == "skovanny_vozhak" else S.Lair.pack("hydra" if id == "yadovitaya_gidra" else "dragon", id == "ledyanoy_drakon")
		var b: Battle = await arena_(["op_latnik", "vechny_strazh", "kostolom", "ce_svyatoy_voitel", "eger", "piromant", "ce_svyashchennik", "luchnik"], L, {field = S.Lair.field(id), seed = 11, lord = id})
		b.waiting = false
		var e: Battle.F = b.men.filter(func(q): return q.h.has("boss"))[0]
		var B = S.Lair.Bosses
		var at: Array = b.ring(e.c, 3).filter(func(c): return b.vacant(c) and b.dist(c, e.c) > 1)
		at.sort_custom(func(x, y): return b.dist(x, e.c + Vector2i(0, 2)) < b.dist(y, e.c + Vector2i(0, 2)))
		for q in b.men:
			if q.ally and at.size() > 1:
				q.c = at.pop_front()
				at.pop_front()
				q.at = b.xy(q.c)
				q.mt = -1
		for q in b.men:
			q.hp = q.mx
		main.cam.zu = main.cam.whole() * 1.3
		main.cam.go(b.xy(e.c) + Vector2(0, 60))
		await get_tree().create_timer(0.8).timeout
		for f in 2:
			if f:
				b.hurt(e, e.mx, b.men.filter(func(q): return q.ally)[0])
				await snap("boss_%s_rise" % id, 0.35)
				await get_tree().create_timer(1.0).timeout
			for k in B.KIT[id].marks[f]:
				if f and k in B.KIT[id].marks[0]:
					continue
				var m: Dictionary = B.aim(b, e, k)
				print(id, " ", k, " ", m.get("cells", []).size())
				if m.is_empty():
					continue
				m.t = b.clk
				e.h.boss.marks = [m]
				await snap("boss_%s_%s_0" % [id, k], 0.5)
				B.strike(b, e, m)
				e.h.boss.marks = []
				for i in 5:
					await snap("boss_%s_%s_%d" % [id, k, i + 1], 0.13 if k != "dive" else 0.11)
				await get_tree().create_timer(1.3).timeout
				for q in b.men:
					q.hp = q.mx if q.ally else q.hp
			if id == "skovanny_vozhak" and f == 0:
				e.h.boss.pull = 1
				B.yank(b, e)
				for i in 4:
					await snap("boss_%s_yank_%d" % [id, i], 0.16)
				await get_tree().create_timer(1.0).timeout
	done_.emit()

## бой с каждым хозяином места: снимок в начале и как разойдётся, потом быстро до конца: --shots папка/ lordfight
func shot_lordfight() -> void:
	S.opt.sound = false
	var mine: Array = ["ce_velikiy_inkvizitor", "op_latnik", "lesnoy_strelok", "kr_bogatyr", "stuzhnik", "ce_lekar"].filter(func(q): return D.units.has(q))
	for id in S.Lair.LORD:
		var L: Array = (S.Vale.GATE.duplicate() if id == "strazh_vrat" else S.Vale.THRONE.duplicate() if id == "skovanny_vozhak" else S.Lair.pack("hydra" if id == "yadovitaya_gidra" else "dragon", id == "ledyanoy_drakon"))
		var end := []
		main.battle(mine.map(func(q): return S.man(q)), L, {field = S.Lair.field(id), seed = 11, title = "Бой", lord = id}, func(w, b): end.append([w, b.hist.size()]))
		var b: Battle = main.bt
		var e: Battle.F = b.men.filter(func(q): return q.id == id)[0]
		print(id, " ОЗ ", e.hp, "/", e.mx, " при обычных ", e.u.hp, ", атака x", 1 + e.atk_up, ", поле ", b.ground_plan.kind, ", низина ", b.pit())
		await snap("fight_%s_0" % id, 1.2)
		if not b.auto:
			main.toggle_auto()
		await snap("fight_%s_1" % id, 5.0)
		await snap("fight_%s_2" % id, 5.0)
		print("  идёт, живы ", b.men.filter(func(q): return not q.dead).size())
	done_.emit()

# ---------------------------------------------------------------- камера, подсказки урона, нажатия и свиток
## бой с настоящим окном до первого хода игрока
func arena_(mine: Array, foes: Array, o: Dictionary) -> Battle:
	main.battle(mine.map(func(i): return S.man(i)), foes, {title = "Бой"}.merged(o), func(_a, _b): pass)
	var t0 := Time.get_ticks_msec()
	while not main.bt.waiting and Time.get_ticks_msec() - t0 < 9000:
		await get_tree().process_frame
	return main.bt
## виды боя: крупно, всё поле, чужой ход, дальний выстрел: --shots папка/ cam [1]
func shot_cam() -> void:
	S.opt.sound = false
	var part := OS.get_cmdline_user_args()[3] if OS.get_cmdline_user_args().size() > 3 else "0"
	for q in ([["crypt", [5, 6], ["hero_paladin", "kr_krestyanin", "pa_pastukh"], ["skelet", "skelet_voin"]], ["forest", [8, 14], ["snayper", "op_shchitnik", "piromant", "ce_tselitel"], ["skelet_voin", "volk", "kr_viking", "luchnik", "velikan"]]] if part == "0" else [["court", [7, 12], ["luchnik", "op_shchitnik", "piromant", "pa_metatel_bumeranga"], ["skelet_voin", "volk", "prizrak", "luchnik"]], ["hall", [8, 11], ["ub_assasin", "goliaf", "ce_lekar"], ["op_strazhnik", "arbaletchik", "kr_viking"]]]):
		S.opt.near = true
		var b: Battle = await arena_(q[2], q[3], {field = q[0], size = q[1], seed = 11})
		await snap("k_%s_1" % q[0], 0.6)
		main.cam.toggle()
		await snap("k_%s_2" % q[0], 0.8)
		main.cam.toggle()
		await get_tree().create_timer(0.7).timeout
		var e := b.cur
		var f: Array = b.men.filter(func(m): return not m.ally)
		b.auto = true
		b.speed = 0.6
		b.chosen.emit({t = "auto"})
		var n := 3
		while n < 13:
			while b.look.is_empty() and not b.ended:
				await get_tree().process_frame
			for i in 2:
				await snap("k_%s_%d" % [q[0], n], 0.22)
				n += 1
			while b.look.size():
				await get_tree().process_frame
		print(q[0], " всё поле ", main.cam.whole(), " крупно ", main.cam.close(), " в ", main.cam.close() / main.cam.whole(), " раза")
	done_.emit()

## спокойна ли камера: считает, сколько раз за ход она трогается и на сколько клеток: --shots папка/ calm auto|hand [поля]. hand — ходит «игрок», думает полсекунды
func shot_calm() -> void:
	S.opt.sound = false
	var u := OS.get_cmdline_user_args()
	for q in [["crypt", [5, 6]], ["court", [7, 12]], ["forest", [8, 14]], ["hall", [8, 11]]]:
		var hand: bool = u.size() > 3 and u[3] == "hand"
		if u.size() > 4 and not q[0] in u[4].split(","):
			continue
		seed(7)
		var b: Battle = await arena_(["luchnik", "op_shchitnik", "piromant", "kr_dvuruchnik"].slice(0, 3 if q[0] == "crypt" else 4), ["skelet_voin", "volk", "kr_viking", "luchnik"].slice(0, 2 if q[0] == "crypt" else 4), {field = q[0], size = q[1], seed = 11})
		b.auto = not hand
		b.speed = 1.6 if hand else 1.0
		await get_tree().create_timer(0.8).timeout
		if not hand:
			b.chosen.emit({t = "auto"})
		var idle := 0.0
		var h0: int = b.hist.size()
		var p: Vector2 = main.cam.p
		var z: float = main.cam.z
		var starts := 0
		var zooms := 0
		var far := 0.0
		var quiet := 9
		var zq := 9
		var most := 0.0
		var t0 := Time.get_ticks_msec()
		while not b.ended and Time.get_ticks_msec() - t0 < (26000 if hand else 15000):
			await get_tree().process_frame
			idle = idle + get_process_delta_time() if b.waiting else 0.0
			if hand and idle > 0.5:
				idle = 0.0
				b.chosen.emit(b.think(b.cur))
			var d: float = main.cam.p.distance_to(p)
			p = main.cam.p
			far += d
			if d > 0.25:
				if quiet >= 5:
					starts += 1
				quiet = 0
			else:
				quiet += 1
			if absf(main.cam.z - z) > 0.0008:
				if zq >= 5:
					zooms += 1
				zq = 0
			else:
				zq += 1
			z = main.cam.z
		var n: float = maxi(1, b.hist.size() - h0)
		print("%-6s %-7s ходов %d, трогается за ход %.2f, клеток за ход %.2f, меняет приближение за ход %.2f" % ["игрок" if hand else "авто", q[0], n, starts / n, far / 62.0 / n, zooms / n])
	done_.emit()

## подсказка урона против настоящего удара: бои с середины, все бойцы и способности. bash tools/run.sh --harm 3000
func harm_checks(n: int) -> void:
	Snd.mute = true
	var ids: Array = D.units.keys()
	var good := 0
	var crit := 0
	var miss := 0
	var kills := [0, 0, 0, 0]  # обещали наверняка и убил, обещали и нет, «может» и убил, «может» и нет
	var bad_ := {}
	var kinds := {plain = 0, skill = 0, moved = 0, stopped = 0}
	for i in n:
		seed(i + 1)
		var b := Battle.new()
		add_child(b)
		b.fast = true
		var tier: int = i % 5
		var same: Array = ids.filter(func(q): return absi(D.units[q].tier - tier) <= 1)
		var kn: String = Field.KIND.keys()[i % Field.KIND.size()]
		b.ground_plan = Field.plan(kn, i + 1, 4, 4, false, [6, 8])
		b.setup([ids[i % ids.size()], same.pick_random(), same.pick_random(), same.pick_random()], [same.pick_random(), same.pick_random(), same.pick_random(), same.pick_random()], i + 1)
		b.pledges()
		for k in randi() % 18:
			var l := b.order()
			if l.is_empty():
				b.new_round()
				l = b.order()
			if b.ended or l.is_empty():
				break
			b.turn(l[0])
			b.check()
		if b.order().is_empty():
			b.new_round()
		var L := b.order()
		if b.ended or L.is_empty() or L[0].ill:
			b.free()
			continue
		var e: Battle.F = L[0]
		b.cur = e
		b.upkeep(e)
		if e.dead or e.act <= 0 or b.sunk(e):
			b.free()
			continue
		b.way = b.route(e)
		var tries: Array = []
		for q in b.men:
			if b.foe(q, e) and not b.hidden(q, e):
				var c: Variant = b.hit_from(e, q, b.way)
				if c != null and b.can_hit(e):
					tries.append([{}, q, c])
				for A in b.acts(e):
					if not b.on_self(A) and not A.has("trap") and not A.has("ally") and not A.R.has("windup") and b.blocked(e, A, q) == "":
						c = b.spot(e, A, q.c, b.way)
						if c != null:
							tries.append([A, q, c])
						if tries.size() and tries[-1][0] == A:
							tries.append(tries[-1])  # способности проверяем чаще
		if tries.is_empty():
			b.free()
			continue
		var t: Array = tries.pick_random()
		var A: Dictionary = t[0]
		var before := var_to_str([e.c, e.st.size(), e.cd, e.used, e.act, e.mv, e.xp, b.gold, b.men.map(func(m): return [m.uid, m.hp, m.c, m.st.map(func(s): return [s.i, s.n])])])
		var f: Dictionary = main.Forecast.of(b, e, A, t[1], t[2], t[1].c)
		if before != var_to_str([e.c, e.st.size(), e.cd, e.used, e.act, e.mv, e.xp, b.gold, b.men.map(func(m): return [m.uid, m.hp, m.c, m.st.map(func(s): return [s.i, s.n])])]):
			print("ПОДСКАЗКА ИСПОРТИЛА БОЙ ", e.id, " ", A.get("n", "удар"))
		var hp := {}
		for m in b.men:
			hp[m] = m.hp
		var at: Vector2i = t[1].c
		if t[2] != e.c:
			b.walk(e, b.path(b.way, t[2]))
			if e.dead or e.c != t[2] or t[1].c != at:  # по пути ловушка или невидимка
				b.free()
				continue
			kinds.moved += 1
		if A.has("dash"):
			var l: Variant = b.lane(e.c, at)
			if l != null and l.size():
				b.walk(e, l, true)
		if e.dead or A.size() and b.blocked(e, A, t[1]) != "":
			b.free()
			continue
		var hp2 := {}
		for m in hp:
			hp2[m] = m.hp
		b.perform(e, A, t[1], at)
		if b.stats.get("crits", 0):
			crit += 1
			b.free()
			continue
		for m in ([t[1]] if A.is_empty() or b.loops(e, A) else f.keys() + ([t[1]] if not f.has(t[1]) else [])):
			if m == e or hp2[m] <= 0:
				continue
			var o: Dictionary = f.get(m, {lo = 0, hi = 0, why = "", miss = 0.0, sure = false, may = false})
			var d: int = hp2[m] - maxi(0, m.hp) if not m.dead else hp2[m]
			var top: int = mini(o.hi, hp2[m])
			if o.why:
				kinds.stopped += 1
			kinds["skill" if A else "plain"] += 1
			if o.sure or o.may:
				kills[(0 if o.sure else 2) + int(not m.dead)] += 1
			if d >= mini(o.lo, hp2[m]) and d <= top:
				good += 1
			elif d == 0 and o.miss > 0:
				miss += 1
			else:
				var name := "%s: %s" % [e.u.name, A.get("n", "удар")]
				bad_.get_or_add(name, []).append("%d вместо %d–%d%s по %s%s" % [d, o.lo, o.hi, " (" + o.why + ")" if o.why else "", m.u.name, "" if m == t[1] else " (рядом)"])
		b.free()
	var nb := 0
	for k in bad_:
		nb += bad_[k].size()
		print("  не сошлось ", bad_[k].size(), " раз. ", k, ": ", "; ".join(bad_[k].slice(0, 3)))
	print("ударов ", good + miss + nb, " ", kinds, ", сошлось ", good, ", увернулся ", miss, ", не сошлось ", nb, ", критов пропущено ", crit)
	print("череп: обещал и убил ", kills[0], ", обещал и не убил ", kills[1], "; может: убил ", kills[2], ", не убил ", kills[3])
## настоящие нажатия в бою: случайное не тратит ход и не открывает окно, промах рядом попадает. bash tools/run.sh --taps [папка/ для снимков] (с окном)
func hold_at(p: Vector2, sec: float) -> void:
	for down in [true, false]:
		var e = InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = down
		e.position = get_viewport().get_final_transform() * (p + Vector2(main.OX, 0))
		Input.parse_input_event(e)
		await get_tree().create_timer(sec if down else 0.05).timeout
func tap_checks() -> void:
	dir = OS.get_cmdline_user_args()[1] if OS.get_cmdline_user_args().size() > 1 else "user://"
	S.opt.sound = false
	S.opt.near = true
	var b: Battle = await arena_(["luchnik", "op_shchitnik", "piromant"], ["skelet_voin", "volk"], {field = "meadow", seed = 5, size = [7, 12]})
	for d in [b.stones, b.cover, b.high, b.pools, b.traps]:
		d.clear()
	var e: Battle.F = b.cur
	var mine: Array = b.men.filter(func(m): return m.ally and m != e)
	var foes: Array = b.men.filter(func(m): return not m.ally)
	var put := func(x: Battle.F, c: Vector2i) -> void:
		x.c = c
		x.at = b.xy(c)
		x.mt = -1
		x.hp = 500
		x.mx = 500
	var lay_out := func() -> void:
		put.call(e, Vector2i(6, 8))
		put.call(mine[0], Vector2i(8, 8))
		put.call(mine[1], Vector2i(4, 8))
		put.call(foes[0], Vector2i(6, 6))
		put.call(foes[1], Vector2i(5, 1))
		b.way = b.route(e)
		main.okey = ""
		main.fore_key = ""
		main.cam.live = false
	print("ходит ", e.id)
	lay_out.call()
	await frames(4)
	var same := func() -> bool: return b.waiting and b.cur == e and e.act == 1 and b.hist.size() == 1 and main.info == null and e.c == Vector2i(6, 8)
	var body := func(m: Battle.F) -> Vector2: return main.scr_of(b.pos_of(m) - Vector2(0, 20))
	await ui_click(body.call(e))
	await frames(8)
	ok("нажал на того, кто ходит: ход цел, окна нет, подсказка «%s»" % main.hint_.get("s", ""), same.call() and main.hint_.size() > 0)
	await ui_click(body.call(mine[0]))
	await frames(8)
	await until(func(): return b.waiting, 5)
	ok("нажал на своего: поменялись местами, ход цел", b.cur == e and e.act == 1 and e.c == Vector2i(8, 8) and mine[0].c == Vector2i(6, 8) and e.mv == b.moves(e) - 1 and mine[0].owe == 1)
	await ui_click(body.call(mine[0]))
	await frames(8)
	ok("второй раз: снова поменялись, подсказка «%s»" % main.hint_.get("s", ""), e.c == Vector2i(6, 8) and mine[0].c == Vector2i(8, 8))
	e.mv = b.moves(e)
	mine[0].owe = 0
	lay_out.call()
	await frames(4)
	await snap("t_ally", 0.1)
	e.u = e.u.duplicate()
	var far: int = e.u.range
	e.u.range = 2
	lay_out.call()
	await frames(4)
	main.cam.go(b.pos_of(foes[1]))
	await get_tree().create_timer(1.0).timeout
	await ui_click(body.call(foes[1]))
	await frames(8)
	ok("нажал на дальнего врага: ход цел, подсказка «%s»" % main.hint_.get("s", ""), same.call() and "Не достать" in main.hint_.get("s", ""))
	await snap("t_far", 0.1)
	e.u.range = far
	await hold_at(body.call(foes[1]), 0.6)
	ok("подержал палец: открылось описание, ход цел", main.info == foes[1] and b.waiting and b.hist.size() == 1)
	await get_tree().create_timer(0.8).timeout
	await ui_click(Vector2(160, 300))
	await frames(4)
	ok("закрыл описание: ход цел", same.call())
	# поле двигают пальцем
	var p0: Vector2 = main.cam.p
	await swipe(Vector2(160, 300), Vector2(120, 220))
	ok("потянул поле: сдвиг %d точек, ход цел" % roundi(main.cam.p.distance_to(p0)), main.cam.p.distance_to(p0) > 20 and same.call() and main.cam.free)
	p0 = main.cam.p
	await get_tree().create_timer(0.8).timeout
	ok("до следующего хода камера стоит, где её оставили", main.cam.p.distance_to(p0) < 0.5)
	# лупа
	var z0: float = main.cam.z
	await ui_click(Vector2(main.W - 22, main.H - main.BOT - 84 - 42 - 34 + 15))
	await get_tree().create_timer(1.0).timeout
	ok("лупа: увеличение %.2f -> %.2f, запомнено %s" % [z0, main.cam.z, S.opt.near], main.cam.z < z0 * 0.75 and S.opt.near == false and same.call())
	await ui_click(Vector2(main.W - 22, main.H - main.BOT - 84 - 42 - 34 + 15))
	await get_tree().create_timer(1.0).timeout
	ok("лупа обратно: %.2f" % main.cam.z, absf(main.cam.z - main.cam.close()) < 0.01 and S.opt.near)
	# колесо
	z0 = main.cam.z
	var m := InputEventMouseButton.new()
	m.button_index = MOUSE_BUTTON_WHEEL_UP
	m.pressed = true
	m.position = get_viewport().get_final_transform() * Vector2(160 + main.OX, 300)
	Input.parse_input_event(m)
	await frames(4)
	ok("колесо: %.2f -> %.2f" % [z0, main.cam.z], main.cam.z > z0 * 1.05)
	# щипок двумя пальцами
	z0 = main.cam.z
	var k: Transform2D = get_viewport().get_final_transform()
	for i in 2:
		var t := InputEventScreenTouch.new()
		t.index = i
		t.pressed = true
		t.position = k * Vector2(120 + i * 100, 300)
		Input.parse_input_event(t)
		await frames(1)
	for i in 6:
		var t := InputEventScreenDrag.new()
		t.index = 1
		t.position = k * Vector2(220 - i * 10, 300)
		Input.parse_input_event(t)
		await frames(1)
	for i in 2:
		var t := InputEventScreenTouch.new()
		t.index = i
		t.position = k * Vector2(120 + i * 50, 300)
		Input.parse_input_event(t)
		await frames(1)
	ok("щипок: %.2f -> %.2f, ход цел" % [z0, main.cam.z], main.cam.z < z0 * 0.8 and same.call())
	# стрелка у края
	S.opt.near = true
	S.opt.zoom = 1.0
	main.cam.zu = 0.0
	put.call(foes[1], Vector2i(5, 1))
	put.call(e, Vector2i(6, 11))
	e.c = Vector2i(6, 8)
	put.call(e, Vector2i(6, 8))
	main.cam.free = false
	main.cam.live = false
	main.cam.last = null
	main.cam.moves = 0
	await frames(6)
	main.cam.p = main.cam.hold(b.pos_of(e) + Vector2(0, 200))
	main.cam.to = main.cam.p
	await frames(3)
	var arrows: Array = main.hits.filter(func(h): return h.has("pan") and not h.has("opt"))
	ok("стрелки к тем, кто за краем: %d" % arrows.size(), arrows.size() > 0)
	if arrows.size():
		await ui_click(arrows[0].r.get_center())
		await get_tree().create_timer(1.1).timeout
		ok("стрелка привезла камеру к врагу, ход цел", foes.any(func(q): return main.in_view(b.pos_of(q)) and main.cam.p.distance_to(b.pos_of(q)) < 260) and same.call())
	# промах рядом с врагом попадает в него
	main.cam.go(b.pos_of(foes[0]))
	await get_tree().create_timer(1.0).timeout
	var hp: int = foes[0].hp
	var p: Vector2 = main.scr_of(b.pos_of(foes[0]) - Vector2(0, 66)) - Vector2(0, 6)
	print("  промах над головой: клетка ", main.cell_at(p), ", целил в ", main.aimed(p).name if main.aimed(p) is Battle.F else main.aimed(p))
	await snap("t_near", 0.05)
	await ui_click(p)
	await get_tree().create_timer(1.5).timeout
	ok("палец чуть выше головы врага: ударил, ОЗ %d -> %d" % [hp, foes[0].hp], foes[0].hp < hp or e.act == 0)
	# способность снизу
	var t0 := Time.get_ticks_msec()
	while not (b.waiting and b.cur.id == "piromant") and Time.get_ticks_msec() - t0 < 30000:
		if b.waiting:
			b.chosen.emit({t = "skip"})
		await get_tree().process_frame
	e = b.cur
	put.call(e, Vector2i(6, 8))
	for x in b.men.filter(func(q): return q != e and q.c == Vector2i(6, 8) or q.c == Vector2i(6, 6)):
		put.call(x, b.closest(Vector2i(8, 8)))
	put.call(foes[0], Vector2i(6, 6))
	b.way = b.route(e)
	main.okey = ""
	main.cam.live = false
	await frames(6)
	var turn: int = b.hist.size()
	await ui_click(Vector2(72, main.H - main.BOT - 84 + 50))
	await frames(6)
	ok("выбрал способность «%s», числа для %d целей, ход цел" % [main.sel_A.get("n", ""), main.hurts.size()], main.sel_A.size() > 0 and b.waiting and main.modal.is_empty() and main.hurts.size() > 0)
	await snap("t_skill", 0.1)
	var used: int = b.stats.skills
	await ui_click(body.call(foes[0]))
	await get_tree().create_timer(0.4).timeout
	ok("нажал на врага: способность применена", b.stats.skills == used + 1)
	ok("в чужой ход чисел под врагами нет", b.waiting or main.hurts.is_empty())
	# палец опустили до начала хода: не считается
	while not b.waiting and not b.ended:
		await get_tree().process_frame
	await frames(3)
	e = b.cur
	turn = b.hist.size()
	main.down_t = main.wait_from - 5
	var cell: Vector2i = b.way.keys().filter(func(c): return not b.way[c].busy)[0]
	main.field_tap(main.scr_of(b.xy(cell)))
	await frames(4)
	ok("нажатие, начатое до хода, ничего не сделало", b.waiting and b.cur == e and b.hist.size() == turn)
	# свиток
	main.info = e
	await frames(3)
	await get_tree().create_timer(0.25).timeout
	ok("свиток разворачивается: %.2f" % main.page.open(), main.page.open() > 0.02 and main.page.open() < 0.98 and not main.page.ready_())
	await ui_click(Vector2(160, 300))
	await frames(3)
	ok("нажатие раскрыло его сразу, окно не закрылось", main.info == e and main.page.ready_())
	await ui_click(Vector2(160, 300))
	await frames(2)
	ok("следующее нажатие закрывает", main.info == null)
	print("нажатия: плохого ", bad)

## свиток по кадрам: описание бойца, способности и вопрос с кнопками; как закрывается: --shots папка/ scroll
func shot_scroll() -> void:
	S.opt.sound = false
	var b: Battle = await arena_(["snayper", "op_shchitnik", "piromant"], ["skelet_voin", "volk"], {field = "meadow", seed = 5, size = [7, 12]})
	await get_tree().create_timer(0.5).timeout
	main.info = b.cur
	for i in 9:
		await snap("sc%d" % i, 0.03)
	await get_tree().create_timer(0.4).timeout
	await snap("sc_full", 0.1)
	main.info = null
	for i in 3:
		await snap("sc_out%d" % i, 0.01)
	await get_tree().create_timer(0.3).timeout
	main.ability_info(b.cur.u.ab[0])
	await snap("sc_ab", 1.0)
	main.modal = {}
	var most := ["", 0]
	for id in D.units:
		var n := 0
		for A in D.units[id].ab:
			n += D.lines(A.t, 226).size() * 11 + 18
		if n > most[1]:
			most = [id, n]
	print("больше всего слов: ", most)
	for m in b.men:
		if not m.ally:
			m.u = D.units[most[0]]
			m.id = most[0]
			main.info = m
			break
	await snap("sc_long", 1.0)
	main.info = null
	main.unit_info(most[0])
	await snap("sc_unit", 1.0)
	main.modal = {}
	main.go("about")
	await snap("sc_about", 0.6)
	b.queue_free()
	main.bt = null
	await frames(2)
	S.fresh("hero_luchnik", false, 77)
	main.open_map()
	main.world.pick = S.map.adj[S.g.node][0][0]
	await snap("sc_map", 0.6)
	main.camp_ask()
	await snap("sc_ask", 0.8)
	done_.emit()

## вихрь топора: значок только над самим бойцом, бьёт всех рядом; когда рядом никого, говорит об этом. bash tools/run.sh --shots папка/ whirl
func shot_whirl() -> void:
	S.opt.sound = false
	for id in ["kr_dvuruchnik", "kr_khuskarl", "kr_stenolom"]:
		main.battle([S.man(id)], ["op_opolchenets", "op_opolchenets", "op_opolchenets"], {field = "meadow", seed = 5, title = "Бой"}, func(_w, _b): pass)
		var b: Battle = main.bt
		var t0 := Time.get_ticks_msec()
		while not (b.waiting and b.cur and b.cur.id == id) and Time.get_ticks_msec() - t0 < 9000:
			await get_tree().process_frame
		var e: Battle.F = b.cur
		var L: Array = b.men.filter(func(q): return b.foe(q, e))
		for near in [false, true]:
			for i in L.size():
				L[i].c = e.c + ([Vector2i(2, 0), Vector2i(-1, 1), Vector2i(1, -1)][i] if near else Vector2i(8 + 2 * i, 0))
				L[i].at = b.xy(L[i].c)
			b.way = b.route(e)
			main.okey = ""
			main.options()
			var l: Array = main.opts.filter(func(o): return b.spins(o.A))
			print(id, " рядом " if near else " далеко ", l.map(func(o): return [o.A.n, o.q == e, o.why]))
			if near and l.size():
				var hp: Array = L.map(func(q): return q.hp)
				main.use(l[0])
				await get_tree().create_timer(3.0).timeout
				print("  было ", hp, " стало ", L.map(func(q): return q.hp))
	done_.emit()

## злодеи-герои: цели, «догнал, уйти нельзя», бой: --shots папка/ villains
func shot_villains() -> void:
	S.fresh("hero_paladin", false, 12)
	main.open_map()
	S.g.calm = 999.0
	for d in 24:
		S.g.gold = 500
		if d in [8, 17]:
			for f in S.g.squad:
				if D.kids_of(f.id).size():
					f.id = D.kids_of(f.id)[0]
					f.max = D.units[f.id].hp
					f.hp = f.max
		if d % 5 == 4:
			S.add("luchnik")
		for i in 40:
			S.pass_time(0.025)
	S.g.clear = true
	main.modal = {}
	main.go("goals")
	await snap("v_goals", 0.8)
	main.go("map")
	var v: Dictionary = S.g.foes[1]
	v.at = [S.hero_pos().x + 40, S.hero_pos().y]
	v.next = -1
	v.mode = "hunt"
	main.world.cam = S.hero_pos()
	main.meet(v)
	await snap("v_trap", 1.4)
	print("кнопок в окне: ", main.modal.btns.size(), ", ", main.modal.title)
	main.modal.btns[0][1].call()
	await snap("v_fight", 2.5)
	print("выходы с поля: ", main.bt.exits.size())
	done_.emit()
