extends RefCounted
## Долина великанов: вторая карта похода. Места, дороги, река и лава стоят всегда одинаково, лес и горы растут от зерна похода.
## Точки записаны прямо в точках карты.
## Всё, что можно менять руками, собрано здесь: места, кто их держит, сила охраны и отряды боссов

## имя -> [x, y, вид места (от него услуги, доход и поле боя), картинка, название, подпись, описание]. Вид cross — развилка
const SPOTS := {
	gates = [750, 5610, "gates", "v_gates", "Врата великанов", "Дорога домой", "Створы открыты. Дорога сквозь них ведёт на Север, пройти можно прямо пешком."],
	j1 = [750, 5270, "cross"],
	market = [380, 4800, "town", "v_market", "Торжище", "Торг великанов", "Под полосатыми шатрами торгуют всем, что пролезет в мешок великана. Чужие деньги здесь любят."],
	lodge = [240, 5300, "field", "v_lodge", "Дом рыбака", "Хутор у озера", "Сети висят на бивнях. Рыбы хватает и на продажу: 6 золота в день."],
	house = [1120, 4620, "village", "v_house", "Стойбище", "Селение великанов", "Четыре дома, один костёр. Здесь можно выспаться и нанять Великана или шамана."],
	kettle = [720, 4560, "tavern", "v_kettle", "Великий котёл", "Общий стол", "Варево не остывает сто лет. Кто поел из котла, тот гость, а гостей в долине не бьют."],
	j2 = [740, 3800, "cross"],
	forge = [330, 4150, "mine", "v_forge", "Кузня титанов", "Кузня", "Горн питает живая лава. Приносит 20 золота в день тому, кто её держит."],
	pen = [1180, 4060, "mill", "v_pen", "Загон мамонтов", "Загон", "Шерсть и молоко дают 8 золота в день. Здесь же можно взять Мамонта в отряд."],
	quarry = [1240, 3020, "mine", "v_quarry", "Каменоломня", "Каменоломня", "Отсюда вывезли камень на все замки долины. Приносит 20 золота в день."],
	j3 = [730, 3060, "cross"],
	arena = [340, 2620, "camp", "v_arena", "Арена", "Арена", "Великаны решают здесь споры. Победителя слушают, проигравшего уносят."],
	castle = [1130, 2480, "castle", "v_castle", "Чёрная твердыня", "Замок великанов", "Базальтовые стены, красные крыши. Кто держит твердыню, получает 30 золота в день."],
	watch = [860, 2760, "tower", "v_watch", "Дозорная башня", "Башня", "На крыше горит сигнальный огонь. С неё видно полдолины."],
	j4 = [800, 2180, "cross"],
	circle = [930, 1930, "shrine", "v_circle", "Круг шаманов", "Святое место", "Знаки на камнях светятся сами. Раз в день голубое пламя лечит весь отряд."],
	barrow = [240, 2080, "graves", "v_barrow", "Курганы предков", "Могилы вождей", "Под холмами лежат старые вожди. Лежат не все."],
	cave = [1233, 2010, "lair", "v_cave", "Логово людоеда", "Пещера", "Вместо двери клыки. Кости у входа свежие, и не только звериные."],
	j5 = [600, 1960, "cross"],
	j6 = [470, 1640, "cross"],
	fallen = [210, 1640, "dungeon", "v_fallen", "Поле павших", "Кости дракона", "Здесь великаны убили последнего старого дракона. Мечи из его рёбер так никто и не вынул."],
	icehouse = [1190, 1560, "village", "v_house", "Горный хутор", "Селение в снегах", "Последний тёплый дом перед перевалом. Можно переночевать и нанять Великана или шамана."],
	j7 = [620, 1400, "cross"],
	nest = [430, 1400, "lair", "v_nest", "Гнездо каменного орла", "Гнездо", "Орёл прилетает раз в год. Яйца стерегут круглый год."],
	j8 = [760, 1060, "cross"],
	stars = [930, 1300, "hut", "v_stars", "Башня звездочёта", "Башня", "Звездочёт давно ушёл на Олимп и не вернулся. Дверь открыта."],
	icecastle = [230, 1210, "castle", "v_icecastle", "Ледяной замок", "Замок великанов", "Стены из вечного льда держатся на морозе и упрямстве. Приносит 30 золота в день."],
	throne = [750, 700, "throne", "v_throne", "Трон Вожака", "Дорога на Олимп", "Трон стоит в проходе сквозь гору, другой дороги нет. Скованный Вожак никого не пускает к лестнице богов."],
	# такие же места стоят по долине ещё раз. Новые дописывать только в конец: порядок держат сохранения
	castle2 = [1200, 5130, "castle", "v_castle", "Нижняя твердыня", "Замок великанов", "Родная сестра Чёрной твердыни, стережёт дорогу от врат. Приносит 30 золота в день."],
	watch2 = [990, 3640, "tower", "v_watch", "Мостовая башня", "Башня", "Стережёт мост через пропасть. Огонь наверху видно от самых врат."],
	kettle2 = [560, 2330, "tavern", "v_kettle", "Дымный котёл", "Общий стол", "Варят то же самое, но перца не жалеют. Здесь тоже наливают всем."],
	quarry2 = [250, 3100, "mine", "v_quarry", "Старая каменоломня", "Каменоломня", "Камень тут похуже, зато его много. Приносит 20 золота в день."],
	barrow2 = [780, 1700, "graves", "v_barrow", "Безымянные курганы", "Могилы воинов", "Кто здесь лежит, забыли даже шаманы. Огоньки у входа всё ещё горят."],
	cave2 = [1250, 1090, "lair", "v_cave", "Снежная берлога", "Пещера", "Следы ведут внутрь. Обратных не видно."],
	icecastle2 = [430, 890, "castle", "v_icecastle", "Замок метелей", "Замок великанов", "Башни обросли льдом до самых крыш. Приносит 30 золота в день."],
	olymp = [750, 330, "olymp", "v_olymp", "Лестница на Олимп", "Конец долины", "Мраморные ступени уходят в облака. Наверху живут боги, и смертных там пока не ждут."]}
