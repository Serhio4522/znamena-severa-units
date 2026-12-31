extends RefCounted
## Долина великанов: вторая карта похода. Места, дороги, река и лава стоят всегда одинаково, лес и горы растут от зерна похода.
## Точки взяты с наброска автора (900x1700) и растянуты на размер обычной карты.
## Всё, что можно менять руками, собрано здесь: места, кто их держит, сила охраны и отряды боссов

## имя -> [x, y, вид места (от него услуги, доход и поле боя), картинка, название, подпись, описание]. Вид cross — развилка
const SPOTS := {
	gates = [450, 1540, "gates", "v_gates", "Врата великанов", "Дорога домой", "Створы открыты: ключ от них теперь у вас. За вратами Север, там всё идёт своим чередом."],
	j1 = [450, 1420, "cross"],
	market = [226, 1392, "town", "v_market", "Торжище", "Торг великанов", "Под полосатыми шатрами торгуют всем, что пролезет в мешок великана. Чужие деньги здесь любят."],
	lodge = [108, 1512, "field", "v_lodge", "Дом рыбака", "Хутор у озера", "Сети висят на бивнях. Рыбы хватает и на продажу: 6 золота в день."],
	house = [694, 1316, "village", "v_house", "Стойбище", "Селение великанов", "Четыре дома, один костёр. Здесь можно выспаться и нанять Великана или шамана."],
	kettle = [450, 1232, "tavern", "v_kettle", "Великий котёл", "Общий стол", "Варево не остывает сто лет. Кто поел из котла, тот гость, а гостей в долине не бьют."],
	j2 = [452, 1130, "cross"],
	forge = [172, 1196, "mine", "v_forge", "Кузня титанов", "Кузня", "Горн питает живая лава. Приносит 20 золота в день тому, кто её держит."],
	pen = [720, 1150, "mill", "v_pen", "Загон мамонтов", "Загон", "Шерсть и молоко дают 8 золота в день. Здесь же можно взять Мамонта в отряд."],
	quarry = [752, 968, "mine", "v_quarry", "Каменоломня", "Каменоломня", "Отсюда вывезли камень на все замки долины. Приносит 20 золота в день."],
	j3 = [450, 880, "cross"],
	arena = [214, 874, "camp", "v_arena", "Арена", "Арена", "Великаны решают здесь споры. Победителя слушают, проигравшего уносят."],
	castle = [690, 800, "castle", "v_castle", "Чёрная твердыня", "Замок великанов", "Базальтовые стены, красные крыши. Кто держит твердыню, получает 30 золота в день."],
	watch = [486, 806, "tower", "v_watch", "Дозорная башня", "Башня", "На крыше горит сигнальный огонь. С неё видно полдолины."],
	j4 = [452, 700, "cross"],
	circle = [420, 640, "shrine", "v_circle", "Круг шаманов", "Святое место", "Знаки на камнях светятся сами. Раз в день голубое пламя лечит весь отряд."],
	barrow = [150, 690, "graves", "v_barrow", "Курганы предков", "Могилы вождей", "Под холмами лежат старые вожди. Лежат не все."],
	cave = [772, 556, "lair", "v_cave", "Логово людоеда", "Пещера", "Вместо двери клыки. Кости у входа свежие, и не только звериные."],
	j5 = [330, 610, "cross"],
	j6 = [300, 540, "cross"],
	fallen = [196, 520, "dungeon", "v_fallen", "Поле павших", "Кости дракона", "Здесь великаны убили последнего старого дракона. Мечи из его рёбер так никто и не вынул."],
	icehouse = [742, 392, "village", "v_house", "Горный хутор", "Селение в снегах", "Последний тёплый дом перед перевалом. Можно переночевать и нанять Великана или шамана."],
	j7 = [330, 480, "cross"],
	nest = [392, 448, "lair", "v_nest", "Гнездо каменного орла", "Гнездо", "Орёл прилетает раз в год. Яйца стерегут круглый год."],
	j8 = [430, 380, "cross"],
	stars = [560, 468, "hut", "v_stars", "Башня звездочёта", "Башня", "Звездочёт давно ушёл на Олимп и не вернулся. Дверь открыта."],
	icecastle = [150, 356, "castle", "v_icecastle", "Ледяной замок", "Замок великанов", "Стены из вечного льда держатся на морозе и упрямстве. Приносит 30 золота в день."],
	throne = [450, 290, "throne", "v_throne", "Трон Вожака", "Дорога на Олимп", "За троном начинается подъём на Олимп. Скованный Вожак никого туда не пускает."]}
