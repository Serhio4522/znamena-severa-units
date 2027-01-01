extends Arena
## Все экраны игры, кроме боя: меню, герой, карта, места, отряд, прокачка, цели, выбор боя, настройки

const HERO := {
	sorcerer = ["Маг", "hero_mag", "Огонь, лёд, проклятия и призраки. Слабый вблизи, страшный издалека."],
	church = ["Паладин", "hero_paladin", "Свет и латы: лечит своих, бьёт нечисть, держит строй."],
	archer = ["Лучница", "hero_luchnik", "Стрелы, яды и засады. Бьёт первой и далеко."],
	skeleton = ["Скелет", "hero_skelet", "Не боится ни страха, ни яда. Поднимается после смерти."]}
const BRANCHES := ["peasant", "militia", "archer", "church", "shepherd", "merchant", "jester", "assassin", "sorcerer", "spirit", "skeleton", "giant", "elder", "mammoth", "boss", "gods", "beast"]
const FACE := {gods = "nebesny_strazh", peasant = "kr_kuznets", militia = "op_shchitnik", archer = "luchnik", church = "ce_rytsar_ordena", shepherd = "pa_pastukh", trapper = "lov_zverolov", merchant = "kupets", jester = "s_shut_skomorokh", assassin = "ub_ten", sorcerer = "charodey", spirit = "prizrak", skeleton = "skelet_voin", giant = "velikan", elder = "velikan_shaman", mammoth = "mamont", boss = "strazh_vrat", beast = "volk", hero = "hero_paladin"}
var world := World.new()
var valley: Texture2D
var flakes: Array = []
var hero_i := 0
var creative := false
var sel := 0  # выбранный боец отряда
var up_pick := ""
var place := -1
var kat := {}  # каталог: {fn, title, branch, pick, back}
var fight := {me = ["hero_luchnik", "op_opolchenets", "kr_krestyanin", "ce_poslushnik"], foe = ["skelet", "skelet_voin", "skelet_luchnik", "ogonyok"], kind = 0}
var before := "menu"
var name_box := LineEdit.new()
var bag_pick := {}  # на какую вещь нажали: {id, of — на ком надета, или пусто}
var bag_page := 0  # какая часть сумки открыта
var slot_pick := ""  # на какое пустое место нажали: weapon, armor или charm
var risen := {}  # чью прокачку только что смотрели: второе нажатие на него просто выбирает
var loot := []  # значки того, что нашли в последнем бою
var fell := false  # герой пал в последнем бою
var sip := {}  # боец только что выпил зелье: {man, id, from, t}

func _ready() -> void:
	randomize()
	build_kit()
	add_child(world)
	world.visible = false
	build_arena()
	valley = load("res://art/valley.png")
	for i in 70:
		flakes.append([randf() * 420 - 50, randf() * 900, randf_range(8, 26), randf() * 9])
	name_box.visible = false
	name_box.max_length = 18
	name_box.alignment = HORIZONTAL_ALIGNMENT_CENTER
	name_box.add_theme_font_override("font", D.font)
	name_box.add_theme_font_size_override("font_size", 20)
	ui.add_child(name_box)
	name_box.text_submitted.connect(func(_t): set_name_())
	get_tree().quit_on_go_back = false
	measure()
	Snd.play("title_nordic_wist")
	var a = OS.get_cmdline_user_args()
	if a.size() and FileAccess.file_exists("res://scripts/test.gd"):
		var t = load("res://scripts/test.gd").new()
		t.main = self
		add_child(t)
		t.run(a)

## игру свернули или закрыли: телефон может выгрузить её в любую минуту
func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_WM_CLOSE_REQUEST, NOTIFICATION_WM_GO_BACK_REQUEST] and bt == null and scr in ["map", "place", "squad", "goals", "up"] and S.g.size():
		S.save()
func _process(d: float) -> void:
	measure()
	hold_check()
	fade = maxf(0, fade - d * 5)
	world.visible = scr in ["map"]
	if scr == "map":
		if world.leaving():  # дракон улетает или гидра уходит на дно: сначала они, потом всё остальное
			S.halt()
		else:
			walk_map(d)
		if modal.is_empty() and S.g.get("drake", {}).get("off", false):
			world.drake_go()
		elif modal.is_empty() and S.g.get("hydra", {}).get("off", false):
			world.hydra_go()
	for f in flakes:
		f[1] += f[2] * d
		f[0] += sin(f[3] + f[1] * 0.02) * 8 * d
		if f[1] > H + 5:
			f[1] = -5.0
	if name_box.visible and not (modal and modal.has("name")):
		name_box.visible = false
	ui.queue_redraw()

const Teach := preload("res://scripts/teach.gd")
func teach_paint() -> void:
	Teach.paint(self)
func paint() -> void:
	call("s_" + scr)
	carry_paint()
	if fade > 0:
		ui.draw_rect(Rect2(-OX, 0, W + 2 * OX, H), Color(0.05, 0.03, 0.09, fade * 0.8))
	toast_paint()
	modal_paint()

func empty_tap(p: Vector2) -> void:
	if scr == "map" and not world.leaving():
		map_tap(p)
	elif scr == "battle" and bt:
		field_tap(p)
func empty_hold(p: Vector2) -> void:
	if scr == "battle" and bt:
		battle_hold(p)
func drag(r: Vector2) -> void:
	if scr == "map" and not world.leaving():
		world.cam -= r / world.zoom
		follow = false
	elif scr == "battle" and bt:
		cam.drag(r)
func wheel(k: float, p: Vector2) -> void:
	if scr == "map":
		world.zoom = clampf(world.zoom * k, world.far(), 1.2)
	elif scr == "battle" and bt and modal.is_empty() and info == null:
		cam.pinch(k, p)
func go_back() -> void:
	if Teach.cur:
		Teach.done(self, Teach.cur.id)
	elif world.leaving() or scr == "parting" or bt and bt.parting:  # сцену не пропустить
		pass
	elif modal:
		soft_close()
	elif scr == "place":
		leave_place()
	elif scr in ["place", "squad", "goals"]:
		go("map" if not S.g.is_empty() else "menu")
	elif scr == "up":
		go("squad")
	elif scr == "cat":
		go(kat.back)
	elif scr == "battle":
		flee()
	elif scr == "map":
		to_menu()
	elif scr != "menu":
		go("menu")
	else:
		get_tree().quit()

# ================================================================ меню
func snow_paint() -> void:
	for f in flakes:
		ui.draw_rect(Rect2(roundf(f[0]), roundf(f[1]), 2 if f[2] > 15 else 1, 2 if f[2] > 15 else 1), Color(1, 1, 1, 0.75))
func scenery(shade := 0.35) -> void:
	var k = maxf((W + 2 * OX) / 1728.0, H / 2400.0) * 1.12
	var o = sin(now * 0.05) * 18
	ui.draw_texture_rect(valley, Rect2(W / 2 - 864 * k + o, H / 2 - 1200 * k, 1728 * k, 2400 * k), false)
	ui.draw_rect(Rect2(-OX, 0, W + 2 * OX, H), Color(0.06, 0.05, 0.14, shade))
	for i in 12:
		ui.draw_rect(Rect2(-OX, H - 132 + i * 11, W + 2 * OX, 11), Color(0.05, 0.04, 0.1, i * 0.05))
		ui.draw_rect(Rect2(-OX, 110 - i * 10, W + 2 * OX, 10), Color(0.05, 0.04, 0.1, i * 0.05))

## вывеска на цепях
func sign_(y: float, w: float, s: String, fn: Callable, style: String, icon: String, h := 42.0, x := -1.0) -> void:
	x = (W - w) / 2 if x < 0 else x
	for q in [x + 18, x + w - 23]:
		D.spr(ui, "chain", q, y - 9)
	btn(Rect2(x, y, w, h), s, fn, style, icon, true, w > 150)

func s_menu() -> void:
	scenery()
	snow_paint()
	var y = TOP + 20 + maxf(0, (H - 690) * 0.12)
	for q in [[14, 1], [W - 14 - 40, -1]]:
		var s = sin(now * 1.5 + q[1]) * 2
		D.nine(ui, "tab_red", Rect2(q[0], y, 40, 74 + s))
		D.ico(ui, "crown", q[0] + 20, y + 32, 1.0)
	D.head(ui, W / 2, y + 2, "ЗНАМЁНА", 1, 2)
	D.head(ui, W / 2, y + 42, "СЕВЕРА", 1, 2)
	y += 96
	var g = y + 104
	var ids = ["hero_skelet", "hero_luchnik", "hero_paladin", "hero_mag"]
	for i in 4:
		var x = 49 + i * 74
		ui.draw_set_transform(Vector2(x, g), 0, Vector2(1, 0.35))
		ui.draw_circle(Vector2.ZERO, 26, Color(0, 0, 0, 0.45))
		ui.draw_set_transform(Vector2.ZERO)
		D.idle(ui, ids[i], Vector2(x, g), 1.45 * D.slim(ids[i]), i > 1, Color.WHITE, i * 1.3)
	y = g + 32
	var step := 52.0
	if range(S.SLOTS).any(func(i): return FileAccess.file_exists(S.slot(i))):
		sign_(y, 236, "Продолжить", carry_on, "red", "continue")
		y += step
	sign_(y, 236, "Новый поход", func(): creative = false; go("hero"), "wood", "new")
	y += step
	sign_(y, 236, "Креатив", func(): creative = true; go("hero"), "blue", "creative")
	y += step
	sign_(y, 236, "Битва", func(): before = "menu"; go("setup"), "wood", "battle")
	y += step
	sign_(y, 119, "Настройки", func(): go("settings"), "scroll", "settings", 38, 40)
	sign_(y, 119, "Об игре", func(): go("about"), "scroll", "about", 38, 161)
	T(W - 8, H - BOT - 15, "версия " + D.VERSION, Color(1, 1, 1, 0.6), 1, 2)

## один поход открывается сразу, из нескольких игрок выбирает
func full() -> Array:
	return range(S.SLOTS).filter(func(i): return FileAccess.file_exists(S.slot(i)))
func carry_on() -> void:
	if full().size() == 1:
		S.SAVE = S.slot(full()[0])
		resume()
	else:
		to_saves(false)
var saves: Array = []
var swap := false  # выбираем, какой поход заменить новым
func to_saves(s: bool) -> void:
	saves = S.slots()
	swap = s
	go("saves")
func s_saves() -> void:
	scenery(0.6)
	snow_paint()
	var y := header("Какой заменить?" if swap else "Ваши походы", func(): go("hero" if swap else "menu")) + 10
	if swap:
		y = P(20, y, 280, "Все три места заняты. Выберите поход, который сотрётся.", D.GOLD, 1) + 8
	for i in saves.size():
		var d: Dictionary = saves[i]
		panel(Rect2(10, y, 300, 128))
		if d.is_empty():
			T(W / 2, y + 36, "Пустое место", D.DIM, 1, 1)
			btn(Rect2(60, y + 62, 200, 38), "Новый поход", func(): creative = false; go("hero"), "wood", "new", true, true)
		elif d.has("bad"):
			T(W / 2, y + 36, "Запись повреждена", D.RED, 1, 1)
			btn(Rect2(60, y + 62, 200, 38), "Стереть", wipe.bind(i), "stone", "no", true, true)
		else:
			D.slot(ui, d.id, Rect2(20, y + 10, 64, 64))
			T(94, y + 12, d.name, D.GOLD)
			T(94, y + 28, "День %d, %s" % [d.day, "креатив" if d.rich else S.HARD[clampi(d.hard, 0, 2)].n.to_lower() + " сложность"])
			T(94, y + 44, "Бойцов: %d" % d.men + ("" if d.rich else ", золото: %d" % d.gold))
			var t := Time.get_datetime_dict_from_unix_time(int(d.when) + int(Time.get_time_zone_from_system().bias) * 60)
			T(94, y + 60, "Сохранён %02d.%02d в %02d:%02d" % [t.day, t.month, t.hour, t.minute], D.DIM)
			if swap:
				btn(Rect2(60, y + 82, 200, 36), "Заменить", replace.bind(i), "red", "new", true, true)
			else:
				btn(Rect2(20, y + 82, 176, 36), "Играть", play_slot.bind(i), "green", "play", true, true)
				btn(Rect2(202, y + 82, 98, 36), "Стереть", wipe.bind(i), "stone", "no")
		y += 136
func play_slot(i: int) -> void:
	S.SAVE = S.slot(i)
	resume()
func about_slot(i: int) -> String:
	return "%s, день %d." % [saves[i].name, saves[i].day] if saves[i].has("name") else "Повреждённая запись."
func replace(i: int) -> void:
	modal = {title = "Заменить поход?", text = about_slot(i) + " Он сотрётся навсегда.", enter = 1, btns = [["Заменить", begin_in.bind(i), "red", "new"], ["Отмена", soft_close, "stone"]]}
func begin_in(i: int) -> void:
	S.SAVE = S.slot(i)
	begin_run()
func wipe(i: int) -> void:
	modal = {title = "Стереть поход?", text = about_slot(i) + " Вернуть его будет нельзя.", enter = 1, btns = [["Стереть", erase_slot.bind(i), "red", "no"], ["Отмена", soft_close, "stone"]]}
func erase_slot(i: int) -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path(S.slot(i)))
	S.g = {}
	if full().size():
		to_saves(false)
	else:
		go("menu")

func resume() -> void:
	if S.load_game():
		open_map()
		for v in S.g.foes:
			if v.alive and v.k == int(S.g.get("caught", -1)):
				v.mode = "hunt"
				meet(v)
	else:
		say("Сохранение не открылось", true)
## проба Долины великанов: сильный отряд, бесконечное золото и своё сохранение, чтобы обычный поход не пропал
var home_save := ""  # куда писал обычный поход, пока открыта проба
func trial_save() -> String:
	return S.slot(0).get_basename() + "_dolina.json"
func to_trial() -> void:
	if home_save == "":
		home_save = S.SAVE
	S.SAVE = trial_save()
const TRIAL_MEN := ["hero_paladin_nepobezhdyonny", "op_sotnik", "ce_rytsar_ordena", "kr_khuskarl", "snayper", "piromant", "ce_tselitel", "kostolom"]
func trial_ask() -> void:
	modal = {title = "Долина великанов", text = "Проба: сильный отряд, бесконечные золото и опыт. Ваш обычный поход не изменится.", btns = [["К вратам, где стоит страж", trial.bind(false), "red", "battle"], ["Сразу в долину", trial.bind(true), "green", "map"], ["Отмена", soft_close, "stone"]]}
	if FileAccess.file_exists(trial_save()):
		modal.btns.push_front(["Продолжить пробу", func(): modal = {}; to_trial(); resume(), "blue", "continue"])
func trial(inside: bool) -> void:
	modal = {}
	to_trial()
	S.fresh("hero_paladin", true)
	S.g.squad.clear()
	for i in TRIAL_MEN.size():
		S.g.squad.append(S.man(TRIAL_MEN[i], i == 0))
	S.rows()
	var i: int = S.gates()
	if inside:
		S.clear_boss(i)
		S.travel()
		S.g.clear = true  # в пробе долину видно всю сразу
	else:
		var p: Vector2 = S.map.near_road(S.map.nodes[i].p + Vector2(0, 90)).p
		S.g.at = [p.x, p.y]
		S.reveal(S.map.nodes[i].p, 330)
		S.look_around()
	S.save()
	open_map()
func to_menu() -> void:
	S.save()
	if home_save != "":
		S.SAVE = home_save
		home_save = ""
	Snd.play("title_nordic_wist")
	go("menu")

func s_hero() -> void:
	scenery(0.6)
	snow_paint()
	var y = header("Креатив" if creative else "Новый поход", func(): go("menu")) + 10
	var k: String = HERO.keys()[hero_i]
	var h: Array = HERO[k]
	var u: Dictionary = D.units[h[1]]
	panel(Rect2(10, y, 300, 262))
	D.head(ui, W / 2, y + 10, h[0])
	ui.draw_set_transform(Vector2(W / 2, y + 170), 0, Vector2(1, 0.35))
	ui.draw_circle(Vector2.ZERO, 46, Color(0, 0, 0, 0.45))
	ui.draw_set_transform(Vector2.ZERO)
	D.idle(ui, h[1], Vector2(W / 2, y + 170), 1.7 * D.slim(h[1]))
	y = P(30, y + 184, 260, h[2], D.CREAM, 1) + 6
	stats_row(28, y, u)
	mark("stats", Rect2(20, y - 5, 280, 20))
	y += 16
	T(W / 2, y, "Растёт в уровнях и выбирает свой путь", D.GOLD, 1, 1)
	y = TOP + 42 + 10 + 270
	for i in 4:
		var r = Rect2(12 + i * 75, y, 71, 71)
		var on = i == hero_i
		var a: String = HERO.keys()[i]
		hit(r, func(): hero_i = i)
		D.slot(ui, HERO[a][1], r, Color.WHITE if on else Color(0.65, 0.62, 0.7), "slot_4" if on else "slot_0")
		T(r.position.x + 36, y + 74, HERO[a][0], D.GOLD if on else D.DIM, 1, 1)
	y += 94
	if creative:
		panel(Rect2(10, y, 300, 58), "panel_wood")
		D.ico(ui, "infinity", 34, y + 29)
		P(58, y + 12, 240, "Бесконечные золото и опыт. Любого бойца можно сразу поднять до любой ветки и взять в отряд кого угодно.")
		btn(Rect2(42, H - BOT - 104, 236, 38), "Долина великанов", trial_ask, "red", "battle", true, true)
	else:
		panel(Rect2(10, y, 300, 58), "panel_wood")
		D.ico(ui, "map", 34, y + 29)
		P(58, y + 12, 240, "С героем пойдут Крестьянин и Пастух. Остальные три героя станут злодеями. Цель: победить того, кто держит главный замок.")
		y += 64
		for i in 3:
			btn(Rect2(10 + i * 101, y, 98, 32), S.HARD[i].n, func(): level = i, "green" if i == level else "stone")
		P(20, y + 37, 280, S.HARD[level].t, D.CREAM, 1)
		var on: bool = S.opt.get("teach", true)
		btn(Rect2(60, H - BOT - 98, 200, 30), "Обучение: " + ("вкл" if on else "выкл"), func(): S.opt.teach = not on; Teach.before.clear(); S.save_opt(), "blue" if on else "stone", "about")
	main_fn = ask_run
	btn(Rect2(42, H - BOT - 60, 236, 44), "В поход", ask_run, "green", "new", true, true)
