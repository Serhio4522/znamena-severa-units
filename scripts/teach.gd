extends RefCounted
## Обучение первого похода. Каждый шаг: на каком экране, когда показать, что подсветить и что сказать.
## Шаг с act ждёт, пока игрок сам нажмёт на светлую рамку: всё остальное в это время не нажимается.
## Что уже показано, лежит в S.g.teach. Нет такого ключа — похода с обучением нет, подсказки молчат.

static var cur := {}      # шаг на экране, пусто — подсказки нет
static var since := 0     # когда он появился: случайное второе нажатие его не закроет
static var before := {}   # показанное до похода, на экране выбора героя
static var list: Array = []

static func book(m) -> Variant:
	if m.scr == "hero":
		return before if S.opt.get("teach", true) and not m.creative else null
	return S.g.teach if m.scr in ["map", "place", "squad", "up", "goals", "battle"] and S.g.has("teach") else null

static func start() -> void:
	S.opt.teach = false  # следующий поход уже без подсказок, если их не включить снова
	S.save_opt()
	S.g.teach = {}
	S.stash("sword")  # на нём учимся надевать вещи
static func stop(m) -> void:
	if m.scr == "hero":
		S.opt.teach = false
		S.save_opt()
	S.g.erase("teach")
	cur = {}
	m.say("Обучение выключено. Вернуть: шестерёнка на карте")
static func done(m, id: String) -> void:
	var b: Variant = book(m)
	if b != null:
		b[id] = 1
	cur = {}

# ---------------------------------------------------------------- что подсветить
static func hole(m, s: Dictionary) -> Rect2:
	var at: Variant = s.get("at")
	if at == null:
		return Rect2()
	if at is Callable:
		return at.call(m)
	for k in m.marks:
		if k == at or str(k).begins_with(at):
			return m.marks[k]
	return Rect2()
static func man_box(m, e) -> Rect2:
	var p: Vector2 = m.scr_of(m.bt.pos_of(e))
	return Rect2(p - Vector2(28, 40), Vector2(56, 62))
static func prey(m) -> Variant:
	var b = m.bt
	for q in b.men:
		if b.foe(q, b.cur) and not q.dead and not q.gone and not b.unseen(q) and b.can_hit(b.cur) and b.hit_from(b.cur, q, b.way) != null:
			return q
	return null
static func calm(m) -> bool:  # на карте: стоим, окон и карточек нет
	return not m.world.walking and m.world.pick < 0 and not m.world.leaving()
static func turn(m, n := 1) -> bool:  # в бою: ход нашего бойца, и он у него не раньше n-го
	return m.bt.cur != null and int(m.bt.cur.turns) >= n
static func ready(f: Dictionary) -> bool:
	return f.hp > 0 and not S.rich() and S.ready_up(f)

