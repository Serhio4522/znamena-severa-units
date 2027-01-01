extends Node
## Поход: отряд, золото, дни, места на карте, злодеи. Всё состояние лежит в словаре g, он же сохраняется.

var SAVE := "user://pohod.json"
var SETS := "user://settings.json"
const POTIONS := {heal = ["Зелье лечения", "Возвращает бойцу 60% ОЗ.", 25, "potion_heal"], might = ["Зелье силы", "+25% атаки бойцу в следующем бою.", 40, "potion_might"], rise = ["Зелье воскрешения", "Поднимает павшего бойца. Работает только вне боя.", 45, "potion_rise"]}
const FOES := [
	{base = "hero_paladin", name = "Паладин", tint = Color(0.99, 0.9, 0.9), col = Color("e0604e"), army = ["hero_paladin_vershitel", "op_sotnik", "ce_rytsar_ordena", "ce_rytsar_ordena", "ce_rytsar_ordena", "op_gvardeets", "ce_tselitel"]},
	{base = "hero_luchnik", name = "Лучница", tint = Color(0.9, 0.95, 0.99), col = Color("8a8aa8"), army = ["hero_luchnik_skorostrel", "snayper", "lesnoy_strelok", "lesnoy_strelok", "op_alebardist", "op_alebardist", "op_kopeyshchik"]},
	{base = "hero_mag", name = "Маг", tint = Color(0.92, 0.99, 0.92), col = Color("6fc46a"), army = ["hero_mag_kamen", "piromant", "stuzhnik", "stuzhnik", "shaman", "op_strazhnik", "op_strazhnik", "op_strazhnik"]},
	{base = "hero_skelet", name = "Скелет", tint = Color(0.96, 0.9, 0.99), col = Color("b98cf0"), army = ["hero_skelet_sklep", "kostyanoy_latnik", "kostyanoy_latnik", "kostyanoy_latnik", "kostyanoy_strelok", "kostyanoy_strelok"]}]
const HIRE := {castle = ["luchnik", "op_opolchenets", "kr_kuznets"], town = ["op_opolchenets", "kupets", "s_shut_ulichny_shut", "kr_kuznets"], village = ["kr_krestyanin", "pa_pastukh", "lov_zverolov", "ce_poslushnik", "kr_oborvanets"], church = ["ce_poslushnik", "ce_lekar", "ce_khramovnik"], tavern = ["s_shut_ulichny_shut", "kupets", "ub_nayomnik"], camp = ["ub_nayomnik", "lov_zverolov", "op_kopeyshchik", "pa_kochevnik", "kr_oborvanets"], hut = ["uchenik_kolduna", "ogonyok"], graves = []}
const INCOME := {castle = 30, mine = 20, town = 12, mill = 8, field = 6, village = 5}
const TAKE := ["castle", "town", "village", "church", "tavern", "camp", "tower", "gate", "mine", "mill", "field"]  # после победы место становится вашим
const Ground := preload("res://scripts/ground.gd")
const Chase := preload("res://scripts/chase.gd")
const Items := preload("res://scripts/items.gd")
const Names := preload("res://scripts/names.gd")
const Lair := preload("res://scripts/lair.gd")
const Lord := preload("res://scripts/villain.gd")
const Mind := preload("res://scripts/mind.gd")
const Vale := preload("res://scripts/vale.gd")  # Долина великанов
const TRICK := {castle = 0.9, gate = 0.8, town = 0.7, camp = 1.0, tower = 0.6, village = 0.5, church = 0.5, dungeon = 0.5, cairn = 0.5, den = 0.5}  # как часто охрана места умеет приём вдвоём (scripts/mind.gd)
static var TRICK_ON := true  # проверки выключают
const Nooks := preload("res://scripts/nooks.gd")
const GOODS := {nook = [5, 5], town = [1, 5], castle = [2, 5], tavern = [1, 4], church = [1, 3]}  # сколько вещей лежит в лавке: у каждого места своё число от и до, mix()
const ROW := 4  # мест в ряду отряда
# ---- золото: все числа в одном месте. Содержание каждого бойца лежит в units.json (wage). Проверка: bash tools/run.sh --gold
const HOME := 10  # родная деревня даёт герою каждый день
const PURSE := [6, 10, 16, 24, 36]  # сколько в день приносит купец по тирам
const AID := {schetovod = 20, investor = 35, glavny_investor = 60}  # сверх того, пока он в строю
const CUT := {schetovod = 0.15, investor = 0.3, glavny_investor = 0.5}  # на столько меньше содержание
const LOOT := [10, 0.28]  # добыча с каждого побеждённого: столько и такая доля его цены найма
const FREE := 6  # столько бойцов обходятся как обычно
const EXTRA := 12  # не меньше стольких золотых в день за каждого сверх шести
const MORE := 0.2  # и не меньше такой доли содержания всего отряда
const CAMP := 0.75  # боец в лагере просит такую долю обычного

var g := {}
var map: MapGen
var ground: Ground  # где можно ходить
# куда герой идёт сейчас. В сохранение не попадает: после загрузки он просто стоит
var trail := PackedVector2Array()  # точки впереди
var dest := -1  # место, к которому идёт, или -1
var flee := false  # уходит от врага: пока не отошёл, не ловят
var chase := Chase.new()  # кто за кем гонится
var track: Array = []  # следы за спиной, по ним и отступают
var opt = {sound = true, music = true, speed = 1, shake = true}
var log_: Array = []

# туман войны: открытая земля клетками по 30 точек карты
const FC := 30
var FW: int:  # новые карты шире прежних
	get:
		return (map.W if map else MapGen.OLD_W) / FC
var FH: int:  # долина длиннее Севера
	get:
		return (map.H if map else MapGen.NORTH) / FC
var fog := PackedByteArray()
var fog_new := true  # карте пора обновить картинку тумана
var now := PackedByteArray()  # что видно прямо сейчас
var now_new := true
var looked := [Vector2.INF, 0.0]

func fog_reset() -> void:
	fog = PackedByteArray()
	fog.resize(FW * FH)
	fog_new = true
	now = PackedByteArray()
	now.resize(FW * FH)
	looked = [Vector2.INF, 0.0]
## открыть круг земли
func reveal(p: Vector2, r: float) -> void:
	var c = p / FC
	var q = r / FC + 1
	for j in range(maxi(0, int(c.y - q)), mini(FH, int(c.y + q) + 1)):
		for i in range(maxi(0, int(c.x - q)), mini(FW, int(c.x + q) + 1)):
			var v = int(255 * clampf((r - Vector2(i * FC + FC / 2, j * FC + FC / 2).distance_to(p)) / 55.0, 0, 1))
			if fog[j * FW + i] < v:
				fog[j * FW + i] = v
				fog_new = true
## открыта ли эта земля
func lit(p: Vector2) -> bool:
	var i = clampi(int(p.y / FC), 0, FH - 1) * FW + clampi(int(p.x / FC), 0, FW - 1)
	return open_() or fog[i] > 90
## герой осматривает землю вокруг: деревья и горы мешают, вдоль тропинки видно дальше
func gaze() -> void:
	var h := hero_pos()
	var r := sight()
	if h.distance_to(looked[0]) < 11 and looked[1] == r:
		return
	looked = [h, r]
	var far := r / 0.72
	var tall := on_top()
	now.fill(0)
	now_new = true
	for j in range(maxi(0, int((h.y - far) / FC)), mini(FH - 1, int((h.y + far) / FC)) + 1):
		for i in range(maxi(0, int((h.x - far) / FC)), mini(FW - 1, int((h.x + far) / FC)) + 1):
			var p := Vector2((i + 0.5) * FC, (j + 0.5) * FC)
			if p.distance_to(h) > far:
				continue
			var s := ground.gaze(h, p, r, tall)
			if s == INF:
				continue
			var v := int(255 * clampf((r - s) / 55.0, 0, 1))
			var k := j * FW + i
			now[k] = v
			if fog[k] < v:
				fog[k] = v
				fog_new = true
func on_top() -> bool:
	return not out() and map.nodes[g.node].kind == "tower"
## как далеко видит герой
func sight() -> float:
	if on_top():
		return 680.0
	return 215.0 if night() else 300.0
func known(i: int) -> bool:
	return open_() or i in g.chart
## охрана места известна, только если его видели вблизи
func scouted(i: int) -> bool:
	return open_() or i in g.seen
## видно ли это место прямо сейчас
func sees(p: Vector2) -> bool:
	if open_() or p.distance_to(hero_pos()) < sight() * 1.25 and ground.gaze(hero_pos(), p, sight() * 0.9, on_top()) < INF:
		return true
	for i in g.places.size():
		if g.places[i].owner == 1 and map.nodes[i].p.distance_to(p) < 190:
			return true
	return false
## потайное место: что уже взято, лежит в places[i].took
func took(i: int) -> bool:
	return g.places[i].get("took", false)
## мимо лаза: герой замечает просвет между деревьями, один раз
func _hint(h: Vector2) -> void:
	for i in map.nodes.size():
		var n: Dictionary = map.nodes[i]
		if n.has("secret") and not i in g.chart and not g.places[i].get("hint", false) and n.mouth.distance_to(h) < 62:
			g.places[i].hint = true
			say("Между деревьями виден узкий лаз")
## герой осматривается: вызывается на каждом шагу
func look_around() -> void:
	var h = hero_pos()
	var r = sight()
	gaze()
	_hint(h)
	reveal(h, 70)
	for i in map.nodes.size():
		if map.nodes[i].p.distance_to(h) < r * 1.25 and ground.gaze(h, map.nodes[i].p, r - 60, on_top()) < INF:
			if not i in g.chart:
				g.chart.append(i)
				if map.nodes[i].kind != "cross":
					say("Открыто: " + map.nodes[i].name)
			if not i in g.seen:
				g.seen.append(i)
## на развилке видно, куда ведут тропинки
func scout(i: int) -> void:
	look_around()
	for e in map.adj[i]:
		var pts: PackedVector2Array = map.edges[e[1]].pts
		for k in range(0, pts.size(), 5):
			reveal(pts[k], 84)
		reveal(map.nodes[e[0]].p, 128)
		if not e[0] in g.chart:
			g.chart.append(e[0])
func own_look(i: int) -> void:
	reveal(map.nodes[i].p, 230)
	for l in [g.chart, g.seen]:
		if not i in l:
			l.append(i)

func _ready() -> void:
	if FileAccess.file_exists(SETS):
		var o = JSON.parse_string(FileAccess.get_file_as_string(SETS))
		if o is Dictionary:
			opt.merge(o, true)
	gold_words()
	Snd.on = opt.sound
	Snd.music_on = opt.music