var level := 1  # сложность нового похода
func ask_run() -> void:
	for i in S.SLOTS:  # свободное место занимаем молча
		if not i in full():
			begin_in(i)
			return
	to_saves(true)
func begin_run() -> void:
	modal = {}
	S.fresh(HERO.values()[hero_i][1], creative, 0, 2, 1 if creative else level)
	if not creative and S.opt.get("teach", true):
		Teach.start()
		S.save()
	open_map()

## числа бойца. b — прибавки от вещей: такие числа зелёные или красные
func stats_row(x: float, y: float, u: Dictionary, col := D.CREAM, shade := true, b := {}) -> void:
	for q in [["heart", "hp"], ["atk", "atk"], ["def", "def"], ["ini", "ini"], ["agi", "agi"], ["move", "move"], ["range", "range"]]:
		var v: int = b.get(q[1], 0)
		D.ico(ui, q[0], x + 6, y + 5, 0.7)
		x += 15 + T(x + 14, y, str(u[q[1]] + v), D.GREEN if v > 0 else D.RED if v < 0 else col, 1, 0, shade) + 7

func s_settings() -> void:
	scenery(0.6)
	var y = header("Настройки", func(): go("menu")) + 20
	for q in [["Звуки", "sound", "sound"], ["Музыка", "music", "music"]]:
		panel(Rect2(20, y, 280, 48))
		D.ico(ui, q[2], 46, y + 24)
		T(70, y + 19, q[0])
		var v: bool = S.opt[q[1]]
		btn(Rect2(206, y + 8, 84, 32), "Вкл" if v else "Выкл", toggle.bind(q[1]), "green" if v else "stone", "yes" if v else "no")
		y += 56
	panel(Rect2(20, y, 280, 48))
	D.ico(ui, "speed", 46, y + 24)
	T(70, y + 19, "Скорость боя")
	btn(Rect2(206, y + 8, 84, 32), "×2" if S.opt.speed > 1.5 else "×1", func(): S.opt.speed = 1 if S.opt.speed > 1.5 else 2; S.save_opt(), "wood", "play")
func toggle(k: String) -> void:
	S.opt[k] = not S.opt[k]
	S.save_opt()
	if k == "sound":
		Snd.on = S.opt.sound
	else:
		Snd.set_music(S.opt.music)

func s_about() -> void:
	scenery(0.6)
	var y = header("Об игре", func(): go("menu")) + 16
	page.flat(ui, y + 4, minf(366, H - y - BOT - 28))
	y = P(42, y + 20, 236, "Знамёна Севера, версия %s.\n\nСоберите отряд, ходите по тропинкам и по открытой земле, берите замки и прокачивайте бойцов. Чтобы победить, одолейте главного врага: он держит главный замок. За Вратами великанов лежит долина, туда можно идти и до победы, и после.\n\nВ бою: нажмите на синюю клетку, чтобы пойти, на врага, чтобы ударить. Числа под врагом говорят, сколько снимет удар, череп — что вы его добьёте. Шестиугольник над бойцом применяет способность. Песочные часы пропускают ход. Подержите палец на бойце, чтобы узнать о нём. Поле двигают пальцем, приближают щипком или лупой.\n\nС компьютера: стрелки ходят по карте, правая кнопка мыши сразу ведёт к месту или рассказывает о бойце, колесо приближает, пробел нажимает главную кнопку, а в бою пропускает ход, A включает автобой, цифры применяют способности.\n\nОтряд: потяните бойца пальцем, чтобы поменять место, ряд или отправить в лагерь. Зелья и вещи лежат под бойцом, их тоже можно тянуть." % D.VERSION, D.BROWN, 0, false)

# ================================================================ карта
var follow := true
var stepped := 0.0
func open_map() -> void:
	place = -1
	sel = 0
	sip = {}
	world.build(S.map, pixel)
	world.loose = 0.0
	beyond = Vector2.INF
	world.cam = S.hero_pos()
	world.pick = -1
	world.route = []
	follow = true
	go("map")
	map_music()
	before = "map"
func map_music() -> void:
	Snd.play("map_night_rising_moon" if S.night() else "map_day_exploration")

## ближайшее известное место под точкой экрана
func node_at(p: Vector2) -> int:
	var w = world.to_world(p + Vector2(OX, 0))
	var b := -1
	var bd := 1.0
	for i in S.map.nodes.size():
		if not S.known(i):
			continue
		var bare: bool = S.map.nodes[i].kind == "cross"
		var d = (S.map.nodes[i].p - Vector2(0, 0 if bare else 14)).distance_to(w) / (maxf(34.0, 22.0 / world.zoom) if bare else maxf(60.0, 30.0 / world.zoom))
		if d < bd:
			bd = d
			b = i
	return b
func foe_under(p: Vector2) -> Dictionary:
	var w = world.to_world(p + Vector2(OX, 0))
	var b := {}
	var bd = maxf(38.0, 24.0 / world.zoom)  # фигурка маленькая, а под палец места хватает
	for v in S.enemies():
		if S.sees(S.foe_pos(v)):
			var d = (world.stand(S.foe_pos(v)) - Vector2(0, 20)).distance_to(w)
			if d < bd:
				bd = d
				b = v
	return b
## первое нажатие показывает место, второе ведёт туда. На пустую развилку и открытую землю герой идёт сразу
func map_tap(p: Vector2) -> void:
	var v = foe_under(p)
	if v:
		foe_card(v)
		return
	var b = node_at(p)
	if b < 0:
		var w = world.to_world(p + Vector2(OX, 0))
		if world.walking and w.distance_to(S.hero_pos() - Vector2(0, 16)) < maxf(30.0, 18.0 / world.zoom):
			unpick()
		else:
			walk_to(w)
		return
	Snd.tap()
	var bare: bool = S.map.nodes[b].kind == "cross" and not (hostile(b) and S.sees(S.map.nodes[b].p))
	if b == by_place() and not world.walking:
		enter(b)
	elif world.walking or b == world.pick or bare:
		start_walk(b)
	else:
		world.pick = b
		world.route = Array(S.plan(S.map.nodes[b].p, b))
		way_len = S.ground.cost(PackedVector2Array(world.route))
var way_len := 0.0  # сколько идти до выбранного места
## дружественное место, у которого стоит герой, или -1
func by_place() -> int:
	if not S.out():
		return S.g.node if S.map.nodes[S.g.node].kind != "cross" else -1
	for i in S.map.nodes.size():
		if S.map.nodes[i].kind != "cross" and not hostile(i) and S.map.nodes[i].p.distance_to(S.hero_pos()) < 62:
			return i
	return -1
## герой останавливается там, где стоит
func unpick() -> void:
	if world.walking:
		Snd.ui("footstep_road_1", 0.35)
	drop_way()
func drop_way() -> void:
	prey = {}
	world.pick = -1
	world.route = []
	S.halt()
## куда встанет герой, если нажать на эту землю. INF — туда не пройти или там туман
func spot(w: Vector2) -> Vector2:
	var q: Vector2 = S.ground.near(w, 45)
	if q == Vector2.INF:
		return q
	for k in 9:  # на край тумана идти можно, вглубь нет
		if S.lit(q + (Vector2.from_angle(k * TAU / 8) * 110 if k else Vector2.ZERO)):
			return q
	return Vector2.INF
## идти к любой открытой точке карты
func walk_to(w: Vector2) -> void:
	if S.gated() and not S.tunnel() and S.yonder(w):
		through(w)
		return
	var q = spot(w)
	if q == Vector2.INF:
		say("Туда не пройти" if S.lit(w) else "Там туман: сначала подойдите ближе", true)
		return
	Snd.tap()
	set_out(q, -1)
## к точке по ту сторону врат: сперва до порога, а за ним дальше
var beyond := Vector2.INF
func through(w := Vector2.INF) -> void:
	if not S.door_open():
		say("Врата закрыты: сначала одолейте стража", true)
		return
	var far: Vector2 = w - S.over() if w != Vector2.INF else Vector2.INF
	set_out(S.map.door[2], -1)
	if S.trail.size() and S.tunnel():
		S.trail.append(Vector2(S.map.door[2].x, S.map.H + 4) if S.vale() else S.map.door[2])
		beyond = Vector2.ZERO
	elif S.trail.size() and S.side().x:
		S.trail.append(S.map.door[2] + S.side() * 9)
		beyond = far
		if far == Vector2.INF:
			beyond = S.map.door[2] - S.over() + S.side() * (110 if S.vale() else 360)
	elif S.trail.size():
		S.trail.append(Vector2(S.map.door[2].x, S.map.H + 4 if S.vale() else -4))
		beyond = far
		if far == Vector2.INF:
			beyond = Vector2(S.map.W / 2.0, 66 if S.vale() else S.Vale.high(S.form()) - 420)
## карта целиком или снова герой
func overlook() -> void:
	if S.open_() and world.zoom > 0.34:
		follow = false
		world.zoom = world.far()
		world.cam = Vector2(S.map.W, S.map.H) / 2
		return
	follow = true
	world.zoom = 0.62
## врата в горе: герой ушёл в проход и вышел с другой стороны
func under() -> void:
	S.travel()
	beyond = Vector2.INF
	fade = 1.0
	world.build(S.map, pixel)
	world.cam = S.hero_pos()
	say("Долина великанов" if S.vale() else "Вы снова на Севере")
	map_music()
	set_out(S.map.nodes[S.gates()].p + Vector2(0, -230 if S.vale() else 64), -1)
## герой перешагнул край карты: другая половина мира становится этой, а он идёт дальше
func step_over(b: Vector2) -> void:
	var o := S.over()  # не из картинки: соседняя карта могла ещё не построиться
	var to := beyond
	S.travel(b - o)
	var cam_: Vector2 = world.cam - o
	world.build(S.map, pixel)
	world.cam = cam_
	world.loose = 1.5
	beyond = Vector2.INF
	say("Долина великанов" if S.vale() else "Вы снова на Севере")
	map_music()
	if to != Vector2.INF:
		var q := spot(to)
		set_out(q if q != Vector2.INF else S.map.nodes[S.gates()].p - (S.side() if S.side().x else Vector2(0, 1)) * (250 if S.vale() else 0), -1)
func set_out(q: Vector2, i: int) -> void:
	steered = false
	if S.alive().is_empty():
		say("Некому идти: все пали", true)
		return
	var l: PackedVector2Array = S.plan(q, i)
	if l.size() < 2:
		say("Туда не пройти", true)
		return
	drop_way()
	beyond = Vector2.INF
	S.trail = l.slice(1)
	S.dest = i
	world.pick = i
	follow = true
## правая кнопка мыши: сразу идти
func right_tap(p: Vector2) -> void:
	if scr == "battle" and bt:
		battle_hold(p)
	elif scr == "map" and modal.is_empty() and find(p) == null:
		var b = node_at(p)
		if b >= 0:
			start_walk(b)
		else:
			walk_to(world.to_world(p + Vector2(OX, 0)))

func name_edit() -> bool:
	return name_box.visible
func key(k: int, echo: bool, phys: int) -> bool:
	if k == KEY_F11 and not echo:
		var full = DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if full else DisplayServer.WINDOW_MODE_FULLSCREEN)
		return true
	if scr == "parting" or scr == "map" and modal.is_empty() and world.leaving():
		return true
	if modal.is_empty() and not echo:
		if scr == "map":
			match phys:
				KEY_C: follow = true; return true
				KEY_Q: go("squad"); return true
				KEY_J: go("goals"); return true
				KEY_R: camp_ask(); return true
				KEY_E: map_act(); return true
			if k == KEY_ESCAPE and (world.pick >= 0 or world.walking):
				unpick()
				return true
		elif scr == "battle" and bt:
			if battle_key(k, phys):
				return true
	if scr == "map" and modal.is_empty() and k in [KEY_EQUAL, KEY_KP_ADD, KEY_MINUS, KEY_KP_SUBTRACT]:
		wheel(1.15 if k in [KEY_EQUAL, KEY_KP_ADD] else 1 / 1.15, Vector2.ZERO)
		return true
	return super.key(k, echo, phys)
## главное действие на карте: идти к выбранному месту или войти туда, где стоим
func map_act() -> void:
	if world.pick >= 0 and not world.walking:
		start_walk(world.pick)
	elif by_place() >= 0:
		enter(by_place())

## ходьба стрелками: герой идёт, куда смотрит клавиша, держится тропинки и обходит преграды
var steered := false
func keys_dir() -> Vector2:
	if not pc or name_box.visible:
		return Vector2.ZERO
	var d = Vector2.ZERO
	for q in [[KEY_A, KEY_LEFT, Vector2.LEFT], [KEY_D, KEY_RIGHT, Vector2.RIGHT], [KEY_W, KEY_UP, Vector2.UP], [KEY_S, KEY_DOWN, Vector2.DOWN]]:
		if Input.is_physical_key_pressed(q[0]) or Input.is_physical_key_pressed(q[1]):
			d += q[2]
	return d.normalized()
func steer(d: Vector2, far: float) -> Vector2:
	var a: Vector2 = S.hero_pos()
	var best := 0.05
	var go_ := Vector2.ZERO
	for k in [0.0, 0.25, -0.25, 0.5, -0.5, 0.75, -0.75, 1.0, -1.0, 1.25, -1.25, 1.45, -1.45]:
		var q = d.rotated(k)
		if S.ground.open(a + q * 7) and S.ground.open(a + q * 14):
			var v = cos(k) * S.ground.pace(a + q * 14)
			if v > best:
				best = v
				go_ = q
	var b = a + go_ * S.ground.pace(a) * far
	return b if S.ground.open(b) else a

func foe_card(v: Dictionary) -> void:
	var th = S.threat(v.army, S.hurt(v))
	modal = {title = S.title(v), ph = 134.0, paint = func(y): foe_paint(v, y, th), text = "", btns = [["Закрыть", func(): modal = {}, "stone"]]}
	if S.foe_pos(v).distance_to(S.hero_pos()) < BESIDE:
		modal.btns.push_front(["Напасть", func(): modal = {}; meet(v), "red", "battle"])
	else:
		modal.btns.push_front(["Догнать" if v.mode == "flee" else "Идти навстречу", func(): modal = {}; follow_foe(v), "red", "move"])
	if S.rich():
		modal.btns.push_front(["В бой", func(): modal = {}; fight_foe(v), "red", "battle"])
const BESIDE := 105.0  # враг так близко, что идти к нему уже не надо
## отряд врага рядом с героем: на него можно напасть, даже если герой стоит в своём месте
func near_foe() -> Dictionary:
	var b := {}
	var d := BESIDE
	for v in S.enemies():
		var q: float = S.foe_pos(v).distance_to(S.hero_pos())
		if q < d and S.sees(S.foe_pos(v)):
			d = q
			b = v
	return b
## идти за отрядом, пока он виден
var prey := {}
func follow_foe(v: Dictionary) -> void:
	v.erase("escape_until")  # идём на него сами: перемирие после отступления кончилось
	set_out(S.foe_pos(v), -1)
	if S.trail.size():
		prey = v
func foe_paint(v: Dictionary, y: float, th: Array) -> void:
	army_row(v.army, 36, y + 4, 8, S.FOES[v.k].tint if v.has("k") else Color.WHITE, S.hurt(v))
	T(W / 2, y + 78, "Отряд: %d, %s, ход %s" % [v.army.size(), th[0], S.Chase.word(S.Chase.pace(v.army))], Color("a03a2c"), 1, 1, false)
	T(W / 2, y + 91, {hunt = "Гонится за вами!", flee = "Убегает от вас"}.get(v.mode, plans(v)), Color("a03a2c") if v.mode == "hunt" else D.BROWN, 1, 1, false)
	if v.has("k"):
		T(W / 2, y + 104, "Главный злодей. Победите его, и поход выигран" if v.get("boss") else "Злодей: захватывает деревни, замки и рудники", D.BROWN, 1, 1, false)
## что отряд сделает, если заметит героя
func plans(v: Dictionary) -> String:
	var m: String = S.chase.will(v)
	return "Осаждает замок" if v.get("siege") else "Сильнее вас: заметит и погонится" if m == "hunt" else "Боится вас: заметит и убежит" if m == "flee" else "Сам не нападёт и не убежит"
func army_row(l: Array, x: float, y: float, n: int, tint := Color.WHITE, h: Array = [], frame := "slot_red") -> void:
	for i in mini(l.size(), n):
		var r = Rect2(x + i % 4 * 63, y + i / 4 * 36, 34, 34)
		D.nine(ui, frame, r)
		D.pic(ui, l[i], r.grow(-3), tint if i == 0 else Color.WHITE)
		wound(r, h, i)

## раны врага после прошлого боя: полоска внизу ячейки
func wound(r: Rect2, h: Array, i: int) -> void:
	if i < h.size() and h[i] < 0.99:
		var q := Rect2(r.position.x + 4, r.end.y - 7, r.size.x - 8, 4)
		ui.draw_rect(q, D.INK)
		ui.draw_rect(Rect2(q.position + Vector2(1, 1), Vector2(maxf(1, roundf((q.size.x - 2) * h[i])), 2)), Color("e0604e"))
