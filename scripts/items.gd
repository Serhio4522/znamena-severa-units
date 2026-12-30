extends RefCounted
## Вещи, которые надевают на бойцов. У каждого три места: оружие, защита и сувенир, в каждом одна вещь.
## Бой сам прибавляет bonus(f.items) к числам бойца. Картинки рисует tools/wares.py (x_it_...), рамки по редкости — tools/frames.py.
## who — кто это носит: без него люди, а у зверей, духов и машин вещи свои.
## boss — в лавках и простой добыче не бывает, только у боссов и главных злодеев. rank — ступень вручную, без неё по цене. Всё, что лечит, не ниже добротной.
## R — особая сила: такое же правило боя, как у способностей (battle.gd, has и on_hit), t — она же словами.

const SLOTS := ["weapon", "armor", "charm"]
const SLOT_NAME := {weapon = "Оружие", armor = "Защита", charm = "Сувенир"}
const SHAPE := {weapon = "sword", armor = "shield", charm = "ring"}  # чей силуэт виден на пустом месте
const KINDS := {
	beast = {name = "звериные вещи", slot = {weapon = "Когти и клыки", armor = "Броня зверя", charm = "Ошейник"}, shape = {weapon = "b_claws", armor = "b_barding", charm = "b_collar"}},
	spirit = {name = "вещи духов", slot = {weapon = "Проклятие", armor = "Саван", charm = "Память"}, shape = {weapon = "g_chain", armor = "g_shroud", charm = "g_candle"}},
	machine = {name = "части для машин", slot = {weapon = "Снаряды", armor = "Обшивка", charm = "Механизм"}, shape = {weapon = "m_stone", armor = "m_plates", charm = "m_gear"}}}