## способности вне боя, которые считает этот файл: слова и числа держим рядом
func gold_words() -> void:
	var t := {
		"Торг": "После боя +25% золота. Вещи, зелья и наём на 15% дешевле.",
		"Уход от налогов": "Содержание отряда −15% и +20 золота в день, пока он в строю. Для бойцов в лагере скидка вдвое меньше.",
		"Вложения": "Содержание отряда −30% и +35 золота в день, пока он в строю. Для бойцов в лагере скидка вдвое меньше.",
		"Доля в каждом деле": "Содержание отряда −50% и +60 золота в день, пока он в строю. Для бойцов в лагере скидка вдвое меньше.",
		"Удача": "Шанс 20% нанять бойца, купить зелье или вещь бесплатно.",
		"Большая удача": "Шанс 35% нанять бойца, купить зелье или вещь бесплатно.",
		"Ограниченное предложение": "Среди нанимаемых больше нет новобранцев, только тир I.",
		"Редкий товар": "Среди нанимаемых только тир I, и в каждой лавке на две вещи больше, но не больше пяти.",
		"Ставка": "Сам ставит на вас 20% золота, если врагов трое или больше. Победа приносит половину ставки сверху, до 150 золота. Поражение забирает ставку.",
		"Крупная ставка": "Сам ставит на вас 30% золота, если врагов трое или больше. Победа приносит 70% ставки сверху, до 300 золота. Поражение забирает ставку.",
		"Воровская гильдия": "В лавках на две вещи больше, но не больше пяти. После боя отряд находит +15% золота."}
	for id in D.units:
		var own := "Не требует содержания и приносит %d золота в день, пока он в строю. Первый купец не в счёт шести бойцов." % PURSE[clampi(D.units[id].tier, 0, 4)]
		for A in D.units[id].ab:
			if A.n == "Сам себя кормит":
				A.t = own
			if t.has(A.n):
				A.t = t[A.n]
		if D.units[id].tree == "merchant" and not D.units[id].ab.any(func(A): return A.n == "Сам себя кормит"):
			D.units[id].ab.push_front({n = "Сам себя кормит", t = own, icon = _coin(), st = "old", R = {m = "out"}})
func _coin() -> String:
	return D.units.kupets.ab[0].icon if D.units.kupets.ab.size() else "gold"

## кем игрок уже бывал: в прокачке вместо вопроса виден силуэт. Помнится и в новых походах
func learn(id: String) -> void:
	var l: Dictionary = opt.get_or_add("met", {})
	if not l.has(id):
		l[id] = 1
		save_opt()
func met(id: String) -> bool:
	return opt.get("met", {}).has(id)
func save_opt() -> void:
	FileAccess.open(SETS, FileAccess.WRITE).store_string(JSON.stringify(opt))
## до 1.9.22 великаны, шаманы и мамонты росли с нулевого тира. Кто стал кем в старых сохранениях
const GONE := {velikan = ["zhelezny_velikan", "zhelezny_krushitel", "zhelezny_titan", "ogromny_velikan", "shipasty_gromila", "zadira", "velikan_metatel", "bouler", "metatel_valunov"],
	kostolom = ["stalnoy_titan"], gruda_myshts = ["buyan"], skalolom = ["kamnekat"], mamont = ["mamont_taran", "zhelezny_biven", "kosmaty_mamont"],
	velikan_shaman = ["govoryashchiy_s_kamnyami", "kamenny_shaman", "kostoprav", "bubenshchik", "barabanshchik_voyny", "zovushchiy_veter", "snezhny_shaman"]}
func has_save() -> bool:
	return FileAccess.file_exists(SAVE)
## три места под походы. Первое — прежний файл, поэтому старый поход никуда не делся
const SLOTS := 3
func slot(i: int) -> String:
	var b := SAVE.get_basename().trim_suffix("_dolina")
	for q in ["_2", "_3"]:
		b = b.trim_suffix(q)
	return b + ["", "_2", "_3"][i] + ".json"
## что лежит в каждом месте: пустое место — пустой словарь
func slots() -> Array:
	var out := []
	for i in SLOTS:
		var d := {}
		if FileAccess.file_exists(slot(i)):
			var j := JSON.new()  # битую запись разбираем без крика в журнал
			var o = j.data if j.parse(FileAccess.get_file_as_string(slot(i))) == OK else null
			if o is Dictionary and o.get("squad") is Array and o.squad.size():
				var h: Dictionary = o.squad[0]
				for f in o.squad:
					if f.get("hero"):
						h = f
				var id: String = str(h.id)
				if id.right(1).is_valid_int():  # герои до 1.9 росли без ветки
					id = id.left(id.rfind("_"))
				d = {id = id if D.units.has(id) else "hero_paladin", name = str(h.get("name", "")), day = int(o.get("day", 1)), men = o.squad.size(), gold = int(o.get("gold", 0)), hard = int(o.get("hard", 1)), rich = bool(o.get("creative", false)), when = FileAccess.get_modified_time(slot(i))}
			else:
				d = {bad = true}
		out.append(d)
	return out
## сложность похода: сила врагов, добыча с боёв и то, как часто враг видит ваш замысел
const HARD := [
	{n = "Лёгкая", foe = 0.8, boss = 0.85, gain = 1.25, wit = -0.2, t = "Враги слабее и чаще ошибаются. За бой больше опыта и золота."},
	{n = "Обычная", foe = 1.0, boss = 1.0, gain = 1.0, wit = 0.0, t = "Так задумана игра."},
	{n = "Тяжёлая", foe = 1.2, boss = 1.15, gain = 0.9, wit = 0.15, t = "Отряды врагов сильнее и почти не ошибаются. Добычи чуть меньше."}]
func hard() -> Dictionary:
	return HARD[clampi(int(g.get("hard", 1)), 0, 2)]
func save() -> void:
	if not g.is_empty():
		g.fog = Marshalls.raw_to_base64(fog)
		var f := FileAccess.open(SAVE + ".tmp", FileAccess.WRITE)  # сперва рядом: если запись оборвётся, прежний поход цел
		if f and f.store_string(JSON.stringify(g)):
			f.close()
			if DirAccess.rename_absolute(SAVE + ".tmp", SAVE) == OK:
				return
		FileAccess.open(SAVE, FileAccess.WRITE).store_string(JSON.stringify(g))

func load_game() -> bool:
	if not has_save():
		return false
	var text := FileAccess.get_file_as_string(SAVE)
	for k in GONE:  # облики, которых больше нет
		for id in GONE[k]:
			text = text.replace("\"%s\"" % id, "\"%s\"" % k)
	var o = JSON.parse_string(text.replace("\"kr_goliaf\"", "\"kr_bogatyr\"").replace("\"shut_ulichnyy\"", "\"s_shut_ulichny_shut\"").replace("\"shut_", "\"s_shut_").replace("\"oborvanets\"", "\"kr_oborvanets\""))  # крестьянский Голиаф теперь Богатырь
	if not o is Dictionary or not o.has("seed"):
		return false
	g = o
	for k in ["seed", "day", "gold", "node", "unpaid"]:
		g[k] = int(g[k])
	for f in g.squad:
		for k in ["hp", "xp", "max"]:
			f[k] = int(f[k])
		f.items = f.get("items", []).filter(func(id): return Items.ITEMS.has(id))
		if f.has("row"):
			f.row = int(f.row)
		if f.has("col"):
			f.col = int(f.col)
	for f in g.squad:  # у великанов другие числа, чем были
		if D.units[f.id].branch in D.GIANTS and f.max != D.units[f.id].hp:
			f.hp = clampi(roundi(float(f.hp) / maxf(1, f.max) * D.units[f.id].hp), int(f.hp > 0), D.units[f.id].hp)
			f.max = D.units[f.id].hp
	g.bag = g.get("bag", {})
	for k in g.bag.keys():
		if Items.ITEMS.has(k):
			g.bag[k] = int(g.bag[k])
		else:
			g.bag.erase(k)
	for f in g.squad:  # раньше герой рос без ветки: теперь выбирает её с начала, опыт за пройденное возвращается
		if f.id.begins_with("hero_") and f.id.right(1).is_valid_int():
			var n := int(f.id.right(1))
			f.id = f.id.left(f.id.rfind("_"))
			var c: String = f.id
			for i in n:
				f.xp += need(c)
				c = D.kids_of(c)[0] if D.kids_of(c).size() else c
			f.max = D.units[f.id].hp
			f.hp = mini(f.hp, f.max)
	for f in g.squad:  # раньше можно было надеть три щита: лишнее уходит в сумку
		var c: Variant = f.id  # старый поход: всё, чем боец уже был
		while c and D.units.has(c):
			learn(c)
			c = D.units[c].parent
		var l: Array = Items.fit(f.items, f.id)
		f.items = l[0]
		for id in l[1]:
			g.bag[id] = g.bag.get(id, 0) + 1
	if not g.get("names", false):  # раньше имена были одни на всех
		Names.settle(g.squad)
		g.names = true
	_whole()
	for k in g.items:
		g.items[k] = int(g.items[k])
	if vale() and not gated():  # поход из пробных сборок: долина теперь только в Творчестве, герой возвращается на Север
		for k in LAND:
			g.erase(k)
		g.merge(g.get("other", {}), true)
		g.vale = false
		g.away = 0
		g.erase("other")
		_whole()
		_unfog()
	if g.get("valley", 0) != 2:  # долина стала длиннее: герой ждёт у врат, туман и бродячие шайки заново, захваченное остаётся
		g.valley = 2
		var l: Dictionary = g if vale() else g.get("other", {})
		if l.size():
			l.merge({packs = [], at = [], fog = "", node = 0, seen = [], eyed = []}, true)
	if form() == 2:  # долина стала втрое меньше: герой ждёт у врат на Севере, её места охраняются заново, победа над Вожаком остаётся
		g.form = 3
		var l: Dictionary = g if vale() else g.get("other", {})
		var t := Vale.find(2, "throne")
		if l.get("places", []).size() > t and l.places[t].done:
			g.summit = true
		if vale():
			for k in LAND:
				g.erase(k)
			g.merge(g.get("other", {}), true)
			g.vale = false
			_whole()
			_unfog()
		g.erase("other")
		g.away = 0
	map = MapGen.new(g.seed, vale(), gated(), form())
	if not vale() and g.places.size() > map.nodes.size():  # врат на карте больше нет
		g.places.resize(map.nodes.size())
		if int(g.node) >= map.nodes.size():
			stand(map.start)
	_grow()
	ground = Ground.new(map, door_open())
	_summit()
	twin = {}
	twin_fog = PackedByteArray()
	if not g.has("at"):
		_from_old()
	Lair.mend(self)
	Lord.mend()
	for v in g.foes:
		unstack(v)
	chase = Chase.new()
	for v in enemies():  # после загрузки все сначала успокаиваются
		v.mode = ""
	g.calm = time() + 0.3
	if out() and not ground.open(hero_pos()):  # карта стала другой, и на этом месте теперь дерево
		var p = ground.near(hero_pos(), 200)
		g.at = [p.x, p.y] if p != Vector2.INF else []
	halt()
	track.clear()
	fog_reset()
	_unfog()
	signpost()
	if out():
		look_around()
	else:
		scout(g.node)
	log_.clear()
	return true