static func steps() -> Array:
	return [
	# ---- выбор героя
	{id = "h1", scr = "hero", free = true, title = "Ваш герой", at = func(m): return Rect2(8, m.TOP + 318, 304, 92), text = "Нажмите на портрет, чтобы посмотреть каждого. Паладин крепкий, ему проще всего в первый раз. Герой всегда с вами: если он падёт в бою, он поднимется с одним очком здоровья."},
	{id = "h2", scr = "hero", title = "Что значат значки", at = func(m): return m.marks.get("stats", Rect2()), text = "Сердце: здоровье. Меч: сила удара. Щит: сколько урона гасит броня. Молния: кто ходит раньше. Перо: ловкость, с ней легче увернуться. Сапог: сколько клеток проходит за ход. Лук: как далеко бьёт."},
	{id = "h3", scr = "hero", free = true, title = "Сложность", at = func(m): return Rect2(6, m.TOP + 478, 308, 54), text = "Играете впервые? Возьмите «Лёгкую»: враги слабее, а золота и опыта больше."},
	{id = "h4", scr = "hero", title = "В путь", at = "В поход", act = true, text = "Выбрали героя? Тогда нажмите «В поход»."},
	# ---- карта, самое начало
	{id = "m1", scr = "map", title = "Добро пожаловать!", when = calm, text = "Вы ведёте отряд по Северу. Дерётесь, получаете золото и опыт, нанимаете новых бойцов и делаете их сильнее. Главный злодей сидит в замке на севере. К нему пока рано: начнём с малого."},
	{id = "m2", scr = "map", title = "Золото", when = calm, at = func(m): return Rect2(2, m.TOP + 3, 120, 32), text = "Слева ваше золото. Рядом, сколько прибудет или убудет за день. Бойцам надо платить каждый день. Не заплатите три дня подряд, и самый дорогой уйдёт."},
	{id = "m3", scr = "map", title = "Время", when = calm, at = func(m): return Rect2(124, m.TOP + 3, 104, 32), text = "Время идёт, пока отряд шагает или спит. Вы стоите, и время стоит. Думайте сколько хотите."},
	{id = "m4", scr = "map", title = "Глаз и шестерёнка", when = calm, at = func(m): return Rect2(m.W - 84, m.TOP + 1, 82, 40), text = "Глаз возвращает карту к вашему герою. Шестерёнка: выйти, выключить звук или это обучение. Игра сохраняется сама."},
	{id = "m5", scr = "map", title = "Ваш отряд", when = calm, at = "Отряд", act = true, text = "С вами уже идут Крестьянин и Пастух, а в сумке лежит меч. Нажмите «Отряд»."},
	# ---- отряд
	{id = "s1", scr = "squad", title = "Кто где стоит", at = func(m): return Rect2(8, m.TOP + 65, 210, 138), text = "Верхний ряд выходит в бой впереди, нижний позади. Крепких ставьте вперёд, стрелков назад. Чтобы переставить бойца, потяните его пальцем."},
	{id = "s2", scr = "squad", title = "Лагерь", at = func(m): return Rect2(221, m.TOP + 50, 94, 150), text = "Здесь запасные. В бой они не идут и просят за день на четверть меньше. Перетащите сюда того, кого хотите поберечь."},
	{id = "s3", scr = "squad", title = "Сколько бойцов держать", at = func(m): return Rect2(7, m.TOP + 200, 306, 36), text = "Шесть бойцов обходятся как обычно. За седьмого и восьмого платите гораздо больше. Чем тяжелее отряд, тем медленнее он идёт по карте."},
	{id = "s4", scr = "squad", title = "Здоровье и опыт", at = "bars", text = "Красная полоса: здоровье. Жёлтая: опыт, он приходит за бои. Когда жёлтая заполнится, над бойцом загорится зелёная стрелка, и его можно повысить."},
	{id = "s5", scr = "squad", title = "Три места для вещей", at = "worn", text = "У каждого бойца три места: оружие, защита и сувенир. Вещи находят в боях и покупают в лавках. Цвет рамки показывает, насколько вещь редкая."},
	{id = "s6", scr = "squad", title = "Наденем меч", at = "bag0", act = true, when = func(m): return m.bag_pick.is_empty() and S.g.bag.size() > 0, text = "Это ваша сумка. Нажмите на меч."},
	{id = "s7", scr = "squad", title = "Ещё раз", at = "bag_on", act = true, when = func(m): return m.bag_pick.size() > 0 and not m.bag_pick.get("of"), text = "Строка выше говорит, что даёт вещь. Нажмите на меч ещё раз, и боец его возьмёт. А можно просто потянуть вещь пальцем на бойца. Снять: так же, два нажатия на надетую вещь."},
	{id = "s8", scr = "squad", title = "Зелья", at = "potions", text = "«Лечение» возвращает здоровье сразу. «Сила» усиливает удар на один бой. «Оживить» поднимает павшего. Пьёт тот боец, который сейчас выбран наверху."},
	{id = "s9", scr = "squad", title = "Назад на карту", at = "i:back", act = true, when = func(m): return not S.g.teach.has("m6"), text = "Стрелка в углу всегда возвращает назад. Нажмите её."},
	# ---- деревня
	{id = "m6", scr = "map", title = "Зайдём в деревню", when = calm, at = "Войти", act = true, text = "Втроём воевать трудно. Вы стоите у родной деревни. Нажмите «Войти»."},
	{id = "p1", scr = "place", title = "Новые бойцы", at = "hires", act = true, text = "Здесь нанимают. На карточке здоровье, сила удара и плата за день, внизу цена найма. Нажмите на бойца, чтобы узнать о нём больше."},
	{id = "p2", scr = "modal", title = "Нанять или нет", at = func(m): return both(m, "Нанять", "Закрыть"), act = true, text = "Хватает золота, и боец нравится? Нажмите «Нанять». Нет, тогда «Закрыть» и посмотрите других."},
	{id = "p3", scr = "place", title = "Ночлег", at = "Ночлег", text = "Ночлег лечит весь отряд до конца, но проходит ночь. В местах, которые стали вашими, он бесплатный."},
	{id = "p4", scr = "place", title = "Лавка", at = "shop", text = "Здесь продают зелья и вещи. Нажмите на товар, чтобы прочитать о нём. От одного нажатия золото не уйдёт: сначала откроется окно."},
	{id = "p5", scr = "place", title = "Займите это место", at = "Занять", text = "Врагов тут нет. Нажмите «Занять», и место станет вашим: каждый день будет приносить золото."},
	{id = "p6", scr = "place", title = "В дорогу", at = "На карту", act = true, when = func(m): return not S.g.teach.has("m7"), text = "Одного-двух новых бойцов для начала хватит. Оставьте золота на плату отряду. Теперь обратно: «На карту»."},
	# ---- первые шаги
	{id = "m7", scr = "map", title = "Как ходить", when = calm, text = "Коснитесь места или просто земли, и отряд пойдёт туда. По дороге быстрее. Тёмное вокруг ещё не разведано: подойдите, и оно откроется. Карту двигают одним пальцем, приближают двумя."},
	{id = "m8", scr = "map", title = "С кем драться", when = func(m): return m.world.pick >= 0 and not m.world.walking and m.hostile(m.world.pick) and S.sees(S.map.nodes[m.world.pick].p), at = func(m): return Rect2(2, m.H - m.BOT - 160, 316, 102), text = "Место держит враг. Справа сказано, сколько там бойцов и сильнее ли они вас. «Слабее» и «равный» вам по силам. От тех, кто сильнее, пока держитесь подальше."},
	{id = "m9", scr = "map", title = "Цели и привал", when = func(m): return calm(m) and S.g.wins > 0, at = func(m): return Rect2(107, m.H - m.BOT - 60, 209, 58), text = "«Цели»: кого надо победить и где он сидит. «Привал»: отряд спит до утра и возвращает четверть здоровья. Пока вы спите, враги ходят."},
	{id = "f1", scr = "place", title = "Здесь враг", when = func(m): return m.hostile(m.place), at = "В бой", text = "Наверху написано, сильнее он вас или слабее. Уверены, тогда «В бой». Нет, тогда «Отступить»: отряд отойдёт, никто не пострадает."},
	{id = "f2", scr = "modal", title = "Встреча с врагом", when = func(m): return m.modal.get("ph", 0.0) > 90, at = "В бой", text = "Враг рядом. В окне видно, кто в его отряде и сильнее ли он. Есть кнопка «Отступить», значит, можно уйти без боя. Если её нет, вас догнали, и драться придётся."},
	# ---- бой
	{id = "b1", scr = "battle", title = "Чей сейчас ход", at = func(m): return Rect2(-m.OX, 0, m.W + 2 * m.OX, m.TOP + m.TAPE), text = "Бойцы ходят по очереди. В середине тот, кто ходит сейчас, справа те, кто за ним. Синяя рамка: ваш. Красная: враг."},
	{id = "b2", scr = "battle", title = "Идти", at = func(m): return man_box(m, m.bt.cur).grow_individual(78, 72, 78, 40).intersection(Rect2(3, m.TOP + m.TAPE + 4, 314, m.H - m.BOT - m.TOP - m.TAPE - 96)), text = "Светлые клетки: докуда боец дойдёт. Нажмите на клетку, и он встанет туда. Нажмёте на своего рядом, и они поменяются местами."},
	{id = "b3", scr = "battle", title = "Бить", act = true, when = func(m): return prey(m) != null, at = func(m): return man_box(m, prey(m)), text = "До этого врага боец достаёт. Нажмите на врага: боец сам подойдёт и ударит. Сначала идти отдельно не надо."},
	{id = "b4", scr = "battle", title = "Кто ходит", at = func(m): return Rect2(2, m.H - m.BOT - 84, 244, 82), text = "Здоровье, сила удара, броня и шаги того, кто ходит. Нажмите на его портрет, и узнаете о нём всё. Значки под полосой: его способности."},
	{id = "b5", scr = "battle", title = "Способность", at = "ability", text = "Золотой значок: нажмите на него, потом на цель. Белое число: через сколько ходов можно снова. Серые значки работают сами. Подержите палец на значке, и прочитаете, что он делает."},
	{id = "b6", scr = "battle", title = "Закончить ход", when = func(m): return turn(m, 2), at = "i:glass", text = "Нечего делать? Песочные часы пропускают ход. Иногда лучше подождать, пока враг подойдёт сам, и ударить первым."},
	{id = "b7", scr = "battle", title = "Бой сам по себе", when = func(m): return turn(m, 2), at = "АВТО", text = "«АВТО»: ваши бойцы дерутся сами. Ещё одно нажатие вернёт управление вам. Кнопка выше ускоряет бой, лупа приближает поле."},
	{id = "b8", scr = "battle", title = "Как отступить", when = func(m): return m.bt.exits.size() > 0 and (turn(m, 3) or m.bt.men.any(func(q): return q.ally and not q.dead and q.hp < q.mx * 0.35)), at = func(m): return door(m), text = "Бой проигран? Нажмите на следы сапог внизу поля, и боец уйдёт. Уводите всех по одному. Кто останется, погибнет. За такой бой дадут половину опыта."},
	# ---- после боя
	{id = "r1", scr = "modal", low = true, title = "После боя", when = func(m): return m.modal.title == "Победа!", text = "В окне ваша добыча: золото, вещи и зелья. Каждый боец получил опыт. Павшего можно поднять зельем «Оживить» на экране отряда."},
	{id = "r2", scr = "modal", low = true, title = "Не беда", when = func(m): return m.modal.title == "Поражение", text = "Такое бывает. Герой уцелел. Подлечитесь, наймите новых бойцов и ищите врагов послабее."},
	{id = "m10", scr = "map", title = "Боец готов вырасти!", when = func(m): return calm(m) and S.g.squad.any(ready), at = "Отряд", act = true, text = "Зелёная стрелка: кто-то набрал опыт. Повышать надо сразу, это самый верный способ стать сильнее. Нажмите «Отряд»."},
	{id = "s10", scr = "squad", title = "Кого повысить", at = "ready", act = true, when = func(m): return not ready(S.g.squad[m.sel]), text = "Вот он, со стрелкой. Нажмите на стрелку над ним."},
	{id = "s11", scr = "squad", title = "Прокачка", at = "Прокачка", act = true, when = func(m): return ready(S.g.squad[m.sel]), text = "Опыт собран. Нажмите «Прокачка»."},
	# ---- прокачка
	{id = "u1", scr = "up", title = "Путь бойца", at = "ups", text = "Боец растёт снизу вверх. Большие карточки: кем он станет сейчас. Маленькие над ними: кем сможет стать потом. Вопросы откроются, когда вы до них дойдёте."},
	{id = "u2", scr = "up", title = "Развилка", at = "cards", when = func(m): return D.kids_of(S.g.squad[m.sel].id).size() > 1, text = func(m): return fork(m)},
	{id = "u3", scr = "up", title = "Что изменится", at = "cards", text = "Слева число сейчас, справа зелёное: сколько станет. Ниже новые способности. Ещё ниже: сколько нужно опыта и как вырастет плата за день. Само повышение золота не стоит."},
	{id = "u4", scr = "up", title = "Выбирайте", at = "cards", act = true, when = func(m): return m.up_pick == "", text = "Нажмите на того, кто нравится. Пока только посмотрим: внизу появится рассказ о нём."},
	{id = "u5", scr = "up", title = "Последний шаг", when = func(m): return m.up_pick != "", at = "cards", text = "Внизу рассказ о том, кого вы выбрали. Нравится: нажмите на ту же карточку ещё раз, и боец повысится. Передумали: нажмите на соседнюю."},
	# ---- то, что случится позже
	{id = "g1", scr = "goals", title = "Кого победить", text = "Одолеете того, кто держит главный замок, и Север ваш. Остальные злодеи ходят по карте, захватывают места и растут вместе с вами. Кнопка «На карте» покажет, где враг."},
	{id = "m11", scr = "map", title = "Злодей рядом", when = func(m): return calm(m) and S.enemies().any(func(v): return S.sees(S.foe_pos(v))), text = "Виден отряд злодея. Он может погнаться за вами. Сильнее вас, тогда уходите подальше, не стойте на пути. Слабее, тогда нападайте сами: добыча богатая."},
	{id = "m12", scr = "map", title = "Отряд ранен", when = func(m): return calm(m) and S.alive().any(func(f): return f.hp < f.max * 0.5), text = "Не идите в бой ранеными. Вылечить можно зельем в отряде, ночлегом в деревне, у лекаря в церкви или городе. Самое простое: «Привал»."},
	{id = "m13", scr = "map", title = "Боец пал", when = func(m): return calm(m) and S.g.squad.any(func(f): return f.hp <= 0), at = "Отряд", text = "Павший ждёт в отряде. Его вернёт зелье «Оживить», оно есть в лавках. Не нужен, тогда отпустите его, и место освободится."},
	{id = "m14", scr = "map", title = "Ночь", when = func(m): return calm(m) and S.night(), text = "Стемнело. Ночью в лесу на шум боя могут сбежаться волки. Хотите переждать, нажмите «Привал»."},
	{id = "m15", scr = "map", title = "Золото тает", when = func(m): return calm(m) and not S.rich() and S.income() < S.wages(), at = func(m): return Rect2(2, m.TOP + 3, 120, 32), text = "Отряд стоит дороже, чем приносит земля. Это не страшно, пока вы побеждаете. Захватывайте хутора, мельницы и шахты: они дают золото каждый день."},
	]