const STACK := ["leech", "thorns", "dodge", "counter", "iron", "windy", "mend", "beast", "wounded", "pierce", "medic", "drain"]  # складываются со своей такой же способностью
const ITEMS := {
	dagger = {slot = "weapon", n = "Кинжал", price = 60, atk = 2, ini = 1},
	spear = {slot = "weapon", n = "Длинное копьё", price = 85, atk = 3, ini = 1},
	sword = {slot = "weapon", n = "Острый меч", price = 90, atk = 4},
	mace = {slot = "weapon", n = "Шипастая булава", price = 115, atk = 5},
	axe = {slot = "weapon", n = "Боевой топор", price = 150, atk = 7, ini = -1},
	great = {slot = "weapon", n = "Двуручный меч", price = 210, atk = 9, ini = -2},
	quilt = {slot = "armor", n = "Стёганка", price = 45, hp = 8},
	helm = {slot = "armor", n = "Железный шлем", price = 60, def = 1, hp = 6},
	shield = {slot = "armor", n = "Дубовый щит", price = 80, def = 2},
	cloak = {slot = "armor", n = "Плащ странника", price = 80, hp = 10, ini = 1},
	tower = {slot = "armor", n = "Башенный щит", price = 140, def = 4, ini = -1},
	mail = {slot = "armor", n = "Кольчуга", price = 160, def = 3, hp = 8, ini = -1},
	plate = {slot = "armor", n = "Латный нагрудник", price = 230, def = 5, hp = 10, ini = -2},
	gloves = {slot = "charm", n = "Рукавицы ловкача", price = 65, ini = 2},
	clover = {slot = "charm", n = "Четырёхлистник", price = 70, hp = 6, ini = 1},
	fang = {slot = "charm", n = "Волчий клык", price = 75, atk = 2, ini = 1},
	amulet = {slot = "charm", n = "Рунный оберег", price = 100, def = 1, hp = 8},
	ring = {slot = "charm", n = "Кольцо жизни", price = 110, hp = 18},
	horn = {slot = "charm", n = "Боевой рог", price = 120, atk = 2, hp = 6, ini = 1},
	plume = {slot = "charm", n = "Перо жар-птицы", price = 140, ini = 3},
	boots = {slot = "charm", n = "Сапоги скорохода", price = 180, move = 1},
	# со своей силой
	venom = {slot = "weapon", n = "Отравленный клинок", price = 170, atk = 2, t = "Яд: 4 урона за ход, 2 хода", R = {on = 1, st = [["poison", 2, {flat = 4}]]}},
	stiletto = {slot = "weapon", n = "Гранёный стилет", price = 180, atk = 1, ini = 1, t = "Не замечает 30% брони", R = {pierce = 0.3}},
	silver = {slot = "weapon", n = "Серебряный меч", price = 190, atk = 3, t = "По нежити и духам +40%", R = {smite = 0.4}},
	fell = {slot = "weapon", n = "Драконье копьё", price = 210, atk = 3, t = "По огромным врагам +35%", R = {fell = 0.35}},
	frost = {slot = "weapon", n = "Ледяная секира", price = 230, atk = 4, t = "Враг мёрзнет: −1 ход", R = {on = 1, st = [["frost", 1, {move = -1}]]}},
	vamp = {slot = "weapon", boss = 1, n = "Клинок вампира", price = 240, atk = 3, t = "Лечит на 20% от удара", R = {leech = 0.2}},
	flame = {slot = "weapon", boss = 1, n = "Пламенный меч", price = 260, atk = 3, t = "Поджигает врага", R = {on = 1, st = [["fire", 1, {burn = 1}]]}},
	thunder = {slot = "weapon", boss = 1, n = "Громовой молот", price = 280, atk = 5, ini = -1, t = "15% оглушить ударом", R = {stun = [0.15, 0.08]}},
	scythe = {slot = "weapon", n = "Коса жнеца", price = 240, atk = 5, ini = -1, t = "По раненым +25%", R = {wounded = 0.25}},
	dawn = {slot = "weapon", boss = 1, n = "Клинок рассвета", price = 400, atk = 6, t = "По нежити и духам +30%, лечит 4% ОЗ в начале хода", R = {smite = 0.3, mend = 0.04}},
	leech = {slot = "weapon", n = "Жало пиявки", price = 165, atk = 2, t = "Лечит на 12% от удара", R = {leech = 0.12}},
	flail = {slot = "weapon", n = "Кистень", price = 185, atk = 4, ini = -1, t = "Удар отбрасывает на клетку", R = {shove = 1}},
	jacket = {slot = "armor", n = "Куртка следопыта", price = 170, hp = 8, t = "Стрелы бьют на 30% слабее", R = {windy = 0.3}},
	robe = {slot = "armor", n = "Ряса лекаря", price = 190, hp = 6, t = "Лечит 5% ОЗ в начале хода", R = {mend = 0.05}},
	belt = {slot = "armor", n = "Пояс знахаря", price = 160, hp = 8, t = "Любое лечение помогает ему на 40% сильнее", R = {medic = 0.4}},
	mirror = {slot = "armor", n = "Зеркальный щит", price = 210, def = 2, t = "Магия бьёт на 35% слабее", R = {spell = 0.35}},
	shadow = {slot = "armor", n = "Плащ теней", price = 220, hp = 6, t = "Уклонение +12%", R = {dodge = 0.12}},
	spikes = {slot = "armor", n = "Шипастый доспех", price = 230, def = 3, ini = -1, t = "Возвращает 25% удара вблизи", R = {thorns = 0.25}},
	guard = {slot = "armor", n = "Щит стража", price = 240, def = 2, t = "Первый удар в бою не проходит", R = {open = [["block", 0, {block = 1}]]}},
	scales = {slot = "armor", boss = 1, n = "Драконья чешуя", price = 330, def = 4, hp = 12, t = "Огонь не жжёт", R = {fireproof = 1}},
	titan = {slot = "armor", boss = 1, n = "Латы Северного короля", price = 420, def = 5, hp = 14, t = "Возвращает 15% удара вблизи", R = {thorns = 0.15}},
	flask = {slot = "charm", n = "Фляга живой воды", price = 125, rank = 1, hp = 4, t = "Лечит 3% ОЗ в начале хода", R = {mend = 0.03}},
	chalice = {slot = "charm", n = "Чаша монаха", price = 190, hp = 6, t = "Убил врага: лечит себя на 20% ОЗ", R = {drain = 0.2}},
	cleats = {slot = "charm", n = "Сапоги горца", price = 150, def = 1, t = "Его нельзя сдвинуть с места", R = {solid = 1}},
	quiver = {slot = "charm", n = "Охотничий колчан", price = 175, ini = 1, t = "По раненым +20%", R = {wounded = 0.2}},
	purse = {slot = "charm", n = "Кошель мародёра", price = 130, ini = 1, t = "+6 золота за каждого убитого", R = {loot = 6}},
	badge = {slot = "charm", n = "Знак храбреца", price = 140, hp = 8, t = "Он и соседи не боятся страха", R = {brave = 1}},
	rage = {slot = "charm", n = "Череп берсерка", price = 200, atk = 1, t = "Чем меньше ОЗ, тем злее: до +30%", R = {anger = [0.25, 0.1, 0.3]}},
	mark = {slot = "charm", n = "Печать мести", price = 210, def = 1, t = "Отвечает 30% на удар вблизи", R = {counter = 0.3}},
	eagle = {slot = "charm", n = "Орлиный глаз", price = 230, ini = 1, range = 1, t = "Стрелкам и магам дальность +1"},
	troll = {slot = "charm", boss = 1, n = "Сердце тролля", price = 250, hp = 8, t = "Лечит 7% ОЗ в начале хода", R = {mend = 0.07}},
	phoenix = {slot = "charm", boss = 1, n = "Пепел феникса", price = 420, hp = 4, t = "Раз за бой встаёт с 35% ОЗ", R = {reborn = [1, 0.35]}},
	crown = {slot = "charm", boss = 1, n = "Корона павшего короля", price = 390, atk = 3, hp = 10, t = "Он и соседи не боятся страха", R = {brave = 1}},
	# звери и чудовища
	b_claws = {who = "beast", slot = "weapon", n = "Железные когти", price = 90, atk = 4},
	b_tusk = {who = "beast", slot = "weapon", n = "Кованый бивень", price = 190, atk = 4, t = "Удар отбрасывает на клетку", R = {shove = 1}},
	b_venom = {who = "beast", slot = "weapon", n = "Ядовитые клыки", price = 160, atk = 2, t = "Яд: 4 урона за ход, 2 хода", R = {on = 1, st = [["poison", 2, {flat = 4}]]}},
	b_blood = {who = "beast", slot = "weapon", n = "Кровавый клык", price = 220, atk = 3, t = "Лечит на 20% от укуса", R = {leech = 0.2}},
	b_barding = {who = "beast", slot = "armor", n = "Кожаная попона", price = 80, hp = 14},
	b_plates = {who = "beast", slot = "armor", n = "Звериные латы", price = 170, def = 4, hp = 4, ini = -1},
	b_spikes = {who = "beast", slot = "armor", n = "Шипы на хребет", price = 190, def = 2, t = "Возвращает 25% удара вблизи", R = {thorns = 0.25}},
	b_hide = {who = "beast", slot = "armor", n = "Шкура древнего медведя", price = 230, hp = 14, t = "Лечит 5% ОЗ в начале хода", R = {mend = 0.05}},
	b_collar = {who = "beast", slot = "charm", n = "Ошейник вожака", price = 110, atk = 2, ini = 2},
	b_bell = {who = "beast", slot = "charm", n = "Охотничий бубенец", price = 150, ini = 2, t = "По раненым +20%", R = {wounded = 0.2}},
	b_honey = {who = "beast", slot = "charm", n = "Миска мёда", price = 130, rank = 1, hp = 6, t = "Лечит 3% ОЗ в начале хода", R = {mend = 0.03}},
	b_paw = {who = "beast", slot = "charm", n = "Лапа рыси", price = 180, move = 1},
	b_moon = {who = "beast", slot = "charm", n = "Лунный камень", price = 210, hp = 6, t = "Чем меньше ОЗ, тем злее: до +30%", R = {anger = [0.25, 0.1, 0.3]}},
	b_heart = {who = "beast", slot = "charm", boss = 1, n = "Сердце древнего зверя", price = 340, atk = 2, hp = 14, t = "Лечит 5% ОЗ в начале хода", R = {mend = 0.05}},
	# духи
	g_chain = {who = "spirit", slot = "weapon", n = "Гремящие цепи", price = 90, atk = 4},
	g_frost = {who = "spirit", slot = "weapon", n = "Могильный холод", price = 190, atk = 2, t = "Враг мёрзнет: −1 ход", R = {on = 1, st = [["frost", 1, {move = -1}]]}},
	g_grief = {who = "spirit", slot = "weapon", n = "Чаша скорби", price = 220, atk = 3, t = "Лечит на 20% от удара", R = {leech = 0.2}},
	g_shroud = {who = "spirit", slot = "armor", n = "Старый саван", price = 80, hp = 14},
	g_veil = {who = "spirit", slot = "armor", n = "Вуаль тумана", price = 200, hp = 6, t = "Уклонение +12%", R = {dodge = 0.12}},
	g_seal = {who = "spirit", slot = "armor", n = "Печать покоя", price = 210, def = 2, t = "Магия бьёт на 35% слабее", R = {spell = 0.35}},
	g_lamp = {who = "spirit", slot = "charm", n = "Блуждающий фонарь", price = 180, move = 1},
	g_censer = {who = "spirit", slot = "charm", n = "Кадило памяти", price = 130, rank = 1, hp = 5, t = "Лечит 3% ОЗ в начале хода", R = {mend = 0.03}},
	g_candle = {who = "spirit", slot = "charm", n = "Неугасимая свеча", price = 220, ini = 1, t = "Лечит 6% ОЗ в начале хода", R = {mend = 0.06}},
	g_glass = {who = "spirit", slot = "charm", n = "Треснувшее зеркало", price = 210, ini = 1, t = "Отвечает 30% на удар вблизи", R = {counter = 0.3}},
	g_crown = {who = "spirit", slot = "charm", n = "Корона мертвеца", price = 400, atk = 2, t = "Раз за бой встаёт с 35% ОЗ", R = {reborn = [1, 0.35]}},
	# машины
	m_stone = {who = "machine", slot = "weapon", n = "Кованые ядра", price = 120, atk = 5},
	m_pitch = {who = "machine", slot = "weapon", n = "Горшки со смолой", price = 230, atk = 2, t = "Поджигает врага", R = {on = 1, st = [["fire", 1, {burn = 1}]]}},
	m_core = {who = "machine", slot = "weapon", n = "Руническое ядро", price = 300, atk = 5, t = "15% оглушить ударом", R = {stun = [0.15, 0.08]}},
	m_hide = {who = "machine", slot = "armor", n = "Мокрые шкуры", price = 190, hp = 14, t = "Огонь не жжёт", R = {fireproof = 1}},
	m_plates = {who = "machine", slot = "armor", n = "Железная обшивка", price = 150, def = 3, hp = 10},
	m_tools = {who = "machine", slot = "charm", n = "Сумка механика", price = 160, hp = 8, t = "Чинит 4% ОЗ в начале хода", R = {mend = 0.04}},
	m_gear = {who = "machine", slot = "charm", n = "Точный механизм", price = 180, ini = 2, range = 1, t = "Дальность +1"}}