## в новой версии мест на карте больше: дописать их в старый поход
func _grow() -> void:
	for i in range(g.places.size(), map.nodes.size()):
		g.places.append({owner = 0, guard = guard(map.nodes[i].kind, i) if held(i) else [], stock = [], day = 0, done = false, bless = 0})
## числа этой карты после чтения из файла: там они все дробные
func _whole() -> void:
	for p in g.places:
		p.owner = int(p.owner)
		p.stock = p.stock.filter(for_hire)  # раньше нанимались великаны и второй тир
		p.goods = p.get("goods", []).filter(func(id): return Items.ITEMS.has(id))
		if p.owner == 1:
			p.guard = []  # в своём месте драться не с кем
	for v in g.foes:
		v.node = int(v.node)
		v.next = int(v.next)
		v.k = int(v.k)
		v.at = v.get("at", [])
	g.packs = g.get("packs", [])
	for v in g.packs:
		v.home = int(v.home)
	for k in ["chart", "seen", "eyed"]:
		g[k] = g.get(k, []).map(func(x): return int(x))
## врата видны на карте с самого начала похода: иначе о долине можно и не узнать
func signpost() -> void:
	var i := gates()
	if vale() or map.nodes[i].kind != "gates":
		return
	reveal(map.nodes[i].p, 150)
	if not i in g.chart:
		g.chart.append(i)
func _unfog() -> void:
	var old = Marshalls.base64_to_raw(g.get("fog", ""))
	if old.size() == fog.size():
		fog = old

# ---------------------------------------------------------------- Долина великанов: вторая карта того же похода
## всё, что у каждой карты своё. Пока герой на одной, другая лежит в g.other и ждёт
## карта без тумана. В Творчестве она открыта сразу, туман там можно вернуть
func open_() -> bool:
	return g.get("clear", g.get("creative", false))
## какой формы карты этого похода: 0 — прежние прямоугольные
func form() -> int:
	return int(g.get("form", 0))
## врата стоят не на верхнем краю, а в горе: соседней карты за ними не видно, герой выходит по ту сторону прохода
func tunnel() -> bool:
	return map.exit != 0 and map.form == 1
## куда от этой карты лежит другая: единичный шаг и где там начало в точках этой карты
func side() -> Vector2:
	if map.cold.x < 0:
		return Vector2(0, 1 if vale() else -1)
	return Vector2(-1 if map.cold.x < map.W / 2.0 else 1, 0)
func over() -> Vector2:
	var o := MapGen.beyond(g.seed, form())
	return -o if vale() else o
## точка уже за краем, на земле соседей
func yonder(p: Vector2) -> bool:
	var s := side()
	return p.y * s.y > (map.H if s.y > 0 else 0) if s.y else p.x * s.x > (map.W if s.x > 0 else 0)
const LAND := ["places", "foes", "packs", "node", "at", "eyed", "chart", "seen", "drake", "hydra", "fog", "clear"]
## врата и долина есть в каждом походе
func gated() -> bool:
	return not g.get("no_gates", false)
func vale() -> bool:
	return g.get("vale", false)
## где на этой карте стоят врата
func spot(id: String) -> int:  # место долины по имени
	return Vale.find(form(), id)
func gates() -> int:
	for i in map.nodes.size():
		if map.nodes[i].kind == "gates":
			return i
	return map.start
## место зачищено насовсем
func clear_boss(i: int) -> void:
	g.places[i].guard = []
	g.places[i].done = true
	if map.nodes[i].kind in ["gates", "throne"]:
		ground.unlock(map)
## проход за троном открыт, если Вожак уже побеждён
func _summit() -> void:
	if vale() and g.places[map.boss].done:
		ground.unlock(map)
## открыт ли проход между Севером и долиной
func door_open() -> bool:
	return vale() or gated() and not hostile(gates())
## вторая половина мира: пока герой на одной карте, край другой виден за вратами. {map, ground}, готовится один раз
var twin := {}
var twin_fog := PackedByteArray()  # что герой уже открыл на той карте
const EDGE := 600  # докуда видно соседнюю карту
const EH := EDGE / FC
## соседнюю карту готовит отдельный поток: иначе телефон замирает на несколько секунд при входе в поход
var twin_job := -1
var twin_box := {}
var twin_key := []
func twin_start() -> void:
	var key := [g.seed, not vale(), form()]
	if twin_job >= 0:
		if twin_key == key:
			return
		WorkerThreadPool.wait_for_task_completion(twin_job)  # это от прошлого похода
	var box := {}
	twin_box = box
	twin_key = key
	twin_job = WorkerThreadPool.add_task(func():
		var m := MapGen.new(key[0], key[1], true, key[2])
		box.ground = Ground.new(m)
		box.map = m)
func twin_ready() -> bool:
	if not gated():
		return false
	if twin.size():
		return true
	twin_start()
	return WorkerThreadPool.is_task_completed(twin_job)
func _exit_tree() -> void:
	if twin_job >= 0:
		WorkerThreadPool.wait_for_task_completion(twin_job)
func other_map() -> MapGen:
	if not gated():
		return null
	if twin.is_empty():
		twin_start()
		WorkerThreadPool.wait_for_task_completion(twin_job)
		twin_job = -1
		twin = twin_box
	if twin_fog.is_empty():
		twin_fog = Marshalls.base64_to_raw(g.get("other", {}).get("fog", ""))
		var n: int = FW * (twin.map.H / FC)
		if twin_fog.size() != n:
			twin_fog = PackedByteArray()
			twin_fog.resize(n)
	return twin.map
## чем ближе край своей карты, тем дальше виден соседний: туман за краем продолжает здешний
func edge_fog(own: PackedByteArray, far := PackedByteArray()) -> PackedByteArray:
	var out := PackedByteArray()
	if side().x:  # полоса сбоку: её строки короткие
		out.resize(FH * EH)
		var right := side().x > 0
		var gate := map.cold.y / FC
		var dy := -int(over().y / FC)
		var fh: int = twin.map.H / FC if twin.size() else 0
		for j in FH:
			var near := own[j * FW + (FW - 1 if right else 0)] * clampf(1.9 - absf(j - gate) / 11.0, 0, 1)
			var jj := j + dy
			for i in EH:
				var d := float(i if right else EH - 1 - i) / EH
				var v := int(near * clampf(1.25 - d * 1.2, 0, 1))
				if far.size() and jj >= 0 and jj < fh:
					v = maxi(v, far[jj * FW + (i if right else FW - EH + i)])
				out[j * EH + i] = v
		return out
	out.resize(FW * EH)
	var row := FH - 1 if vale() else 0
	for j in EH:
		var d := float(j if vale() else EH - 1 - j) / EH
		var from: int = (j if vale() else Vale.high(form()) / FC - EH + j) * FW
		var k := clampf(1.25 - d * 1.2, 0, 1)
		for i in FW:
			out[j * FW + i] = maxi(int(own[row * FW + i] * k), far[from + i] if far.size() else 0)
	return out
## пройти через врата: на Севере всё замирает, пока герой в долине, но захваченные места платят и там и тут
## at — герой переходит пешком и продолжает путь с этой точки, иначе он стоит у врат
func travel(at := Vector2.INF) -> void:
	halt()
	other_map()
	var peek := PackedByteArray() if tunnel() else edge_fog(fog, twin_fog)
	var was := {map = map, ground = ground}
	var turn := side()
	var dy := -int(over().y / FC)
	var rows := FH
	track.clear()
	g.fog = Marshalls.raw_to_base64(fog)
	var away := 0
	for i in g.places.size():
		if g.places[i].owner == 1:
			away += INCOME.get(map.nodes[i].kind, 0)
	var keep := {}
	for k in LAND:
		if g.has(k):
			keep[k] = g[k]
			g.erase(k)
	var back: Dictionary = g.get("other", {})
	g.other = keep
	g.away = away
	g.vale = not vale()
	map = twin.map
	ground = twin.ground if twin.has("ground") else Ground.new(map)
	twin = was
	twin_fog = fog.duplicate()
	chase = Chase.new()
	fog_reset()
	g.merge({places = [], foes = [], packs = [], node = map.start, at = [], eyed = [], chart = [], seen = []}, true)
	if back.is_empty():
		for i in map.nodes.size():
			g.places.append({owner = 0, guard = guard(map.nodes[i].kind, i) if held(i) else [], stock = [], day = 0, done = false, bless = 0})
		if vale() and g.get("summit", false):
			clear_boss(map.boss)
	else:
		g.merge(back, true)
		_whole()
		_grow()
		_unfog()
	var from := FW * (FH - EH) if vale() else 0  # край, который герой видел с той стороны, уже открыт
	if turn.x and peek.size():
		for j in rows:
			if j + dy >= 0 and j + dy < FH:
				for i in EH:
					var k := (j + dy) * FW + (i if turn.x > 0 else FW - EH + i)
					fog[k] = maxi(fog[k], peek[j * EH + i])
	else:
		for i in peek.size():
			fog[from + i] = maxi(fog[from + i], peek[i])
	_summit()
	stand(gates())
	if at != Vector2.INF:
		g.at = [at.x, at.y]
		look_around()
	else:
		scout(g.node)
	g.calm = time() + 0.3
	if back.is_empty():
		add_bands(true)
	save()

## поход из прежних версий: герой был на тропинке между местами, а города стояли без охраны
func _from_old() -> void:
	var n = int(g.get("next", -1))
	g.at = []
	if n >= 0:
		var p = map.along(g.node, n, float(g.get("pos", 0.0)))
		g.at = [p.x, p.y]
	for k in ["next", "pos", "path", "goal", "halt"]:
		g.erase(k)
	for i in g.places.size():
		var p: Dictionary = g.places[i]
		if p.owner != 1 and p.guard.is_empty() and not p.done and i != g.node and held(i):
			p.guard = guard(map.nodes[i].kind, i)

