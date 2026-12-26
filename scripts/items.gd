extends RefCounted
## Вещи, которые надевают на бойцов. У каждого три места: оружие, защита и сувенир, в каждом одна вещь.
## Бой сам прибавляет bonus(f.items) к числам бойца. Картинки значков рисуют tools/ui.py и tools/gear.py (i_it_...).

const SLOTS := ["weapon", "armor", "charm"]
const SLOT_NAME := {weapon = "Оружие", armor = "Защита", charm = "Сувенир"}
const SHAPE := {weapon = "sword", armor = "shield", charm = "ring"}  # чей силуэт виден на пустом месте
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
	boots = {slot = "charm", n = "Сапоги скорохода", price = 180, move = 1}}
const KEYS := {hp = "ОЗ", atk = "атака", def = "броня", ini = "инициатива", move = "ход"}

## что надето на это место, пусто — ничего
static func worn(ids: Array, slot: String) -> String:
	for id in ids:
		if ITEMS[id].slot == slot:
			return id
	return ""
## раскладывает надетое по местам: [что остаётся, что лишнее]. Раньше можно было надеть три щита
static func fit(ids: Array) -> Array:
	var keep: Array = []
	var rest: Array = []
	for id in ids:
		(keep if worn(keep, ITEMS[id].slot) == "" else rest).append(id)
	return [keep, rest]
## порядок в сумке: оружие, защита, сувениры, внутри дорогие впереди
static func before(a: String, b: String) -> bool:
	var i := SLOTS.find(ITEMS[a].slot)
	var j := SLOTS.find(ITEMS[b].slot)
	return ITEMS[a].price > ITEMS[b].price if i == j else i < j

## сколько всего прибавляют вещи
static func bonus(ids: Array) -> Dictionary:
	var b := {hp = 0, atk = 0, def = 0, ini = 0, move = 0}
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
	return ", ".join(l)
## случайная вещь: дешёвые чаще. best — трофей получше, от злодея
static func roll(best := false, slot := "") -> String:
	var l: Array = ITEMS.keys().filter(func(id): return (not best or ITEMS[id].price >= 90) and (slot == "" or ITEMS[id].slot == slot))
	var sum := 0.0
	for id in l:
		sum += 1.0 / ITEMS[id].price
	var r := randf() * sum
	for id in l:
		r -= 1.0 / ITEMS[id].price
		if r <= 0:
			return id
	return l[-1]