## редкость: простая, добротная, со своей силой — редкая, чудесная или легендарная
const RANK := ["Простая", "Добротная", "Редкая", "Чудесная", "Легендарная"]
const RANK_COL := [Color("d8c8b0"), Color("8edc7c"), Color("7cb8ff"), Color("cf9cff"), Color("ffd65c")]
static func rank(id: String) -> int:
	var it: Dictionary = ITEMS[id]
	return it.rank if it.has("rank") else int(it.price >= 100) if not it.has("t") else 2 if it.price < 200 else 3 if it.price < 250 else 4
const KEYS := {hp = "ОЗ", atk = "атака", def = "броня", ini = "инициатива", move = "ход"}

## чьи вещи носит этот боец
static func kind(unit: String) -> String:
	var b: String = D.units[unit].branch
	return b if KINDS.has(b) else "man"
static func suits(id: String, unit: String) -> bool:
	return ITEMS[id].get("who", "man") == kind(unit)
static func no_word(id: String, unit: String) -> String:
	var k := kind(unit)
	if k == "man":
		return "%s это не носит: это %s" % [D.units[unit].name, KINDS[ITEMS[id].who].name]
	return "%s такое не носит, нужны %s" % [D.units[unit].name, KINDS[k].name]
static func shape(unit: String, slot: String) -> String:
	var k := kind(unit)
	return SHAPE[slot] if k == "man" else KINDS[k].shape[slot]