func fresh(hero: String, creative := false, seed := 0, shape := 3, level := 1) -> void:
	seed = seed if seed else randi() % 1000000 + 1
	map = MapGen.new(seed, false, true, shape)
	ground = Ground.new(map, false)
	twin = {}
	twin_fog = PackedByteArray()
	halt()
	track.clear()
	chase = Chase.new()
	g = {form = shape, hard = level, seed = seed, creative = creative, day = 1, tod = 0.05, gold = 150, squad = [], items = {heal = 1, might = 0, rise = 0}, bag = {}, node = map.start, at = [], eyed = [], packs = [], valley = 2, calm = 0.0, unpaid = 0, names = true, places = [], foes = [], won = false, hero = hero, wins = 0, chart = [], seen = []}
	fog_reset()
	g.squad.append(man(hero, true))
	g.squad.append(man("kr_krestyanin"))
	g.squad.append(man("pa_pastukh"))
	for i in map.nodes.size():
		var k: String = map.nodes[i].kind
		g.places.append({owner = 0, guard = guard(k, i) if held(i) else [], stock = [], day = 0, done = false, bless = 0})
	var spots = [map.boss]
	var far: Array = range(map.nodes.size()).filter(func(i): return i != map.boss and map.nodes[i].r <= 3 and map.nodes[i].kind in ["castle", "gate", "cross", "tower", "mine", "camp", "town"])
	far.shuffle()
	spots.append_array(far.slice(0, 3))
	var lords: Array = range(FOES.size()).filter(func(k): return k != Lord.mine())  # злодеи — герои, которых игрок не выбрал
	lords.shuffle()
	for i in mini(3, mini(lords.size(), spots.size())):
		g.foes.append(Lord.make(lords[i], spots[i], i == 0, 0.3 + i * 0.25))
		if map.nodes[spots[i]].kind in INCOME:
			g.places[spots[i]].owner = lords[i] + 2
	add_bands(true)
	scout(g.node)
	signpost()
	log_.clear()
	save()

func man(id: String, hero := false) -> Dictionary:
	var n: String = Names.roll(id, g.get("squad", []).map(func(f): return f.name))
	var u: Dictionary = D.units[id]
	return {id = id, name = n, hp = u.hp, max = u.hp, xp = 0, camp = false, hero = hero, might = 0, items = []}

func hero() -> Dictionary:
	for f in g.squad:
		if f.hero:
			return f
	return g.squad[0]
## место бойца в списке отряда. Сравниваем самих бойцов, а не их числа: бывают двое одинаковых
func at(f: Dictionary) -> int:
	for i in g.squad.size():
		if is_same(g.squad[i], f):
			return i
	return -1
func front() -> Array:
	return g.squad.filter(func(f): return not f.camp)
func camp() -> Array:
	var l: Array = g.squad.filter(func(f): return f.camp)
	seat(l)
	return l
## раздаёт бойцам одного ряда (или лагеря) клетки col, у кого клетки нет или она уже занята. Потом ставит их слева направо
func seat(l: Array) -> void:
	if l.all(func(f): return not f.has("col")):  # старый поход: ряд стоит посередине
		for i in l.size():
			l[i].col = i if l[i].camp else maxi(0, (ROW - l.size()) / 2) + i
		return
	var busy := {}
	for f in l:
		if f.has("col") and not busy.has(f.col):
			busy[f.col] = f
		else:
			f.erase("col")
	for f in l:
		if not f.has("col"):
			for c in ([0, 1, 2, 3] if f.camp else [1, 2, 0, 3]) + range(4, 16):
				if not busy.has(c):
					f.col = c
					busy[c] = f
					break
	l.sort_custom(func(a, b): return a.col < b.col)
## четыре клетки ряда вместе с пустыми: 0 — передний, 1 — задний, 2 — лагерь
func spots(row: int) -> Array:
	var r := [{}, {}, {}, {}]
	for f in camp() if row == 2 else rows()[row]:
		if f.col < ROW:
			r[f.col] = f
	return r
## в каком ряду бойцу место: стрелки, лекари и помощники сзади
func own_row(id: String) -> int:
	return int(D.units[id].range > 1 or D.units[id].role in ["support", "healer"])
## [передний ряд, задний ряд]. Заодно раздаёт места тем, у кого их ещё нет
func rows() -> Array:
	var r := [[], []]
	for f in front():
		var k: int = f.row if f.has("row") else own_row(f.id)
		if r[k].size() >= ROW:
			k = 1 - k
		if r[k].size() >= ROW:
			f.camp = true
			f.erase("col")
			continue
		if f.get("row", k) != k:
			f.erase("col")
		f.row = k
		r[k].append(f)
	seat(r[0])
	seat(r[1])
	return r
## почему бойца f нельзя поставить туда: в лагерь или в ряд row, на место бойца o (или на пустое). Пусто — можно
func shift_no(f: Dictionary, to_camp: bool, row: int, o: Dictionary) -> String:
	if to_camp and f.hero or o and o.hero and f.camp:
		return "Герой всегда в строю"
	if o.is_empty():
		if to_camp and not f.camp and camp().size() >= 4:
			return "В лагере только 4 места"
		if not to_camp and (f.camp or f.row != row) and rows()[row].size() >= ROW:
			return "Ряд полон"
	return ""
## col — на какую клетку ряда; на занятой бойцы меняются местами
func shift(f: Dictionary, to_camp: bool, row: int, o: Dictionary, col := -1) -> void:
	if o and is_same(f, o) or shift_no(f, to_camp, row, o):
		return
	rows()
	camp()
	if o:
		var z: int = f.col
		f.col = o.col
		o.col = z
		var c: bool = f.camp
		var r: int = f.get("row", own_row(f.id))
		f.camp = o.camp
		f.row = o.get("row", own_row(o.id))
		o.camp = c
		o.row = r
	else:
		f.camp = to_camp
		if not to_camp:
			f.row = row
		f.erase("col")
		if col >= 0:
			f.col = col
	save()
func alive() -> Array:
	return g.squad.filter(func(f): return not f.camp and f.hp > 0)
func rich() -> bool:
	return g.creative
func can(n: int) -> bool:
	return g.creative or g.gold >= n
func pay(n: int) -> void:
	if not g.creative:
		g.gold = maxi(0, g.gold - n)
func earn(n: int) -> void:
	g.gold += n
func night() -> bool:
	return g.tod > 0.68

# ---------------------------------------------------------------- вещи
func bonus(f: Dictionary) -> Dictionary:
	return Items.bonus(f.get("items", []))
## атака, с которой боец выйдет в бой: вместе с вещами и зельем силы. pot — как будто зелье уже выпито
func strike_of(f: Dictionary, pot := false) -> int:
	return roundi((D.units[f.id].atk + int(bonus(f).get("atk", 0))) * (1.25 if pot or f.get("might", 0) else 1.0))
## прибавки ко всем числам бойца: вещи и выпитое зелье
func gains(f: Dictionary) -> Dictionary:
	var b := bonus(f).duplicate()
	b.atk = strike_of(f) - int(D.units[f.id].atk)
	return b
func stash(id: String, n := 1) -> void:
	g.bag[id] = int(g.bag.get(id, 0)) + n
	if g.bag[id] <= 0:
		g.bag.erase(id)
func equip_no(id: String, f: Dictionary) -> String:
	if f.hp <= 0:
		return "Пал, сначала поднимите"
	if not Items.suits(id, f.id):
		return Items.no_word(id, f.id)
	if id in f.items:
		return "Такая вещь на нём уже есть"
	return ""
## надеть вещь из сумки или с бойца from на её место. Что там лежало, уходит обратно: в сумку или тому же бойцу
func equip(id: String, f: Dictionary, from := {}) -> bool:
	if from and is_same(from, f) or equip_no(id, f) or (from.is_empty() and not g.bag.has(id)):
		return false
	var old := Items.worn(f.items, Items.ITEMS[id].slot)
	if from:
		from.items.erase(id)
	else:
		stash(id, -1)
	if old:
		f.items.erase(old)
		if from and from.hp > 0:
			from.items.append(old)
		else:
			stash(old)
	f.items.append(id)
	save()
	return true
func strip(id: String, f: Dictionary) -> void:
	if id in f.items:
		f.items.erase(id)
		stash(id)
		save()
## всё, что на бойце, возвращается в сумку. Возвращает, сколько вещей вернулось
func strip_all(f: Dictionary) -> int:
	var n: int = f.get("items", []).size()
	for id in f.get("items", []):
		stash(id)
	f.items = []
	return n
## боец уходит насовсем
func dismiss(f: Dictionary) -> void:
	strip_all(f)
	g.squad.remove_at(at(f))
## вещи в лавке: меняются раз в три дня
func goods(i: int) -> Array:
	var p: Dictionary = g.places[i]
	var n := mix(i)
	if n and (not p.has("gday") or g.day - int(p.gday) >= 3):
		p.gday = g.day
		p.goods = []
		n = mini(5, n + int(best({glava_gildii = 2, s_shut_korol_vorov = 2})))
		var more: Array = kinds().filter(func(k): return k != "man")  # вещи для зверей, духов и машин отряда лежат среди остальных
		more.shuffle()
		var slots: Array = Items.SLOTS.duplicate()
		slots.shuffle()
		while p.goods.size() < n:
			var other: bool = more.size() > 0 and (p.goods.size() > 0 or randf() < 0.5)
			var id := Items.roll(false, "", [more.pop_back()]) if other else Items.roll(false, slots[p.goods.size() % 3], ["man"])
			if map.nodes[i].kind == "nook":  # потайная лавка: из трёх вещей берётся самая редкая
				for t in 2:
					var z := Items.roll(false, slots[p.goods.size() % 3], ["man"])
					if Items.rank(z) > Items.rank(id):
						id = z
			if not id in p.goods:
				p.goods.append(id)
	return p.get("goods", [])
## сколько вещей обычно в этой лавке. Число своё у каждого места и не меняется: берётся самое редкое на карте, поэтому лавки разные
func mix(i: int) -> int:
	var q: Array = GOODS.get(map.nodes[i].kind, [])
	if q.is_empty():
		return 0
	var p: Dictionary = g.places[i]
	if not p.has("mix"):
		var used := {}
		for o in g.places:
			if o.has("mix"):
				used[int(o.mix)] = used.get(int(o.mix), 0) + 1
		var l: Array = range(q[0], q[1] + 1)
		l.shuffle()
		l.sort_custom(func(a, b): return used.get(a, 0) < used.get(b, 0))
		p.mix = l[0]
	return int(p.mix)
## сколько людей ждёт найма: где много вещей, там мало людей, и наоборот
func crowd(i: int, l: Array) -> int:
	var n := mix(i)
	return [0, 4, 4, 3, 2, 2][n] if n else 4 if l.size() > 2 else l.size() + 1
## какой редкости вещь может лежать у побеждённых: легендарная только за сильным гарнизоном, у пары бойцов не лучше редкой
func spoils(foes: Array) -> int:
	var k := power(foes)
	return 4 if k >= 600 and foes.size() >= 5 else 3 if k >= 300 and foes.size() >= 4 else 2 if k >= 90 else 1
## какие вещи нужны отряду: для людей и для тех, кто людских не носит
func kinds() -> Array:
	var l := ["man"]
	for f in g.squad:
		var k: String = Items.kind(f.id)
		if not k in l:
			l.append(k)
	return l