const FROM := "gates"
## дороги: места по порядку, между ними изгибы
const WAYS := [["gates", "j1"], ["j1", [640, 5110], [820, 4900], [860, 4720], "kettle"], ["kettle", [560, 4400], [600, 4180], [860, 4050], [880, 3900], "j2"], ["j2", [690, 3640], [750, 3500], [750, 3350], [750, 3200], "j3"],
	["j3", [600, 2930], [640, 2800], "watch"], ["watch", [800, 2600], [900, 2420], "j4"], ["j4", [700, 2060], "j5"], ["j5", [460, 1860], [560, 1760], "j6"], ["j6", [540, 1520], "j7"], ["j7", [760, 1290], [700, 1180], "j8"], ["j8", [690, 920], [750, 800], "throne"], ["throne", [750, 560], "olymp"],
	["j1", [560, 5220], [400, 5170], "lodge"], ["lodge", [180, 5080], [330, 4960], "market"], ["market", [540, 4700], "kettle"], ["j1", [930, 5360], [1080, 5230], "castle2"], ["castle2", [1330, 4950], [1240, 4780], "house"], ["house", [920, 4660], "kettle"],
	["market", [440, 4560], [450, 4330], "forge"], ["forge", [440, 4020], [560, 3900], "j2"], ["house", [1330, 4420], [1160, 4250], "pen"], ["pen", [1010, 3930], "j2"], ["j2", [860, 3720], "watch2"],
	["j3", [500, 3160], "quarry2"], ["quarry2", [180, 2860], "arena"], ["arena", [560, 2700], "watch"], ["j3", [1000, 3120], "quarry"], ["quarry", [1330, 2760], "castle"], ["watch", [1000, 2620], "castle"], ["arena", [430, 2440], "kettle2"], ["kettle2", [680, 2260], "j4"],
	["kettle2", [380, 2200], "barrow"], ["barrow", [400, 2010], "j5"], ["j4", [1010, 2130], "cave"], ["castle", [1300, 2280], "cave"], ["cave", [1330, 1800], "icehouse"], ["j4", [830, 2030], "circle"],
	["j6", "fallen"], ["fallen", [130, 1430], "icecastle"], ["j6", [620, 1690], "barrow2"], ["barrow2", [980, 1650], "icehouse"], ["j7", "nest"], ["j7", [780, 1390], "stars"], ["stars", [1060, 1420], "icehouse"],
	["icecastle", [420, 1250], [600, 1110], "j8"], ["j8", [1000, 1130], "cave2"], ["j8", [600, 980], "icecastle2"]]
const EXTRA := [["v_house2", 1279, 4553], ["v_house3", 1300, 4689], ["v_house2", 943, 4585], ["v_house2", 1050, 1560], ["v_house3", 1330, 1640], ["v_house2", 224, 4720]]  # остальные дома стойбищ
const RIFT := [[-60, 3390], [210, 3400], [405, 3350], [750, 3350], [975, 3390], [1125, 3380], [1560, 3340]]
const LAKE := [432, 5346, 80]
const LAVA := [[[-18, 4051], [123, 4108], [102, 4167], [162, 4243], [252, 4269]], [[-18, 4210], [120, 4226], [165, 4243]], [[1515, 2053], [1383, 2094], [1395, 2148], [1515, 2194]]]
const H := 5700  # высота карты: она в два с половиной раза длиннее Севера, чтобы между местами было далеко
const SNOW := 1950.0  # выше этой строки карты снег
const RIDGE := Vector2(-230, -40)  # хребет за троном: от и до, считая от самого трона. Сквозь него ведёт только проход Вожака