static func both(m, a: String, b: String) -> Rect2:
	var r := hole(m, {at = a})
	var q := hole(m, {at = b})
	return r.merge(q) if r.has_area() and q.has_area() else Rect2()
static func door(m) -> Rect2:
	var p: Vector2 = m.scr_of(m.bt.door_at(m.bt.exits[mini(1, m.bt.exits.size() - 1)]))
	return Rect2(p - Vector2(50, 24), Vector2(100, 48))
## развилку объясняем на том бойце, который сейчас перед игроком
static func fork(m) -> String:
	var t := "Дорог несколько, а выбрать можно одну. Потом её не поменять, поэтому не спешите.\n"
	var ks: Array = D.kids_of(S.g.squad[m.sel].id).slice(0, 3)
	var top := func(k: String, q: String) -> bool: return ks.all(func(o): return o == k or D.units[o][q] < D.units[k][q])
	for k in ks:
		var v: Dictionary = D.units[k]
		var l: Array = []
		if v.range > 1:
			l.append("бьёт издалека")
		if top.call(k, "hp"):
			l.append("самый крепкий")
		elif top.call(k, "atk"):
			l.append("бьёт сильнее других")
		if top.call(k, "move"):
			l.append("самый быстрый")
		if v.ab.size():
			l.append("умеет «%s»" % v.ab[0].n)
		t += "\n%s: %s." % [v.name, ", ".join(l) if l.size() else "крепче, чем сейчас"]
	return t + "\n\nСмотрите, кого вам не хватает: того, кто держит удар, или того, кто бьёт издалека."