func cheap() -> float:
	return 0.85 if handy("Торг") else 1.0
func item_price(id: String) -> int:
	return roundi(Items.ITEMS[id].price * cheap())
func potion_price(id: String) -> int:
	return roundi(POTIONS[id][2] * cheap()) + DEARER * int(g.get("bought", {}).get(id, 0))
const DEARER := 5  # на сколько дорожает зелье после каждой покупки такого же
## купленное зелье в сумку. Доставшееся даром цену не поднимает
func got_potion(id: String, paid: bool) -> void:
	g.items[id] += 1
	if paid and not rich():
		g.get_or_add("bought", {})[id] = int(g.bought.get(id, 0)) + 1
## в строю есть живой боец с такой способностью
func handy(ab: String) -> bool:
	return g.squad.any(func(f): return not f.camp and f.hp > 0 and D.units[f.id].ab.any(func(A): return A.n == ab))

# ---------------------------------------------------------------- зелья
## сколько ОЗ станет у бойца после зелья
func after_potion(id: String, f: Dictionary) -> int:
	match id:
		"heal":
			return mini(f.max, f.hp + ceili(f.max * 0.6))
		"rise":
			return maxi(1, f.max / 2)
	return f.hp
## почему зелье сейчас не поможет, пусто — поможет
func potion_no(id: String, f: Dictionary) -> String:
	match id:
		"heal":
			return "Пал, лечение не поможет" if f.hp <= 0 else "Здоров, лечить не нужно" if f.hp >= f.max else ""
		"might":
			return "Пал, сначала поднимите" if f.hp <= 0 else "Уже выпил, силы хватит на бой" if f.might else ""
		"rise":
			return "Жив, поднимать не нужно" if f.hp > 0 else ""
	return ""
func potion_does(id: String, f: Dictionary) -> String:
	match id:
		"heal":
			return "ОЗ станет %d из %d" % [after_potion(id, f), f.max]
		"rise":
			return "Встанет в строй, ОЗ %d из %d" % [after_potion(id, f), f.max]
	return "Атака станет %d вместо %d, на один бой" % [strike_of(f, true), strike_of(f)]
func drink(id: String, f: Dictionary) -> bool:
	if potion_no(id, f) or (g.items[id] <= 0 and not g.creative):
		return false
	f.hp = after_potion(id, f)
	if id == "might":
		f.might = 1
	if not g.creative:
		g.items[id] -= 1
	save()
	return true

## пассивные способности купцов вне боя
func best(ids: Dictionary) -> float:
	var m := 0.0
	for f in g.squad:
		if ids.has(f.id) and not f.camp and f.hp > 0:
			m = maxf(m, ids[f.id])
	return m
func discount() -> float:
	return best(CUT)
func luck() -> float:
	return 0.35 if handy("Большая удача") else 0.2 if handy("Удача") else 0.0
func lucky() -> bool:
	return randf() < luck()
## ставка на победу: [доля золота, сколько от ставки приходит сверху, но не больше]
func bet() -> Array:
	return [0.3, 0.7, 300] if handy("Крупная ставка") else [0.2, 0.5, 150] if handy("Ставка") else []

func trader(f: Dictionary) -> bool:
	return D.units[f.id].tree == "merchant" and not f.camp and f.hp > 0
func wage_of(id: String) -> int:
	var w = D.units[id].get("wage")
	return int(w) if w != null else D.units[id].pay
func wage(f: Dictionary) -> int:
	if f.hero or f.hp <= 0 or trader(f):
		return 0
	return ceili(wage_of(f.id) * (CAMP if f.camp else 1.0) * (1.0 - discount() * (0.5 if f.camp else 1.0)))
func purse(f: Dictionary) -> int:
	return PURSE[clampi(D.units[f.id].tier, 0, 4)] if trader(f) else 0
## сколько ртов в отряде и лагере. Первый купец не в счёт
func mouths() -> int:
	return g.squad.filter(func(f): return f.hp > 0).size() - int(g.squad.any(trader))
## надбавка за каждого сверх шести: четверть содержания всего отряда, но не меньше EXTRA
func surcharge() -> int:
	var k := maxi(0, mouths() - FREE)
	return ceili(k * maxf(EXTRA * (1.0 - discount()), _wages() * MORE))
func _wages() -> int:
	return g.squad.reduce(func(s, f): return s + wage(f), 0)
func wages() -> int:
	return _wages() + surcharge()
func income() -> int:
	var s := HOME + int(g.get("away", 0))
	for i in g.places.size():
		if g.places[i].owner == 1:
			s += INCOME.get(map.nodes[i].kind, 0)
	for f in g.squad:
		s += purse(f)
	return s + int(best(AID))
## сколько золота приносит победа над этими врагами, пока без надбавок
func loot(foes: Array) -> float:
	return foes.reduce(func(s, id): return s + LOOT[0] + D.units[id].hire * LOOT[1], 0.0)

func tierless(b: String, t: int) -> String:
	var l: Array = D.units.keys().filter(func(i): var u: Dictionary = D.units[i]; return u.branch == b and u.tier == t and not u.tag)
	return l.pick_random() if l.size() else D.roots[b][0]

## стоит ли на месте враг в начале похода. Свободны родная деревня, хутор рядом с ней,
## хижина и святилище, изредка церковь, таверна, лагерь или башня
func held(i: int) -> bool:
	match map.nodes[i].kind:
		"cross", "hut", "shrine", "nook", "hollow", "hermit", "ring":
			return false
		"tavern", "olymp" when map.vale:
			return false
		"field", "mill", "mine", "tower", "village", "graves", "lair", "camp" when map.vale:  # половина мест стоит без охраны: долина не должна кишеть отрядами
			return absi(hash([g.get("seed", 0), i, "vale"])) % 5 < 3
		"field":
			return map.hops(i) > 1
		"church", "tavern", "camp", "tower":
			return map.hops(i) > 1 and absi(hash([g.get("seed", 0), i, "held"])) % 3 > 0
	return i != map.start

const STRONG := {castle = 1.25, dungeon = 1.2, gate = 1.3, graves = 0.8, mine = 0.85, den = 0.95, cairn = 1.1, mill = 0.55, town = 1.1, village = 0.8, church = 0.85, tavern = 0.8, tower = 0.75, field = 0.6}
## охрана места: чем севернее, тем сильнее
func guard(kind: String, i: int) -> Array:
	if map.vale and not kind in ["gates", "throne"]:
		return Vale.army(self, kind, budget(i) * STRONG.get(kind, 1.0))
	var l = _guard(kind, i)
	if l.is_empty() or kind in ["dragon", "hydra", "gates", "throne"]:
		return l
	var army := fit_army(l, minf(budget(i) * STRONG.get(kind, 1.0), 99999.0 if cap(i) > 2 else budget(i) * 1.1), cap(i))
	if TRICK_ON and not map.vale and map.hops(i) >= 2 and randf() < TRICK.get(kind, 0.0):  # не раньше второго перехода от деревни, силы столько же
		for t in 4:
			var pair := Mind.squad(kind, army, cap(i), kind == "castle" and absi(hash([g.get("seed", 0), i])) % 5 < 2)
			pair = vary(pair, maxi(1, cap(i)))
			if pair.size() and power(pair) < power(army) * 1.3:  # чтобы и надпись «сильнее вас» не врала
				return Vale.few(pair)
	return Vale.few(army)

func hostile(i: int) -> bool:
	return g.places[i].guard.size() > 0 and g.places[i].owner != 1

# ---------------------------------------------------------------- ходьба
## герой посреди карты, а не в каком-то месте
func out() -> bool:
	return g.at.size() > 0
func halt() -> void:
	trail = PackedVector2Array()
	dest = -1
	flee = false
## герой теперь в этом месте
func stand(i: int) -> void:
	halt()
	g.node = i
	g.at = []
	track = [map.nodes[i].p]
func tread(p: Vector2) -> void:
	if track.is_empty() or p.distance_to(track[-1]) > 14:
		track.append(p)
		if track.size() > 80:
			track.pop_front()
	g.at = [p.x, p.y]
## как близко подпускает охрана: x — остановят точно, y — могут заметить
func watch(i: int) -> Vector2:
	match map.nodes[i].kind:
		"cross":
			return Vector2(56, 105)
		"castle", "gate", "dragon", "hydra":
			return Vector2(84, 165)
		"gates", "throne":
			return Vector2(96, 104)  # босс стоит на месте и ждёт: издалека не бросается
	return Vector2(72, 135)
## заметят ли, если пройти у них на виду
func risk() -> float:
	return 0.15 if night() else 0.4
## путь отсюда до точки: известных врагов обходит стороной, если есть где. to — место, куда идём нарочно
func plan(p: Vector2, to := -1) -> PackedVector2Array:
	var z: Array = []
	for i in map.nodes.size():
		if i != to and scouted(i) and hostile(i):
			var r = watch(i)
			z.append([map.nodes[i].p, r.y + 8, 3.0])
			z.append([map.nodes[i].p, r.x + 8, 40.0])
	for v in enemies():
		if not escaped(v) and sees(foe_pos(v)) and foe_pos(v).distance_to(p) > 90:
			z.append([foe_pos(v), 90.0, 8.0])
	return ground.path(hero_pos(), p, z)
## герой шагнул из a в b: чья охрана его поймала? [место, вплотную ли] или []
func caught(a: Vector2, b: Vector2) -> Array:
	for i in map.nodes.size():
		var p: Vector2 = map.nodes[i].p
		var d = p.distance_to(b)
		var r = watch(i)
		if d > r.y + 12 or not hostile(i):
			g.eyed.erase(i)
		elif not flee and d < p.distance_to(a):  # кто уходит, того не трогают
			if d < r.x:
				return [i, true]
			if d < r.y and i != dest and not i in g.eyed:
				g.eyed.append(i)
				if randf() < risk():
					return [i, false]
	return []
## куда отступить от врага в точке p, чтобы стать дальше r: по своим следам, а без следов — где короче
func flight(p: Vector2, r: float) -> PackedVector2Array:
	var l = PackedVector2Array()
	for k in range(track.size() - 1, -1, -1):
		l.append(track[k])
		if track[k].distance_to(p) > r:
			return l
	var best = PackedVector2Array()
	var bc := INF
	for k in 16:
		var q = ground.near(p + Vector2.from_angle(k * TAU / 16) * (r + 24), 20)
		if q != Vector2.INF:
			var w = ground.path(hero_pos(), q)
			var c = ground.cost(w)
			if w.size() and c < bc:
				bc = c
				best = w
	return best