func walk_map(d: float) -> void:
	if S.g.is_empty() or modal or Teach.cur:
		world.walking = false
		return
	var g = S.g
	if follow:
		world.cam = world.cam.lerp(S.hero_pos(), minf(1, d * 5))
	d = minf(d, 0.1)
	chase_prey()
	var speed: float = 210.0 * S.Chase.HERO * S.pace()  # какой отряд, так и идём
	var a: Vector2 = S.hero_pos()
	var b = a
	var by = keys_dir() if S.alive().size() else Vector2.ZERO
	if by:
		drop_way()
		steered = true
		follow = true
		b = steer(by, d * speed)
	elif steered:  # клавишу отпустили: стоим
		steered = false
		S.halt()
	else:
		var left := speed * S.ground.pace(a) * d
		while left > 0 and S.trail.size():
			var L = b.distance_to(S.trail[0])
			b = b.move_toward(S.trail[0], left)
			left -= L
			if left >= 0:
				S.trail.remove_at(0)
	if b == a and S.trail.is_empty() and S.dest < 0:
		if world.walking:
			S.save()
		world.walking = false
		return
	world.walking = true
	if beyond != Vector2.INF and S.tunnel() and S.door_open() and (b.y > S.map.H if S.vale() else b.distance_to(S.map.door[2]) < 6):
		under()
		return
	if S.gated() and S.door_open() and not S.tunnel() and S.yonder(b):
		step_over(b)
		return
	S.tread(b)
	if absf(b.x - a.x) > 0.05:
		world.face = 1 if b.x > a.x else -1
	stepped += a.distance_to(b)
	if stepped > 34:
		stepped = 0
		var seen: int = g.seen.size()
		S.look_around()
		if g.seen.size() > seen and S.trail.size() and beyond == Vector2.INF and not S.flee and g.seen.slice(seen).any(hostile):  # увидели врага: обойти, если есть где
			var l: PackedVector2Array = S.plan(S.trail[-1], S.dest)
			if l.size() > 1:
				S.trail = l.slice(1)
		Snd.ui("footstep_road_%d" % (randi() % 3 + 1), 0.35)
	var n = S.night()
	S.pass_time(0.14 * d)
	if n != S.night():
		map_music()
	for v in S.enemies():
		if not S.escaped(v) and S.foe_pos(v).distance_to(b) < 60:
			meet(v)
			return
	var c = S.caught(a, b)
	if c:
		stopped(c[0], c[1])
		return
	for i in S.map.nodes.size():  # проходим место: видно, куда ведут тропинки
		if i != g.node and not hostile(i) and S.map.nodes[i].p.distance_to(b) < 30:
			g.node = i
			S.scout(i)
	if S.trail.is_empty() and not steered:
		arrive()

## цель ходит: дорогу к ней поправляем на ходу
func chase_prey() -> void:
	if prey.is_empty():
		return
	var p: Vector2 = S.foe_pos(prey)
	if not S.enemies().any(func(e): return is_same(e, prey)) or not S.sees(p):
		prey = {}
		drop_way()
		say("Потеряли из виду")
	elif S.trail.is_empty() or S.trail[-1].distance_to(p) > 45:
		var l: PackedVector2Array = S.plan(p, -1)
		if l.size() > 1:
			S.trail = l.slice(1)

## дошли, куда собирались
func arrive() -> void:
	var i: int = S.dest
	drop_way()
	if i >= 0 and not hostile(i):
		S.stand(i)
		S.scout(i)
		world.refresh()
		if S.map.nodes[i].kind != "cross":
			enter(i)
	S.save()
## охрана места i: close — вышли к самым воротам, иначе заметили издали
func stopped(i: int, close: bool) -> void:
	drop_way()
	S.look_around()
	var boss = S.g.foes.filter(func(v): return v.alive and S.foe_home(v) == i)
	if boss.size():  # место держит злодей: бой один, с ним
		meet(boss[0])
	elif S.map.nodes[i].kind == "cross":
		meet_band(i, close)
	elif close:
		Snd.ui("village_gate", 0.7)
		place = i
		go("place")
	else:
		meet_guard(i)
	S.save()
func hostile(i: int) -> bool:
	return S.hostile(i)
func enter(i: int) -> void:
	place = i
	if not hostile(i):
		S.stand(i)
	Snd.ui("site_enter", 0.6)
	go("place")

func meet(v: Dictionary) -> void:
	drop_way()
	if v.get("siege") and S.besieger(v.node).size():
		meet_siege(v)
		return
	Snd.ui("village_gate", 0.7)
	var th = S.threat(v.army, S.hurt(v))
	modal = {title = S.title(v), close = false, ph = 118.0 if v.has("k") else 106.0, paint = func(y): foe_paint(v, y, th), text = "Вас догнали!" if v.mode == "hunt" else "Вы догнали беглецов!" if v.mode == "flee" else "Вражеский отряд рядом!" if S.foe_home(v) < 0 or S.map.nodes[v.node].kind == "cross" else "Враг пришёл отнять ваше место!" if S.g.places[v.node].owner == 1 else "Враг держит это место. Победите его, и второго боя не будет.", btns = [["В бой", func(): modal = {}; fight_foe(v), "red", "battle"], ["Отступить", func(): modal = {}; retreat(v), "stone", "back"]], foe = v}
	if trapped(v):  # злодей сильнее и сам догнал: бой начнётся в любом случае
		modal.btns.pop_back()
		modal.text = "Враг догнал вас! Уйти уже не выйдет."
		S.g.caught = v.k  # выход из игры от боя не спасёт
		S.save()
## под стенами замка застали злодея: бой на троих
func meet_siege(v: Dictionary) -> void:
	Snd.ui("village_gate", 0.7)
	var p: Dictionary = S.g.places[v.node]
	modal = {title = "Осада замка", close = false, ph = 62.0 + 36 * (ceili(minf(8, v.army.size()) / 4.0) + ceili(minf(8, p.guard.size()) / 4.0)), paint = func(y): siege_paint(v, p, y), text = "%s ломает стены, охрана ещё держится. Враги вам и те и другие, и между собой они тоже дерутся." % S.title(v), btns = [["В бой", func(): modal = {}; fight_siege(v), "red", "battle"], ["Отступить", func(): modal = {}; retreat(v), "stone", "back"]], foe = v}
func siege_paint(v: Dictionary, p: Dictionary, y: float) -> void:
	var a = S.threat(v.army, S.hurt(v))
	var b = S.threat(p.guard, S.hurt(p))
	T(W / 2, y + 2, "%s: %d, %s" % [S.title(v), v.army.size(), a[0]], Color("a03a2c"), 1, 1, false)
	army_row(v.army, 36, y + 12, 8, S.FOES[v.k].tint, S.hurt(v))
	y += 26 + 36 * ceili(minf(8, v.army.size()) / 4.0)
	T(W / 2, y, "Охрана замка: %d, %s" % [p.guard.size(), b[0]], Color("6a3fb8"), 1, 1, false)
	army_row(p.guard, 36, y + 10, 8, Color.WHITE, S.hurt(p), "slot_3")
func fight_siege(v: Dictionary) -> void:
	if S.alive().is_empty():
		say("Некому драться", true)
		return
	var i: int = v.node
	var p: Dictionary = S.g.places[i]
	var o = opts_for(i)
	o.field = "ssiege" if S.map.snowy(S.map.nodes[i].p) else "siege"
	o.tiny = false
	o.title = "Осада: " + S.map.nodes[i].name
	o.hurt = S.hurt(p)
	o.wing = v.army
	o.wing_hurt = S.hurt(v)
	o.wing_tint = S.FOES[v.k].tint
	o.music = "boss_strength_of_the_titans"
	S.rows()
	battle(S.alive(), p.guard, o, func(w, b): siege_end(w, b, v, i))
## креатив: проверочный бой на троих в любом месте карты. Отряд идёт здоровыми копиями, на карте после боя всё как было
func trio_ask() -> void:
	drop_way()
	modal = {title = "Тройной бой", text = "Вы, второй отряд и третий, все против всех. Это проверка: на карте после боя ничего не изменится.", btns = [["Осада замка", trio.bind("siege"), "red", "battle"], ["Два отряда в поле", trio.bind("field"), "red", "battle"], ["Враг и стая волков", trio.bind("wolves"), "red", "battle"], ["Закрыть", func(): modal = {}, "stone"]]}
func trio(how: String) -> void:
	modal = {}
	if S.alive().is_empty():
		say("Некому драться", true)
		return
	var mine: Array = S.alive().map(func(f):
		var q: Dictionary = f.duplicate(true)
		q.hp = q.max
		return q)
	var o := opts_for(S.g.node, true)
	if how == "siege":
		o.field = "ssiege" if S.map.snowy(S.hero_pos()) else "siege"
	elif how == "wolves":
		o.field = "vsnow" if S.map.vale and S.map.snowy(S.hero_pos()) else "vwood" if S.map.vale else "snow" if S.map.snowy(S.hero_pos()) else "forest"
	o.seed = randi() % 1000000 + 1
	o.tiny = false
	o.erase("house")
	o.title = {siege = "Осада замка", field = "Два отряда в поле", wolves = "Враг и стая волков"}[how]
	var p: float = S.power(mine)
	var k: int = randi() % S.FOES.size()
	var a: Array = S.fit_army(S.FOES[k].army.duplicate(), p * (0.9 if how == "wolves" else 0.6))
	var b: Array = S.fit_army((["op_sotnik", "op_gvardeets", "op_latnik", "snayper", "op_kopeyshchik", "op_shchitnik"] if how == "siege" else S.FOES[(k + 1 + randi() % (S.FOES.size() - 1)) % S.FOES.size()].army).duplicate(), p * 0.6)
	if how == "wolves":
		o.tint = S.FOES[k].tint
		o.wolves = 4
		b = a
	else:
		o.wing = a
		o.wing_tint = S.FOES[k].tint
	battle(mine, b, o, func(w, z): trio_end(w, z, how))
func trio_end(win: bool, b: Battle, how: String) -> void:
	var alive := b.men.filter(func(e): return not e.dead and not e.by)
	var t := func(f: Callable) -> int: return alive.filter(f).size()
	modal = {title = "Победа!" if win else "Отступили" if b.fled else "Поражение", close = false, text = "Кругов: %d\nВаших на поле: %d, ушли: %d\nВторой отряд: %d\nТретий отряд: %d\n\nНа карте всё осталось как было." % [b.round_, t.call(func(e): return e.ally), b.left_list.size(), t.call(func(e): return not e.ally and not e.third), t.call(func(e): return not e.ally and e.third)], btns = [["Ещё раз", trio.bind(how), "red", "battle"], ["На карту", back_to_map, "wood", "map"]]}

## тройной бой кончился. Победить надо обоих; если герой ушёл или пал, замок у того, кто остался сильнее
func siege_end(win: bool, b: Battle, v: Dictionary, i: int) -> void:
	var p: Dictionary = S.g.places[i]
	var L = after(win, b, v.army + p.guard, true, true)
	if win:
		L.append("%s %s" % [S.title(v), S.past(v, "повержен", "повержена")])
		S.foe_falls(v)
		clear_place(i, L)
		S.hush(S.map.nodes[i].p, 120, 3)
		if v.get("boss") and not S.g.won:
			S.g.won = true
			L.append("Север свободен! Поход выигран. Можно гулять дальше")
		result(win, b, L, [["Войти", func(): back_to_map(); enter(i), "green", "yes"]])
		return
	S.maim(v, everyone(b))
	S.maim(p, everyone(b), true)
	if S.power(v.army, S.hurt(v)) >= S.power(p.guard, S.hurt(p)):
		S.take(v)
		L.append("%s %s замок" % [S.title(v), S.past(v, "взял", "взяла")])
	else:
		S.driven(v)
		L.append("Охрана замка отбилась")
	L.append("Раненые враги останутся ранеными")
	lose(b, L)
	S.chase.calm(v, 3.0)
	result(win, b, L, [["На карту", func(): back_to_map(); retreat(v) if ran(b) else null, "wood", "map"]])
## от злодея, который сам догнал героя, не отступают ни на карте, ни в бою
func trapped(v: Dictionary) -> bool:
	return v.has("k") and v.mode == "hunt"
## шайка на развилке
func meet_band(i: int, close := true) -> void:
	guard_ask(i, "Шайка", "Развилку заняли и дальше не пускают." if close else "Вас заметили с развилки и бегут наперерез.")
## охрана заметила отряд, который хотел пройти мимо
func meet_guard(i: int) -> void:
	guard_ask(i, S.map.nodes[i].name, "Вас заметили! Охрана выходит навстречу.")
func guard_ask(i: int, title: String, text: String) -> void:
	var a: Array = S.g.places[i].guard
	var h: Array = S.hurt(S.g.places[i])
	var th = S.threat(a, h)
	if not i in S.g.chart:  # потайное место выдала его же охрана
		S.g.chart.append(i)
	drop_way()
	Snd.ui("village_gate", 0.7)
	modal = {title = title, close = false, ph = 100.0, paint = func(y): band_paint(a, y, th, h), text = text, btns = [["В бой", func(): modal = {}; fight_place(i, true), "red", "battle"], ["Отступить", func(): modal = {}; back_off(i), "stone", "back"]], at = i}
func band_paint(a: Array, y: float, th: Array, h: Array = []) -> void:
	army_row(a, 36, y + 4, 8, Color.WHITE, h)
	T(W / 2, y + 80, "Врагов: %d, %s" % [a.size(), th[0]], Color("a03a2c"), 1, 1, false)
func retreat(v: Dictionary) -> void:
	var at: int = S.foe_home(v)
	run_away(S.foe_pos(v), maxf(130, S.watch(at).y + 14 if at >= 0 else 0.0))
	v.escape_until = float(S.g.day) + S.g.tod + 0.14
	S.chase.calm(v, 1.5)  # от кого ушли, тот не сразу погонится снова
	if v.has("home"):
		return
	v.wait = maxf(v.wait, 0.2)
	if v.at.is_empty() and v.next >= 0 and v.pos > 60:
		v.pos -= 60
## отступить от места, которое держит враг
func back_off(i: int) -> void:
	run_away(S.map.nodes[i].p, S.watch(i).y + 14)
	map_music()
func run_away(p: Vector2, r: float) -> void:
	if scr != "map":
		go("map")
	place = -1
	drop_way()
	S.g.calm = maxf(S.g.calm, S.time() + 0.4)  # отступившему дают уйти
	S.trail = S.flight(p, r)
	S.flee = S.trail.size() > 0

## тёмная табличка под цифры: на досках золото не видно
func plate(r: Rect2) -> void:
	ui.draw_rect(r, Color("0d0a16"))
	ui.draw_rect(r.grow(-1), Color("2b2140"))
	ui.draw_rect(Rect2(r.position + Vector2(1, 1), Vector2(r.size.x - 2, 2)), Color("1a1329"))
func label(x: float, y: float, s: String, col: Color, pad := 4.0) -> void:
	var w = D.width(s)
	ui.draw_rect(Rect2(roundf(x - w / 2) - pad, y - 3, w + pad * 2, 14), Color(0.05, 0.04, 0.10, 0.74))
	T(x, y, s, col, 1, 1)

func s_map() -> void:
	if S.g.is_empty():
		go("menu")
		return
	risen = {}
	if modal.is_empty() and world.leaving():
		return
	var g = S.g
	var free: bool = pc and modal.is_empty() and find(mouse) == null and mouse.x > -OX
	world.hover = node_at(mouse) if free else -1
	world.dot = spot(world.to_world(mouse + Vector2(OX, 0))) if free and world.hover < 0 else Vector2.INF
	for i in S.map.nodes.size():
		var n: Dictionary = S.map.nodes[i]
		if n.kind == "cross" or not S.known(i) or world.zoom <= 0.42 and i != world.hover:
			continue
		var p = world.to_screen(n.p + Vector2(0, 74 if n.has("art") and S.lord(i) != "" and S.scouted(i) else 36)) - Vector2(OX, 0)
		if p.x < -60 - OX or p.x > W + 60 + OX or p.y < 30 or p.y > H - 40:
			continue
		var o: int = g.places[i].owner if S.scouted(i) else 0
		var w = D.width(n.name)
		var held: bool = S.scouted(i) and hostile(i)
		label(p.x, p.y, n.name, D.BLUE if o == 1 else D.RED if held or o > 1 else D.CREAM)
		if o:
			D.ico(ui, "flagme" if o == 1 else "flagfoe", p.x - w / 2 - 12, p.y + 4, 0.8)
		if held and o < 2:
			D.ico(ui, "battle", p.x + w / 2 + 14, p.y + 5, 0.7)
	# верхняя балка
	D.nine(ui, "beam", Rect2(-OX - 4, -4, W + 2 * OX + 8, TOP + 42))
	block(Rect2(-OX, 0, W + 2 * OX, TOP + 38))
	plate(Rect2(5, TOP + 6, 116, 26))
	D.ico(ui, "gold", 19, TOP + 19, 1.0)
	if S.rich():
		D.ico(ui, "infinity", 46, TOP + 19, 0.9)
	else:
		var gx = 33 + T(33, TOP + 14, str(g.gold), Color.WHITE)
		var df = S.income() - S.wages()
		T(116, TOP + 14, "%+d в день" % df if gx < 58 else "%+d" % df, D.GREEN if df >= 0 else D.RED, 1, 2)
	plate(Rect2(126, TOP + 6, 100, 26))
	var t: float = g.tod
	D.ico(ui, "moon" if S.night() else "sun", 140, TOP + 19, 0.9)
	T(155, TOP + 9, ("Ночь %d" if S.night() else "День %d") % g.day, Color.WHITE)
	bar(Rect2(155, TOP + 20, 66, 9), t, "xp" if not S.night() else "mp")
	ibtn(W - 82, TOP + 3, 36, "eye", func(): follow = true; world.zoom = 0.62, "wood")
	ibtn(W - 42, TOP + 3, 36, "settings", map_menu, "stone")
	if S.rich() and not world.walking:
		btn(Rect2(W - 122, TOP + 48, 116, 30), "Тройной бой", trio_ask, "red", "battle", true, true)
	if S.open_() and not world.walking:  # тумана нет: можно взглянуть на карту целиком
		btn(Rect2(W - 122, TOP + (82 if S.rich() else 48), 116, 30), "К герою" if world.zoom < 0.34 else "Вся карта", overlook, "blue", "eye", true, true)
	# вкладки-вымпелы
	var y = H - BOT - 58
	D.nine(ui, "beam", Rect2(-OX - 4, y + 4, W + 2 * OX + 8, 60 + BOT))
	block(Rect2(-OX, y, W + 2 * OX, 60 + BOT))
	var ready = g.squad.any(can_rise)
	var tabs = [["Отряд", "squad", func(): go("squad"), "red"], ["Цели", "quest", func(): go("goals"), "blue"], ["Привал", "camp", camp_ask, "green"]]
	for i in 3:
		tab_(Rect2(4 + i * 105, y, 102, 56), tabs[i], i == 0 and ready)
	if ready:  # стрелка на вкладке ведёт сразу в прокачку
		hit(Rect2(74, y - 2, 34, 40), func(): to_up(g.squad.filter(can_rise)[0]))
	if world.pick >= 0 and not world.walking:
		main_fn = map_act
		place_card(world.pick, y - 100)
	elif world.walking and not steered:
		btn(Rect2(100, y - 44, 120, 36), "Стоять", unpick, "stone", "no", true, true)
	elif not world.walking and by_place() >= 0:
		main_fn = map_act
		if g.day <= 2 and by_place() == S.map.start and not S.vale():
			label(W / 2, y - 78, "Наймите бойцов в деревне.", D.CREAM, 6)
			label(W / 2, y - 63, "Почти все места вокруг держит враг.", D.GOLD, 6)
		var foe_ := near_foe()
		if foe_.size():
			btn(Rect2(8, y - 46, 150, 40), "Напасть", func(): meet(foe_), "red", "battle", true, true)
			btn(Rect2(162, y - 46, 150, 40), "Войти", map_act, "green", "yes", true, true)
		else:
			btn(Rect2(60, y - 46, 200, 40), "Войти", map_act, "green", "yes", true, true)
	elif not world.walking and near_foe().size():
		btn(Rect2(60, y - 46, 200, 40), "Напасть", func(): meet(near_foe()), "red", "battle", true, true)
	elif not pc and g.day <= 3 and not world.walking:
		label(W / 2, y - 33, "Коснитесь места или открытой земли.", D.CREAM, 6)
		label(W / 2, y - 18, "Два пальца: приблизить карту.", D.CREAM, 6)
	elif pc and g.day <= 2 and not world.walking:
		label(W / 2, y - 34, "Щёлкните по месту или по открытой земле", D.CREAM, 8)
		label(W / 2, y - 18, "Стрелки: ходьба. Колесо: ближе, дальше", D.CREAM, 8)
	var ly = TOP + 46
	for q in S.log_:
		var a = 1.0 - (Time.get_ticks_msec() - q[1] - 3500) / 900.0
		if a > 0:
			ui.draw_rect(Rect2(5, ly - 3, D.width(q[0]) + 8, 14), Color(0.05, 0.04, 0.10, 0.7 * minf(1, a)))
			T(9, ly, q[0], Color(D.CREAM, minf(1, a)))
			ly += 15