## название места у этого бойца
static func place_word(unit: String, slot: String) -> String:
	var k := kind(unit)
	return "Место: " + (SLOT_NAME if k == "man" else KINDS[k].slot)[slot].to_lower()
static func hint(unit: String) -> String:
	var k := kind(unit)
	return "Три места: оружие, защита и сувенир. Нажмите на вещь или на место." if k == "man" else "Обычные вещи этому бойцу не подходят, есть свои: %s." % KINDS[k].name
## что это за вещь, для лавки
static func title(id: String) -> String:
	var it: Dictionary = ITEMS[id]
	return RANK[rank(id)] + " вещь. " + SLOT_NAME[it.slot] if not it.has("who") else RANK[rank(id)] + " вещь. " + {beast = "Для зверей и чудовищ", spirit = "Для духов", machine = "Для машин"}[it.who]
## правила боя от надетых вещей, каждый раз новые: бой их меняет
static func rules(ids: Array) -> Array:
	var l := []
	for id in ids:
		if ITEMS.has(id) and ITEMS[id].has("R"):
			var q: Dictionary = ITEMS[id].R.duplicate(true)
			q.m = "pass"
			l.append(q)
	return l

## что надето на это место, пусто — ничего
static func worn(ids: Array, slot: String) -> String:
	for id in ids:
		if ITEMS[id].slot == slot:
			return id
	return ""