## сколько силы у врагов на этом поясе карты: у начала слабые, на севере настоящие армии
func budget(i: int) -> float:
	if map.vale:
		return Vale.POWER[clampi(int(map.nodes[i].r), 0, 6)] * hard().foe
	var h = MapGen.ROWS - 1 - int(map.nodes[i].r)
	var soft: float = [58.0, 66.0, 86.0, 120.0, 175.0, 290.0][map.hops(i)] if map.hops(i) < 6 else INF
	return minf(soft, _rows(h)) * hard().foe
func _rows(h: int) -> float:
	return [62.0, 95.0, 170.0, 290.0, 440.0, 620.0, 800.0, 950.0][clampi(h, 0, 7)]

## самый высокий тир, который можно встретить: рядом с деревней 0 и 1, чуть дальше бывает 2, потом любые
func cap(i: int) -> int:
	if map.vale:
		return 4
	return [1, 1, 1, 2, 2, 3][map.hops(i)] if map.hops(i) < 6 else 4
## в строю не больше двух одинаковых: лишних сменяют бойцы той же стороны, близкие по силе
const KIN := [["militia", "archer", "peasant", "shepherd", "assassin", "church", "trapper", "jester"], ["skeleton", "spirit", "sorcerer"], ["beast"], ["giant", "elder", "mammoth"]]
func vary(l: Array, top := 4) -> Array:
	for j in range(l.size() - 1, 1, -1):  # с конца: лишнего, которому нет замены, можно убрать
		if l.slice(0, j).count(l[j]) < 2:
			continue
		var u: Dictionary = D.units[l[j]]
		var kin: Array = KIN.filter(func(q): return u.branch in q)
		if kin.is_empty():
			continue
		var p := power([l[j]])
		var c: Array = D.units.keys().filter(func(id): return D.units[id].branch in kin[0] and not D.units[id].tag and D.units[id].tier <= top and l.count(id) < 2)
		c.sort_custom(func(a, b): return absf(power([a]) - p) < absf(power([b]) - p))
		var near: Array = c.filter(func(id): return absf(power([id]) / p - 1.0) < 0.6)
		var new: Array = near.filter(func(id): return not id in l)  # лучше тот, кого в отряде ещё нет
		if new.size() or near.size():
			l[j] = (new if new.size() else near).slice(0, 4).pick_random()
		elif l.size() > 3:
			l.remove_at(j)
	return l
## подгоняет отряд под нужную силу: понижает и убирает лишних или повышает
func fit_army(l: Array, want: float, top := 4) -> Array:
	for j in l.size():
		while D.units[l[j]].tier > top:
			l[j] = D.units[l[j]].parent if D.units[l[j]].parent != null else ["volk", "kaban"].pick_random()
		if top == 1 and D.units[l[j]].parent != null and D.units[l[j]].tier == 1 and randf() < 0.6:
			l[j] = D.units[l[j]].parent
	for n in 60:
		var k = power(l)
		if k > want * 1.08 and l.size() > 1:
			var hi: Array = l.filter(func(q): return D.units[q].parent != null and D.units[q].tier > 0)
			if hi.size() and randf() < 0.8:
				hi.sort_custom(func(a, b): return D.units[a].tier > D.units[b].tier)
				l[l.find(hi[0])] = D.units[hi[0]].parent
			else:
				l.pop_back()
		elif k < want * 0.85:
			var j: int = randi() % l.size()
			var up: Array = D.kids_of(l[j]).filter(func(q): return not D.units[q].tag and D.units[q].tier <= mini(top, 3))
			if l.size() < 8 and (up.is_empty() or randf() < 0.35):
				l.append(l[j])
			elif up.size():
				l[j] = up.pick_random()
		else:
			break
	return vary(l, top)

## шайки на развилках: появляются заново, поэтому подраться и заработать можно всегда
const BANDS := [["volk", "volk", "volk"], ["skelet", "skelet", "skelet_luchnik"], ["ub_nayomnik", "op_opolchenets", "luchnik"], ["kaban", "volk", "volk"], ["skelet_voin", "ogonyok"], ["ub_nayomnik", "s_shut_ulichny_shut", "luchnik"], ["volk", "volk", "volk", "volk"]]
const WEAK := [["kr_krestyanin", "pa_pastukh"], ["ub_nayomnik", "luchnik"], ["skelet", "skelet"], ["op_opolchenets", "luchnik"], ["ogonyok", "ogonyok", "ogonyok"], ["s_shut_ulichny_shut", "ub_nayomnik"], ["volk"], ["kaban"], ["skelet", "skelet_luchnik"], ["pa_pastukh", "volk"]]
func band(i: int) -> Array:
	if map.vale:
		return Vale.army(self, "", budget(i) * randf_range(0.6, 0.9))
	return (WEAK if cap(i) == 1 else BANDS).pick_random().duplicate()
# ---------------------------------------------------------------- тихие места: после победы там никто не появляется
func quiet(i: int) -> bool:
	return float(g.day) + g.tod < float(g.places[i].get("quiet", 0.0))
## вокруг точки p несколько дней спокойно. Кто туда шёл, поворачивает, и сразу второго боя не будет
func hush(p: Vector2, r: float, days: float) -> void:
	var t := time()
	g.calm = maxf(g.calm, t + 0.4)
	for i in map.nodes.size():
		if map.nodes[i].p.distance_to(p) < r:
			g.places[i].quiet = maxf(g.places[i].get("quiet", 0.0), t + days)
		if hostile(i) and map.nodes[i].p.distance_to(hero_pos()) < watch(i).y + 12 and not i in g.eyed:
			g.eyed.append(i)
	for v in enemies():
		if v.at.is_empty() and v.next >= 0 and quiet(v.next) and (not quiet(v.node) or map.nodes[v.node].p.distance_to(p) > map.nodes[v.next].p.distance_to(p)):
			v.pos = map.edge(v.node, v.next).len - v.pos
			var n: int = v.node
			v.node = v.next
			v.next = n
		v.escape_until = maxf(v.get("escape_until", 0.0), t + 0.2)
## место, в котором стоит злодей, или -1, если он в пути
func foe_home(v: Dictionary) -> int:
	return v.node if v.at.is_empty() and v.next < 0 else -1
## злодей разбит. Шайки рядом уходят вместе с ним, гарнизоны остаются. Возвращает место, которое он держал, или -1
func foe_falls(v: Dictionary) -> int:
	var at = foe_home(v)
	var p = foe_pos(v)
	v.alive = false
	for i in map.nodes.size():
		if map.nodes[i].kind == "cross" and map.nodes[i].p.distance_to(p) < 230:
			g.places[i].guard = []
	g.packs = g.packs.filter(func(e): return foe_pos(e).distance_to(p) > 230)
	hush(p, 230, 5)
	return at if at >= 0 and map.nodes[at].kind != "cross" else -1
## есть ли рядом с местом живой злодей: шайка туда не встанет
func foe_near(i: int) -> bool:
	return enemies().any(func(v): return v.get("node", -1) == i or v.get("next", -1) == i or v.get("home", -1) == i or foe_pos(v).distance_to(map.nodes[i].p) < 200)
## шайка и злодей на одной развилке не стоят: шайка уходит к нему в отряд
func unstack(v: Dictionary) -> void:
	if v.alive and foe_home(v) >= 0 and map.nodes[v.node].kind == "cross":
		g.places[v.node].guard = []

func add_bands(first := false) -> void:
	var near = reach()
	var ok: Array = range(map.nodes.size()).filter(func(i): return map.nodes[i].kind == "cross" and i != g.node and map.nodes[i].p.distance_to(hero_pos()) > 200 and not quiet(i) and not foe_near(i))
	var now: Array = ok.filter(hostile)
	var idle: Array = ok.filter(func(i): return not hostile(i))
	var mine = power(alive())
	idle.shuffle()
	# рядом всегда есть с кем справиться, иначе из разорения не выбраться
	if not near.any(func(i): return hostile(i) and power(g.places[i].guard, hurt(g.places[i])) < mine * 0.8):
		var here = hero_pos()
		var l: Array = idle.filter(func(i): return i in near)
		if l.is_empty():
			l = near.filter(hostile)
		l.sort_custom(func(a, b): return map.nodes[a].p.distance_to(here) < map.nodes[b].p.distance_to(here))
		if l.size():
			idle.erase(l[0])
			var k: String = map.nodes[l[0]].kind
			var want := clampf(mine * 0.6, 24, maxf(30, budget(l[0])))
			g.places[l[0]].guard = Vale.army(self, k, want) if map.vale else fit_army(band(l[0]) if k == "cross" else _guard(k, l[0]), want, cap(l[0]))
	while now.size() + g.packs.size() < (Vale.MOST if map.vale else 7) and idle.size() and (first or randf() < 0.6):
		var i: int = idle.pop_back()
		g.places[i].guard = band(i) if map.vale else fit_army(band(i), budget(i) * randf_range(0.7, 0.98), cap(i))
		now.append(i)

## куда можно дойти, не проходя сквозь чужие заставы (сами заставы на краю входят)
func reach() -> Array:
	var from: int = g.node
	if map.adj[from].is_empty():  # потайное место и врата стоят без тропинок: считаем от ближайшего места на дороге
		for i in map.nodes.size():
			if map.adj[i].size() and (map.adj[from].is_empty() or map.nodes[i].p.distance_to(map.nodes[g.node].p) < map.nodes[from].p.distance_to(map.nodes[g.node].p)):
				from = i
	var seen := {g.node: 1, from: 1}
	var q = [from]
	while q.size():
		var n: int = q.pop_back()
		for e in map.adj[n]:
			if not seen.has(e[0]):
				seen[e[0]] = 1
				if not hostile(e[0]):
					q.append(e[0])
	return seen.keys()