func tab_(r: Rect2, q: Array, mark := false, on := true) -> void:
	var p = hit(r, q[2])
	D.nine(ui, "tab_" + q[3] + ("" if on else "_off"), r)
	D.ico(ui, q[1], r.position.x + r.size.x / 2, r.position.y + 21 + int(p), 0.95)
	B(r.position.x + r.size.x / 2, r.position.y + 34 + int(p), q[0], D.CREAM, 1)
	mark(q[0], r)
	if mark:
		D.ico(ui, "up", r.end.x - 13, r.position.y + 15 + sin(now * 5) * 2, 0.8)

func place_card(i: int, y: float) -> void:
	var n: Dictionary = S.map.nodes[i]
	var pl: Dictionary = S.g.places[i]
	var r = Rect2(4, y, W - 8, 98)
	page.card(ui, r)
	block(r)
	var here: bool = i == by_place() or i == S.g.node and not S.out()
	T(26, y + 14, "Шайка на развилке" if n.kind == "cross" and S.sees(n.p) and hostile(i) else n.name if n.name else "Развилка", D.BROWN, 1, 0, false)
	T(26, y + 26, S.map.label(i) + ({0: "", 1: ", ваше"}.get(int(pl.owner), ", держит враг") if S.scouted(i) else ""), Color("8a5a3c"), 1, 0, false)
	P(26, y + 39, 172, plans({home = i, army = pl.guard, mode = "", at = []}) + "." if n.kind == "cross" and hostile(i) and S.sees(n.p) else S.map.about(i, pl.done), D.BROWN, 0, false, 4)
	var L: float = way_len / S.Chase.HERO / S.pace() if world.route.size() else 0.0
	if not S.scouted(i):
		T(206, y + 14, "Не разведано", Color("8a5a3c"), 1, 0, false)
		if L:
			T(206, y + 26, "Дней пути: %.1f" % (L / 1500.0), Color("8a5a3c"), 1, 0, false)
	elif hostile(i) and S.sees(n.p):
		var th = S.threat(pl.guard, S.hurt(pl))
		T(206, y + 14, "Охрана: %d" % pl.guard.size(), Color("a03a2c"), 1, 0, false)
		T(206, y + 26, th[0], Color("a03a2c"), 1, 0, false)
	elif L:
		T(206, y + 14, "Дней пути: %.1f" % (L / 1500.0), Color("8a5a3c"), 1, 0, false)
	if here:
		btn(Rect2(202, y + 54, 98, 34), "Войти", func(): enter(i) if n.kind != "cross" else say("Это просто развилка"), "green", "yes")
	else:
		btn(Rect2(202, y + 54, 98, 34), "Идти", func(): start_walk(i), "green", "move")
		if S.rich() and (pl.owner == 1 or i == S.map.start) and not hostile(i):  # только между своими местами
			btn(Rect2(202, y + 34, 98, 20), "Перенестись", func(): teleport(i), "blue")
func start_walk(i: int) -> void:
	if not S.known(i):
		say("Сначала разведайте дорогу", true)
	elif S.out() or i != S.g.node:
		set_out(S.map.nodes[i].p, i)
func teleport(i: int) -> void:
	S.stand(i)
	S.scout(i)
	world.pick = -1
	world.route = []
	follow = true
	if S.map.nodes[i].kind != "cross":
		enter(i)

func camp_ask() -> void:
	if world.walking and not steered:
		say("Сначала остановитесь", true)
		return
	modal = {title = "Привал", text = "Сон до утра в палатке: живые бойцы вернут по 25% ОЗ. Пока вы спите, вражеские отряды ходят по карте.", btns = [["Спать", func(): modal = {}; sleep_(0.25), "blue", "camp"], ["Не сейчас", func(): modal = {}, "stone"]]}
func sleep_(k: float) -> void:
	S.heal_all(k)
	S.look_around()
	var left: float = 1.0 - S.g.tod + 0.05
	while left > 0:
		S.pass_time(minf(0.05, left))
		left -= 0.05
	fade = 1.0
	map_music()
	world.refresh()
	for v in S.enemies():
		if not S.escaped(v) and S.foe_pos(v).distance_to(S.hero_pos()) < 60:
			meet(v)
			return
func map_menu() -> void:
	modal = {title = "Поход", text = "День %d, карта № %d" % [S.g.day, S.g.seed], btns = [["Сохранить и выйти", func(): modal = {}; to_menu(), "red", "back"], ["Звук: " + ("вкл" if S.opt.sound else "выкл"), func(): toggle("sound"); map_menu(), "wood", "sound"], ["Музыка: " + ("вкл" if S.opt.music else "выкл"), func(): toggle("music"); map_menu(), "wood", "music"], ["Дальше", func(): modal = {}, "green", "play"]]}
	if S.rich():
		modal.btns.push_front(["Вернуть туман" if S.open_() else "Убрать туман", func(): S.g.clear = not S.open_(); modal = {}, "blue", "eye"])
	elif not S.vale():
		var on: bool = S.g.has("teach")
		modal.btns.insert(modal.btns.size() - 1, ["Обучение: " + ("вкл" if on else "выкл"), func(): modal = {}; Teach.stop(self) if on else teach_on(), "blue", "about"])
	modal.enter = modal.btns.size() - 1
func teach_on() -> void:
	S.g.teach = {s6 = 1, s7 = 1} if S.g.bag.is_empty() else {}
	S.save()

# ================================================================ место
## вид места: небо, деревья, земля и сам дом. h — высота картинки
func view(n: Dictionary, pl: Dictionary, y: float, h: float) -> void:
	var sn = S.map.snowy(n.p)
	var g = h - 70  # где кончается небо
	panel(Rect2(8, y, 304, h))
	var dusk: Color = Color(0.66, 0.70, 0.84) if S.map.vale else Color.WHITE  # в долине темнее, и лиственных деревьев там нет
	var fl: String = "snow" if sn else "rock" if S.map.vale else {dragon = "ice" if S.map.ice() else "lava", hydra = "bog", mine = "rock", lair = "rock", graves = "ruin", hut = "forest", dungeon = "ruin"}.get(n.kind, "grass")
	var au: bool = S.map.autumn(n.p) > 0.4
	var m = ceili(g / 5.0) - 1
	for i in m:
		ui.draw_rect(Rect2(13, y + 5 + i * 5, 294, 5), (Color("2b3350").lerp(Color("8d8796"), i / maxf(1, m - 1)) if S.map.vale else Color("4d7fb0").lerp(Color("dce8dc"), i / maxf(1, m - 1))))
	for i in 3:  # облака
		var cx = 13 + fposmod(now * 3 + i * 118, 330.0) - 36
		for q in [[0, 0, 34], [6, -4, 20], [-5, 4, 44]]:
			var l = clampf(cx + q[0], 13, 307)
			ui.draw_rect(Rect2(l, y + 15 + i % 2 * 11 + q[1], clampf(cx + q[0] + q[2], 13, 307) - l, 4), Color(1, 1, 1, 0.18 if S.map.vale else 0.55))
	var tr: Array = ["sfir%d", "sfir%d", "sfir%d" if S.map.vale else "soak%d"] if sn else ["maple%d", "fir%d", "maple%d"] if au else ["fir%d", "fir%d", "fir%d" if S.map.vale else "oak%d"]
	var small = 0.72 if h > 130 else 0.55
	for i in 15:
		D.field_at(ui, "%s" % (tr[0] if i % 3 else tr[1]) % (i * 5 % 3), 24 + i * 19.5, y + g + 2 + (i * 7) % 5, small, Color(0.46, 0.60, 0.74) * dusk, 14, 306)
	ui.draw_texture_rect_region(Field.floor_(fl), Rect2(13, y + g, 294, 65), Rect2(40, 60, 294, 65), dusk)
	ui.draw_rect(Rect2(13, y + g, 294, 4), Color(0, 0.05, 0.1, 0.35))
	ui.draw_rect(Rect2(13, y + g + 4, 294, 5), Color(0, 0.05, 0.1, 0.18))
	for q in [[34, 24, 1], [286, 22, 1], [70, 15, 2], [252, 14, 2], [24, 54, 2], [296, 56, 2]]:
		D.field_at(ui, tr[q[2]] % (int(q[0]) % 3), q[0], y + g + q[1], 0.85 if h > 130 else 0.7, dusk, 14, 306)
	var pic: String = S.map.look(place, 1 if pl.done and n.kind in ["dragon", "hydra"] else pl.owner)
	if n.kind == "throne" and pl.done:
		pic = "v_throne_"
	if n.kind == "gates" and (pl.done or S.vale()):
		pic = "v_gates_"
	var a: Array = D.land[pic]
	var k = minf(1.5 if a[3] < 70 else 1.15, (h - 28) / a[5])
	D.land_at(ui, pic, W / 2, y + g + 48, k)

func s_place() -> void:
	var n: Dictionary = S.map.nodes[place]
	var pl: Dictionary = S.g.places[place]
	var foe: bool = hostile(place)
	wall_()
	var y = begin("place", Rect2(0, TOP + 42, W, H - TOP - BOT - 42 - 60)) + 6
	var vh := 150.0 if foe or not S.hires(n.kind).size() else 118.0
	view(n, pl, y, vh)
	y += vh + 5
	var lost: bool = foe and pl.owner > 1 and pl.get("lost", false)
	y = P(16, y, 288, "%s: теперь это место за врагом. Выбейте его людей, и оно снова ваше." % S.FOES[pl.owner - 2].name if lost else S.map.about(place, pl.done), D.RED if lost else D.CREAM, 1) + 5
	if foe:
		var th = S.threat(pl.guard, S.hurt(pl))
		var h_: Array = S.hurt(pl)
		panel(Rect2(8, y, 304, 96))
		B(W / 2, y + 8, "Охрана: " + th[0], th[1], 1)
		var m = mini(pl.guard.size(), 7)
		for i in m:
			D.slot(ui, pl.guard[i], Rect2(W / 2 - m * 20 + i * 40, y + 25, 38, 38), Color.WHITE, "slot_red")
			wound(Rect2(W / 2 - m * 20 + i * 40, y + 25, 38, 38), h_, i)
		T(W / 2, y + 71, "Ваш отряд: %d бойцов" % S.alive().size(), D.CREAM, 1, 1)
		y += 102
		main_fn = func(): fight_place(place)
		btn(Rect2(42, y, 236, 42), "В бой", main_fn, "red", "battle", true, true)
		y += 48
		btn(Rect2(72, y, 176, 34), "Отступить", func(): back_off(place), "stone", "back")
		y += 40
	else:
		if pl.owner == 1:
			T(W / 2, y, "Это место ваше: +%d золота в день" % S.INCOME[n.kind] if S.INCOME.has(n.kind) else "Это место ваше", D.GOLD, 1, 1)
			y += 15
		y = services(n, pl, y)
		y = shop(n, y)
		if S.hires(n.kind).size():
			var st = S.stock(place)
			D.head(ui, W / 2, y - 2, "Наём")
			y += 21
			if st.is_empty():
				T(W / 2, y + 4, "Все разобраны. Новые придут через пару дней", D.CREAM, 1, 1)
				y += 20
			else:
				var rows_ = ceili(st.size() / 2.0)
				var h = clampf(floorf((H - BOT - 62 - y - 2) / rows_) - 4, 78, 104)
				for i in st.size():
					hire_card(i, st[i], Rect2(8 + i % 2 * 154, y + i / 2 * (h + 4), 150, h))
				y += rows_ * (h + 4)
	end("place", y - 4)
	cover(Rect2(-OX, H - BOT - 60, W + 2 * OX, 60 + BOT))
	header(n.name, leave_place)
	btn(Rect2(42, H - BOT - 50, 236, 42), "Отряд" if foe else "На карту", func(): go("squad") if hostile(place) else leave_place(), "wood", "squad" if foe else "map", true, true)
	if not S.rich():
		var gw = boldw(str(S.g.gold)) + 34
		var gx = W - gw - 14
		D.nine(ui, "tag", Rect2(gx, TOP + 54, gw, 22))
		D.ico(ui, "gold", gx + 13, TOP + 65, 0.9)
		B(gx + gw - 8, TOP + 58, str(S.g.gold), Color.WHITE, 2)

func leave_place() -> void:
	if hostile(place):
		back_off(place)
	else:
		go("map")
		map_music()
func capture(i: int) -> void:
	S.g.places[i].owner = 1
	S.g.places[i].guard = []
	S.own_look(i)
	Snd.ui("castle_captured", 0.9)
	say("Теперь это место ваше")
	world.refresh()
	S.save()

## дела этого места: ночлег, лечение, источник. По две кнопки в ряд
func services(n: Dictionary, pl: Dictionary, y: float) -> float:
	var l: Array = []
	var c = S.heal_cost()
	var hurt = S.g.squad.any(func(f): return f.hp > 0 and f.hp < f.max)
	if S.map.INCOME_OF(n.kind) and pl.owner != 1:
		l.append(["Занять", "flagme", func(): capture(place), true, "red"])
	if n.kind in ["village", "town", "tavern", "castle"]:
		var p = 0 if pl.owner == 1 else 12 + ceili(c * 0.5)
		l.append(["Ночлег: %d" % p if p else "Ночлег", "bed", func(): buy(p, func(): sleep_(1.0); say("Отряд выспался: все здоровы")), true, "blue"])
	if n.kind in ["church", "castle", "town"]:
		l.append(["Лечение: %d" % c if hurt else "Все здоровы", "heart", func(): buy(c, func(): S.heal_all(); say("Раны залечены")), hurt, "green"])
	if n.kind == "shrine":
		l.append(["Умыться в источнике" if pl.day != S.g.day else "Отдыхает до завтра", "potion_mana", func(): S.heal_all(0.5); pl.day = S.g.day; say("Отряду легче: +50% ОЗ"), pl.day != S.g.day, "blue"])
	if n.kind == "gates":
		l.append(["Выйти на Север" if S.vale() else "Пройти в долину", "move", func(): go("map"); through(), true, "green"])
	if n.kind == "throne":
		l.append(["Пройти сквозь гору", "move", func(): go("map"); start_walk(S.spot("olymp")), true, "green"])
	if n.kind == "olymp":
		l.append(["Подняться на Олимп", "move", func(): say("Олимп ещё строится: здесь будет следующая земля"), true, "blue"])
	match n.kind:
		"hollow":
			l.append(["Забрать находку" if not S.took(place) else "Здесь пусто", "bag", func(): find_(place), not S.took(place), "green"])
		"hermit":
			l.append(["Послушать старика" if not S.map.vale else "Поговорить со знахаркой", "xp", func(): lesson(place), not S.took(place), "green"])
		"ring":
			var wait: int = int(pl.day) + S.Nooks.REST - S.g.day if pl.day else 0
			l.append(["Встать в круг" if wait <= 0 else "Круг погас: ждать дней %d" % wait, "potion_might", func(): circle(place), wait <= 0, "green"])
	if n.kind in ["den", "cairn"] and pl.done and not S.took(place):  # герой пал в выигранном бою: добыча дождётся его
		l.append(["Забрать находку", "bag", func(): find_(place), true, "green"])
	if n.kind == "graves" or n.kind == "den" or n.kind == "cairn" or n.kind == "dungeon" or n.kind == "lair" or n.kind == "dragon" or n.kind == "hydra":
		T(W / 2, y, "Здесь теперь тихо", D.CREAM, 1, 1)
		y += 18
	for i in l.size():
		var q: Array = l[i]
		var one: bool = l.size() == 1 or i == 0 and l.size() == 3
		var k: int = i + int(l.size() == 3 and i > 0)  # первая из трёх во всю ширину
		btn(Rect2(42, y, 236, 36) if one else Rect2(8 + k % 2 * 154, y, 150, 36), q[0], q[2], q[4], q[1], q[3])
		if one or k % 2 or i == l.size() - 1:
			y += 40
	return y + 2

## потайные места. Находка: золото, зелье и вещь
func find_(i: int) -> void:
	S.g.places[i].took = true
	prize(i, [], 1, true)
func lesson(i: int) -> void:
	S.g.places[i].took = true
	for f in S.alive():
		f.xp += ceili(S.need(f.id) * S.Nooks.LESSON)
	Snd.ui("level_up", 0.6)
	modal = {title = S.map.nodes[i].name, text = "Каждый боец услышал что-то для себя: отряд стал опытнее.", btns = [["Поблагодарить", func(): modal = {}, "green", "yes"]]}
	S.save()
func circle(i: int) -> void:
	S.g.places[i].day = S.g.day
	for f in S.alive():
		f.might = 1
	Snd.ui("site_enter", 0.7)
	modal = {title = S.map.nodes[i].name, text = "Руки налились силой: в следующем бою весь отряд бьёт на четверть сильнее.", btns = [["Дальше", func(): modal = {}, "green", "yes"]]}
	S.save()