const FROM := "gates"
## дороги: места по порядку, между ними изгибы
const WAYS := [["gates", "j1"], ["j1", [470, 1330], "kettle"], ["kettle", "j2"], ["j2", [450, 1050], [450, 985], [450, 920], "j3"], ["j3", [466, 850], "watch"], ["watch", [440, 762], "j4"], ["j4", [400, 672], "j5"], ["j5", "j6"], ["j6", "j7"], ["j7", [356, 420], "j8"], ["j8", "throne"],
	["j1", [330, 1440], "market"], ["market", [170, 1470], "lodge"], ["j1", [540, 1440], [612, 1462], [660, 1390], "house"], ["kettle", [330, 1250], "forge"], ["kettle", [590, 1220], "pen"], ["j2", [300, 1150], "forge"], ["house", [770, 1240], "pen"],
	["j3", [340, 910], "arena"], ["j3", [570, 860], "castle"], ["castle", [800, 880], "quarry"], ["arena", [90, 800], "barrow"], ["j4", "circle"], ["j5", [240, 660], "barrow"], ["j4", [600, 660], "cave"], ["j6", "fallen"], ["cave", [680, 480], "icehouse"], ["j7", "nest"], ["j8", [500, 430], "stars"], ["stars", [650, 450], "icehouse"], ["fallen", [110, 440], "icecastle"], ["icecastle", [290, 370], "j8"]]
const EXTRA := [["v_house2", 810, 1246], ["v_house3", 812, 1392], ["v_house2", 604, 1412]]  # остальные дома стойбища
const RIFT := [[-80, 1050], [90, 1062], [220, 1012], [450, 985], [600, 1040], [700, 1034], [980, 1010]]
const LAKE := [208, 1600, 88]
const LAVA := [[[-60, 1080], [34, 1124], [20, 1170], [60, 1230], [120, 1250]], [[-60, 1204], [30, 1216], [60, 1230]], [[960, 590], [872, 622], [880, 664], [960, 700]]]
const SNOW := 800.0  # выше этой строки карты снег

## кто пойдёт в бой за место: первый — старший
const GUARDS := {
	town = [["ogromny_velikan", "zhelezny_velikan", "velikan"], ["kostoprav", "ogromny_velikan", "zhelezny_velikan"]],
	field = [["velikan", "velikan"]], mill = [["mamont_taran", "mamont", "velikan"]],
	village = [["ogromny_velikan", "velikan", "velikan_metatel"], ["govoryashchiy_s_kamnyami", "velikan", "ogromny_velikan"]],
	tavern = [["zadira", "bubenshchik", "velikan"]],
	mine = [["zhelezny_krushitel", "zhelezny_velikan", "velikan"], ["metatel_valunov", "bouler", "velikan"]],
	camp = [["buyan", "barabanshchik_voyny", "zadira"], ["krivoy_biven", "gruda_myshts", "zadira"]], tower = [["skalolom", "metatel_valunov", "zhelezny_velikan"]],
	castle = [["nesokrushimy", "stalnoy_titan", "kostolom", "kamnekat"], ["zemlekrushitel", "stalnoy_titan", "vladyka_meteli", "skalolom"], ["sokrushitel_sten", "khodyachaya_krepost", "lekar_plemeni", "stalnoy_titan"]],
	graves = [["kostyanoy_titan", "kostyanoy_koloss", "kostyanoy_koloss", "kostyanoy_golem"]],
	dungeon = [["kostyanoy_titan", "kostyanoy_koloss", "gnevnyy_dukh", "gnevnyy_dukh"]],
	lair = [["gruda_myshts", "medved", "medved", "shipasty_gromila"], ["syn_gor", "metatel_valunov", "metatel_valunov"]]}
const BANDS := [["velikan", "velikan"], ["velikan", "velikan_metatel"], ["ogromny_velikan", "velikan"], ["zhelezny_velikan", "velikan_metatel"], ["zadira", "velikan"], ["bouler", "velikan", "velikan"], ["mamont", "velikan"], ["velikan_shaman", "velikan", "velikan"], ["zovushchiy_veter", "ogromny_velikan"], ["kosmaty_mamont", "velikan_metatel"]]
const POWER := [1500.0, 1300.0, 1100.0, 950.0, 800.0, 640.0, 520.0]  # сила охраны по рядам карты, от снегов к вратам
## боссы и кто выходит вместе с ними
const GATE := ["strazh_vrat", "stalnoy_titan", "zhelezny_krushitel", "kostolom"]
const THRONE := ["skovanny_vozhak", "nesokrushimy", "stalnoy_titan", "kostolom"]
const HIRE := {village = ["velikan", "velikan_shaman"], town = ["velikan", "velikan_shaman", "mamont"], tavern = ["velikan", "mamont"], castle = ["velikan", "velikan_shaman", "mamont"], camp = ["velikan", "mamont"], mill = ["mamont"]}

static func spot(x: float, y: float) -> Vector2:
	return Vector2(75 + x * 1.5, 70 + y * 1.28)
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