## раскладывает надетое по местам: [что остаётся, что лишнее]. Раньше можно было надеть три щита
## и меч на волке: такое тоже уходит в сумку
static func fit(ids: Array, unit := "") -> Array:
	var keep: Array = []
	var rest: Array = []
	for id in ids:
		(keep if worn(keep, ITEMS[id].slot) == "" and (unit == "" or suits(id, unit)) else rest).append(id)
	return [keep, rest]
## порядок в сумке: оружие, защита, сувениры, внутри дорогие впереди
static func before(a: String, b: String) -> bool:
	var i := SLOTS.find(ITEMS[a].slot)
	var j := SLOTS.find(ITEMS[b].slot)
	return ITEMS[a].price > ITEMS[b].price if i == j else i < j

## сколько всего прибавляют вещи
static func bonus(ids: Array) -> Dictionary:
	var b := {hp = 0, atk = 0, def = 0, ini = 0, move = 0, range = 0}
	for id in ids:
		if ITEMS.has(id):
			for k in b:
				b[k] += int(ITEMS[id].get(k, 0))
	return b
static func icon(id: String) -> String:
	return "it_" + id
## «+4 атака, −1 инициатива»
static func words(id: String) -> String:
	var l: Array = []
	for k in KEYS:
		var v: int = ITEMS[id].get(k, 0)
		if v:
			l.append("%s%d %s" % ["+" if v > 0 else "−", absi(v), KEYS[k]])
	var s := ", ".join(l)
	return s + (". " if s else "") + ITEMS[id].t if ITEMS[id].has("t") else s
## случайная вещь: чем выше ступень, тем реже. boss — трофей с босса или злодея, такие больше нигде не взять
## kinds — для кого: люди, звери, духи, машины
## top — самая высокая ступень, какая может выпасть
const OFTEN := [1.0, 1.0, 0.7, 0.18, 0.06]
static func roll(boss := false, slot := "", kinds := ["man"], top := 4) -> String:
	var l: Array = ITEMS.keys().filter(func(id): return ITEMS[id].has("boss") == boss and ITEMS[id].get("who", "man") in kinds and (slot == "" or ITEMS[id].slot == slot) and rank(id) <= top)
	var sum := 0.0
	for id in l:
		sum += 1.0 if boss else OFTEN[rank(id)]
	var r := randf() * sum
	for id in l:
		r -= 1.0 if boss else OFTEN[rank(id)]
		if r <= 0:
			return id
	return l[-1]