func _guard(kind: String, i: int) -> Array:
	if kind == "gates":
		return Vale.GATE.duplicate()
	if kind == "throne":
		return Vale.THRONE.duplicate()
	# 0 у начала, до 2 на севере
	var r: int = map.nodes[i].r
	var h = MapGen.ROWS - 1 - r
	var t = func(a: int) -> int: return clampi(a + int(h / 2.6), 0, 4)
	match kind:
		"castle":
			return [tierless("militia", t.call(1)), tierless("militia", 1), tierless("militia", 1), tierless("archer", 1), tierless("archer", 1)]
		"mine":
			return [tierless("peasant", t.call(1)), tierless("peasant", 1), tierless("shepherd", 1), "kr_krestyanin"].slice(0, 3 + mini(1, h / 3))
		"dungeon":
			return [tierless("skeleton", t.call(2)), tierless("skeleton", 1), "skelet", "skelet", "skelet_luchnik"] + (["ogonyok"] if h > 3 else [])
		"den":
			return [tierless("assassin", t.call(2)), tierless("assassin", 1), tierless("archer", 1), "ub_nayomnik"]
		"cairn":
			return [tierless("skeleton", t.call(2)), tierless("spirit", 1), tierless("skeleton", 1), "ogonyok"]
		"graves":
			return ["skelet", "skelet", "skelet"] + (["skelet_voin"] if h > 1 else [])
		"lair":
			return (["volk", "volk", "volk", "kaban"] if h < 3 else ["medved", "staryy_volk" if D.units.has("staryy_volk") else "volk", "volk", "sekach"])
		"dragon":
			return Lair.pack("dragon", map.ice())
		"hydra":
			return Lair.pack("hydra", false)
		"gate":
			return [tierless("giant", 1), tierless("militia", 2), tierless("archer", 2), tierless("militia", 1), tierless("archer", 1)]
		"mill", "field":
			return ["kr_krestyanin", "kr_krestyanin"]
		"town":
			return [tierless("militia", t.call(1)), tierless("militia", 1), "ub_nayomnik", "ub_nayomnik", tierless("archer", 1)]
		"village":
			return ["ub_nayomnik", "ub_nayomnik", "luchnik"] + ([tierless("assassin", t.call(1))] if h > 2 else [])
		"church":
			return ["skelet", "skelet", "skelet_luchnik"] + (["prizrak"] if h > 2 else [])
		"tavern":
			return ["ub_nayomnik", "s_shut_ulichny_shut", "ub_nayomnik", tierless("jester", t.call(0))]
		"camp":
			return [tierless("assassin", t.call(1)), "op_kopeyshchik", "ub_nayomnik", "pa_kochevnik"]
		"tower":
			return ["luchnik", tierless("archer", t.call(0)), "op_opolchenets"]
	return []

## h — какая доля здоровья осталась у каждого из l (см. hurt)
func power(l: Array, h: Array = []) -> float:
	var s := 0.0
	var n := 0  # павшие силы не прибавляют
	for i in l.size():
		var f = l[i]
		var u: Dictionary = D.units[f.id if f is Dictionary else f]
		var hp: float = f.hp if f is Dictionary else u.hp * (h[i] if i < h.size() else 1.0)
		var b: Dictionary = Items.bonus(f.get("items", [])) if f is Dictionary else {hp = 0, atk = 0, def = 0}
		n += int(hp > 0)
		s += sqrt(maxf(0, hp + (b.hp if hp > 0 else 0)) * (1 + (u.def + b["def"]) * 0.07) * (u.atk + b.atk) * (1.15 if u.range > 1 else 1.0)) * (Lair.weight(f) if f is String else 1.0)
	return s * sqrt(maxf(1, n))
func threat(l: Array, h: Array = []) -> Array:
	var k = power(l, h) / maxf(1.0, power(alive()))
	if k < 0.6:
		return ["слабее вас", D.GREEN]
	if k < 0.85:  # при 0.7–0.9 выигрывают шесть боёв из десяти, выше уже редко
		return ["равный", D.GOLD]
	if k < 1.3:
		return ["опасно", Color("ffb04a")]
	return ["очень опасно", D.RED]

# ---------------------------------------------------------------- раны врагов
## После боя, который игрок не выиграл, враги остаются побитыми: павших больше нет, у живых столько здоровья, сколько осталось.
## Доли здоровья лежат рядом с отрядом: hurt у злодея и шайки (army), hurt и was у места (guard; was — чьи это раны: новая охрана цела)
const REST := ["castle", "town", "village", "church", "tavern", "camp"]  # где раны заживают быстро
func hurt(e: Dictionary) -> Array:
	var h: Array = e.get("hurt", [])
	return h if e.has("army") or e.get("was") == e.guard else []
func worn(e: Dictionary) -> float:
	var h := hurt(e)
	var l: Array = e.get("army", e.get("guard", []))
	return 1.0 if h.is_empty() or l.is_empty() else (h.reduce(func(a, x): return a + x, 0.0) + maxf(0, l.size() - h.size())) / l.size()
## кто пережил бой: men — враги игрока из этого боя, у каждого slot, номер в отряде. Возвращает, сколько пало
func maim(e: Dictionary, men: Array, third := false) -> int:
	var k := "army" if e.has("army") else "guard"
	var part := {}
	for q in men:
		if q.slot >= 0 and q.third == third and not q.ally and not q.dead and q.hp > 0 and not q.tamed:
			part[q.slot] = clampf(float(q.hp) / q.mx, 0.05, 1.0)
	var l: Array = []
	var h: Array = []
	for i in e[k].size():
		if part.has(i) or i == 0 and (e.has("k") or part.is_empty()):  # сам злодей не гибнет, пока его отряд держит поле: еле живой, но в строю
			l.append(e[k][i])
			h.append(part.get(i, 0.1))
	var lost: int = e[k].size() - l.size()
	e[k] = l
	e.hurt = h
	if k == "guard":
		e.was = l.duplicate()
	return lost
## где отряд отдохнёт: злодей в своём месте, охрана у себя дома
func rest_in(v: Dictionary) -> bool:
	var i := foe_home(v)
	return i >= 0 and g.places[i].owner == v.k + 2 and map.nodes[i].kind in REST
func _mend(e: Dictionary, k: float) -> void:
	if e.get("hurt", []).size():
		e.hurt = e.hurt.map(func(x): return minf(1.0, x + k))
		if e.hurt.min() >= 1.0:
			e.erase("hurt")
			e.erase("was")
func mend(dt: float) -> void:
	for v in g.foes:
		if v.alive:
			_mend(v, dt * (0.9 if rest_in(v) else 0.06))
	for e in g.packs:
		_mend(e, dt * 0.06)
	for i in g.places.size():
		_mend(g.places[i], dt * (0.2 if map.nodes[i].kind in REST else 0.08))

## кого вообще можно нанять: новобранцы и первый тир, без великанов
func for_hire(id: String) -> bool:
	if vale():  # в долине нанимают только её жителей
		return Vale.HIRE.values().any(func(l): return id in l)
	return D.units.has(id) and D.units[id].tier <= 1 and not D.units[id].tree in D.GIANTS and not D.units[id].branch in D.GIANTS
func hires(kind: String) -> Array:
	return (Vale.HIRE if map.vale else HIRE).get(kind, [])
func stock(i: int) -> Array:
	var p: Dictionary = g.places[i]
	var k: String = map.nodes[i].kind
	if (p.stock.is_empty() and p.day == 0) or g.day - int(p.day) >= 3:
		p.day = g.day
		p.stock = []
		var l: Array = hires(k)
		var low = int(best({perekupshchik = 1, schastlivchik = 1, glava_gildii = 1}))
		for n in crowd(i, l):
			if l.size():
				var id: String = l.pick_random()
				while not map.vale and D.units[id].tier < low or not map.vale and (randf() < 0.2 + g.day * 0.01 and D.units[id].tier == 0):
					var kk: Array = D.kids_of(id).filter(func(q): return not D.units[q].tag and for_hire(q))
					if kk.is_empty():
						break
					id = kk.pick_random()
				p.stock.append(id)
		if k == "village" and not map.vale and g.squad.size() < 3:
			p.stock.append("kr_oborvanets")
	return p.stock

func hire(i: int, n: int) -> String:
	var p: Dictionary = g.places[i]
	var id: String = p.stock[n]
	var c = price(id)
	if g.squad.size() >= 12:
		return "Отряд полон: 12 бойцов"
	if not can(c):
		return "Не хватает золота"
	if c and lucky():
		c = 0
		say("Удача! Боец пошёл за вами бесплатно")
	pay(c)
	p.stock.remove_at(n)
	add(id)
	return ""

func add(id: String) -> void:
	var f = man(id)
	f.camp = front().size() >= 8
	g.squad.append(f)
	rows()

func price(id: String) -> int:
	if id == "kr_oborvanets" and g.squad.filter(func(f): return f.hp > 0).size() <= 1 and g.gold < 30:  # и те, кто в лагере, тоже считаются
		return 0
	return roundi(D.units[id].hire * cheap())

## сколько опыта до повышения, 0 — выше некуда
func need(id: String) -> int:
	if D.kids_of(id).is_empty():
		return 0
	var x = D.units[id].get("xp")
	return int(x) if x != null else D.NEED.get(D.units[id].tier, 9999)
## сколько опыта нужно, чтобы стать именно этим: к некоторым путь короче
func need_to(id: String, to: String) -> int:
	return mini(need(id), int(D.units[to].get("xin", 9999)))
func ready_up(f: Dictionary) -> bool:
	return D.kids_of(f.id).any(func(k): return g.creative or f.xp >= need_to(f.id, k))

func allowed(id: String) -> String:
	var u: Dictionary = D.units[id]
	if not u.tag or g.creative:
		return ""
	var need: String = str(u.tag)
	for f in g.squad:
		var c: String = f.id
		while c != "" and c != null:
			if D.units[c].name == need:
				return ""
			c = D.units[c].parent if D.units[c].parent != null else ""
	return "Нужен %s в отряде" % need

func promote(f: Dictionary, id: String) -> void:
	var n: Dictionary = D.units[id]
	if not g.creative:
		f.xp = clampi(f.xp - need_to(f.id, id), 0, need(id) / 2)  # лишний опыт переходит, но не больше половины пути до следующего тира
	if own_row(f.id) != own_row(id) and f.get("row", -1) == own_row(f.id):  # взял лук: теперь ему место сзади
		f.erase("row")
		f.erase("col")
	var part = float(f.hp) / maxf(1, f.max)
	f.id = id
	learn(id)
	f.max = n.hp
	f.hp = maxi(1, roundi(n.hp * part)) if part > 0 else 0

func heal_cost() -> int:
	var s := 0.0
	for f in g.squad:
		if f.hp > 0:
			s += (1.0 - float(f.hp) / f.max) * (12 + 9 * maxi(0, D.units[f.id].tier))
	return ceili(s)
func heal_all(k := 1.0) -> void:
	for f in g.squad:
		if f.hp > 0:
			f.hp = mini(f.max, f.hp + ceili(f.max * k))

func say(s: String) -> void:
	log_.append([s, Time.get_ticks_msec()])
	if log_.size() > 4:
		log_.pop_front()

## прошло dt дня
func pass_time(dt: float) -> bool:
	var was = night()
	g.tod += dt
	var fresh_day := false
	if not was and night():
		Snd.ui("night_falls", 0.6)
		say("Наступила ночь")
	if g.tod >= 1.0:
		g.tod -= 1.0
		fresh_day = true
		new_day()
	mend(dt)
	_foes(dt)
	chase.step(dt)
	return fresh_day

## сидит ли на этом месте дракон: сначала на своей горе, а после поражения, может быть, в дальнем логове
func perched(i: int) -> bool:
	return not g.places[i].done and (map.nodes[i].kind == "dragon" or int(g.get("drake", {}).get("at", -1)) == i)