## награда потайного места: золото, зелья и вещь не хуже обычной
func prize(i: int, L: Array, potions: int, show_ := false) -> void:
	var kind: String = S.map.nodes[i].kind
	var pics: Array = []
	if not S.rich():
		var n := roundi(S.budget(i) * S.Nooks.GOLD[kind]) + 30
		S.earn(n)
		L.append("В тайнике золото: +%d" % n)
	for k in potions:
		var it: String = ["heal", "might", "rise"].pick_random()
		S.g.items[it] += 1
		pics.append(S.POTIONS[it][3])
		L.append("Найдено: " + S.POTIONS[it][0])
	var id := ""
	for k in 4 if kind == "cairn" else 2:  # в могиле витязя вещь лучше
		var z: String = S.Items.roll(false, "", ["man"])
		if id == "" or S.Items.rank(z) > S.Items.rank(id):
			id = z
	S.stash(id)
	pics.append(S.Items.icon(id))
	L.append("Найдена вещь: " + S.Items.ITEMS[id].n)
	if show_:
		Snd.ui("chest_open", 0.7)
		modal = {title = "Находка", ph = 42, paint = func(y): loot_paint(pics, y), text = "\n".join(L), btns = [["Забрать", func(): modal = {}, "green", "yes"]]}
		S.save()
	else:
		loot.append_array(pics)
## цена вещи в этой лавке
func cost(id: String) -> int:
	return roundi(S.item_price(id) * (S.Nooks.CHEAP if S.map.nodes[place].kind == "nook" else 1.0))

## лавка в один ряд: зелья и вещи маленькими ячейками с ценой. Нажать — подробности и покупка
func shop(n: Dictionary, y: float) -> float:
	if not S.GOODS.has(n.kind):
		return y
	D.head(ui, W / 2, y - 2, "Лавка")
	mark("shop", Rect2(6, y + 18, 308, 64))
	y += 21
	var l: Array = S.POTIONS.keys().map(func(id): return [id, true]) + S.goods(place).map(func(id): return [id, false])
	var w = minf(48, floorf((304.0 - (l.size() - 1) * 3) / l.size()))
	var x = roundf(W / 2 - (l.size() * (w + 3) - 3) / 2)
	for q in l:
		var r = Rect2(x, y, w, 58)
		var pr: int = S.potion_price(q[0]) if q[1] else cost(q[0])
		var p = hit(r, ware.bind(q[0], q[1]))
		niche(Rect2(x, y, w, 43), "" if q[1] else q[0], Color(1.18, 1.16, 1.1) if over(r) else Color.WHITE)
		D.ico(ui, S.POTIONS[q[0]][3] if q[1] else S.Items.icon(q[0]), x + w / 2, y + 21 + int(p), 1.0)
		var have: int = S.g.items[q[0]] if q[1] else S.g.bag.get(q[0], 0)
		if have:
			B(x + w - 5, y + 3, str(have), D.GREEN, 2)
		price_tag(Rect2(x, y + 41, w, 18), pr)
		x += w + 3
	return y + 66
func price_tag(r: Rect2, n: int) -> void:
	D.nine(ui, "tag", r)
	var s = str(n) if not S.rich() else "взять"
	if S.rich() or r.size.x < 44:
		T(r.get_center().x, r.position.y + 5, s, D.CREAM if S.can(n) else D.RED, 1, 1)
		return
	var w = boldw(s) + 13
	var x = r.get_center().x - w / 2
	D.ico(ui, "gold", x + 5, r.position.y + 9, 0.7)
	B(x + 13, r.position.y + 2, s, Color("ffe9a8") if S.can(n) else D.RED)
## подробности о товаре и покупка
func ware(id: String, potion: bool) -> void:
	var name_: String = S.POTIONS[id][0] if potion else S.Items.ITEMS[id].n
	var pr: int = S.potion_price(id) if potion else cost(id)
	var pic: String = S.POTIONS[id][3] if potion else S.Items.icon(id)
	var have: int = S.g.items[id] if potion else S.g.bag.get(id, 0)
	var text: String = S.POTIONS[id][1] + ("" if S.rich() else "\nКаждая покупка поднимает его цену на %d." % S.DEARER) if potion else "%s: %s.\nНадеть можно на экране «Отряд»." % [S.Items.title(id), S.Items.words(id)]
	modal = {title = name_, ph = 52.0, paint = func(y): niche(Rect2(W / 2 - 24, y + 2, 48, 46), "" if potion else id); D.ico(ui, pic, W / 2, y + 25, 1.0), text = text + ("\nУ вас уже есть: %d" % have if have else ""), btns = [["Взять" if S.rich() else "Купить за %d" % pr if S.can(pr) else "Нужно %d золота" % pr, func(): modal = {}; take_ware(id, potion, pr), "green" if S.can(pr) else "dark", "gold"], ["Закрыть", func(): modal = {}, "stone"]]}
func take_ware(id: String, potion: bool, pr: int) -> void:
	if S.can(pr) and S.lucky():
		pr = 0
		say("Удача! Досталось бесплатно")
	buy(pr, func():
		if potion:
			S.got_potion(id, pr > 0)
		else:
			S.stash(id)
			S.goods(place).erase(id)
		Snd.ui("purchase_big", 0.6))
func buy(n: int, fn: Callable) -> void:
	if not S.can(n):
		say("Не хватает золота", true)
		return
	S.pay(n)
	fn.call()
	S.save()

## карточка новобранца: крупная фигурка, имя, числа и цена
func hire_card(i: int, id: String, r: Rect2) -> void:
	var u: Dictionary = D.units[id]
	var c = S.price(id)
	var p = hit(r, hire_info.bind(i, id))
	mark("hires", r)
	D.nine(ui, "panel_dark", r, Color(1.16, 1.14, 1.1) if over(r) and not p else Color(0.86, 0.84, 0.9) if p else Color.WHITE)
	var x = r.position.x
	var y = r.position.y
	var a = Rect2(x + 7, y + 7, 66, r.size.y - 14)
	D.nine(ui, "slot_%d" % clampi(u.tier, 0, 4), a)
	ui.draw_set_transform(Vector2(a.get_center().x, a.end.y - 9), 0, Vector2(1, 0.3))
	ui.draw_circle(Vector2.ZERO, 21, Color(0, 0, 0, 0.45))
	ui.draw_set_transform(Vector2.ZERO)
	D.idle(ui, id, Vector2(a.get_center().x, a.end.y - 8), minf(1.3, (a.size.y - 8) / 62.0) * D.slim(id), false, Color.WHITE, i * 1.7)
	x += 78
	y += 9
	var l = D.lines(u.name, 66)
	if l.size() == 1 and boldw(u.name) <= 66:
		B(x, y - 1, u.name, D.GOLD)
		y += 13
	else:
		y = P(x, y, 66, u.name, D.GOLD, 0, true, 2) + 1
	D.ico(ui, "heart", x + 5, y + 7, 0.7)
	var w = T(x + 13, y + 2, str(u.hp))
	D.ico(ui, "atk", x + 22 + w, y + 7, 0.7)
	T(x + 31 + w, y + 2, str(u.atk))
	if r.size.y >= 88 or l.size() == 1:
		T(x, y + 15, "%d в день" % S.wage_of(id) if u.tree != "merchant" else "+%d в день" % S.PURSE[maxi(0, u.tier)], Color("d8ccdc") if u.tree != "merchant" else D.GREEN)
	price_tag(Rect2(x - 1, r.end.y - 26, 66, 19), c)
func hire_info(i: int, id: String) -> void:
	var c = S.price(id)
	unit_info(id)
	var u: Dictionary = D.units[id]
	modal.text += "\n\n" + ("Сам приносит %d золота в день." % S.PURSE[maxi(0, u.tier)] if u.tree == "merchant" else "Содержание: %d золота в день." % S.wage_of(id))
	if S.mouths() >= S.FREE and u.tree != "merchant":
		modal.text += " Он будет сверх шести: отряд подорожает."
	modal.btns = [["Нанять" if S.rich() else "Даром" if c == 0 else "Нанять за %d" % c if S.can(c) else "Нужно %d золота" % c, func(): modal = {}; do_hire(i), "green" if S.can(c) else "dark", "hire"], ["Закрыть", func(): modal = {}, "stone"]]
func do_hire(i: int) -> void:
	var e = S.hire(place, i)
	if e:
		say(e, true)
	else:
		Snd.ui("hire_recruit", 0.8)
		say("%s теперь с вами" % S.g.squad[-1].name)
		S.save()

## карточка бойца из справочника
func unit_info(id: String) -> void:
	var u: Dictionary = D.units[id]
	var t := ""
	for A in u.ab:
		t += "• %s. %s\n" % [A.n, A.t]
	modal = {title = u.name if D.headw(u.name) < 225 else D.titles.get(u.branch, "Боец"), ph = 104.0, paint = func(y): info_head(u, y), text = t.strip_edges() if t else "Способности появятся с прокачкой." if D.kids_of(id).size() else "Особых способностей нет.", btns = [["Закрыть", func(): modal = {}, "stone"]]}
func info_head(u: Dictionary, y: float) -> void:
	D.idle(ui, u.id, Vector2(W / 2, y + 70), (1.0 if D.bulk(u.sp) > 1 else 1.2) * D.slim(u.id))
	if D.headw(u.name) >= 225:
		T(W / 2, y + 2, u.name, D.BROWN, 1, 1, false)
	stats_row(42, y + 84, u, D.BROWN, false)

# ================================================================ отряд
var over_man := {}  # над кем сейчас держат поднятого бойца
func s_squad() -> void:
	wall_()
	var g = S.g
	sel = clampi(sel, 0, g.squad.size() - 1)
	var y = TOP + 47
	var rich: bool = S.rich()
	var rs := [S.spots(0), S.spots(1)]
	var cm: Array = S.spots(2)
	var ph := 176.0 if rich else 193.0
	panel(Rect2(4, y, 312, ph))
	T(24, y + 9, "В бою %d из 8" % S.front().size(), D.GOLD)
	if g.squad.any(can_rise):
		D.ico(ui, "up", 118, y + 13 + sin(now * 5) * 1.5, 0.75)
		T(128, y + 9, "можно повысить", D.GREEN)
	var was: Dictionary = over_man
	over_man = {}
	for k in 2:
		var ry = y + 22 + k * 67
		D.ico(ui, "range" if k else "def", 15, ry + 22, 0.7, Color(0.85, 0.82, 0.9))
		for i in 4:
			man_slot(rs[k][i], Rect2(24 + i * 48, ry, 46, 46), false, k, i, was)
	ui.draw_rect(Rect2(218, y + 8, 2, 146 if not rich else 140), D.INK)
	D.ico(ui, "camp", 238, y + 20, 1.0)
	T(254, y + 16, "Лагерь", D.GOLD)
	for i in 4:
		man_slot(cm[i], Rect2(225 + i % 2 * 44, y + 34 + i / 2 * 60, 40, 40), true, 0, i, was)
	if rich:
		march_strip(Rect2(9, y + 155, 302, 16))
	else:
		march_strip(Rect2(9, y + 155, 302, 16))
		pay_strip(Rect2(9, y + 172, 302, 16))
	y += ph + 4
	fighter(g.squad[sel], y, H - BOT - y - (54 if rich else 6))
	header("Отряд", func(): go("place" if place >= 0 and hostile(place) else "map"))
	if rich:
		btn(Rect2(8, H - BOT - 49, 304, 42), "Добавить бойца", add_any, "blue", "hire", true, true)

## сколько бойцов и как быстро отряд ходит по карте
func march_strip(r: Rect2) -> void:
	var over_: bool = S.mouths() > S.FREE and not S.rich()
	ui.draw_rect(r, Color("4a1420") if over_ else Color("1c1428"))
	ui.draw_rect(Rect2(r.position, Vector2(r.size.x, 1)), Color(0, 0, 0, 0.5))
	var ty = r.position.y + 4
	if not S.rich():
		T(r.position.x + 5, ty, "Бойцов %d из %d" % [S.mouths(), S.FREE], D.RED if over_ else D.CREAM)
		hit(Rect2(r.position, Vector2(100, r.size.y)), pay_info)
	var k: float = S.pace()
	var w: String = S.Chase.word(k)
	var x = r.end.x - 5 - D.width("?")
	T(x, ty, "?", D.GOLD)
	x -= 6 + D.width(w)
	T(x, ty, w, D.GREEN if k >= 1.12 else D.CREAM if k >= 0.92 else D.RED)
	x -= 4 + D.width("Шаг на карте:")
	T(x, ty, "Шаг на карте:", D.DIM)
	D.ico(ui, "move", x - 9, ty + 4, 0.7)
	hit(Rect2(x - 18, r.position.y - 1, r.end.x - x + 18, r.size.y + 1), speed_info)
## сколько отряд стоит в день: доход, расход и что остаётся
func pay_strip(r: Rect2) -> void:
	var k: int = maxi(0, S.mouths() - S.FREE)
	var df: int = S.income() - S.wages()
	ui.draw_rect(r, Color("1c1428"))
	ui.draw_rect(Rect2(r.position, Vector2(r.size.x, 1)), Color(0, 0, 0, 0.5))
	var ty = r.position.y + 4
	D.ico(ui, "gold", r.position.x + 11, ty + 4, 0.7)
	T(r.position.x + 21, ty, "Доход %d, отряду %d" % [S.income(), S.wages()] + (" (лишним %d)" % S.surcharge() if k else ""), D.CREAM)
	var x = r.end.x - 5 - D.width("?")
	T(x, ty, "?", D.GOLD)
	T(x - 6, ty, "%+d в день" % df, D.GREEN if df >= 0 else D.RED, 1, 2)
	hit(r.grow_individual(0, 0, 0, 3), pay_info)
func pay_info() -> void:
	var k: int = maxi(0, S.mouths() - S.FREE)
	var df: int = S.income() - S.wages()
	var own := 0
	for i in S.g.places.size():
		if S.g.places[i].owner == 1:
			own += S.INCOME.get(S.map.nodes[i].kind, 0)
	var rest: int = S.income() - S.HOME - own
	var l: Array = ["Каждый день приходит %d золота: деревня %d" % [S.income(), S.HOME] + (", ваши места %d" % own if own else "") + (", купцы %d" % rest if rest else "") + "."]
	l.append("Каждый день отряд просит %d" % S.wages() + (", из них %d за бойцов сверх шести." % S.surcharge() if k else "."))
	l.append("Итог дня: %+d. Добыча с боёв приходит сверх этого." % df)
	l.append("\nШестеро, считая героя, обходятся как обычно. За каждого сверх шести отряд просит ещё %d%%, и не меньше %d золота. Считаются и те, кто в лагере. Павшие и первый купец не в счёт." % [roundi(S.MORE * 100), S.EXTRA])
	modal = {title = "Золото в день", text = "\n".join(l), btns = [["Понятно", func(): modal = {}, "green"]]}

## бойца можно повысить прямо сейчас: над ним зелёная стрелка
func can_rise(f: Dictionary) -> bool:
	return f.hp > 0 and not S.rich() and S.ready_up(f)
func to_up(f: Dictionary) -> void:
	sel = S.at(f)
	risen = f
	up_pick = ""
	go("up")
## нажали на бойца. Со стрелкой — сразу к его прокачке, а после возврата или если подержать палец — просто выбрать
func tap_man(f: Dictionary) -> void:
	if can_rise(f) and not is_same(risen, f) and Time.get_ticks_msec() - down_t < 450:
		to_up(f)
		return
	sel = S.at(f)
	if not is_same(risen, f):
		risen = {}

## ячейка отряда или лагеря. Потянуть — поднять бойца, сюда же кладут бойца, вещь или зелье.
## i — какая она в ряду, was — над кем держали на прошлом кадре
func man_slot(f: Dictionary, r: Rect2, camp: bool, row: int, i: int, was: Dictionary) -> void:
	var c: Dictionary = carry.what if carry else {}
	var on := land(r.grow(2), slot_no.bind(f, camp, row), slot_put.bind(f, camp, row, i))
	var far: bool = carry and carry.far
	if f.is_empty():
		D.nine(ui, "slot_0", r, Color(0.6, 0.6, 0.7))
		if c.has("man") and far and S.shift_no(c.man, camp, row, f) == "":  # встать можно на любое свободное место
			var t = 0.55 + 0.35 * sin(now * 7)
			ui.draw_rect(r.grow(-2), Color(D.GREEN, 0.5 if on > 0 else t * 0.35), true)
			ui.draw_rect(r.grow(-1), Color(D.GREEN, t), false, 1)
			if on > 0:
				D.pic(ui, c.man.id, r.grow(-4), Color(1, 1, 1, 0.7))
		return
	if on and c.has("man"):
		over_man = f
	var up: bool = far and c.has("man") and is_same(c.man, f)  # этого бойца держат в руке
	hit(r, tap_man.bind(f), Callable(), {man = f})
	if can_rise(f):
		marks.ready = Rect2(r.end.x - 22, r.position.y - 4, 26, 26)
	if can_rise(f):
		hit(Rect2(r.end.x - 20, r.position.y - 3, 22, 24), to_up.bind(f), Callable(), {man = f})
	var show: Dictionary = f
	var col = Color.WHITE if f.hp > 0 else Color(0.45, 0.4, 0.5)
	if up:
		show = was if was and not is_same(was, f) and S.shift_no(f, was.camp, was.get("row", 0), was) == "" else f  # с кем поменяется
		col = Color(1, 1, 1, 0.55) if not is_same(show, f) else Color(0.5, 0.48, 0.6, 0.35)
	elif on > 0 and c.has("man"):
		show = c.man
		col = Color(1, 1, 1, 0.75)
	D.nine(ui, "slot_%d" % clampi(D.units[f.id].tier, 0, 4) if f.hp > 0 else "slot_red", r)
	D.pic(ui, show.id, r.grow(-4), col)
	if on:
		ui.draw_rect(r.grow(2), D.INK, false, 3)
		ui.draw_rect(r.grow(1), D.GREEN if on > 0 else D.RED, false, 2)
	elif is_same(S.g.squad[sel], f):
		ui.draw_rect(r.grow(1), D.GOLD, false, 2)
	if up:
		return
	if f.hp <= 0:
		D.ico(ui, "skull", r.position.x + r.size.x / 2, r.position.y + r.size.y / 2, 1.0)
	bar(Rect2(r.position.x, r.end.y + 1, r.size.x, 7), hp_now(f) / f.max, "ok" if f.hp > f.max * 0.35 else "hp")
	if f.might:
		D.ico(ui, "potion_might", r.end.x - 7, r.end.y - 8, 0.6)
	for k in 3:  # надетые вещи видны точками, у каждого места своя
		if S.Items.worn(f.items, S.Items.SLOTS[k]):
			ui.draw_rect(Rect2(r.position.x + 5 + k * 5, r.end.y - 9, 4, 4), D.INK)
			ui.draw_rect(Rect2(r.position.x + 6 + k * 5, r.end.y - 8, 2, 2), [Color("ff9a5a"), D.BLUE, D.GOLD][k])
	if f.hero:
		D.ico(ui, "crown", r.position.x + 9, r.position.y + 4, 0.55)
	if can_rise(f):
		D.ico(ui, "up", r.end.x - 7, r.position.y + 8 + sin(now * 5) * 1.5, 0.75)
	T(r.position.x + r.size.x / 2, r.end.y + 9, D.lines(f.name, 200)[0].get_slice(" ", 0) if f.hp > 0 else "Пал", Color("e2d8ea") if f.hp > 0 else D.RED, 1, 1)