# ---------------------------------------------------------------- показ
static func pick(m) -> Dictionary:
	var b: Variant = book(m)
	if b == null or m.carry or m.fade > 0.3:
		return {}
	var s: String = m.scr
	if m.modal:
		s = "modal"
		if not m.page.ready_():  # свиток ещё разворачивается
			return {}
	elif s == "battle" and (m.bt == null or not m.bt.waiting or m.bt.auto or m.bt.cur == null or not m.bt.cur.ally or m.info or m.sel_A.size() or m.bt.parting or m.bt.arc.size() or m.bt.pick_cells.size()):
		return {}
	if list.is_empty():
		list = steps()
	for q in list:
		if q.scr == s and not b.has(q.id) and (not q.has("when") or q.when.call(m)):
			if q.has("at") and not hole(m, q).has_area():
				continue
			return q
	return {}

static func paint(m) -> void:
	var q := pick(m)
	if q.get("id") != cur.get("id"):
		since = Time.get_ticks_msec()
	cur = q
	if q.is_empty():
		return
	var act: bool = q.get("act", false)
	var full := Rect2(-m.OX, 0, m.W + 2 * m.OX, m.H)
	var r := hole(m, q)
	if r.has_area():
		r = r.grow(3).intersection(full)
	var free: bool = q.get("free", false)  # внутри рамки можно нажимать сколько угодно
	m.clip = full
	m.in_modal = true
	# темнота вокруг рамки. Она же ловит все нажатия мимо
	var dark := Color(0.03, 0.02, 0.07, 0.66)
	var l: Array = [full]
	if r.has_area():
		l = [Rect2(full.position, Vector2(full.size.x, r.position.y)), Rect2(full.position.x, r.end.y, full.size.x, full.end.y - r.end.y),
			Rect2(full.position.x, r.position.y, r.position.x - full.position.x, r.size.y), Rect2(r.end.x, r.position.y, full.end.x - r.end.x, r.size.y)]
	var ok := func(): if Time.get_ticks_msec() - since > 350: done(m, q.id)
	if act:
		for h in m.hits:
			if h.fn.is_valid() and r.has_point(h.r.get_center()):
				var was: Callable = h.fn
				h.fn = func(): done(m, q.id); was.call()
	for p in l:
		if p.has_area():
			m.ui.draw_rect(p, dark)
			if act or free:
				m.block(p)
	if m.scr == "battle" and act and not m.modal:  # на поле кнопок нет: нажатие уходит самому бою
		var c: Vector2 = r.get_center()
		m.hits.append({r = r, fn = func(): done(m, q.id); m.empty_tap(c), hold = Callable(), key = Vector2(-7, -7)})
	if not act:
		if not free:
			m.hits.append({r = full, fn = ok, hold = Callable(), key = Vector2(-8, -8)})
		m.main_fn = ok
	else:
		m.main_fn = Callable()
	# карточка: там, где свободнее
	var text: String = q.text.call(m) if q.text is Callable else q.text
	var n: int = D.lines(text, 268).size()
	var h := 44.0 + n * 11 + 42
	var y: float = (m.H - h) / 2
	if q.get("low", false):
		y = m.H - m.BOT - h - 30
	if r.has_area():
		var low: float = m.H - m.BOT - r.end.y
		y = r.end.y + 18 if low > h + 24 else r.position.y - h - 18 if r.position.y - m.TOP > h + 22 else m.H - m.BOT - h - 6 if low > r.position.y - m.TOP else m.TOP + 6.0
		var a := 0.5 + 0.5 * sin(m.now * 5)
		for k in 3:
			m.ui.draw_rect(r.grow(k), Color("fff0a8").lerp(Color("ffb830"), a) if k < 2 else D.INK, false, 1.0)
		var up: bool = y > r.position.y  # стрелка смотрит на рамку со стороны карточки
		var p := Vector2(r.get_center().x, r.end.y + 9 + a * 3 if up else r.position.y - 9 - a * 3)
		if absf(y - r.end.y) > 12 or not up:
			m.ui.draw_set_transform(p, 0.0 if up else PI)
			D.ico(m.ui, "up", 0, 0, 0.9)
			m.ui.draw_set_transform(Vector2.ZERO)
	y = roundf(clampf(y, m.TOP + 4, m.H - m.BOT - h - 4))
	var box := Rect2(12, y, 296, h)
	m.panel(box)
	if act or free:
		m.block(box)
	D.head(m.ui, m.W / 2, y + 9, q.title)
	m.P(26, y + 36, 268, text, D.CREAM, 1)
	y += h - 40
	m.btn(Rect2(22, y, 120, 28), "Без обучения", func(): stop(m), "stone")
	if act:
		m.btn(Rect2(178, y, 120, 28), "Пропустить", func(): done(m, q.id), "wood")
	else:
		m.btn(Rect2(178, y, 120, 28), "Понятно", ok, "green", "yes")