## кто пойдёт в бой за место. Отряд каждый раз собирается заново: на каждое место в строю свой набор, двух одинаковых бойцов не бывает
const TROOPS := {
	town = ["giant", "elder", "giant", "mammoth"], field = ["giant", "thrower"], mill = ["mammoth", "giant", "mammoth"],
	village = ["giant", "elder", "giant"], tavern = ["giant", "elder"], mine = ["giant", "thrower", "giant"],
	camp = ["giant", "elder", "mammoth", "giant"], tower = ["thrower", "giant", "elder"],
	castle = ["giant", "giant", "elder", "thrower", "mammoth"], graves = ["bones", "spirit", "bones", "bones"],
	dungeon = ["bones", "spirit", "bones", "spirit"], den = ["giant", "thrower", "elder", "giant"], cairn = ["spirit", "bones", "elder", "bones"], lair = ["giant", "beast", "thrower", "beast"]}
const BANDS := [["giant", "giant"], ["giant", "thrower"], ["giant", "elder"], ["mammoth", "giant"], ["mammoth", "thrower"], ["elder", "giant", "thrower"], ["beast", "giant", "beast"], ["bones", "bones", "spirit"], ["mammoth", "elder"], ["elder", "beast", "beast"]]
const MOST := 3  # сколько шаек бродит по долине
const POWER := [1500.0, 1300.0, 1100.0, 950.0, 800.0, 640.0, 520.0]  # сила охраны по рядам карты, от снегов к вратам
## боссы и кто выходит вместе с ними
const GATE := ["strazh_vrat", "stalnoy_titan", "zhelezny_krushitel", "kostolom"]
const THRONE := ["skovanny_vozhak", "nesokrushimy", "stalnoy_titan", "kostolom"]
const HIRE := {village = ["velikan", "velikan_shaman"], town = ["velikan", "velikan_shaman", "mamont"], tavern = ["velikan", "mamont"], castle = ["velikan", "velikan_shaman", "mamont"], camp = ["velikan", "mamont"], mill = ["mamont"]}

static var pools := {}
static func pool(k: String) -> Array:
	if pools.is_empty():
		for id in D.units:
			var u: Dictionary = D.units[id]
			if u.tag and not id in ["kostyanoy_golem", "kostyanoy_koloss", "kostyanoy_titan", "gnevnyy_dukh", "dukh_buri", "banshi"]:
				continue
			var b: String = u.branch
			var q := "thrower" if b == "giant" and u.range > 1 else b if b in ["giant", "elder", "mammoth"] else "bones" if b == "skeleton" and u.tier > 1 else b if b in ["spirit", "beast"] and u.tier > 1 else ""
			if q != "" and not id in ["yadovitaya_gidra"] and not "drakon" in id and not "gidra" in id:
				pools.get_or_add(q, []).append(id)
	return pools.get(k, [])
## отряд места или шайка силой около want: из многих случайных берём самый близкий по силе
static func army(S: Node, kind: String, want: float) -> Array:
	var best: Array = []
	var gap := INF
	for t in 90:
		var plan: Array = TROOPS[kind] if TROOPS.has(kind) else BANDS.pick_random()
		var l: Array = []
		for k in plan.slice(0, randi_range(2, plan.size())):
			var c: Array = pool(k).filter(func(id): return not id in l)
			if c.size():
				l.append(c.pick_random())
		var d: float = absf(S.power(l) / want - 1.0)
		if d < gap:
			gap = d
			best = l
		if d < 0.15:
			break
	best.sort_custom(func(a, b): return S.power([a]) > S.power([b]))
	return best

static func spot(x: float, y: float) -> Vector2:
	return Vector2(x, y)
static func names() -> Array:
	return SPOTS.keys()
static func curve(l: Array) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in l.size() - 1:
		var a: Vector2 = l[maxi(0, i - 1)]
		var d: Vector2 = l[mini(l.size() - 1, i + 2)]
		var n := maxi(2, int(l[i].distance_to(l[i + 1]) / 7))
		for k in n:
			out.append(l[i].cubic_interpolate(l[i + 1], a, d, float(k) / n))
	out.append(l[-1])
	return out