## почему поднятое нельзя положить на эту ячейку
func slot_no(w: Dictionary, f: Dictionary, camp: bool, row: int) -> String:
	if w.has("man"):
		return S.shift_no(w.man, camp, row, f)
	if f.is_empty():
		return "-"  # вещь мимо бойца: просто вернётся
	if w.has("item"):
		return "-" if w.of and is_same(w.of, f) else S.equip_no(w.item, f)
	return S.potion_no(w.potion, f)
func slot_put(w: Dictionary, f: Dictionary, camp: bool, row: int, col := -1) -> void:
	if w.has("man"):
		S.shift(w.man, camp, row, f, col)
		sel = S.at(w.man)
	elif w.has("item"):
		S.equip(w.item, f, w.of)
		sel = S.at(f)
		bag_pick = {}
	else:
		sel = S.at(f)
		give(w.potion, f)
## то, что держат: рисуется над пальцем, чтобы палец не закрывал
func carry_paint() -> void:
	if carry.is_empty():
		return
	var c: Dictionary = carry.what
	var p: Vector2 = carry.p
	var k = minf(1, (Time.get_ticks_msec() - carry.t) / 120.0)
	if c.has("man"):
		var r = Rect2(p - Vector2(28, 30 + 22 * k), Vector2(56, 56))
		ui.draw_rect(Rect2(r.position + Vector2(4, 6), r.size), Color(0, 0, 0, 0.4))
		D.slot(ui, c.man.id, r, Color.WHITE if c.man.hp > 0 else Color(0.5, 0.45, 0.55))
		ui.draw_rect(r.grow(1), D.GOLD, false, 2)
	else:
		var q = p - Vector2(0, 8 + 18 * k)
		niche(Rect2(q - Vector2(20, 20), Vector2(40, 40)), c.get("item", ""))
		D.ico(ui, S.Items.icon(c.item) if c.has("item") else S.POTIONS[c.potion][3], q.x, q.y, 1.0)

## выбранный боец: числа, вещи на нём, зелья, сумка и способности
func fighter(f: Dictionary, y: float, h: float) -> void:
	var u: Dictionary = D.units[f.id]
	panel(Rect2(4, y, 312, h))
	# куда бы на карточке бойца ни отпустили вещь или зелье, они сами найдут своё место
	over_card = land(Rect2(4, y, 312, h), slot_no.bind(f, f.camp, 0), slot_put.bind(f, f.camp, 0)) if carry and not carry.what.has("man") else 0
	ui.draw_set_transform(Vector2(56, y + 90), 0, Vector2(1, 0.35))
	ui.draw_circle(Vector2.ZERO, 28, Color(0, 0, 0, 0.4))
	ui.draw_set_transform(Vector2.ZERO)
	D.idle(ui, f.id, Vector2(56, y + 90), (1.4 if D.bulk(u.sp) <= 1 else 1.15) * D.slim(f.id), false, Color.WHITE if f.hp > 0 else Color(0.5, 0.5, 0.6))
	if f.hp <= 0:
		D.ico(ui, "skull", 56, y + 58)
	if f.might:
		D.ico(ui, "potion_might", 92, y + 26)
	B(112, y + 8, f.name, D.GOLD)
	hit(Rect2(108, y + 4, 190, 18), rename)
	D.ico(ui, "about", 122 + boldw(f.name), y + 14, 0.5)
	T(112, y + 23, u.name + (", герой" if f.hero else ""), D.CREAM)
	T(112, y + 35, D.titles.get(u.branch, "") + (", " + D.rank(u)), D.DIM)
	var hp = hp_now(f)
	bar(Rect2(112, y + 47, 130, 13), hp / f.max, "ok" if sip and is_same(sip.man, f) and hp < f.hp else "hp")
	T(177, y + 49, "%d/%d" % [hp, f.max] if f.hp > 0 else "пал в бою", Color.WHITE, 1, 1)
	var need: int = S.need(f.id)
	bar(Rect2(112, y + 62, 130, 13), 1.0 if S.rich() or not need else float(f.xp) / need, "xp")
	T(177, y + 64, "опыт без конца" if S.rich() else "опыт %d/%d" % [f.xp, need] if need else "выше некуда", Color.WHITE, 1, 1)
	if not S.rich() and not f.hero:
		var pr: int = S.purse(f)
		T(248, y + 49, "+%d/день" % pr if pr else "%d/день" % S.wage(f), D.GREEN if pr else D.CREAM)
	stats_row(112, y + 80, u, D.CREAM, true, S.gains(f))
	if f.might:  # сколько именно дало зелье
		var aw: float = 15 + D.width(str(u.hp + int(S.bonus(f).get("hp", 0)))) + 7
		D.ico(ui, "potion_might", 112 + aw + 3, y + 90, 0.4)
	# вещи на бойце и слова о том, на что нажали
	var py = y + 98
	for i in 3:
		worn(f, i, Rect2(12 + i * 37, py, 35, 35))
	mark("worn", Rect2(10, py - 2, 114, 39))
	mark("bars", Rect2(109, y + 45, 196, 32))
	note(f, Rect2(126, py, 182, 35))
	potions(f, py + 40)
	var gy = py + 82
	var rows_: int = clampi(ceili(S.g.bag.size() / 8.0), 2 if h > 390 else 1, 3)  # на высоком экране сумка сразу в два ряда
	var pages: int = maxi(1, ceili(S.g.bag.size() / (rows_ * 8.0)))  # не помещается — листается
	bag_page = clampi(bag_page, 0, pages - 1)
	T(14, gy, "Сумка" if pages == 1 else "Сумка %d из %d" % [bag_page + 1, pages], D.GOLD)
	if pages > 1:
		btn(Rect2(92, gy - 7, 62, 17), "дальше", func(): bag_page = (bag_page + 1) % pages, "wood")
	T(306, gy, "потяните вещь на бойца" if S.g.bag.size() else "пусто: вещи продают в лавках и находят в боях", D.DIM if S.g.bag.size() else D.CREAM, 1, 2)
	bag(f, Rect2(12, gy + 12, 296, rows_ * 37 - 2), rows_)
	var ay = gy + 16 + rows_ * 37
	var by = y + h - 42
	skills(f, u, Rect2(8, ay, 304, by - ay - 3))
	btn(Rect2(12, by, 180, 36), "Прокачка", to_up.bind(f), "gold" if S.ready_up(f) else "wood", "up", D.kids_of(f.id).size() > 0)
	btn(Rect2(198, by, 110, 36), "Отпустить", func(): modal = {title = "Отпустить?", enter = 1, text = "%s уйдёт навсегда." % f.name + (" Его вещи останутся у вас." if f.items.size() else ""), btns = [["Отпустить", func(): modal = {}; S.dismiss(f); sel = 0; S.save(), "red"], ["Оставить", func(): modal = {}, "green"]]}, "red", "", not f.hero)
	sip_paint(f, Vector2(56, y + 90))

var over_card := 0  # поднятую вещь держат над карточкой бойца: 1 — ляжет, −1 — нельзя
## место для вещи на бойце: 0 оружие, 1 защита, 2 сувенир. Пустое показывает силуэт
func worn(f: Dictionary, i: int, r: Rect2) -> void:
	var slot: String = S.Items.SLOTS[i]
	var id: String = S.Items.worn(f.items, slot)
	niche(r, id, Color.WHITE if id else Color(0.72, 0.7, 0.8))
	if id == "":
		hit(r, func(): bag_pick = {}; slot_pick = "" if slot_pick == slot else slot)
		D.ico(ui, "it_" + S.Items.shape(f.id, slot), r.get_center().x, r.get_center().y, 1.0, Color(0.3, 0.27, 0.38, 0.9))
		if slot_pick == slot:
			ui.draw_rect(r.grow(-1), D.GOLD, false, 2)
	else:
		hit(r, tap_item.bind(id, f), Callable(), {item = id, of = f})
		if not (carry and carry.far and carry.what.get("item") == id and carry.what.of):
			D.ico(ui, S.Items.icon(id), r.get_center().x, r.get_center().y)
		if bag_pick and bag_pick.id == id and bag_pick.of:
			ui.draw_rect(r.grow(-1), D.GOLD, false, 2)
	var want: String = carry.what.item if carry and carry.what.has("item") and carry.what.of.is_empty() else bag_pick.id if bag_pick and bag_pick.of.is_empty() else ""
	if want and S.Items.ITEMS[want].slot == slot and f.hp > 0:  # сюда ляжет вещь из сумки
		var good: bool = S.Items.suits(want, f.id)
		if over_card and carry and carry.what.has("item"):
			ui.draw_rect(r, D.GREEN if over_card > 0 else D.RED, false, 2)
		elif good:
			ui.draw_rect(r.grow(-1), Color(D.GREEN, 0.55 + 0.35 * sin(now * 7)), false, 1)
## первое нажатие рассказывает о вещи, второе надевает или снимает
func tap_item(id: String, f: Dictionary) -> void:
	var of: Dictionary = f if f else {}
	if bag_pick and bag_pick.id == id and bag_pick.of.is_empty() == of.is_empty():
		if of:
			S.strip(id, of)
		else:
			var no: String = S.equip_no(id, S.g.squad[sel])
			if no:
				say(no, true)
				return
			S.equip(id, S.g.squad[sel])
		Snd.ui("purchase_big", 0.4)
		bag_pick = {}
	else:
		bag_pick = {id = id, of = of}
		slot_pick = ""
func note(f: Dictionary, r: Rect2) -> void:
	ui.draw_rect(r, Color("1c1428"))
	ui.draw_rect(r.grow(-1), Color("2a2036"))
	if bag_pick and (bag_pick.of and not bag_pick.id in f.items or bag_pick.of.is_empty() and not S.g.bag.has(bag_pick.id)):
		bag_pick = {}
	var x = r.position.x + 6
	var y = r.position.y
	if bag_pick.is_empty():
		if slot_pick:
			T(x, y + 3, S.Items.place_word(f.id, slot_pick), D.GOLD)
			var some: bool = S.g.bag.keys().any(func(id): return S.Items.ITEMS[id].slot == slot_pick and S.Items.suits(id, f.id))
			P(x, y + 13, r.size.x - 10, "Подходящие вещи в сумке подсвечены." if some else "В сумке таких вещей нет. Ищите в лавках и после боёв.", D.CREAM, 0, true, 2)
		else:
			P(x, y + 7, r.size.x - 10, S.Items.hint(f.id), D.DIM, 0, true, 2)
		return
	var it: Dictionary = S.Items.ITEMS[bag_pick.id]
	T(x, y + 3, it.n, S.Items.RANK_COL[S.Items.rank(bag_pick.id)])
	var old: String = S.Items.worn(f.items, it.slot)
	var no: String = "" if bag_pick.of else S.equip_no(bag_pick.id, f)
	if it.has("t") or no:  # вещь со своей силой: две строки о ней, что делать — справа от имени
		var w: String = "" if no else "снять" if bag_pick.of else "надеть" if old == "" else "сменить"
		T(r.end.x - 5, y + 3, w, D.GREEN, 1, 2)
		P(x, y + 13, r.size.x - 9, no if no else S.Items.words(bag_pick.id), D.RED if no else D.CREAM, 0, true, 2)
		return
	T(r.end.x - 5, y + 3, S.Items.SLOT_NAME[it.slot].to_lower(), D.DIM, 1, 2)
	T(x, y + 13, S.Items.words(bag_pick.id), D.CREAM)
	T(x, y + 23, "Ещё раз: снять" if bag_pick.of else "Ещё раз: надеть" if old == "" else "Ещё раз: сменить (%s)" % S.Items.words(old) if D.width("Ещё раз: сменить (%s)" % S.Items.words(old)) < r.size.x - 10 else "Ещё раз: сменить", D.GREEN)

## зелья в один ряд: значок, сколько есть и что будет с этим бойцом
func potions(f: Dictionary, y: float) -> void:
	var i := 0
	for id in S.POTIONS:
		potion_cell(id, f, Rect2(12 + i * 100, y, 96, 38))
		mark("potions", Rect2(12 + i * 100, y, 96, 38))
		i += 1
func potion_cell(id: String, f: Dictionary, r: Rect2) -> void:
	var n: int = S.g.items[id]
	var have: bool = n > 0 or S.rich()
	var no: String = S.potion_no(id, f)
	var on: bool = have and no == ""
	var at = by_place()
	var pr: int = S.potion_price(id)
	var sell: bool = not have and at >= 0 and S.GOODS.has(S.map.nodes[at].kind)
	var p = hit(r, func():
		if on:
			give(id, f)
		elif sell:
			buy(pr, func(): S.got_potion(id, true); Snd.ui("purchase_big", 0.6))
		else:
			say(no if have else "Нет. Продают в городе, замке, церкви, таверне", true), Callable(), {potion = id} if have else {})
	D.nine(ui, "btn_green" + ("_d" if p else "") if on else "btn_dark", r, Color(1.16, 1.14, 1.08) if over(r) and not p else Color.WHITE)
	var y = r.position.y + 2 * int(p)
	D.ico(ui, S.POTIONS[id][3], r.position.x + 18, y + 17, 1.0, Color.WHITE if have else Color(0.5, 0.5, 0.58))
	B(r.position.x + 33, y + 5, {heal = "Лечение", might = "Сила", rise = "Оживить"}[id], Color("fff4d8") if on else Color("bdb4c8"))
	var s = "купить: %d" % pr if sell else "нет" if not have else ("× %d" % n if not S.rich() else "") if not on else "× %d" % n if not S.rich() else "сколько угодно"
	if on and id != "might":
		s = ("×%d, " % n if not S.rich() else "") + "ОЗ %d" % S.after_potion(id, f)
	elif on:
		s = "атака %d" % S.strike_of(f, true) if S.rich() else "×%d, атака %d" % [n, S.strike_of(f, true)]
	elif id == "might" and f.might:
		s = "атака %d" % S.strike_of(f)
	T(r.position.x + 33, y + 20, s, (D.GOLD if S.can(pr) else D.RED) if sell else D.CREAM if have else Color("bdb4c8"))

## сумка: все вещи, которые никто не носит
func bag(_f: Dictionary, r: Rect2, rows_: int) -> void:
	land(r.grow(6), func(w): return "" if w.has("item") and w.of else "-", func(w): S.strip(w.item, w.of); bag_pick = {})
	var l: Array = S.g.bag.keys()
	l.sort_custom(func(a, b): return S.Items.before(a, b) if S.Items.suits(a, _f.id) == S.Items.suits(b, _f.id) else S.Items.suits(a, _f.id))  # сперва то, что ему подходит
	l = l.slice(bag_page * rows_ * 8)
	for i in rows_ * 8:
		var q = Rect2(r.position.x + i % 8 * 37, r.position.y + i / 8 * 37, 35, 35)
		var id: String = l[i] if i < l.size() else ""
		niche(q, id, Color.WHITE if id else Color(0.6, 0.58, 0.68))
		if id == "":
			continue
		var n: int = S.g.bag[id]
		var p = hit(q, tap_item.bind(id, {}), Callable(), {item = id, of = {}})
		if i == 0:
			mark("bag0", q)
		if bag_pick and bag_pick.id == id and not bag_pick.of:
			mark("bag_on", q)
		if carry and carry.far and carry.what.get("item") == id and carry.what.of.is_empty():
			n -= 1
		if n > 0:
			D.ico(ui, S.Items.icon(id), q.get_center().x, q.get_center().y + int(p), 1.0, Color(0.4, 0.38, 0.48) if slot_pick and S.Items.ITEMS[id].slot != slot_pick or not S.Items.suits(id, _f.id) else Color.WHITE)
		if n > 1:
			B(q.end.x - 4, q.position.y + 21, str(n), Color.WHITE, 2)
		if bag_pick and bag_pick.id == id and bag_pick.of.is_empty():
			ui.draw_rect(q.grow(-1), D.GOLD, false, 2)

## способности словами; не помещаются — список ездит под пальцем
func skills(f: Dictionary, u: Dictionary, r: Rect2) -> void:
	if r.size.y < 16:
		return
	ui.draw_rect(Rect2(12, r.position.y - 3, 296, 1), D.INK)
	var y = begin("skills", r) + 2
	for A in u.ab:
		var l = D.lines(A.t, 270)
		var h = 13 + l.size() * 11
		if y + h > r.position.y and y < r.end.y:
			hit(Rect2(12, y, 296, h), func(): ability_info(A))
		if y >= r.position.y and y + 14 <= r.end.y:  # строки, которые не помещаются целиком, видно после прокрутки
			D.ab_icon(ui, A.icon, 22, y + 9)
			T(36, y + 2, A.n, D.GOLD)
			T(306, y + 2, ab_kind(A).get_slice(",", 0), D.DIM, 1, 2)
		y += 13
		for q in l:
			if y >= r.position.y and y + 9 <= r.end.y:
				T(36, y, q, Color("e6dccb"))
			y += 11
		y += 4
	if u.ab.is_empty():
		y = P(16, y + 4, 288, "Способности появятся с прокачкой." if D.kids_of(f.id).size() else "Особых способностей нет.", D.CREAM, 1)
	end("skills", y - 5)