## хозяин места, если он ещё жив: дракон или гидра. Пусто — обычная охрана
func lord(i: int) -> String:
	return g.places[i].guard[0] if not g.places[i].done and g.places[i].guard.size() and (map.nodes[i].kind in ["hydra", "gates", "throne"] or perched(i)) and Lair.LORD.has(g.places[i].guard[0]) else ""
## дракона победили: он улетает. С горы — в дальние края и через несколько дней ещё вернётся, из логова — насовсем
func drake_off(i: int) -> void:
	g.drake = {from = i, at = -1, back = g.day + 6 + randi() % 4 if map.nodes[i].kind == "dragon" else 0, off = true}
## гидру победили: она ныряет и уходит на дно. Показывает World.hydra_go, когда игрок вернулся на карту
func hydra_off(i: int) -> void:
	g.hydra = {at = i, off = true}
func drake_back() -> void:
	var d: Dictionary = g.get("drake", {})
	if d.is_empty() or d.get("off", false) or int(d.at) >= 0 or int(d.back) <= 0 or g.day < int(d.back):
		return
	var l: Array = range(map.nodes.size()).filter(func(i): return map.nodes[i].kind == "lair" and i != g.node and map.nodes[i].p.distance_to(hero_pos()) > 420)
	if l.is_empty():
		return
	l.sort_custom(func(a, b): return map.nodes[a].p.distance_to(hero_pos()) > map.nodes[b].p.distance_to(hero_pos()))
	var i: int = l[0]
	d.at = i
	d.back = 0
	g.places[i].guard = Lair.pack("dragon", map.ice(), true)
	g.places[i].done = false
	say("Ходят слухи: дракона видели в дальних краях, «%s»" % map.nodes[i].name)

func new_day() -> void:
	g.day += 1
	drake_back()
	var inc = income()
	var w = wages()
	Snd.ui("new_day", 0.6)
	if not g.creative:
		g.gold += inc - w
		if g.gold < 0:
			g.gold = 0
			g.unpaid += 1
			say("Нечем платить отряду! День %d" % g.unpaid)
			if g.unpaid >= 3:
				var l: Array = g.squad.filter(func(f): return not f.hero)
				l.sort_custom(func(a, b): return wage(a) > wage(b))
				if l.size():
					dismiss(l[0])
					say("%s уходит: не заплатили" % l[0].name)
				g.unpaid = 0
		else:
			g.unpaid = 0
			say("День %d. Доход %d, отряду %d" % [g.day, inc, w])
	for f in g.squad:
		if f.hp > 0:
			f.hp = mini(f.max, f.hp + ceili(f.max * 0.06))
	add_bands()
	g.peak = maxf(float(g.get("peak", 0.0)) * 0.96, power(g.squad))  # разбитому отряду дают время: злодеи перестают расти
	for v in g.foes:  # злодеи растут вместе с игроком
		if v.alive and v.mode == "":
			Lord.day(v)
	save()

## докуда заходит злодей: хозяин замка держится севера, остальные с каждой неделей спускаются ближе к герою
func patrol_row(v: Dictionary) -> int:
	if v.get("boss"):
		return maxi(2, int(map.nodes[v.node].r))
	return maxi(int(map.nodes[v.node].r), mini(MapGen.ROWS - 2, 4 + int((g.day - 1) / 6)))

func escaped(v: Dictionary) -> bool:
	return float(g.day) + g.tod < float(v.get("escape_until", 0.0))

func _foes(dt: float) -> void:
	for v in g.foes:
		if not v.alive or v.at.size():
			continue
		if v.next < 0:
			v.wait -= dt
			if v.wait <= 0:
				if v.get("siege"):
					siege_ends(v)
					continue
				if worn(v) < 0.95 and rest_in(v):  # лечится, пока не придёт в себя
					v.wait = 0.15
					continue
				if v.get("boss") and randf() < 0.55:
					v.wait = 0.5
					continue
				var l: Array = map.adj[v.node].map(func(e): return e[0])
				var limit = patrol_row(v)
				l = l.filter(func(i): return i != map.start and map.nodes[i].kind != "dragon" and map.nodes[i].r <= limit and not quiet(i) and not g.foes.any(func(o): return o != v and o.alive and (o.node == i or o.next == i)))
				if l.is_empty():
					v.wait = 0.3
					continue
				var to: int = Lord.aim(v, limit)  # к ближайшему чужому месту, а если всё уже его, просто обходит владения
				v.next = to if to in l else l.pick_random()
				v.pos = 0.0
		else:
			var was = foe_pos(v)
			v.pos += dt * 640.0 * Chase.pace(v.army)
			var now = foe_pos(v)
			for o in g.foes:  # дорогу занял другой злодей: поворачиваем
				if o.alive and o.k != v.k and foe_pos(o).distance_to(now) < 50 and foe_pos(o).distance_to(now) < foe_pos(o).distance_to(was):
					v.pos = map.edge(v.node, v.next).len - v.pos
					var n: int = v.node
					v.node = v.next
					v.next = n
					break
			if v.pos >= map.edge(v.node, v.next).len:
				v.node = v.next
				v.next = -1
				v.pos = 0.0
				foe_comes(v)
## злодей дошёл до места v.node
func foe_comes(v: Dictionary) -> void:
	v.wait = randf_range(0.1, 0.3)
	unstack(v)
	var p: Dictionary = g.places[v.node]
	if INCOME.has(map.nodes[v.node].kind) and p.owner != v.k + 2 and (p.owner == 1 or p.guard.is_empty() or power(p.guard, hurt(p)) <= power(v.army, hurt(v)) * 1.6):
		if map.nodes[v.node].kind == "castle" and p.guard.size() and p.owner != 1:  # замок с охраной с ходу не взять
			v.siege = true
			v.wait = randf_range(0.9, 1.4)
			say("%s осаждает: %s" % [FOES[v.k].name, map.nodes[v.node].name])
			return
		take(v)
## злодей, который прямо сейчас осаждает место i. Пока стены держатся, там бьются трое: он, охрана и герой
func besieger(i: int) -> Dictionary:
	for v in g.foes:
		if v.alive and v.get("siege") and foe_home(v) == i and g.places[i].guard.size():
			return v
	return {}
## осада кончилась без героя: сильный берёт замок, но и сам уходит со стен побитым
func siege_ends(v: Dictionary) -> void:
	v.erase("siege")
	var p: Dictionary = g.places[v.node]
	if p.owner == 1 or p.owner == v.k + 2 or p.guard.is_empty():
		v.wait = 0.3
		return
	var a := power(v.army, hurt(v))
	var b := power(p.guard, hurt(p))
	var loss := clampf(minf(a, b) / maxf(1.0, maxf(a, b)), 0.1, 1.0) * 0.55
	if a * 1.15 >= b:
		bleed(v, loss)
		take(v)
	else:
		bleed(v, 0.6)
		bleed(p, loss)
		driven(v)
## отряд e потерял долю k здоровья
func bleed(e: Dictionary, k: float) -> void:
	var l: Array = e.get("army", e.get("guard", []))
	var h := hurt(e)
	e.hurt = range(l.size()).map(func(i): return clampf((h[i] if i < h.size() else 1.0) - k * randf_range(0.7, 1.3), 0.1, 1.0))
	if not e.has("army"):
		e.was = l.duplicate()
## охрана отбилась: злодей уходит от стен и сюда скоро не вернётся
func driven(v: Dictionary) -> void:
	v.erase("siege")
	v.wait = 0.1
	g.places[v.node].quiet = maxf(g.places[v.node].get("quiet", 0.0), time() + 3)
	say("%s не %s: %s" % [FOES[v.k].name, past(v, "взял", "взяла"), map.nodes[v.node].name])
## место v.node теперь его
func take(v: Dictionary) -> void:
	var p: Dictionary = g.places[v.node]
	v.erase("siege")
	v.wait = randf_range(0.5, 1.0)  # расставляет своих людей
	if p.owner == 1:
		say("%s %s: %s" % [FOES[v.k].name, past(v, "отнял", "отняла"), map.nodes[v.node].name])
		Snd.ui("village_gate", 0.7)
		p.lost = true  # было вашим: на странице места так и сказано
	p.owner = v.k + 2
	p.erase("hurt")
	p.erase("was")
	p.guard = guard(map.nodes[v.node].kind, v.node)  # уходит дальше, а своих людей оставляет

func time() -> float:
	return float(g.day) + g.tod
## все, кто ходит по карте: злодеи и шайки, снявшиеся с развилок
func enemies() -> Array:
	return g.foes.filter(func(v): return v.alive) + g.packs
## лучница — героиня: «взяла», а не «взял». e — злодей с карты или имя вида
func past(e: Variant, him: String, her: String) -> String:
	var id: String = e if e is String else FOES[e.k].base if e.has("k") else ""
	return her if id.begins_with("hero_luchnik") else him
func title(e: Dictionary) -> String:
	return D.units[e.army[0]].name if e.has("k") else "Стая" if chase.beast(e.army) else "Шайка"
## быстрота отряда героя: средняя инициатива всех живых
func pace() -> float:
	return Chase.pace(g.squad.filter(func(f): return f.hp > 0))
## фигурки врагов для карты: [где, кто, цвет, куда смотрит, идёт ли, 2 злодей или 1 шайка, hunt/flee/пусто]
func walkers() -> Array:
	var h = hero_pos()
	var l: Array = []
	for v in g.foes:
		if v.alive:
			var road: bool = v.at.is_empty() and v.next >= 0
			l.append([foe_pos(v), v.army[0], FOES[v.k].tint, (1 if map.nodes[v.next].p.x > map.nodes[v.node].p.x else -1) if road else v.get("face", 1) if v.at.size() else 1, road or v.at.size() and v.get("going", false), 2, v.get("mode", "")])
	for e in g.packs:
		l.append([foe_pos(e), e.army[0], Color.WHITE, e.get("face", 1), e.get("going", false), 1, e.mode])
	for n in map.nodes.size():
		if map.nodes[n].kind == "cross" and hostile(n) and foe_at(n).is_empty():
			l.append([map.nodes[n].p, g.places[n].guard[0], Color.WHITE, 1 if h.x > map.nodes[n].p.x else -1, false, 1, ""])
	return l

func foe_pos(v: Dictionary) -> Vector2:
	if v.at.size():
		return Vector2(v.at[0], v.at[1])
	return map.nodes[v.node].p if v.next < 0 else map.along(v.node, v.next, v.pos)
func hero_pos() -> Vector2:
	return Vector2(g.at[0], g.at[1]) if out() else map.nodes[g.node].p

## кто стоит на месте: злодей или охрана
func foe_at(i: int) -> Dictionary:
	for v in g.foes:
		if v.alive and foe_home(v) == i and not escaped(v):
			return v
	return {}