func give(id: String, f: Dictionary) -> void:
	var from: int = f.hp
	if S.drink(id, f):
		sip = {man = f, id = id, from = from, t = now}
		Snd.ui("level_up", 0.7)
## ОЗ на полоске: после зелья она растёт на глазах
func hp_now(f: Dictionary) -> float:
	if sip and is_same(sip.man, f):
		return roundf(lerpf(sip.from, f.hp, smoothstep(0.0, 0.8, now - sip.t)))
	return f.hp
## зелье подействовало: цифра над бойцом и искорки снизу вверх
func sip_paint(f: Dictionary, p: Vector2) -> void:
	if sip.is_empty() or not is_same(sip.man, f):
		return
	var t: float = now - sip.t
	if t > 1.5:
		sip = {}
		return
	var c: Color = D.GOLD if sip.id == "might" else D.GREEN
	var a = 1.0 - smoothstep(1.0, 1.5, t)
	for i in 14:
		var u = fposmod(i * 0.37, 0.6) + t * 0.7
		if u < 1.0:
			var q = (p + Vector2(sin(i * 2.4) * 30, -u * 78)).round()
			ui.draw_rect(Rect2(q - Vector2(2, 2), Vector2(4, 4)), Color(D.INK, a * (1 - u)))
			ui.draw_rect(Rect2(q - Vector2(1, 1), Vector2(2, 2)), Color(c, a * (1 - u)))
	if t < 1.3:
		label(p.x, p.y - 60 - minf(t, 0.6) * 14, "+%d атаки" % (S.strike_of(f) - roundi(S.strike_of(f) / 1.25)) if sip.id == "might" else "+%d ОЗ" % (f.hp - sip.from), c)

func speed_info() -> void:
	var l: Array = S.g.squad.filter(func(f): return f.hp > 0)
	l.sort_custom(func(a, b): return D.units[a.id].ini > D.units[b.id].ini)
	var s: float = l.reduce(func(a, f): return a + D.units[f.id].ini, 0.0) / maxi(1, l.size())
	var t := "Так быстро отряд ходит по карте. Сейчас шаг %s: %d%% обычного пути за день." % [S.Chase.word(S.pace()), roundi(S.pace() * 100)]
	t += "\n\nБыстрый отряд догоняет врагов, уходит от погони и тратит меньше дней. На ход в бою это не влияет."
	t += "\n\nЗависит от средней инициативы живых бойцов, сейчас она %.1f. Великаны тормозят, конница ускоряет." % s
	if l.size() > 1 and D.units[l[0].id].ini > D.units[l[-1].id].ini:
		t += " Быстрее всех %s (%d), медленнее всех %s (%d)." % [D.units[l[0].id].name, D.units[l[0].id].ini, D.units[l[-1].id].name, D.units[l[-1].id].ini]
	modal = {title = "Шаг на карте", text = t, btns = [["Понятно", func(): modal = {}, "green"]]}
func add_any() -> void:
	if S.g.squad.size() >= 12:
		say("Отряд полон: 12 бойцов", true)
	else:
		catalog("Кого взять?", "squad", func(id): S.add(id); sel = S.g.squad.size() - 1; S.save())
func rename() -> void:
	modal = {title = "Имя бойца", name = true, ph = 44.0, paint = func(y): name_box.position = Vector2(50, y + 4); name_box.size = Vector2(220, 30), btns = [["Готово", set_name_, "green", "yes"]]}
	name_box.text = S.g.squad[sel].name
	name_box.visible = true
	name_box.grab_focus()
func set_name_() -> void:
	var s = name_box.text.strip_edges()
	if s:
		S.g.squad[sel].name = s
		S.g.squad[sel].named = true
		S.save()
	modal = {}
	name_box.visible = false

# ================================================================ прокачка
func s_up() -> void:
	preload("res://scripts/growth.gd").draw(self)
func promote(f: Dictionary) -> void:
	S.promote(f, up_pick)
	Snd.ui("promotion", 0.9)
	fade = 0.8
	S.save()
	say("%s теперь %s!" % [f.name.get_slice(" ", 0), D.units[f.id].name])
	up_pick = ""
	if D.kids_of(f.id).is_empty() or not S.ready_up(f):
		go("squad")

# ================================================================ цели
func s_goals() -> void:
	wall_()
	var y = begin("goals", Rect2(0, TOP + 42, W, H - TOP - 42 - BOT)) + 10
	var cs = S.g.places.filter(func(p): return p.owner == 1).size()
	D.head(ui, W / 2, y, "Хозяева долины" if S.vale() else "Враги Севера")
	y += 28
	for q in [["gates", S.Vale.GATE[0], "Держит вход в долину"], ["throne", S.Vale.THRONE[0], "Держит дорогу на Олимп"]] if S.vale() else [["gates", S.Vale.GATE[0], "Держит вход в долину"]] if S.gated() else []:
		var pl: Dictionary = S.g.places[S.spot(q[0]) if S.vale() else S.gates()]
		var live: bool = (q[0] == "throne" or not S.vale()) and not pl.done
		panel(Rect2(8, y, 304, 58))
		D.nine(ui, "slot_red" if live else "slot_0", Rect2(15, y + 7, 44, 44))
		D.pic(ui, q[1], Rect2(19, y + 11, 36, 36), Color.WHITE if live else Color(0.4, 0.4, 0.5))
		T(68, y + 10, D.units[q[1]].name, D.GOLD if live else D.DIM)
		T(68, y + 23, q[2], D.DIM)
		T(68, y + 36, "Повержен" if not live else "Отряд: %d, %s" % [pl.guard.size(), S.threat(pl.guard, S.hurt(pl))[0]], D.GREEN if not live else D.CREAM)
		if not live:
			D.ico(ui, "yes", 290, y + 28)
		if not S.vale():
			btn(Rect2(222, y + 28, 84, 26) if live else Rect2(192, y + 28, 84, 26), "На карте", func(): go("map"); follow = false; world.pick = S.gates(); world.cam = S.map.nodes[S.gates()].p + Vector2(0, 90), "blue")
		y += 63
	for v in S.g.foes:
		var F0: Dictionary = S.FOES[v.k]
		panel(Rect2(8, y, 304, 58))
		D.nine(ui, "slot_red" if v.alive else "slot_0", Rect2(15, y + 7, 44, 44))
		D.pic(ui, v.army[0] if v.alive else F0.army[0], Rect2(19, y + 11, 36, 36), F0.tint if v.alive else Color(0.4, 0.4, 0.5))
		T(68, y + 10, F0.name + ("" if not v.alive or D.units[v.army[0]].tier == 0 else ": " + D.units[v.army[0]].name), D.GOLD if v.alive else D.DIM)
		T(68, y + 23, "Держит главный замок. Одолеете — победа" if v.get("boss") else "Ходит по Северу, захватывает замки", D.CREAM if v.alive else D.DIM)
		var visible: bool = v.alive and S.sees(S.foe_pos(v))
		T(68, y + 36, "Повержен" if not v.alive else "Не разведан" if not visible else "Отряд: %d, %s" % [v.army.size(), S.threat(v.army, S.hurt(v))[0]], D.GREEN if not v.alive else D.DIM if not visible else S.threat(v.army, S.hurt(v))[1])
		if not v.alive:
			D.ico(ui, "yes", 290, y + 28)
		else:
			pass
		y += 63
	D.head(ui, W / 2, y + 4, "Ваши земли")
	y += 32
	panel(Rect2(8, y, 304, 64))
	D.ico(ui, "flagme", 32, y + 32)
	T(56, y + 12, "Захвачено мест: %d" % cs)
	T(56, y + 26, "Доход в день: %d" % S.income())
	T(56, y + 40, "Платим отряду: %d" % S.wages())
	y += 70
	end("goals", y)
	header("Цели", func(): go("map"))

# ================================================================ каталог бойцов
func catalog(title: String, back: String, fn: Callable) -> void:
	kat = {title = title, back = back, fn = fn, branch = kat.get("branch", "peasant"), pick = kat.get("pick", "")}
	go("cat")
## вкладка каталога: ловцы растут из Пастуха и стоят вместе с ним
func shelf(u: Dictionary) -> String:
	if u.branch == "hero":  # у каждого героя своё окошко. Заготовки без способностей не показываем
		return "" if u.tree == "old" else HERO.values().map(func(h): return h[1]).filter(func(h): return u.id.begins_with(h))[0]
	return "shepherd" if u.branch == "trapper" else u.branch
func s_cat() -> void:
	wall_()
	var top = TOP + 46
	var bh := 108.0
	var th := 138.0  # сверху четыре героя, под ними ветки
	var y = begin("cat", Rect2(0, top + th, W, H - BOT - top - th - bh)) + 6
	var l: Array = D.units.values().filter(func(u): return shelf(u) == kat.branch)
	l.sort_custom(func(a, b): return a.tier < b.tier)
	var t := -9
	var col := 0
	if kat.branch.begins_with("hero_"):
		y = _paths(kat.branch, y)
		l = []
	for u in l:
		if u.tier != t and col:
			y += 60
		if u.tier != t:
			t = u.tier
			col = 0
			T(12, y, "Тир " + D.TIERS[t] if t > 0 else "Новобранцы" if t == 0 else "Самые дешёвые", D.GOLD)
			y += 13
		if col == 6:
			col = 0
			y += 60
		var r = Rect2(9 + col * 51, y, 47, 47)
		hit(r, cat_tap.bind(u.id))
		D.slot(ui, u.id, r)
		if kat.pick == u.id:
			ui.draw_rect(r.grow(1), D.GOLD, false, 2)
		col += 1
	end("cat", y + 60)
	cover(Rect2(-OX, 0, W + 2 * OX, top + th))
	panel(Rect2(2, top, 316, th - 2))
	for i in 4:
		var h: Array = HERO.values()[i]
		var on: bool = kat.branch == h[1]
		var r := Rect2(7 + i * 76.8, top + 8, 75, 38)
		hit(r, func(): kat.branch = h[1]; kat.pick = h[1]; scroll.erase("cat"))
		D.nine(ui, "slot_4" if on else "slot_0", r, Color.WHITE if on else Color(0.75, 0.73, 0.8))
		D.pic(ui, h[1], Rect2(r.position + Vector2(3, 4), Vector2(28, 28)))
		T(r.position.x + 33, r.position.y + 14, h[0], D.GOLD if on else D.CREAM)
	for i in BRANCHES.size():
		var b: String = BRANCHES[i]
		var r = Rect2(8 + i % 9 * 34, top + 52 + i / 9 * 40, 32, 35)
		hit(r, func(): kat.branch = b; scroll.erase("cat"))
		D.slot(ui, FACE[b] if D.units.has(FACE[b]) else D.units.values().filter(func(u): return u.branch == b)[0].id, r, Color.WHITE if b == kat.branch else Color(0.6, 0.58, 0.66), "slot_4" if b == kat.branch else "slot_0")
	y = H - BOT - bh
	cover(Rect2(-OX, y, W + 2 * OX, bh + BOT))
	panel(Rect2(2, y, 316, bh - 2), "panel_wood")
	if D.units.has(kat.pick):
		var u: Dictionary = D.units[kat.pick]
		D.slot(ui, u.id, Rect2(10, y + 10, 52, 52))
		hit(Rect2(8, y + 8, 300, 56), func(): unit_info(u.id))
		T(70, y + 12, u.name, D.GOLD)
		T(70, y + 25, D.titles.get(u.branch, "") + (", " + D.rank(u)))
		stats_row(70, y + 42, u)
		btn(Rect2(28, y + 66, 264, 34), "Взять", take_, "green", "yes", true, true)
	else:
		T(W / 2, y + 40, "Выберите ветку, потом бойца", D.CREAM, 1, 1)
	header(kat.title, func(): go(kat.back))
## герой целиком: три пути, в каждом четыре дороги до вершины. Слева направо от первого повышения к последнему
func _paths(id: String, y: float) -> float:
	var cell := func(u: String, x: float, yy: float) -> void:
		var r := Rect2(x + 17, yy, 42, 42)
		hit(Rect2(x, yy - 2, 76, 66), cat_tap.bind(u))
		D.slot(ui, u, r)
		if kat.pick == u:
			ui.draw_rect(r.grow(1), D.GOLD, false, 2)
		D.para(ui, x + 1, yy + 45, 74, D.units[u].name, D.GOLD if kat.pick == u else D.CREAM, 1, true, 2)
	cell.call(id, 5.0, y)
	T(84, y + 10, "Начало пути", D.GOLD)
	D.para(ui, 84, y + 24, 228, "Ниже три дороги. Слева направо: от первого повышения к вершине.", D.DIM)
	y += 76
	for a in D.kids_of(id):
		T(W / 2, y, D.units[a].name, D.GOLD, 1, 1)
		y += 16
		var at := y
		cell.call(a, 5.0, y)
		for b in D.kids_of(a):
			var by := y
			var hb: int = maxi(1, D.kids_of(b).size())
			_twig(63.0, at + 21, 99.0, by + 21)
			cell.call(b, 82.0, by)
			for c in D.kids_of(b):
				_twig(140.0, by + 21, 176.0, y + 21)
				cell.call(c, 159.0, y)
				for d in D.kids_of(c):
					_twig(217.0, y + 21, 253.0, y + 21)
					cell.call(d, 236.0, y)
				y += 70
			if D.kids_of(b).is_empty():
				y += 70 * hb
		y += 8
	return y - 54
func _twig(x0: float, y0: float, x1: float, y1: float) -> void:
	var m := roundf((x0 + x1) / 2)
	for r in [Rect2(x0 + 1, y0 - 1, m - x0, 2), Rect2(m, minf(y0, y1) - 1, 2, absf(y1 - y0) + 2), Rect2(m, y1 - 1, x1 - m - 1, 2)]:
		ui.draw_rect(r, Color("8a7350"))
func cat_tap(id: String) -> void:
	if kat.pick == id:
		take_()
	else:
		kat.pick = id
func take_() -> void:
	if D.units.has(kat.pick):
		var f: Callable = kat.fn
		go(kat.back)
		f.call(kat.pick)

# ================================================================ любая битва
var WHERE: Array = [""] + Field.KIND.keys()  # пусто — случайное место
const READY := [["Паладин", 0], ["Лучница", 1], ["Маг", 2], ["Скелет", 3]]
func s_setup() -> void:
	scenery(0.62)
	var y = TOP + 50
	for side in 2:
		var l: Array = fight.foe if side == 0 else fight.me
		panel(Rect2(4, y, 312, 150))
		T(14, y + 10, "Враги" if side == 0 else "Ваш отряд", D.RED if side == 0 else D.BLUE)
		T(W - 14, y + 10, "%d из 8" % l.size(), D.DIM, 1, 2)
		for i in 8:
			slot_edit(l, i, Rect2(14 + i % 4 * 52, y + 24 + i / 4 * 58, 48, 48), side)
		btn(Rect2(226, y + 24, 82, 32), "Случайно", func(): roll(l), "wood", "dice")
		btn(Rect2(226, y + 60, 82, 32), "Убрать", func(): l.clear(), "stone", "no")
		btn(Rect2(226, y + 96, 82, 32), "Сильнее", func(): grow_(l), "gold", "up")
		y += 156
	T(W / 2, y + 2, "Готовые враги", D.GOLD, 1, 1)
	y += 15
	for i in 4:
		btn(Rect2(6 + i * 78, y, 74, 32), READY[i][0], func(): fight.foe.assign(S.FOES[i].army), "red")
	y += 38
	fight.kind = posmod(fight.kind, WHERE.size())
	btn(Rect2(6, y, 44, 34), "", func(): fight.kind -= 1, "stone", "left")
	btn(Rect2(54, y, 212, 34), "Случайное место" if fight.kind == 0 else Field.KIND[WHERE[fight.kind]].name, func(): fight.kind += 1, "green")
	btn(Rect2(270, y, 44, 34), "", func(): fight.kind += 1, "stone", "right")
	y += 42
	btn(Rect2(42, minf(y, H - BOT - 50), 236, 44), "В бой", start_free, "red", "battle", fight.me.size() > 0 and fight.foe.size() > 0, true)
	header("Битва", func(): go("menu"))
func slot_edit(l: Array, i: int, r: Rect2, side: int) -> void:
	if i < l.size():
		D.slot(ui, l[i], r, Color.WHITE, "slot_red" if side == 0 else "slot_2")
		hit(r, func(): slot_menu(l, i))
		return
	D.nine(ui, "slot_0", r, Color(0.7, 0.7, 0.8))
	if i == l.size():
		D.ico(ui, "plus", r.position.x + 24, r.position.y + 24)
		hit(r, func(): catalog("Кого взять?", "setup", func(id): l.append(id)))
func slot_paint(y: float, l: Array, i: int) -> void:
	if i < l.size():
		D.idle(ui, l[i], Vector2(W / 2, y + 66), 1.1 * D.slim(l[i]))
func slot_menu(l: Array, i: int) -> void:
	modal = {title = "Боец", ph = 76.0, paint = slot_paint.bind(l, i), text = D.units[l[i]].name, btns = [["Заменить", func(): catalog("На кого?", "setup", func(id): l[i] = id), "wood", "hire"], ["Подробнее", func(): unit_info(l[i]), "wood", "eye"], ["Убрать", func(): modal = {}; l.remove_at(i), "red", "no"]]}
func roll(l: Array) -> void:
	var all: Array = D.units.keys().filter(func(i): return shelf(D.units[i]) in BRANCHES and D.units[i].branch != "hero" and D.units[i].tier >= 1)
	l.clear()
	for i in 6:
		l.append(all.pick_random())
func grow_(l: Array) -> void:
	for i in l.size():
		var k = D.kids_of(l[i])
		if k.size():
			l[i] = k.pick_random()
func start_free() -> void:
	var k: String = WHERE[posmod(fight.kind, WHERE.size())]
	if k == "":
		k = Field.KIND.keys().pick_random()
	var t := Color.WHITE
	for v in S.FOES:
		if v.army == fight.foe:
			t = v.tint
	battle(fight.me, fight.foe, {field = k, tint = t, title = Field.KIND[k].name}, free_end)
func free_end(win: bool, b: Battle) -> void:
	if S.opt.is_empty():
		return
	result(win, b, ["Ходов: %d" % b.hist.size(), "Уцелело ваших: %d" % b.men.filter(func(e): return e.ally and not e.ill).size()], [["Ещё раз", func(): modal = {}; start_free(), "red", "battle"], ["К выбору", func(): leave_arena(); modal = {}; go("setup"); Snd.play("title_nordic_wist"), "stone", "back"]])

# ================================================================ бои похода
## какое поле у какого места; одно и то же место всегда выглядит одинаково
const FIELDS := {nook = "glade", den = "camp", cairn = "grave", hollow = "glade", hermit = "glade", ring = "glade", gates = "scourt", throne = "hall", castle = "court", gate = "court", town = "village", village = "village", church = "village", tavern = "village", mill = "farm", field = "farm", camp = "camp", tower = "cliff", shrine = "glade", lair = "cave", graves = "grave", dungeon = "crypt", mine = "mine", hut = "swamp", dragon = "lava", hydra = "mire", cross = "forest"}
## road — бой не в самом месте, а там, где стоит герой
const VALE := {nook = "vwood", den = "vwood", cairn = "vbones", hollow = "vwood", hermit = "vcave", ring = "vstones", gates = "vgate", throne = "vthrone", castle = "vyard", town = "vcamp", village = "vcamp", tavern = "vcamp", mill = "vcamp", field = "vcamp", camp = "varena", tower = "vale", shrine = "vstones", lair = "vcave", graves = "vstones", dungeon = "vbones", mine = "vquarry", hut = "vsnow", cross = "vale"}
## поле в долине великанов: у каждого места своё, рядом видна сама постройка
func opts_vale(i: int, road: bool) -> Dictionary:
	var n: Dictionary = S.map.nodes[i]
	var p: Vector2 = S.hero_pos() if road else n.p
	var k: String = VALE.get(n.kind, "vale")
	if road or n.kind == "cross":
		k = "vale" if around(p, "vwood") in ["meadow", "cliff"] else "vwood"
		if road and S.ground.road(p) and S.map.river.any(func(q): return q.distance_to(p) < 60):
			k = "vbridge"
	elif "forge" in n.art:
		k = "vforge"
	elif "nest" in n.art:
		k = "vquarry"
	if S.lord(i) and not road:
		k = S.Lair.field(S.lord(i))
	elif S.map.snowy(p):
		k = {vyard = "vice", vale = "vsnow", vwood = "vsnow", vcamp = "vsnow", vbridge = "vsnow", vquarry = "vsnow"}.get(k, k)
	var o = {field = k, seed = absi(hash([S.g.seed, i, road, S.g.day if road else 0])) % 1000000 + 1, tiny = false, gold = 99999 if S.rich() else S.g.gold, title = n.name}
	if not road and Field.KIND[k].has("back"):
		o.house = n.art
	return o
func opts_for(i: int, road := false) -> Dictionary:
	if S.map.vale:
		return opts_vale(i, road)
	var n: Dictionary = S.map.nodes[i]
	var p: Vector2 = S.hero_pos() if road else n.p
	var cold: bool = S.map.snowy(p)
	var k: String = FIELDS[n.kind]
	if n.kind == "castle" and not road and absi(hash([S.g.seed, i])) % 5 < 2:
		k = "hall"  # часть замков берут уже внутри
	if road or n.kind == "cross":
		k = "forest" if S.map.autumn(p) < 0.35 else "autumn"
		if road:
			var way: bool = S.ground.road(p)
			if not way:
				k = around(p, k)
			for q in S.map.river:
				if way and q.distance_to(p) < 60:
					k = "bridge"
	if S.lord(i) and not road:
		k = S.Lair.field(S.lord(i))
	if cold:
		if k == "court":
			k = "scourt"
		elif k in ["forest", "autumn", "village", "meadow", "farm", "cliff", "glade"]:
			k = "snow"
	var o = {field = k, seed = absi(hash([S.g.seed, i, road, S.g.day if road else 0])) % 1000000 + 1, tiny = false, gold = 99999 if S.rich() else S.g.gold, title = n.name}
	if n.kind in ["village", "town", "church", "tavern", "mill", "field"]:
		o.house = S.map.look(i, S.g.places[i].owner)
	o.tiny = n.r >= MapGen.ROWS - 1 and o.seed % 8 == 0
	return o
## в стороне от тропинки поле боя такое, какая земля вокруг: у гор уступы, на открытом месте луг
func around(p: Vector2, k: String) -> String:
	var trees := 0
	for q in S.map.props:
		if absf(q[2] - p.y) < 110 and absf(q[1] - p.x) < 110:
			if "peak" in q[0]:
				return "cliff"
			trees += int(D.land.has(q[0]) and D.land[q[0]][3] > 24)
	return "meadow" if trees < 14 else k
func fight_place(i: int, road := false) -> void:
	if S.alive().is_empty():
		say("Некому драться", true)
		return
	var v: Dictionary = S.besieger(i)
	if v.size():
		fight_siege(v)
		return
	var g: Array = S.g.places[i].guard
	var o = opts_for(i, road and S.map.nodes[i].kind != "cross" and not S.lord(i))
	o.hurt = S.hurt(S.g.places[i])
	if S.lord(i):
		o.lord = S.lord(i)
		o.music = "boss_strength_of_the_titans"
	S.rows()
	o.wolves = pack_near(o.field, g)
	battle(S.alive(), g, o, func(w, b):
		if w and not quick and b.parting and b.parting.id == S.Vale.GATE[0]:
			await gate_scene()
		place_end(w, b, i))
## ключ выходит из руки стража и отпирает врата. Пока идёт сцена, на экране нет ни одной кнопки
const Parting := preload("res://scripts/parting.gd")
var part_t := 0.0
func gate_scene() -> void:
	part_t = now
	go("parting")
	Snd.ui("village_gate", 0.01)
	for q in Parting.LOUD:
		get_tree().create_timer(q[0]).timeout.connect(func(): Snd.rec(q[1]))
	get_tree().create_timer(8.3).timeout.connect(func(): Snd.ui("village_gate", 1.0))
	while now - part_t < Parting.GATE:
		await get_tree().process_frame
	go("battle")
func s_parting() -> void:
	var t := now - part_t
	Parting.gate(ui, t, W, H, OX, S.hero().id)
	var l := "Страж врат пал" if t < 3.0 else "Ключ поднимается к замку" if t < Parting.NEAR[0] else "Ключ поворачивается, засовы отходят" if t < Parting.NEAR[1] else "Врата великанов открыты"
	T(W / 2, H - 46, l, D.CREAM, 1, 1)
	if t < 0.5 or t > Parting.GATE - 0.5:
		ui.draw_rect(Rect2(-OX, 0, W + 2 * OX, H), Color(0.03, 0.03, 0.07, 1 - t / 0.5 if t < 0.5 else 1 - (Parting.GATE - t) / 0.5))
## ночью в лесу и на лугу на шум боя изредка сбегаются волки: примерно каждый десятый бой
func pack_near(field: String, foes: Array) -> int:
	if not S.night() or not field in ["forest", "autumn", "meadow", "glade"] or S.chase.beast(foes) or randf() >= 0.1:
		return 0
	return clampi(1 + S.alive().size() / 2, 2, 4)
func fight_foe(v: Dictionary, _from := -1) -> void:
	if v.get("siege") and S.besieger(v.node).size():
		fight_siege(v)
		return
	if S.alive().is_empty():
		say("Некому драться", true)
		return
	var o = opts_for(S.g.node, S.out())
	o.hurt = S.hurt(v)
	if S.out():
		o.title = "Бой в поле" if not S.ground.road(S.hero_pos()) else "Бой на дороге"
	if v.has("k"):
		o.tint = S.FOES[v.k].tint
		o.flee = not trapped(v)
		o.music = "boss_strength_of_the_titans"
	S.rows()
	o.wolves = pack_near(o.field, v.army)
	battle(S.alive(), v.army, o, func(w, b): foe_end(w, b, v))

## все, кто был в бою: и живые, и павшие, и ушедшие с поля
func everyone(b: Battle) -> Array:
	var l: Array = b.men + b.fallen
	var gone = b.get("left_list")
	if gone is Array:
		for e in gone:
			if not e in l:
				l.append(e)
	return l
## отряд сам ушёл с поля, и герой ушёл с ним
func ran(b: Battle) -> bool:
	return b != null and b.get("fled") == true and not fell
## итоги боя для отряда. town — в этом месте была охрана, lord — разбит злодей: там чаще находят вещи
func after(win: bool, b: Battle, foes: Array, town := false, lord := false) -> Array:
	var L: Array = []
	loot = []
	var died := []
	var back := 0
	var bet: Array = S.bet() if foes.size() >= 3 else []
	if not S.rich():
		S.g.gold = b.gold
	var fled: bool = not win and b.get("fled") == true
	fell = false
	for e in everyone(b):
		if e.man.is_empty():
			if e.tamed and e.ally and not e.dead and win:
				if S.g.squad.size() < 12:
					S.add(e.id)
					L.append("В отряде новый зверь: " + e.u.name)
				else:
					L.append("Отряд полон, зверь ушёл в лес: " + e.u.name)
			continue
		# бой проигран — погибли все. Отряд ушёл — погиб тот, кто остался на поле
		var dead: bool = e.dead or not win and not (fled and e.get("left") == true)
		e.man.hp = 0 if dead else clampi(e.hp, 1, e.man.max)
		e.man.xp += int(e.xp * (0.5 if fled else 1.0) * S.hard().gain)  # ушёл с поля: половина опыта, иначе выгодно драться и убегать
		e.man.might = 0
		if dead and e.man.hero:
			fell = true
			e.man.hp = 1
		elif dead:
			died.append(e.man.name)
			back += S.strip_all(e.man)
	if win:
		S.g.wins += 1
		var gold = roundi(S.loot(foes) * S.hard().gain * (1.0 + (0.25 if S.handy("Торг") else 0.0) + S.best({s_shut_korol_vorov = 0.15})))
		if fell:
			L.append("Герой пал: без добычи")
		elif not S.rich():
			if bet:
				var won: int = mini(bet[2], roundi(S.g.gold * bet[0] * bet[1]))
				S.earn(won)
				L.append("Ставка сыграла: +%d" % won)
			S.earn(gold)
			L.append("Золото: +%d" % gold)
		if not fell and randf() < 0.4:
			var it: String = ["heal", "heal", "might", "rise"].pick_random()
			S.g.items[it] += 1
			loot.append(S.POTIONS[it][3])
			L.append("Найдено: " + S.POTIONS[it][0])
		if not fell and randf() < (1.0 if lord else 0.45 if town else 0.2):
			var it: String = S.Items.roll(lord, "", S.kinds(), 4 if lord else S.spoils(foes))
			S.stash(it)
			loot.append(S.Items.icon(it))
			L.append("Найдена вещь: " + S.Items.ITEMS[it].n)
	elif bet and not S.rich():
		var lost := roundi(S.g.gold * bet[0])
		S.pay(lost)
		L.append("Ставка сгорела: −%d" % lost)
	if died.size() and (win or fled):
		L.append(("Пали: " if win else "Остались на поле: ") + ", ".join(died))
	if back:
		L.append("Вещи павших вернулись в сумку: %d" % back)
	var up = S.g.squad.filter(func(f): return f.hp > 0 and S.ready_up(f)).size()
	if up and not S.rich():
		L.append("Готовы к повышению: %d" % up)
	return L
func back_to_map() -> void:
	leave_arena()
	modal = {}
	go("map")
	map_music()
	world.refresh()
	S.save()
## бой не выигран. Ушли сами вместе с героем — ничего больше не теряем.
## Иначе герой приходит в себя дома: 1 ОЗ, половины золота нет, но есть зелье воскрешения
func lose(b: Battle, L: Array = []) -> void:
	if ran(b):
		L.append("Отряд ушёл с поля")
		return
	for f in S.g.squad:  # кто был в лагере, в бою не участвовал и жив
		if f.hero:
			f.hp = 1
		elif not f.camp and b == null:
			f.hp = 0
			S.strip_all(f)
	if not S.rich():
		var half: int = S.g.gold / 4 if S.g.day <= 3 else S.g.gold - S.g.gold / 2  # в первые дни прощают больше
		S.g.gold -= half
		L.append("Герой очнулся дома: 1 ОЗ, потеряно золота %d" % half)
	else:
		L.append("Герой очнулся дома: 1 ОЗ")
	if S.g.items.rise <= 0:
		S.g.items.rise = 1
		L.append("Вам дали зелье воскрешения")
	var home: int = S.map.start
	for i in S.g.places.size():
		if S.g.places[i].owner == 1 and S.map.nodes[i].kind == "castle":
			home = i
	S.stand(home)
	S.g.calm = S.time() + 1.5
	place = -1
	follow = true
	world.route = []
	world.pick = -1
## место зачищено: охраны нет, замок, город или рудник теперь ваш
func clear_place(i: int, L: Array) -> void:
	if S.perched(i):
		S.drake_off(i)
		L.append("Дракон улетает в далёкие земли")
	elif S.map.nodes[i].kind == "gates":
		L.append("Ключ от врат ваш: Долина великанов открыта")
	elif S.map.nodes[i].kind == "throne":
		L.append("Дорога на Олимп свободна")
	elif S.lord(i) != "":
		S.hydra_off(i)
		L.append("Гидра уходит на дно топи")
	S.clear_boss(i)
	if S.map.nodes[i].kind in S.TAKE:
		S.g.places[i].owner = 1
		S.own_look(i)
		Snd.ui("castle_captured", 0.9)
		L.append("Место теперь ваше")
## бой не выигран, но зря не прошёл: павшие враги не вернутся, раненые останутся ранеными
func beaten(e: Dictionary, b: Battle, L: Array) -> void:
	var n: int = S.maim(e, everyone(b))
	var k := roundi(S.worn(e) * 100)
	if n or k < 95:
		L.append("Враги потеряли бойцов: %d, у остальных здоровья %d%%" % [n, k] if n else "Враги ранены: здоровья осталось %d%%" % k)
func place_end(win: bool, b: Battle, i: int) -> void:
	var boss: String = S.lord(i)
	var L = after(win, b, S.g.places[i].guard, S.map.nodes[i].kind != "cross", boss != "")
	if win and boss and not fell and not S.rich():
		S.earn(S.Lair.LORD[boss].gold)
		L.append("Сокровища логова: +%d" % S.Lair.LORD[boss].gold)
	if win and S.map.nodes[i].kind in ["den", "cairn"] and not S.took(i) and not fell:
		S.g.places[i].took = true
		prize(i, L, 2 if S.map.nodes[i].kind == "den" else 0)
	if win:
		clear_place(i, L)
		S.hush(S.map.nodes[i].p, 120, 3)
	if win and S.map.nodes[i].kind == "cross":
		result(win, b, L, [["На карту", back_to_map, "green", "map"]])
	elif win:
		if world.leaving():  # сначала показываем, как хозяин уходит, войти можно потом
			result(win, b, L, [["На карту", back_to_map, "green", "map"]])
		else:
			result(win, b, L, [["Войти", func(): back_to_map(); enter(i), "green", "yes"]])
	else:
		beaten(S.g.places[i], b, L)
		lose(b, L)
		result(win, b, L, [["На карту", func(): back_to_map(); back_off(i) if ran(b) else null, "wood", "map"]])
func foe_end(win: bool, b: Battle, v: Dictionary) -> void:
	S.g.erase("caught")
	var L = after(win, b, v.army, false, v.has("k"))
	var at := -1
	if win and v.has("home"):
		S.g.packs.erase(v)
		S.g.places[v.home].quiet = maxf(S.g.places[v.home].get("quiet", 0.0), S.time() + 3)
		S.hush(S.foe_pos(v), 120, 3)
	elif win:
		L.append("%s %s" % [S.title(v), S.past(v, "повержен", "повержена")])
		at = S.foe_falls(v)
		if at >= 0:
			clear_place(at, L)
	else:
		beaten(v, b, L)
		lose(b, L)
		if v.has("k"):
			S.chase.calm(v, 8.0)  # победил и доволен: восемь дней не гоняется, иначе одинокого героя бьют снова и снова
	if win and v.has("k") and v.get("boss") and not S.g.won:
		S.g.won = true
		L.append("Север свободен! Поход выигран. Можно гулять дальше")
	if at >= 0 and S.map.nodes[at].p.distance_to(S.hero_pos()) < 200:
		result(win, b, L, [["Войти", func(): back_to_map(); enter(at), "green", "yes"]])
	else:
		result(win, b, L, [["На карту", func(): back_to_map(); retreat(v) if not win and ran(b) else null, "green" if win else "wood", "map"]])

func result(win: bool, b: Battle, L: Array, btns: Array) -> void:
	S.save()
	var l: Array = everyone(b).filter(func(e): return e.ally and not e.ill and not e.by).slice(0, 8)
	var ph := 12.0 + ceili(l.size() / 4.0) * 60
	var found: Array = loot
	loot = []
	modal = {title = "Победа!" if win else "Отступили" if ran(b) else "Поражение", close = false, ph = ph + (42 if found else 0), paint = func(y): res_paint(l, y, not ran(b), ran(b)); loot_paint(found, y + ph), text = "\n".join(L), btns = btns}
## что нашли: значки в ячейках
func loot_paint(l: Array, y: float) -> void:
	for i in l.size():
		var x = W / 2 + (i - (l.size() - 1) / 2.0) * 44
		niche(Rect2(x - 19, y - 2, 38, 38), l[i].trim_prefix("it_"))
		D.ico(ui, l[i], x, y + 17)
## jump — нажатие на бойца со стрелкой ведёт сразу в прокачку
func res_paint(l: Array, y: float, jump := false, half := false) -> void:
	for i in l.size():
		var e: Battle.F = l[i]
		var r = Rect2(48 + i % 4 * 57, y + 6 + i / 4 * 60, 44, 44)
		var gone: bool = e.dead if e.man.is_empty() or e.man.get("hero", false) else e.man.hp <= 0
		D.slot(ui, e.id, r, Color.WHITE if not gone else Color(0.45, 0.4, 0.5))
		if gone:
			D.ico(ui, "skull", r.position.x + 22, r.position.y + 22)
		if e.man and S.at(e.man) >= 0 and can_rise(e.man):
			D.ico(ui, "up", r.end.x - 7, r.position.y + 8 + sin(now * 5) * 1.5, 0.75)
			if jump:
				hit(r.grow(3), func(): back_to_map(); to_up(e.man))
		T(r.position.x + 22, r.end.y + 2, "+%d опыта" % (int(e.xp * 0.5) if half else e.xp), D.BROWN, 1, 1, false)

func s_battle() -> void:
	if bt:
		battle_paint()
