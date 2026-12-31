class_name Field
extends Node2D
## Поле боя: какого размера, из чего пол, где камни, укрытия, высоты и вода, и как всё это выглядит.
## plan() решает правила, остальное рисует. Картинки делает tools/fields.py

const HW := 62.0
const HR := 54.0
## a пол, b второй пол, c земля за краем, edge вид края, rock нельзя пройти, hide укрытия, high высота, air воздух, gloom темнота, back дома сзади
## out — сколько клеток выхода внизу (от и до), bar — чем закрыт остальной нижний край, big и low — редкие большие и малые вещи за краем поля
## high — где есть куда забраться: помост или камень в замке, холмик в поле, уступ в горах. На мосту высоты нет
## deco мелочь на земле, mark приметная вещь у дороги за врагами, open под открытым небом, beast кто летает
const KIND := {
	court = {name = "Двор замка", a = "court", b = "grass", c = "forest", path = 40.0, way = "dirt", blob = 7, edge = "wall", out = [1, 2], big = ["oak0", "oak1", "fir1", "fir2", "fir3"], low = ["bush_green0", "bush_green1", "bush_green2", "bush_green3"], rock = ["statue", "barrels", "crates", "well", "cart", "hay"], hide = ["low0", "low1"], high = ["court"], air = "leaf", gloom = 0.12, open = 1, deco = ["crack0", "crack1", "straw0", "arrow", "rubble0", "tuft0", "tuft1", "shield"]},
	hall = {name = "Тронный зал", a = "hall", b = "hall", c = "rock", path = 46.0, way = "court", neat = 1, edge = "hwall", out = [2, 2], big = [], low = [], rock = ["rcolumn", "statue", "rcolumn", "brazier"], hide = ["low0", "low1"], high = ["court"], air = "dust", gloom = 0.34, deco = ["crack0", "crack1", "sword", "shield", "rubble1"]},
	scourt = {name = "Снежный замок", a = "court", b = "snow", c = "snow", path = 40.0, way = "dirt", blob = 11, edge = "swall", out = [1, 2], big = ["sfir0", "sfir1", "sfir2", "soak0"], low = ["bush_snow0", "bush_snow2"], rock = ["statue", "barrels", "sboulder0", "crates"], hide = ["slow0", "slow1"], high = ["court"], air = "snow", gloom = 0.1, deco = ["crack0", "srubble0", "srubble1", "arrow", "stuft0"]},
	# осада: злодей пробил боковую стену, в замке ещё держится охрана
	siege = {name = "Осаждённый замок", a = "court", b = "grass", c = "forest", path = 40.0, way = "dirt", blob = 7, breach = 1, edge = "wall", out = [1, 2], big = ["oak0", "oak1", "fir1", "fir2", "fir3"], low = ["bush_green0", "bush_green1", "bush_green2", "bush_green3"], rock = ["statue", "barrels", "crates", "well", "cart", "hay"], hide = ["low0", "low1"], high = ["court"], air = "leaf", gloom = 0.12, open = 1, deco = ["crack0", "crack1", "rubble0", "rubble1", "arrow", "arrow", "sword", "shield", "tuft0"]},
	ssiege = {name = "Осаждённый замок", a = "court", b = "snow", c = "snow", path = 40.0, way = "dirt", blob = 11, breach = 1, edge = "swall", out = [1, 2], big = ["sfir0", "sfir1", "sfir2", "soak0"], low = ["bush_snow0", "bush_snow2"], rock = ["statue", "barrels", "sboulder0", "crates"], hide = ["slow0", "slow1"], high = ["court"], air = "snow", gloom = 0.1, deco = ["crack0", "crack1", "rubble0", "rubble1", "arrow", "arrow", "sword", "shield", "srubble0"]},
	village = {name = "Деревня", a = "grass", b = "dirt", c = "forest", way = "dirt", path = 58.0, edge = "open", out = [3, 4], bar = ["fence0", "fence1", "fence2"], big = ["oak0", "oak1", "oak2", "hay", "oak3"], low = ["bush_green0", "bush_green1", "bush_green2", "bush_green3", "fern0", "stump", "peb1"], rock = ["hay", "cart", "well", "barrels", "oak0", "crates"], hide = ["fence", "hedge0", "fence"], high = ["grass"], air = "leaf", back = 1, open = 1, beast = "fly", deco = ["straw0", "straw1", "flower0", "flower2", "tuft0", "tuft1", "tuft2", "fern0"]},
	meadow = {name = "Луг", a = "grass", b = "dirt", c = "forest", way = "dirt", path = 44.0, edge = "open", out = [2, 3], bar = ["hedge0", "hedge1", "hedge2", "bush_green3"], big = ["oak0", "oak2", "oak3", "fir2", "boulder1"], low = ["bush_green0", "bush_green1", "bush_green2", "bush_green3", "fern0", "fern1", "peb0", "peb1"], rock = ["oak2", "boulder0", "oak0", "boulder1"], hide = ["hedge1", "hedge0", "hedge2"], high = ["grass"], air = "leaf", back = 1, open = 1, beast = "fly", deco = ["tuft2", "flower0", "flower1", "flower2", "flower3", "tuft0", "tuft1", "fern1"]},
	farm = {name = "Нива", a = "grass", b = "dirt", c = "forest", way = "dirt", path = 44.0, edge = "open", out = [3, 4], bar = ["fence0", "fence1", "fence2"], big = ["oak0", "oak2", "oak1"], low = ["bush_green0", "bush_green1", "bush_green2", "bush_green3", "fern0", "fern1"], rock = ["hay", "oak2", "crates", "cart"], hide = ["fence", "hedge0", "logs", "hedge2"], high = ["grass"], air = "leaf", back = 1, wheat = 1, open = 1, beast = "fly", deco = ["straw0", "flower0", "flower1", "flower2", "flower3", "tuft0", "tuft1", "fern1"]},
	camp = {name = "Лагерь разбойников", a = "grass", b = "dirt", c = "forest", way = "dirt", path = 48.0, blob = 9, edge = "open", out = [3, 4], bar = ["stakes0", "stakes1", "stakes2"], big = ["fir1", "fir3", "oak1", "fir2", "oak3"], low = ["bush_green0", "bush_green1", "bush_green2", "bush_green3", "crates", "barrels", "stump", "logs1"], rock = ["tentr", "crates", "barrels", "campfire", "cart", "tentb"], hide = ["stakes", "logs", "stakes"], high = ["wood"], air = "leaf", gloom = 0.2, open = 1, mark = ["tentr", "tentb"], deco = ["bones", "arrow", "sword", "shield", "straw0", "tuft0", "tuft1", "stump"]},
	forest = {name = "Лес", a = "forest", b = "dirt", c = "forest", way = "dirt", path = 34.0, edge = "open", out = [2, 3], bar = ["hedge1", "rlogs0", "hedge0", "hedge2", "rlogs1"], big = ["oak0", "fir1", "oak1", "fir2", "oak3", "fir3", "mboulder1"], low = ["bush_green0", "bush_green1", "bush_green2", "bush_green3", "fern0", "fern1", "fern2", "mpeb0", "stump"], rock = ["oak0", "fir1", "oak1", "mboulder0", "fir2", "mboulder1"], hide = ["hedge1", "rlogs", "hedge0"], high = ["moss"], air = "fly", gloom = 0.16, open = 1, mark = ["obelisk", "mboulder2"], deco = ["fern0", "fern1", "fern2", "mush", "mush", "tuft0", "tuft2", "stump", "flower3"]},
	glade = {name = "Грибная роща", a = "forest", b = "forest", c = "forest", way = "dirt", path = 34.0, edge = "open", out = [2, 2], bar = ["hedge1", "hedge2", "bush_green3", "hedge2", "mpeb2"], big = ["oak1", "fir3", "shroom2", "fir1", "oak3", "shroom0"], low = ["bush_green0", "bush_green1", "bush_green2", "bush_green3", "fern0", "fern1", "fern2", "mpeb0"], rock = ["shroom0", "shroom1", "shroom2", "mboulder1", "crystalp"], hide = ["hedge2", "rlogs"], high = ["moss"], air = "fly", gloom = 0.46, lamp = "teal", beast = "fly", mark = ["obelisk", "shroom1"], deco = ["fern0", "fern1", "fern2", "mush", "mush", "mush", "flower3", "flower0"]},
	autumn = {name = "Осенний лес", a = "grass", b = "dirt", c = "forest", way = "dirt", path = 36.0, edge = "open", out = [2, 3], bar = ["hedgef", "logs1", "hedgef", "bush_fall3", "logs2"], big = ["maple0", "maple1", "maple2", "oak1"], low = ["bush_fall0", "bush_fall1", "bush_fall2", "bush_fall3", "peb0", "stump", "fern0"], rock = ["maple0", "maple1", "boulder1", "maple2"], hide = ["hedgef", "logs"], high = ["grass"], air = "fall", gloom = 0.06, open = 1, mark = ["obelisk", "boulder2"], deco = ["leaves0", "leaves1", "leaves0", "leaves1", "mush", "stump", "fern0", "tuft1"]},
	grave = {name = "Кладбище", a = "ruin", b = "forest", c = "forest", path = 36.0, way = "dirt", blob = 13, edge = "open", out = [2, 2], bar = ["rlow0", "rlow1"], big = ["deadtree0", "deadtree1", "fir1", "deadtree2", "deadtree3", "graves0", "graves1"], low = ["bush_dead0", "bush_dead1", "bush_dead2", "mpeb0", "fern1"], rock = ["deadtree0", "rcolumnb", "mboulder1", "deadtree1", "rcolumn", "deadtree2"], hide = ["graves0", "graves1", "graves2"], high = ["ruin"], air = "wisp", gloom = 0.3, fog = 1, beast = "bat", mark = ["statue", "obelisk"], deco = ["skull", "bones", "crack0", "crack1", "fern0", "rubble0", "tuft1", "leaves0"]},
	crypt = {name = "Подземелье", a = "crypt", b = "rock", c = "rock", path = 40.0, way = "court", blob = 4, edge = "cwall", out = [1, 2], big = [], low = ["peb0", "peb1"], rock = ["column", "brazier", "columnb", "statue", "brazier"], hide = ["coffin", "clow0", "clow1"], high = ["crypt"], air = "dust", gloom = 0.5, beast = "bat", deco = ["skull", "bones", "crack0", "crack1", "crubble0", "crubble1", "puddle0", "sword"]},
	cave = {name = "Пещера", a = "rock", b = "dirt", c = "rock", path = 40.0, way = "dirt", blob = 9, edge = "open", out = [2, 2], bar = ["ledge"], big = ["stalag", "boulder1", "stalag", "boulder3", "boulder0"], low = ["peb0", "peb1", "peb2"], rock = ["boulder0", "stalag", "crystal", "boulder1", "boulder3"], hide = ["ribs", "rlogs"], high = ["rock"], air = "dust", gloom = 0.42, beast = "bat", mark = ["bigskull", "crystal"], deco = ["puddle0", "puddle1", "bones", "skull", "rubble0", "rubble1", "crack1"]},
	mine = {name = "Рудник", a = "rock", b = "dirt", c = "rock", way = "dirt", path = 50.0, edge = "open", out = [2, 3], bar = ["ledge"], big = ["boulder1", "stalag", "crates", "boulder3", "barrels"], low = ["peb0", "peb1", "peb2", "logs1"], rock = ["crates", "boulder1", "cart", "brazier", "crystal", "barrels"], hide = ["logs", "low0"], high = ["wood", "rock"], air = "dust", gloom = 0.32, deco = ["rubble0", "rubble1", "crack0", "puddle0", "straw1", "rubble0"]},
	cliff = {name = "Перевал", a = "rock", b = "dirt", c = "rock", way = "dirt", path = 46.0, edge = "open", out = [3, 4], bar = ["ledge"], big = ["fir0", "boulder0", "boulder1", "fir1", "deadtree0", "boulder3"], low = ["peb0", "peb1", "peb2", "bush_dead1", "bush_green1"], rock = ["boulder0", "boulder1", "fir0", "boulder2"], hide = ["low0", "rlogs", "low1"], high = ["rock"], air = "dust", tall = 2, open = 1, deco = ["rubble0", "rubble1", "crack0", "crack1", "bones", "tuft0", "arrow"]},
	swamp = {name = "Топь", a = "forest", b = "dirt", c = "forest", path = 34.0, way = "dirt", blob = 8, edge = "open", out = [2, 2], bar = ["moat"], big = ["deadtree1", "deadtree3", "fir2", "deadtree0", "mboulder0", "oak1"], low = ["bush_dead0", "bush_dead2", "bush_green1", "fern0", "fern2", "mpeb0"], rock = ["deadtree1", "mboulder0", "deadtree3"], hide = ["rlogs", "hedge1"], high = ["moss"], air = "fly", gloom = 0.24, pools = 2, fog = 1, open = 1, murk = 1, mark = ["obelisk", "bigskull"], deco = ["puddle0", "puddle1", "fern0", "fern1", "fern2", "mush", "bones"]},
	bridge = {name = "Переправа", a = "grass", b = "dirt", c = "forest", way = "dirt", path = 56.0, edge = "open", out = [2, 3], bar = ["hedge0", "fence1", "hedge1", "fence0"], big = ["oak0", "fir2", "oak2", "oak3", "fir1"], low = ["bush_green0", "bush_green1", "bush_green2", "bush_green3", "fern0", "peb0"], rock = [], hide = ["fence", "hedge0"], high = [], air = "leaf", deck = 1, open = 1, beast = "fly", deco = ["fern0", "flower0", "flower2", "tuft0", "tuft1", "rubble0"]},
	snow = {name = "Снежная тропа", a = "snow", b = "rock", c = "snow", way = "rock", path = 34.0, edge = "open", out = [2, 3], bar = ["slow0", "shedge0", "slow1", "shedge1", "shedge2"], big = ["sfir1", "sfir2", "sdeadtree0", "sfir3", "soak1", "sboulder1", "sfir0"], low = ["bush_snow0", "bush_snow1", "bush_snow2", "bush_snow3", "speb0", "speb1"], rock = ["sboulder0", "sfir1", "sdeadtree0", "crystal", "sboulder1", "sdeadtree1"], hide = ["shedge0", "slow0", "shedge1"], high = ["snow"], air = "snow", mark = ["crystal", "sboulder2"], deco = ["stuft0", "stuft1", "stuft2", "srubble0", "srubble1", "bones"]},
	lava = {name = "Логово дракона", a = "lava", b = "rock", c = "lava", path = 40.0, way = "rock", blob = 6, edge = "open", out = [2, 2], bar = ["bledge"], big = ["bstalag", "bboulder0", "bboulder1", "bstalag", "bboulder3"], low = ["bpeb0", "bpeb1", "bpeb2"], rock = ["bboulder0", "bstalag", "bboulder1", "bboulder2"], hide = ["ribs"], high = ["lava"], air = "ember", gloom = 0.3, pools = 2, lava = 1, mark = ["bigskull"], deco = ["bones", "bones1", "skull", "skull1", "hot0", "hot1", "brubble0", "brubble1", "sword", "shield"]},
	icelair = {name = "Логово ледяного дракона", a = "ice", b = "snow", c = "ice", path = 40.0, way = "snow", blob = 5, edge = "open", out = [2, 2], bar = ["iledge"], big = ["ishard0", "sboulder0", "sboulder1", "ishard1", "sboulder2"], low = ["speb0", "speb1", "srubble0"], rock = ["sboulder0", "ishard0", "sboulder1", "ishard1"], hide = ["iribs"], high = ["ice"], air = "snow", gloom = 0.2, pools = 2, murk = 2, mark = ["ibigskull"], deco = ["ibones", "ibones1", "iskull", "iskull", "srubble0", "srubble1", "sword", "shield"]},
	mire = {name = "Логово гидры", a = "bog", b = "dirt", c = "bog", path = 34.0, way = "dirt", blob = 5, edge = "open", out = [2, 2], bar = ["moat"], big = ["deadtree1", "driftwood0", "deadtree3", "deadtree0", "driftwood1", "deadtree2"], low = ["bush_dead0", "bush_dead2", "tussock0", "fern2", "tussock1", "mpeb0"], rock = ["deadtree1", "driftwood0", "eggs", "deadtree3", "driftwood1"], hide = ["tussock0", "tussock1", "ribs"], high = ["bog"], air = "gas", gloom = 0.16, pools = 3, fog = 1, murk = 1, open = 1, mark = ["bigskull", "eggs"], deco = ["puddle0", "puddle1", "fern2", "mush", "bones", "bones1", "skull", "skull1", "fern0"]},
	# долина великанов: деревья и камни огромные, свои бойцы нарисованы мельче (vale). Предметы рисует tools/giants.py
	vale = {name = "Пустошь великанов", vale = 1, a = "vale", b = "dirt", c = "vale", way = "dirt", path = 46.0, edge = "open", out = [2, 3], bar = ["vlog0", "vlog1", "vlog2", "hedge1"], big = ["vfir0", "vfir1", "voak0", "vfir2", "voak1", "vfir3", "voak2", "vboulder2"], low = ["bush_green0", "bush_green1", "bush_green3", "fern0", "fern1", "mpeb0", "mpeb1"], rock = ["vboulder0", "vstump", "vfirs", "vskull", "vfirs", "vsnag"], hide = ["vlog", "hedge0", "vlog"], high = ["moss", "rock"], air = "leaf", gloom = 0.18, open = 1, mark = ["vaxe", "vtotem", "vhead"], deco = ["bones", "bones1", "fern0", "fern1", "tuft0", "tuft2", "crack0", "mush", "skull"]},
	vwood = {name = "Исполинский лес", vale = 1, a = "forest", b = "vale", c = "vale", way = "dirt", path = 34.0, blob = 9, edge = "open", out = [2, 3], bar = ["vlog0", "hedge0", "vlog1", "hedge1", "vlog2"], big = ["vfir3", "voak1", "vfir1", "vfir0", "voak0", "vfir3", "vdeadtree1"], low = ["bush_green0", "bush_green1", "bush_green3", "fern0", "fern1", "mpeb0", "mpeb1"], rock = ["vstump", "vfirs", "vsnag", "vfirs", "vboulder0"], hide = ["vlog", "vlog", "hedge1"], high = ["moss"], air = "fly", gloom = 0.26, open = 1, mark = ["vtotem", "vhead", "vaxe"], deco = ["bones", "bones1", "fern0", "fern1", "tuft0", "tuft2", "crack0", "mush", "skull"]},
	vsnow = {name = "Снега великанов", vale = 1, a = "snow", b = "rock", c = "snow", way = "rock", path = 36.0, edge = "open", out = [2, 3], bar = ["vslog0", "shedge0", "vslog1", "shedge1", "vslog2"], big = ["vsfir0", "vsfir1", "vsfir2", "vsfir3", "vsboulder2", "vsdeadtree0"], low = ["bush_snow0", "bush_snow2", "speb0", "speb1", "bush_snow3"], rock = ["vsboulder0", "vsfirs", "vsstump", "vssnag", "vsfirs", "vsskull"], hide = ["vslog", "shedge0", "vslog"], high = ["snow"], air = "snow", gloom = 0.08, mark = ["vsaxe", "vshead"], deco = ["stuft0", "stuft1", "stuft2", "srubble0", "srubble1", "bones"]},
	vcamp = {name = "Стойбище великанов", vale = 1, a = "vale", b = "dirt", c = "vale", way = "dirt", path = 54.0, blob = 9, edge = "open", out = [3, 4], bar = ["vtusks0", "vtusks1", "vtusks2"], big = ["vfir0", "vfir1", "voak0", "vfir2", "voak1", "vfir3", "voak2", "vboulder2"], low = ["bush_green0", "bush_green1", "bush_green3", "fern0", "fern1", "mpeb0", "mpeb1"], rock = ["vkettle", "vtable", "vstump", "vfirs", "vkettle"], hide = ["vtusks", "vlog", "vtusks"], high = ["wood", "moss"], air = "leaf", gloom = 0.2, open = 1, back = 1, mark = ["vtent", "vtotem"], deco = ["straw0", "straw1", "bones", "bones1", "tuft0", "tuft1", "fern0"]},
	varena = {name = "Арена великанов", vale = 1, a = "vstone", b = "dirt", c = "vale", way = "dirt", path = 60.0, blob = 12, edge = "open", out = [2, 3], bar = ["vtusks0", "vtusks1", "vtusks2"], big = ["vboulder2", "vtotem", "vfir1", "vtent", "vboulder3", "vfir2"], low = ["bush_green0", "bush_green1", "bush_green3", "fern0", "fern1", "mpeb0", "mpeb1"], rock = ["vskull", "vmenhir0", "brazier", "vmenhir2"], hide = ["vtusks", "vribs"], high = ["court"], air = "dust", gloom = 0.2, open = 1, back = 1, mark = ["vtotem", "vhead"], deco = ["bones", "bones1", "skull", "skull1", "sword", "shield", "crack0", "arrow"]},
	vyard = {name = "Двор твердыни", vale = 1, a = "vstone", b = "vale", c = "vale", path = 44.0, way = "dirt", blob = 6, edge = "gwall", out = [1, 2], big = ["vfir0", "vfir1", "voak0", "vfir3"], low = ["bush_green0", "bush_green1", "bush_green3", "fern0", "fern1", "mpeb0", "mpeb1"], rock = ["vtable", "vkettle", "vmenhir0", "barrels", "vboulder0", "vanvil"], hide = ["low0", "low1", "vlog"], high = ["court"], air = "leaf", gloom = 0.2, open = 1, deco = ["crack0", "crack1", "straw0", "bones", "rubble0", "tuft0", "tuft1", "shield"]},
	vice = {name = "Двор ледяного замка", vale = 1, a = "vstone", b = "snow", c = "snow", path = 44.0, way = "snow", blob = 14, edge = "iwall", out = [1, 2], big = ["vsfir0", "vsfir1", "vsfir3"], low = ["bush_snow0", "bush_snow2", "speb0", "speb1", "bush_snow3"], rock = ["vmenhir1", "vsboulder0", "vtable", "barrels", "vssnag"], hide = ["slow0", "slow1", "vslog"], high = ["snow"], air = "snow", gloom = 0.1, deco = ["stuft0", "stuft1", "srubble0", "srubble1", "bones", "crack0"]},
	vgate = {name = "Врата великанов", vale = 1, a = "snow", b = "vstone", c = "snow", path = 60.0, way = "vstone", blob = 10, edge = "gwall", out = [1, 2], big = ["vsfir0", "vsfir1", "vsfir3"], low = ["bush_snow0", "bush_snow2", "speb0", "speb1", "bush_snow3"], rock = ["vsboulder0", "vsstump", "vmenhir0", "vsskull", "vsboulder1"], hide = ["slow0", "slow1", "vslog"], high = ["snow"], air = "snow", gloom = 0.14, deco = ["stuft0", "stuft1", "srubble0", "bones", "bones1", "skull", "sword"]},
	vthrone = {name = "Трон Вожака", vale = 1, gate = "vthrone", a = "vstone", b = "snow", c = "snow", path = 60.0, way = "snow", blob = 12, edge = "gwall", out = [2, 2], big = ["vsfir0", "vsfir1", "vsfir3"], low = ["bush_snow0", "bush_snow2", "speb0", "speb1", "bush_snow3"], rock = ["vmenhir1", "vsskull", "vmenhir0", "brazier", "vmenhir2"], hide = ["slow0", "vribs", "slow1"], high = ["snow"], air = "snow", gloom = 0.22, deco = ["stuft0", "srubble0", "bones", "bones1", "skull", "skull1", "sword", "shield"]},
	vforge = {name = "Кузня титанов", vale = 1, a = "vash", b = "lava", c = "lava", path = 44.0, way = "rock", blob = 10, edge = "open", out = [2, 2], bar = ["bledge"], big = ["bboulder0", "vboulder2", "bstalag", "vdeadtree0", "bboulder1", "vboulder3"], low = ["bpeb0", "bpeb1", "bpeb2"], rock = ["vanvil", "bboulder0", "brazier", "vanvil", "bboulder1"], hide = ["vribs", "low1"], high = ["lava"], air = "ember", gloom = 0.3, lava = 1, back = 1, deco = ["hot0", "hot1", "brubble0", "brubble1", "sword", "shield", "bones"]},
	vquarry = {name = "Каменоломня великанов", vale = 1, a = "rock", b = "vale", c = "rock", way = "dirt", path = 48.0, blob = 8, edge = "open", out = [2, 3], bar = ["ledge"], big = ["vboulder2", "vfir0", "vboulder3", "vfir2", "vboulder2"], low = ["peb0", "peb1", "peb2", "mpeb0"], rock = ["vboulder0", "vboulder1", "crates", "vboulder0", "vsnag"], hide = ["low0", "vlog", "low1"], high = ["rock"], air = "dust", gloom = 0.2, tall = 2, open = 1, back = 1, mark = ["vtotem", "vhead"], deco = ["rubble0", "rubble1", "crack0", "crack1", "bones", "tuft0"]},
	vstones = {name = "Круг предков", vale = 1, a = "vale", b = "vstone", c = "vale", way = "dirt", path = 36.0, blob = 8, edge = "open", out = [2, 2], bar = ["vlog0", "rlow0", "vlog1", "rlow1"], big = ["vmenhir2", "vfir1", "vdeadtree0", "vfir3", "vmenhir1", "vdeadtree1", "voak1"], low = ["bush_green0", "bush_green1", "bush_green3", "fern0", "fern1", "mpeb0", "mpeb1"], rock = ["vmenhir0", "vmenhir1", "vmenhir2", "vskull"], hide = ["vribs", "vlog"], high = ["moss", "ruin"], air = "wisp", gloom = 0.32, fog = 1, back = 1, mark = ["vhead", "vtotem"], deco = ["bones", "bones1", "fern0", "fern1", "tuft0", "tuft2", "crack0", "mush", "skull"]},
	vbones = {name = "Поле павших", vale = 1, a = "vash", b = "vale", c = "vale", way = "dirt", path = 40.0, blob = 9, edge = "open", out = [2, 2], bar = ["vlog0", "vtusks1", "vlog2"], big = ["vdeadtree0", "vhead", "vdeadtree1", "vboulder2", "vaxe"], low = ["bush_dead0", "bush_dead1", "mpeb0", "bush_dead2"], rock = ["vskull", "vsnag", "vboulder0", "vskull", "vmenhir0"], hide = ["vribs", "vribs", "ribs"], high = ["ruin"], air = "wisp", gloom = 0.34, fog = 1, beast = "bat", back = 1, mark = ["bigskull", "vaxe"], deco = ["bones", "bones1", "skull", "skull1", "sword", "shield", "arrow", "crack1"]},
	vcave = {name = "Берлога людоеда", vale = 1, a = "rock", b = "vash", c = "rock", path = 40.0, way = "dirt", blob = 9, edge = "open", out = [2, 2], bar = ["ledge"], big = ["vboulder2", "stalag", "vhead", "vboulder3", "boulder1"], low = ["peb0", "peb1", "peb2"], rock = ["vboulder0", "vskull", "stalag", "vkettle", "vboulder1"], hide = ["vribs", "ribs", "vlog"], high = ["rock"], air = "dust", gloom = 0.42, beast = "bat", back = 1, mark = ["vhead", "bigskull"], deco = ["bones", "bones1", "skull", "skull1", "puddle0", "rubble0", "crack1"]},
	vbridge = {name = "Мост через пропасть", vale = 1, a = "vale", b = "dirt", c = "vale", way = "dirt", path = 56.0, edge = "open", out = [2, 3], bar = ["vlog0", "vtusks0", "vlog1"], big = ["vfir0", "vfir1", "voak0", "vfir2", "voak1", "vfir3", "voak2", "vboulder2"], low = ["bush_green0", "bush_green1", "bush_green3", "fern0", "fern1", "mpeb0", "mpeb1"], rock = ["vboulder0", ], hide = ["fence", "hedge0"], high = [], air = "leaf", deck = 1, open = 1, beast = "fly", deco = ["fern0", "flower0", "flower2", "tuft0", "tuft1", "rubble0"]}}
## поле длинное: на телефоне оно занимает всё место между лентой ходов и нижней плашкой. У замка сверху ещё видна стена, в зале трон
const SIZES := [[6, 11], [6, 12], [7, 12], [7, 13], [7, 13], [8, 13], [8, 14]]
const WALLED := [[6, 10], [6, 11], [7, 12], [7, 13], [7, 12], [8, 13], [8, 14]]
const SIEGE := [[7, 11], [8, 11], [8, 12], [8, 13]]
const HALL := [[7, 10], [8, 11], [8, 12]]
const TINY := [5, 6]

# ================================================================ правила
static func inside_(c: Vector2i, w: int, h: int) -> bool:
	return c.y >= 0 and c.y < h and c.x >= 0 and c.x < w * 2 and (c.x + c.y) % 2 == 0

## план поля: {kind, w, h, stones, pools, cover, high, seed, exits}. exits — клетки нижнего ряда, куда выходит тропа: только оттуда можно уйти. tiny — редкая маленькая комната в начале похода
static func plan(kind: String, seed := 0, mine := 6, foes := 6, tiny := false, size := []) -> Dictionary:
	var r = RandomNumberGenerator.new()
	r.seed = seed if seed else randi() + 1
	var K: Dictionary = KIND[kind]
	var most = maxi(mine, foes)
	var s: Array = size
	if s.is_empty():
		var l: Array = (SIEGE if K.has("breach") else HALL if K.edge == "hwall" else WALLED if K.edge != "open" else SIZES).filter(func(q): return q[0] * q[1] >= (mine + foes) * 3.6 and q[0] * 2 >= most)
		if most <= 4:
			l = l.filter(func(q): return q[0] * q[1] <= 84)
		s = l[r.randi() % l.size()] if l.size() else [8, 12] if K.edge == "hwall" else [8, 14]
		if tiny and most <= 5:
			s = TINY
		if K.has("deck"):
			s = [[7, 13], [6, 12], [7, 12]][r.randi() % 3]
	var L = {kind = kind, w = int(s[0]), h = int(s[1]), stones = {}, pools = {}, cover = {}, high = {}, seed = int(r.seed), deck = Rect2()}
	var w: int = L.w
	var h: int = L.h
	if K.has("breach"):
		L.flank = 1 if int(r.seed) % 2 else -1  # с какой стороны пролом
	L.exits = _exits(K, w, h, L.seed)
	L.rain = K.has("open") and kind in Storm.RAINY and int(r.seed) % 6 == 0  # в замке и в логове дождя нет
	if K.has("deck"):
		var a = h / 2 - 2
		var b = h - 1 - a
		var c0: int = w - 3
		var c1: int = w + 2
		for y in range(a, b + 1):
			for x in w * 2:
				if (x + y) % 2 == 0 and (x < c0 or x > c1):
					L.pools[Vector2i(x, y)] = 1
		L.deck = Rect2(c0 * HW / 2 - 2, a * HR - 14, (c1 - c0) * HW / 2 + 66, (b - a + 1) * HR + 46)
	var free = func(c: Vector2i) -> bool: return inside_(c, w, h) and not L.stones.has(c) and not L.pools.has(c) and not L.cover.has(c) and not L.high.has(c)
	# всё ставим парами, напротив друг друга: ни у кого нет преимущества
	var M = w * 2 - 1 if h % 2 == 0 else w * 2 - 2
	var twin = func(c: Vector2i) -> Vector2i: return Vector2i(M - c.x, h - 1 - c.y)
	var put = func(D_: Dictionary, names: Array, top: int, gap: int) -> bool:
		for t in 160:
			var c = Vector2i(r.randi_range(0, w * 2 - 1), r.randi_range(top, h - 1 - top))
			var d: Vector2i = twin.call(c)
			if not free.call(c) or not free.call(d) or Battle.dist(c, d) < 2:
				continue
			if D_ == L.stones and (c.x < 2 or c.x > w * 2 - 3):
				continue  # у края поля всегда есть проход: иначе дерево в крайней клетке делает тупик, которого не видно
			if K.has("neat") and absf(c.x * HW / 2 + 31 - (w * HW + HW / 2) / 2) < 50:
				continue  # ковёр посреди зала свободен
			var near := false
			for q in L.stones.keys() + L.pools.keys():
				if Battle.dist(q, c) < gap or Battle.dist(q, d) < gap:
					near = true
			if near:
				continue
			var n: String = names[r.randi() % names.size()]
			if K.has("deck") and L.deck.has_point(Vector2(c.x * HW / 2 + 31, c.y * HR + 36)):
				n = "stakes"  # на мосту кусты не растут, там стоят колья
			D_[c] = n + vary(n, L.seed, c)
			D_[d] = n + vary(n, L.seed, d)
			if crowded(L, [c, d]) or not joined(L):
				D_.erase(c)
				D_.erase(d)
				continue
			return true
		return false
	var area = w * h
	for i in int(K.get("pools", 0)):
		if h >= 8:
			var c = Vector2i(r.randi_range(1, w * 2 - 2), r.randi_range(3, h - 4))
			if (c.x + c.y) % 2:
				c.x += 1
			for o in [Vector2i.ZERO, Vector2i(2, 0), Vector2i(1, 1) if r.randf() < 0.5 else Vector2i(-1, -1)]:
				for q in [c + o, twin.call(c + o)]:
					if free.call(q) and q.y >= 2 and q.y <= h - 3 and (kind in ["swamp", "mire"] or q.x > 1 and q.x < w * 2 - 2):
						L.pools[q] = 1
						if not joined(L):
							L.pools.erase(q)
	if K.rock.size():
		var giants: Array = K.rock.filter(func(q): return "fir" in q or "snag" in q)
		for i in clampi(int(area / 30.0) + r.randi_range(-1, 0), 1, 4):
			put.call(L.stones, giants if K.has("vale") and i == 0 and giants.size() else K.rock, 2, 2)
	if area > 40 and K.high.size():
		for i in (int(K.get("tall", 1)) if area > 60 or r.randf() < 0.5 else 0):
			var kind_: String = K.high[r.randi() % K.high.size()]
			if put.call(L.high, ["high_%s0" % kind_, "high_%s1" % kind_], 2, 1) and area > 60 and r.randf() < 0.55:
				var c: Vector2i = L.high.keys()[-2]  # площадка из двух клеток
				var o: Vector2i = Battle.WAYS[r.randi() % 6]
				var d: Vector2i = twin.call(c)
				if free.call(c + o) and free.call(d - o) and (c + o).y > 1 and (c + o).y < h - 2 and Battle.dist(c + o, d - o) > 1:
					var was: String = L.high[c]
					for q in [[c, c + o], [d - o, d]]:
						var u: Vector2i = q[0] if o in [Vector2i(2, 0), Vector2i(1, 1), Vector2i(-1, 1)] else q[1]
						var v: Vector2i = q[1] if u == q[0] else q[0]
						L.high[u] = "high_%s%s0" % [kind_, {2: "h", 1: "r", -1: "l"}[v.x - u.x]]
						L.high[v] = ""  # рисуется вместе с первой
					if crowded(L, [c, c + o, d - o, d]):
						for q in [c, c + o, d - o, d]:
							L.high.erase(q)
						L.high[c] = was
						L.high[d] = was
	for i in clampi(int(area / 26.0), 1, 4):
		put.call(L.cover, K.hide, 2 if h > 7 else 1, 1)
	while L.cover.is_empty():  # всё заняли вода и высоты: потеснить их, укрытие есть на каждом поле
		var D_: Dictionary = L.pools if L.pools.size() > 4 else L.high if L.high.size() else L.pools if L.pools.size() else L.stones
		if D_.is_empty():
			break
		if D_ == L.high:
			L.high.clear()
		else:
			for c in D_.keys().slice(-2):
				D_.erase(c)
		put.call(L.cover, K.hide, 2 if h > 7 else 1, 1)
	return L

## выход внизу: сколько клеток рядом и где, решает зерно. В зале он посередине, против ковра
static func _exits(K: Dictionary, w: int, h: int, seed_: int) -> Array[Vector2i]:
	var r = RandomNumberGenerator.new()
	r.seed = seed_ * 31 + 7
	var n: int = mini(r.randi_range(K.out[0], K.out[1]), maxi(1, w - 3))
	var x0: float = w * HW / 2 + HW / 4
	if K.has("breach"):  # ворота подальше от пролома: три отряда стоят в трёх разных углах
		x0 -= w * HW * (0.17 if seed_ % 2 else -0.17)
	elif not K.has("neat"):
		x0 += w * HW * (r.randf_range(-0.05, 0.05) if K.has("deck") else r.randf_range(-0.16, 0.16))
	var p := (h - 1) % 2
	var i := clampi(roundi(((x0 - 31) / HW * 2 - p) / 2 - (n - 1) / 2.0), 1 if n < w - 1 else 0, maxi(0, w - n - 1))
	var l: Array[Vector2i] = []
	for k in n:
		l.append(Vector2i((i + k) * 2 + p, h - 1))
	return l

## до любой свободной клетки можно дойти
static func joined(L: Dictionary) -> bool:
	var n: int = L.w * L.h - L.stones.size() - L.pools.size()
	var st := []
	for x in L.w * 2:
		var c = Vector2i(x, L.h - 1)
		if inside_(c, L.w, L.h) and not L.stones.has(c) and not L.pools.has(c):
			st = [c]
			break
	if st.is_empty():
		return false
	var seen = {st[0]: 1}
	while st.size():
		var c: Vector2i = st.pop_back()
		for d in Battle.WAYS:
			var q = c + d
			if inside_(q, L.w, L.h) and not seen.has(q) and not L.stones.has(q) and not L.pools.has(q):
				seen[q] = 1
				st.append(q)
	return seen.size() == n

# ================================================================ предметы не накрывают друг друга
## Силуэт берётся с самой картинки, поэтому новые предметы учтутся сами: клеточка 3x3 точки — один бит в строке
const BIT := 3.0
static var shapes := {}
static var books := {}
## {x, y — левый верхний угол от точки опоры, w — ширина, rows}. fat — с просветом в одну клеточку вокруг
static func shape(n: String, k := 1.0, land := false, fat := false) -> Dictionary:
	k = snappedf(k, 0.1)
	var key = "%s|%.1f|%s|%s" % [n, k, land, fat]
	if shapes.has(key):
		return shapes[key]
	var s := {}
	if fat:
		var o = shape(n, k, land)
		var rows = PackedInt64Array()
		rows.resize(o.rows.size() + 2)
		for i in o.rows.size():
			var b: int = o.rows[i]
			b = b << 1 | b << 2 | b
			for z in 3:
				rows[i + z] |= b
		s = {x = o.x - 1, y = o.y - 1, w = o.w + 2, rows = rows}
	else:
		var a: Array = (D.land if land else D.things)[n]
		if not books.has(land):
			var im: Image = (D.t_land if land else D.t_field).get_image()
			if im and im.is_compressed():
				im.decompress()
			if im:
				im.convert(Image.FORMAT_RGBA8)
			books[land] = [im.get_data(), im.get_width()] if im else [PackedByteArray(), 1]
		var data: PackedByteArray = books[land][0]
		var wide: int = books[land][1]
		var x0 = floori(-a[4] * k / BIT)
		var y0 = floori(-a[5] * k / BIT)
		var rows = PackedInt64Array()
		rows.resize(floori((a[3] - a[5]) * k / BIT) - y0 + 1)
		var w := 0
		for j in int(a[3]):
			var y = floori((j + 0.5 - a[5]) * k / BIT) - y0
			for i in int(a[2]):
				if data.is_empty() or data[((int(a[1]) + j) * wide + int(a[0]) + i) * 4 + 3] > 100:
					var x = floori((i + 0.5 - a[4]) * k / BIT) - x0
					if x > 61:  # шире не помещается в строку битов
						continue
					rows[y] |= 1 << x
					w = maxi(w, x + 1)
		s = {x = x0, y = y0, w = w, rows = rows}
	shapes[key] = s
	return s

## сколько точек от берега внутрь воды; на суше меньше нуля
func wet(p: Vector2) -> float:
	if L.deck.has_area():
		var y0: float = L.deck.position.y + 27
		var y1: float = L.deck.end.y - 29
		return minf(p.y - y0 + sin(p.x * 0.031 + L.seed) * 8 + sin(p.x * 0.083) * 3, y1 - p.y + sin(p.x * 0.027 + 2.0 + L.seed) * 8 + sin(p.x * 0.071 + 1.0) * 3)
	var best := 1e9
	for c in L.pools:
		var a = Vector2(c.x * HW / 2 + 31, c.y * HR + 40)
		if absf(p.x - a.x) > 110 or absf(p.y - a.y) > 110:
			continue
		best = minf(best, p.distance_to(a))
		for d in [Vector2i(1, 1), Vector2i(-1, 1), Vector2i(2, 0)]:
			if L.pools.has(c + d):
				best = minf(best, p.distance_to(Geometry2D.get_closest_point_to_segment(p, a, a + Vector2(d.x * HW / 2, d.y * HR))))
	if moat and p.y > FHT - 60:  # за нижним краем топи вода, по гати уходит одна тропа
		return maxf(34 - best, minf(p.y - FHT - 9 + sin(p.x * 0.05 + L.seed) * 4, absf(p.x - gate) - gap - 3 + sin(p.y * 0.09 + L.seed) * 4))
	return 34 - best

## вода и лава занимают круг чуть шире клетки
static func pool_shape() -> Dictionary:
	if not shapes.has("~"):
		var rows = PackedInt64Array()
		for j in range(-13, 14):
			var b := 0
			for i in range(-13, 14):
				if i * i + j * j <= 169:
					b |= 1 << (i + 13)
			rows.append(b)
		shapes["~"] = {x = -13, y = -13, w = 27, rows = rows}
	return shapes["~"]

static func touch(a: Dictionary, pa: Vector2, b: Dictionary, pb: Vector2) -> bool:
	var dx: int = roundi(pb.x / BIT) + b.x - roundi(pa.x / BIT) - a.x
	var dy: int = roundi(pb.y / BIT) + b.y - roundi(pa.y / BIT) - a.y
	if dx >= a.w or -dx >= b.w:
		return false
	for j in range(maxi(0, dy), mini(a.rows.size(), dy + b.rows.size())):
		var q: int = b.rows[j - dy]
		if a.rows[j] & (q << dx if dx >= 0 else q >> -dx):
			return true
	return false

## всё, что стоит на клетках: [имя, где нарисовано, клетка]
static func stand(L: Dictionary) -> Array:
	var l: Array = []
	for q in [[L.high, 38], [L.stones, 55], [L.cover, 67]]:
		for c in q[0]:
			if q[0][c]:
				l.append([q[0][c], Vector2(c.x * HW / 2 + 31, c.y * HR + q[1]), c])
	return l

const CHAIN := ["vtusks", "vlog", "vslog", "fence", "hedge", "shedge", "low", "slow", "clow", "stakes"]
## у оград по три вида: какие-то целее, какие-то покосились и поломаны
static func vary(n: String, seed_: int, c: Vector2i) -> String:
	return str(absi(hash([seed_, c.x, c.y])) % 3) if n in ["fence", "stakes", "logs", "rlogs", "vlog", "vslog", "vtusks"] else ""
## два звена одной ограды рядом в ряду: так и задумано, это одна длинная стенка
static func chain(a: Array, b: Array) -> bool:
	return a[2].y == b[2].y and a[0].rstrip("0123456789") == b[0].rstrip("0123456789") and a[0].rstrip("0123456789") in CHAIN

## накрывает ли что-то из поставленного на cells другой предмет, воду, перила моста или стену вокруг поля
static func crowded(L: Dictionary, cells: Array) -> bool:
	var all = stand(L)
	var wide: float = L.w * HW + HW / 2
	for a in all:
		if not a[2] in cells:
			continue
		var s = shape(a[0], 1.0, false, true)
		var x0: float = a[1].x + (s.x + 1) * BIT
		var x1: float = a[1].x + (s.x + s.w - 1) * BIT
		var rim := -22.0 if KIND[L.kind].has("wheat") else 7.0  # у хлеба ничего не ставят: край нивы ровный
		if x0 < -rim or x1 > wide + rim:
			return true
		if KIND[L.kind].has("neat") and x0 < wide / 2 + 32 and x1 > wide / 2 - 32:
			return true  # на ковёр ничего не ставят
		if L.deck.has_area():
			var d: Rect2 = L.deck
			if d.has_point(Vector2(a[1].x, a[2].y * HR + 36)):
				if x0 < d.position.x + 9 or x1 > d.end.x - 8:
					return true
			elif d.grow_individual(10, 22, 12, 0).intersects(Rect2(x0, a[1].y + s.y * BIT, x1 - x0, s.rows.size() * BIT)):
				return true
		for c in L.pools:
			if touch(s, a[1], pool_shape(), Vector2(c.x * HW / 2 + 31, c.y * HR + 40)):
				return true
		for b in all:
			if b[2] != a[2] and not chain(a, b) and touch(s, a[1], shape(b[0]), b[1]):
				return true
	return false

# ================================================================ вид
var L := {}
var K := {}
var bed := Node2D.new()
var back := Node2D.new()
var torch := Node2D.new()
var front := Node2D.new()
var air := Node2D.new()
var glow := Node2D.new()
var fm := ShaderMaterial.new()  # поднятые ударом клетки
var pm := ShaderMaterial.new()  # дорогой шейдер пола: им рисуют только в картинку
var bm := ShaderMaterial.new()  # готовая картинка на экране
var bake := SubViewport.new()  # картинка пола, точка в точку
var pen := Node2D.new()
var heave := Node2D.new()
var tiles: Array = []  # полосы с водой и лавой: только они перерисовываются
var whole := true  # сейчас рисуется весь пол
var tick := 0.0
var slow := 0.0
var gate := 0.0  # середина выхода внизу
var gap := 31.0  # половина его ширины
var moat := false
var way := PackedVector2Array()  # тропа: снизу, откуда пришли, вверх, куда идём
var lights: Array = []  # [где, радиус, огонь: 0 нет, 1 факел на стене (позади бойцов), 2 жаровня или костёр]
var bits: Array = []
var beh: Array = []  # задник: [y, имя, x, увеличение, затемнение, из какой книги]
var fore: Array = []
var deco: Array = []
var flock: Array = []  # бабочки или летучие мыши
var lamp := Color(1.0, 0.55, 0.2)
var FWD := 0.0
var FHT := 0.0
static var texs := {}
static var spot: GradientTexture2D
## мягкое круглое пятно света: одно на поле боя и карту
static func soft() -> void:
	if spot == null:
		spot = GradientTexture2D.new()
		spot.fill = GradientTexture2D.FILL_RADIAL
		spot.fill_from = Vector2(0.5, 0.5)
		spot.fill_to = Vector2(1.0, 0.5)
		spot.width = 64
		spot.height = 64
		var g = Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.4, 1.0])
		g.colors = PackedColorArray([Color(1, 1, 1, 0.55), Color(1, 1, 1, 0.2), Color(1, 1, 1, 0)])
		spot.gradient = g

func _init() -> void:
	pm.shader = load("res://shaders/field.gdshader")
	bm.shader = load("res://shaders/bed.gdshader")
	fm.shader = load("res://shaders/heave.gdshader")
	pm.set_shader_parameter("noise", load("res://art/noise.png"))
	bm.set_shader_parameter("noise", load("res://art/noise.png"))
	fm.set_shader_parameter("noise", load("res://art/noise.png"))
	bake.disable_3d = true
	bake.gui_disable_input = true
	bake.render_target_clear_mode = SubViewport.CLEAR_MODE_NEVER
	bake.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(bake)
	pen.material = pm
	pen.draw.connect(_pen)
	bake.add_child(pen)
	bed.material = bm
	bed.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	bed.draw.connect(_bed)
	add_child(bed)
	heave.material = fm
	heave.visible = false
	heave.draw.connect(_heave)
	add_child(heave)
	add_child(back)
	add_child(torch)
	torch.draw.connect(func():
		for q in lights:
			if q[2] == 1:
				fire(torch, q[0] + Vector2(0, 2), Time.get_ticks_msec() / 1000.0 + q[0].x))
	back.draw.connect(_back)
	front.draw.connect(_front)
	air.draw.connect(_air)
	glow.draw.connect(_glow)
	var add = CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	glow.material = add
	soft()

static func floor_(n: String) -> Texture2D:
	if not texs.has(n):
		var im: Image = load("res://art/floor_%s.png" % n).get_image()
		im.generate_mipmaps()
		texs[n] = ImageTexture.create_from_image(im)
	return texs[n]

func build(plan_: Dictionary, mat: Material, tint := Color.WHITE) -> void:
	L = plan_
	K = KIND[L.kind]
	for n in [back, front, air]:
		n.material = mat
		n.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	FWD = L.w * HW + HW / 2
	FHT = L.h * HR + 18
	var r = RandomNumberGenerator.new()
	r.seed = L.seed
	lights = []
	beh = []
	fore = []
	bits = []
	deco = []
	flock = []
	lamp = {teal = Color(0.25, 0.85, 0.85)}.get(K.get("lamp", ""), Color(1.0, 0.55, 0.2))
	gap = L.exits.size() * HW / 2
	gate = (L.exits[0].x + L.exits[-1].x) * HW / 4 + 31
	moat = "moat" in K.get("bar", [])
	_way(r)
	_mask(r)
	_edge(r)
	_deco(r)
	for c in L.stones:
		if L.stones[c] == "brazier":
			lights.append([Vector2(c.x * HW / 2 + 31, c.y * HR + 24), 190.0, 2])
		elif L.stones[c] == "campfire":
			lights.append([Vector2(c.x * HW / 2 + 31, c.y * HR + 50), 210.0, 2])
		elif L.stones[c] == "vkettle":
			lights.append([Vector2(c.x * HW / 2 + 31, c.y * HR + 40), 190.0, 0])
		elif L.stones[c] == "vanvil" or L.stones[c] == "vmenhir1":
			lights.append([Vector2(c.x * HW / 2 + 31, c.y * HR + 10), 90.0, 0])
		elif L.stones[c].begins_with("shroom"):
			lights.append([Vector2(c.x * HW / 2 + 31, c.y * HR + 14), 170.0, 0])
	beh.sort_custom(func(a, b): return a[0] < b[0])
	fore.sort_custom(func(a, b): return a[0] < b[0])
	pm.set_shader_parameter("fa", floor_(K.a))
	pm.set_shader_parameter("fb", floor_(K.b))
	pm.set_shader_parameter("fc", floor_(K.c))
	pm.set_shader_parameter("fd", floor_(K.way))
	pm.set_shader_parameter("shift", Vector2(r.randi() % 512, r.randi() % 512))
	pm.set_shader_parameter("soft", 1.0 if K.edge == "open" else 0.0)
	pm.set_shader_parameter("river", 1.0 if K.has("deck") else 0.0)
	pm.set_shader_parameter("murk", float(K.get("murk", 0)))
	pm.set_shader_parameter("frost", 1.0 if K.a == "snow" or K.b == "snow" else 0.0)
	pm.set_shader_parameter("lava", 1.0 if K.has("lava") else 0.0)
	fm.set_shader_parameter("dirt", Vector3(0.60, 0.68, 0.80) if K.a in ["snow", "ice"] else Vector3(0.36, 0.25, 0.17) if K.a in ["grass", "forest", "vale"] else Vector3(0.30, 0.28, 0.33))
	fm.set_shader_parameter("quakes", 0)
	pm.set_shader_parameter("gloom", K.get("gloom", 0.0) + (0.12 if L.rain else 0.0))
	pm.set_shader_parameter("neat", 1.0 if K.has("neat") else 0.0)
	for m in [bm, fm]:
		m.set_shader_parameter("cloud", 0.26 if K.has("open") and not L.rain else 0.0)
	pm.set_shader_parameter("wetness", 1.0 if L.rain else 0.0)
	pm.set_shader_parameter("field", Vector2(FWD, FHT))
	var dusk := gone_()
	pm.set_shader_parameter("gone", Vector3(dusk.r, dusk.g, dusk.b))
	pm.set_shader_parameter("warm", Vector3(0.3, 0.85, 0.9) if K.has("lamp") else Vector3(1.0, 0.62, 0.28))
	pm.set_shader_parameter("tint", Vector3(tint.r, tint.g, tint.b))
	var l = PackedVector3Array()
	for q in lights.slice(0, 12):
		l.append(Vector3(q[0].x, q[0].y, q[1]))
	pm.set_shader_parameter("count", l.size())
	l.resize(12)
	pm.set_shader_parameter("lights", l)
	for i in {snow = 90, fly = 26, wisp = 16, ember = 60, dust = 40, leaf = 12, fall = 34, gas = 30}[K.air]:
		bits.append([Vector2(r.randf_range(-60, FWD + 60), r.randf_range(-90, FHT + 60)), r.randf() * 9, r.randf_range(0.6, 1.5)])
	if K.has("beast") and not L.rain:
		for i in (4 if K.beast == "fly" else 5):
			flock.append([r.randf() * 90, r.randf_range(0.7, 1.3), r.randf_range(0.1, 0.9), r.randi() % 4])
	_rebake()
	for n in [bed, back, front]:
		n.queue_redraw()

## темнота за краем поля: у леса зеленоватая, у снега синяя, у лавы бурая
func gone_() -> Color:
	return {snow = Color(0.075, 0.105, 0.17), ice = Color(0.035, 0.07, 0.13), bog = Color(0.02, 0.035, 0.03), grass = Color(0.025, 0.05, 0.055), forest = Color(0.018, 0.04, 0.05), lava = Color(0.045, 0.02, 0.03), rock = Color(0.028, 0.028, 0.05), ruin = Color(0.02, 0.035, 0.05), crypt = Color(0.02, 0.022, 0.045)}.get("snow" if K.edge in ["swall", "iwall"] or L.kind in ["vgate", "vthrone"] else K.a, Color(0.025, 0.04, 0.055))

# ---------------------------------------------------------------- пол печётся в картинку один раз, живут в нём только вода и лава
func _rebake() -> void:
	whole = true
	tick = 0.0
	set_meta("baked", false)
	bake.size = Vector2i(box.size)
	bake.canvas_transform = Transform2D(0, -box.position)
	pm.set_shader_parameter("clock", 0.0)
	fm.set_shader_parameter("bed", bake.get_texture())
	fm.set_shader_parameter("org", box.position)
	fm.set_shader_parameter("size", box.size)
	pen.queue_redraw()
	bake.render_target_update_mode = SubViewport.UPDATE_ONCE
	if not RenderingServer.frame_post_draw.is_connected(_baked):
		RenderingServer.frame_post_draw.connect(_baked, CONNECT_ONE_SHOT)
func _baked() -> void:
	set_meta("baked", true)
func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_RESUMED and not L.is_empty():  # телефон мог забыть картинку, пока игра была свёрнута
		_rebake()
func _pen() -> void:
	if L.is_empty():
		return
	if whole:
		pen.draw_rect(box, Color.WHITE)
		return
	var see: Rect2 = (get_global_transform_with_canvas().affine_inverse() * get_viewport_rect()).grow(6)
	see = Rect2(see.position.floor(), see.size.ceil())
	for q in tiles:
		var c: Rect2 = q.intersection(see)
		if c.has_area():
			pen.draw_rect(c, Color.WHITE)
func _bed() -> void:
	if L.is_empty():
		return
	bed.draw_texture_rect(bake.get_texture(), box, false)
	var c := gone_()  # дальше картинки сплошная темнота
	var far := Rect2(box.position - Vector2(1500, 1100), box.size + Vector2(3000, 2200))
	bed.draw_rect(Rect2(far.position, Vector2(far.size.x, 1100)), c)
	bed.draw_rect(Rect2(far.position.x, box.end.y, far.size.x, 1100), c)
	bed.draw_rect(Rect2(far.position.x, box.position.y, 1500, box.size.y), c)
	bed.draw_rect(Rect2(box.end.x, box.position.y, 1500, box.size.y), c)
func _heave() -> void:
	var l: Variant = fm.get_shader_parameter("quake")
	var n: int = fm.get_shader_parameter("quakes")
	for i in (mini(n, l.size()) if l != null else 0):
		var c := Vector2(l[i].x, l[i].y).floor() - Vector2(31, 0)
		var up := ceilf(maxf(0.0, l[i].z) * 1.25)
		heave.draw_rect(Rect2(c - Vector2(0, 38 + up), Vector2(63, 76 + up)), Color.WHITE)

const Q := 6.0
const PAD := Vector2(186, 252)
var box := Rect2()  # что занимает картинка пола
## тропа идёт по проходимым клеткам от верхнего выхода к нижнему
func _way(r: RandomNumberGenerator) -> void:
	var w: int = L.w
	var h: int = L.h
	var ok = func(c: Vector2i) -> bool: return inside_(c, w, h) and not L.stones.has(c) and not L.pools.has(c)
	if K.has("neat"):  # ковёр лежит ровно
		way = PackedVector2Array([Vector2(FWD / 2, -PAD.y - 60), Vector2(FWD / 2, FHT + PAD.y + 60)])
		return
	var x0 = FWD * (0.5 if K.has("deck") else r.randf_range(0.36, 0.64))
	if L.has("flank"):  # и дальние ворота в стороне от пролома
		x0 = FWD * (0.5 - 0.18 * int(L.flank))
	var l: Array = range(w * 2).map(func(x): return Vector2i(x, 0)).filter(ok)
	l.sort_custom(func(a, b): return absf(a.x * HW / 2 + 31 - x0) < absf(b.x * HW / 2 + 31 - x0))
	var ends: Array = [l[0], L.exits[L.exits.size() / 2]]
	var d = {ends[0]: 0.0}
	var from := {}
	var cost := {}
	var open: Array = [ends[0]]
	while open.size():
		open.sort_custom(func(a, b): return d[a] < d[b])
		var c: Vector2i = open.pop_front()
		if c == ends[1]:
			break
		for q in Battle.WAYS:
			var n: Vector2i = c + q
			if not ok.call(n):
				continue
			if not cost.has(n):
				cost[n] = r.randf_range(1.0, 2.0) + (6.0 if L.cover.has(n) or L.high.has(n) else 0.0) + (0.9 if q.y == 0 else 0.0)
				for o in [n - Vector2i(2, 0), n + Vector2i(2, 0)]:  # рядом с предметами тропа узка
					if L.stones.has(o) or L.cover.has(o) or L.high.has(o) or L.pools.has(o):
						cost[n] += 1.5
			if not d.has(n) or d[c] + cost[n] < d[n]:
				d[n] = d[c] + cost[n]
				from[n] = c
				if not n in open:
					open.append(n)
	var pts: Array = []
	var c: Vector2i = ends[1]
	while true:
		pts.push_front(Vector2(c.x * HW / 2 + 31, c.y * HR + 42))
		if not from.has(c):
			break
		c = from[c]
	pts[-1].x = gate  # к выходу тропа приходит точно посередине
	var a: Vector2 = pts[0]
	var b: Vector2 = pts[-1]
	pts = [Vector2(a.x, -PAD.y - 60), Vector2(a.x, -120), Vector2(a.x, -10)] + pts + [Vector2(b.x, FHT + 20), Vector2(b.x, FHT + 120), Vector2(b.x, FHT + PAD.y + 60)]
	for t in 3:  # сгладить углы
		var o: Array = [pts[0]]
		for i in pts.size() - 1:
			o.append(pts[i].lerp(pts[i + 1], 0.25))
			o.append(pts[i].lerp(pts[i + 1], 0.75))
		o.append(pts[-1])
		pts = o
	way = PackedVector2Array(pts)
## раструб у выхода: тропа за три ряда плавно расширяется с одной клетки до всех клеток выхода. x — середина, y — половина ширины, 0 — раструба тут нет
func flare(y: float) -> Vector2:
	var low := FHT - 8.0
	var tall := minf(HR * 4.2, FHT * 0.5)
	if K.has("neat") or y < low - tall:
		return Vector2.ZERO
	var slim: float = minf(gap - 1, K.path * 0.60)
	if y > FHT + 30:
		return Vector2(gate, lerpf(gap - 1, slim, smoothstep(FHT + 30, FHT + 200, y)))
	var u := clampf((y - low + tall) / tall, 0, 1)
	var x := gate
	for i in range(way.size() - 1, 0, -1):  # середина идёт за самой тропой
		if way[i - 1].y <= y and way[i].y > y:
			x = lerpf(way[i - 1].x, way[i].x, (y - way[i - 1].y) / (way[i].y - way[i - 1].y))
			break
	return Vector2(lerpf(x, gate, smoothstep(0.0, 1.0, u)), lerpf(slim - 8, gap - 1, u ** 1.6))
## край раструба неровный: где утоптано шире, где подступает трава
func _bite(y: float, side: float) -> float:
	var u := smoothstep(FHT - 230, FHT - 150, y) * (1.0 - 0.7 * smoothstep(FHT - 60, FHT - 14, y))
	return (sin(y * 0.071 + L.seed * 1.7 + side * 2.1) * 8.0 + sin(y * 0.173 + L.seed + side * 4.0) * 5.0) * u
func top_x() -> float:
	return way[0].x
func low_x() -> float:
	return way[-1].x
## стоит ли это на выходе с поля
func on_way(p: Vector2, r: float) -> bool:
	if p.y > 20 and p.y < FHT + 10:
		return false
	return absf(p.x - (top_x() if p.y < FHT / 2 else low_x())) < (r if p.y < FHT / 2 else maxf(r, gap + 4))
## насколько темно за краем: 0 на поле, 1 там, где земли уже не видно
func far_(x: float, y: float) -> float:
	if K.edge == "hwall":
		return 0.0
	if K.edge != "open":
		return clampf((maxf(maxf(-x, x - FWD), maxf(-y - 30, y - FHT - 60)) - 26) / (90.0 if L.h > 9 else 150.0), 0, 1)
	return clampf((maxf(maxf(-x - 6, x - FWD - 6), maxf(-y, y - FHT - 14)) - 6) / (132.0 if L.h > 9 else 220.0), 0, 1) ** 0.85
func _mask(r: RandomNumberGenerator) -> void:
	var o = -PAD
	var sz = Vector2(FWD, FHT) + PAD * 2
	var mw = int(sz.x / Q)
	var mh = int(sz.y / Q)
	var walls: bool = K.edge != "open"
	var cliff: bool = K.get("bar", [""])[0].ends_with("ledge")
	box = Rect2(o, Vector2(mw, mh) * Q)
	var buf = PackedByteArray()
	buf.resize(mw * mh * 4)
	for j in mh:
		var y = o.y + (j + 0.5) * Q
		for i in mw:
			var x = o.x + (i + 0.5) * Q
			var out = maxf(maxf(-x, x - FWD), maxf(-y, y - FHT - (90.0 if K.edge == "hwall" else 0.0)))  # пол зала до самой стены
			var k = (j * mw + i) * 4
			buf[k + 2] = int(255 * (clampf((out + 74) / 150.0, 0, 1) ** 1.6 if walls else 0.5 * clampf((out + 60) / 260.0, 0, 1) ** 1.4))
			buf[k + 3] = 255 if cliff and y > FHT + 12 and absf(x - gate) > gap + 5 else int(255 * far_(x, y))
	var dab = func(p: Vector2, rad: float, ch: int, top := 255.0) -> void:
		var c = (p - o) / Q
		var q = rad / Q
		for j in range(maxi(0, int(c.y - q)), mini(mh, int(c.y + q) + 2)):
			for i in range(maxi(0, int(c.x - q)), mini(mw, int(c.x + q) + 2)):
				var d = Vector2(i, j).distance_to(c) / q
				if d < 1.0:
					var k = (j * mw + i) * 4 + ch
					buf[k] = maxi(buf[k], int(top * minf(1.0, (1.0 - d) * 1.7)))
	var wb = PackedByteArray()
	wb.resize(mw * mh)
	var last = Vector2(-9999, 0)
	for i in way.size() - 1:
		var n = maxi(1, int(way[i].distance_to(way[i + 1]) / 9))
		for k0 in n:
			var p = way[i].lerp(way[i + 1], k0 / float(n))
			if p.distance_to(last) < 9 or p.y < o.y - 40 or p.y > o.y + sz.y + 40:
				continue
			last = p
			var cc = (p - o) / Q
			var q: float = (K.path * 0.92 + (0.0 if K.has("neat") else 5 * sin(p.y * 0.05 + L.seed))) / Q
			for jj in range(maxi(0, int(cc.y - q)), mini(mh, int(cc.y + q) + 2)):
				for ii in range(maxi(0, int(cc.x - q)), mini(mw, int(cc.x + q) + 2)):
					var dd = Vector2(ii, jj).distance_to(cc) / q
					if dd < 1.0:
						wb[jj * mw + ii] = maxi(wb[jj * mw + ii], int(255 * minf(1.0, (1.0 - dd) * 1.7)))
	if not K.has("neat"):  # у нижнего края тропа расходится ровно на клетки выхода
		for jj in mh:
			var y = o.y + (jj + 0.5) * Q
			var z := flare(y)
			if z.y <= 0:
				continue
			for ii in range(maxi(0, int((z.x - z.y - 34 - o.x) / Q)), mini(mw, int((z.x + z.y + 34 - o.x) / Q) + 1)):
				var x = o.x + (ii + 0.5) * Q - z.x
				var v = clampf(0.5 + (z.y + _bite(y, signf(x)) - absf(x)) / 34.0, 0, 1)
				wb[jj * mw + ii] = maxi(wb[jj * mw + ii], int(255 * v))
	pm.set_shader_parameter("way", ImageTexture.create_from_image(Image.create_from_data(mw, mh, false, Image.FORMAT_R8, wb)))
	for i in int(K.get("blob", 0)):
		var side = r.randf() < 0.65
		var p = Vector2((r.randf_range(-20, 40) if r.randf() < 0.5 else FWD - r.randf_range(-20, 40)) if side else r.randf_range(0, FWD), r.randf_range(0, FHT))
		for z in 5:
			dab.call(p + Vector2(r.randf_range(-34, 34), r.randf_range(-22, 22)), r.randf_range(18, 40), 0, 210)
	if (L.pools.size() or moat) and not K.has("lava"):
		for j in mh:
			for i in mw:
				var v = wet(o + Vector2(i + 0.5, j + 0.5) * Q)
				if v > -42:
					var k = (j * mw + i) * 4
					buf[k + 1] = clampi(int(128 + v * 3), 0, 255)
	else:
		for c in L.pools:
			var p = Vector2(c.x * HW / 2 + 31, c.y * HR + 40)
			dab.call(p, 54, 1)
			for d in Battle.WAYS:
				if L.pools.has(c + d):
					dab.call(p + Vector2(d.x * HW / 4, d.y * HR / 2), 44, 1)
	for D_ in [L.stones, L.cover]:
		for c in D_:
			dab.call(Vector2(c.x * HW / 2 + 34, c.y * HR + 54), 46, 2, 130)
	pm.set_shader_parameter("mask", ImageTexture.create_from_image(Image.create_from_data(mw, mh, false, Image.FORMAT_RGBA8, buf)))
	pm.set_shader_parameter("org", o)
	pm.set_shader_parameter("size", box.size)
	# где вода или лава: полосы по 24 точки, соседние слиты
	tiles.clear()
	var least: int = 10 if K.has("lava") else 58
	for j in range(0, mh, 4):
		var from := -1
		for i in range(0, mw + 4, 4):
			var on := false
			if i < mw:
				for z in 16:
					var u: int = i + z % 4
					var v: int = j + z / 4
					if u < mw and v < mh and buf[(v * mw + u) * 4 + 1] > least and buf[(v * mw + u) * 4 + 3] < 250:
						on = true
						break
			if on and from < 0:
				from = i
			elif not on and from >= 0:
				tiles.append(Rect2(o + Vector2(from, j) * Q, Vector2(i - from, 4) * Q).intersection(box))
				from = -1

# тронный зал: комната внутри замка. Дальняя стена с галереей, трон, вдоль стен колонны; к зрителю зал продолжается и уходит в тень
func _palace(row: Callable) -> void:
	var y = 8.0
	var x1 := -20.0
	var x2 = FWD + 20
	var mid = FWD / 2 - (int(FWD / 76.0 / 2) + 0.5) * 76.0
	var last = FHT + 420
	for z in 2:
		row.call(y - 115 - z * 111, mid + z * 38, 0.95 - z * 0.35, "pgal", [[x1, x2]])
	row.call(y, mid, 1.0, "pwall", [[x1, x2]])
	var dx: float = top_x()
	beh.append([y + 10, "pthrone", dx, 1.0, 1.0, 0])
	lights.append([Vector2(dx, y - 30), 170.0, 1])
	# стена делится колоннами на части: у трона двери, дальше по очереди витраж и гобелен
	var tap: String = "tapr" if L.seed % 2 else "tapb"
	for q in [-1, 1]:
		var a: float = dx + q * 66
		var b: float = x1 + 12 if q < 0 else x2 - 12
		var len_ = absf(b - a)
		var n: int = maxi(1, int(round(len_ / 56.0)))
		for i in n:
			var x: float = lerpf(a, b, (i + 0.5) / n)
			if len_ < 30:
				continue
			if i == 0:
				beh.append([y + 1, "pexit", x, 1.0, 1.0, 0])
			elif i % 2:
				beh.append([y + 1, "pwindow", x, 1.0, 1.0, 0, -34.0])
				lights.append([Vector2(x, y + 30), 100.0, 0])
			else:
				beh.append([y + 1, tap, x, 1.0, 1.0, 0, -36.0])
			if i < n - 1:
				var c: float = lerpf(a, b, (i + 1.0) / n)
				beh.append([y + 4, "pcol", c, 1.0, 1.0, 0])
				beh.append([y + 5, "torch", c, 1.0, 1.0, 0, -44.0])
				lights.append([Vector2(c, y - 46), 190.0, 1])
	# боковые стены и колонны вдоль них
	var yy = y - 280
	while yy < last:
		beh.append([yy + 57, "psidel", x1, 1.0, clampf(1.0 - (yy - FHT) / 420.0, 0.4, 0.95), 0, 0.0, -1e9, 1e9])
		beh.append([yy + 57, "psider", x2, 1.0, clampf(1.0 - (yy - FHT) / 420.0, 0.4, 0.95), 0, 0.0, -1e9, 1e9])
		yy += 57
	for z in int((last - y + 280) / 60) + 1:
		row.call(y - 220 + z * 60, 0.0, 1.0, "pdark", [[-1e9, x1 - 43], [x2 + 43, 1e9]])
	var step: float = maxf(140.0, (FHT + 74 - y) / maxf(1.0, roundf((FHT + 74 - y) / 170.0)))
	for i in 6:
		var cy: float = y + 12 + i * step
		var to: Array = beh if cy < FHT + 60 else fore
		for x in [x1 - 3, x2 + 3]:
			to.append([cy + (0.0 if to == beh else 9.0), "pcolb", x, 1.0, clampf(1.0 - (cy - FHT) / 500.0, 0.5, 1.0), 0])
			if i and cy < FHT + 100:
				to.append([cy + 1, "torch", x, 1.0, 1.0, 0, -52.0])
				lights.append([Vector2(x, cy - 40), 130.0, 1])
	# у края зала перила, пройти можно только против ковра
	var open_: float = gap - absf(gate - dx)  # ковёр лежит между клетками: проход ровно по сторонам от него
	row.call(FHT + 40, mid, 1.0, "prail", [[x1, dx - open_ - 6], [dx + open_ + 6, x2]], fore)
	for q in [-1, 1]:
		fore.append([FHT + 42, "prailp", dx + q * (open_ + 9), 1.0, 1.0, 0])
	# позади отряда широкая лестница вниз: по ней он и поднялся в зал. Ничего не торчит поперёк пола
	for i in 26:
		var sy: float = FHT + 78 + i * 16
		var sh: float = maxf(0.95 - i * 0.075, 0.12)
		row.call(sy, mid, sh, "pstep", [[x1, x2]], fore)
		fore.append([sy + 0.1, "pstepc", low_x(), 1.0, sh, 0])

## ряд одинаковых кусков: стена, перила, кромка обрыва. limits — какие части по ширине оставить
func _row(y0: float, x0: float, shade: float, name: String, limits: Array, to: Array = beh) -> void:
	var w: float = D.things[name + "0"][2]
	var n := int(620 / w) + 2
	for i in range(-n, int(FWD / w) + n + 1):
		var x = fposmod(x0, w) + i * w
		for z in limits:
			if x < z[1] and x + w > z[0]:
				to.append([y0, name + str(posmod(i * 7, 2)), x, 1.0, shade, 0, 0.0, z[0], z[1]])

func _edge(r: RandomNumberGenerator) -> void:
	var e: String = K.edge
	if e == "hwall":
		_palace(_row)
	elif e != "open":
		_castle(r)
	else:
		_open(r)
	_marks(r)

## двор замка и подземелье: стены с четырёх сторон, вверху ворота, внизу проход, через который отряд вошёл
func _castle(r: RandomNumberGenerator) -> void:
	var w: String = K.edge
	var y = 10.0
	var x1 := -22.0
	var x2 = FWD + 22
	var mid = FWD / 2 - (int(FWD / 76.0 / 2) + 0.5) * 76.0
	_row(y, mid, 1.0, w, [[x1, x2]])
	beh.append([y + 3, K.get("gate", {wall = "gate", swall = "sgate", cwall = "cgate", gwall = "ggate", iwall = "igate"}[w]), top_x(), 1.0, 1.0, 0])
	var t = {wall = "turretb" if L.seed % 2 else "turretr", swall = "sturret", cwall = "cturret", gwall = "gturret", iwall = "iturret"}[w]
	for x in [0.27, 0.73].filter(func(u): return absf(FWD * u - top_x()) > (110 if K.has("vale") else 76)):
		beh.append([y + 1, "banner_red" if L.seed % 2 else "banner_blue", FWD * x, 1.0, 1.0, 0, -58.0])
	for x in [0.13, 0.41, 0.59, 0.87].filter(func(u): return absf(FWD * u - top_x()) > (100 if K.has("vale") else 68)):
		beh.append([y + 2, "torch", FWD * x, 1.0, 1.0, 0, -40.0])
		lights.append([Vector2(FWD * x, y - 42), 150.0 if K.gloom < 0.3 else 210.0, 1])
	# боковые стены: одна сплошная стена, вид сверху, от башни до башни
	var foot = FHT + 85
	var yy = foot - 57 * ceilf((foot - y - 30) / 57.0) + 57
	var hole := INF  # середина пролома
	if L.has("flank"):
		hole = yy + 57 * roundf(((L.h / 2 - 1) * HR + 36 + 68 - yy) / 57.0)
		var x: float = x2 if L.flank > 0 else x1
		beh.append([hole + 17, ("s" if w == "swall" else "") + "breach", x, 1.0, 0.95, 0, 0.0])
		beh.append([hole - 24, "warflag", x - 48 if L.flank > 0 else x + 16, 1.0, 1.0, 0])
		for q in [[30, -96, 0], [44, -72, 1], [32, -44, 0], [58, -58, 0], [36, -18, 1]]:  # камни, что скатились во двор
			beh.append([hole + q[1], ("srubble%d" if w == "swall" else "rubble%d") % q[2], x - L.flank * q[0], 1.0, 1.0, 0])
		for q in [-1, 1]:
			lights.append([Vector2(x, hole - 68 + q * 60), 120.0, 1])
	while yy <= foot + 1:
		for x in [x1, x2]:
			if absf(yy - hole) < 60 and (x == x2) == (L.flank > 0):
				continue
			beh.append([yy - 40, {wall = "side", swall = "sside", cwall = "cside", gwall = "gside", iwall = "iside"}[w], x, 1.0, 0.9, 0, 0.0])
		yy += 57
	for x in [x1, x2]:
		beh.append([y + 12, t, x, 1.0, 1.0, 0])
		fore.append([foot + 8, t, x, 1.0, 0.86, 0])
	# нижняя стена: проход ровно на клетки выхода, по сторонам башенки и распахнутые створки
	_row(foot, mid, 0.86, w, [[x1, gate - gap - 8], [gate + gap + 8, x2]], fore)
	for q in [-1, 1]:
		fore.append([foot + 3, "leafl" if q < 0 else "leafr", gate + q * (gap + 1), 1.0, 0.9, 0])
		fore.append([foot + 5, {wall = "post", swall = "spost", cwall = "cpost", gwall = "gpost", iwall = "ipost"}[w], gate + q * (gap + 13), 1.0, 0.95, 0])
		lights.append([Vector2(gate + q * (gap + 13), foot - 40), 96.0, 0])
	if K.big.size():  # за стеной редкие деревья, дальше темно
		_rim(r, -300.0, -76.0)
	_rim(r, foot + 104, foot + 200)

## поле под открытым небом или в пещере: земля просто продолжается и уходит в темноту. Снизу всё, кроме тропы, закрыто чем-то низким
func _open(r: RandomNumberGenerator) -> void:
	var bar: Array = K.bar
	if bar[0].ends_with("ledge"):
		_row(FHT + 11, r.randf() * 96, 1.0, bar[0], [[-1e9, gate - gap - 2], [gate + gap + 2, 1e9]], fore)
	elif not moat:
		for q in [-1, 1]:
			var x: float = gate + q * (gap + 3)
			var k := r.randi() % bar.size()
			while x > -130 and x < FWD + 130:
				var n: String = bar[k % bar.size()]
				k += 1 if bar.size() > 3 else r.randi_range(1, 2)
				var a: Array = D.things[n]
				var y: float = FHT + 5 + a[5] + r.randi_range(-1, 1)
				if n.begins_with("bush") or n.contains("peb"):
					y += 2
				fore.append([y, n, x + a[4] if q > 0 else x - a[2] + a[4], 1.0, _dusk(Vector2(clampf(x, 0, FWD), y - 24)), 0])
				x += q * (a[2] - 7)
	if L.kind in ["cave", "mine"]:  # в пещере и руднике вход освещён жаровнями
		for q in [-1, 1]:
			var x: float = top_x() + q * (K.path * 0.6 + 34)
			beh.append([-6.0, "brazier", x, 1.0, 1.0, 0])
			lights.append([Vector2(x, -37), 190.0, 2])
	if L.kind == "mine":
		beh.append([-16.0, "portal", top_x(), 1.0, 1.0, 0])
	_rim(r, -300.0, -12.0)
	if not bar[0].ends_with("ledge"):
		_rim(r, FHT + 60, FHT + 215)
	# по бокам: то дерево, то куст, то просто земля
	for q in [-1, 1]:
		var y := r.randf_range(10, 60)
		while y < FHT - 12:
			for z in 3:
				var big: bool = r.randf() < (0.55 if z else 0.42)
				if z == 0 or r.randf() < 0.5:
					var n: String = (K.big if big else K.low)[r.randi() % (K.big if big else K.low).size()]
					var a: Array = _art(n)
					var x: float = 6.0 - (a[2] - a[4]) - z * r.randf_range(58, 74)
					_set_out(beh, n, x if q < 0 else FWD - 6 + a[4] + z * r.randf_range(58, 74), y + z * r.randf_range(-24, 24))
			y += r.randf_range(64, 118)

## цвет вещи за краем: чем дальше, тем темнее
func _dusk(p: Vector2) -> float:
	return 1.0 - (0.45 if K.has("vale") else 0.82) * far_(p.x, p.y)  # в долине лес-исполин виден и за краем
func _art(n: String) -> Array:
	return D.things[n] if D.things.has(n) else D.land[n]
## поставить вещь за краем поля, если она ничего не задевает, не стоит на тропе и не в воде
func _set_out(to: Array, n: String, x: float, y: float) -> bool:
	var land_: bool = not D.things.has(n)  # пень с карты
	var a: Array = _art(n)
	var p := Vector2(roundf(x), roundf(y))
	if on_way(p, K.path * 0.62 + a[2] * 0.42) or p.x < box.position.x - 40 or p.x > box.end.x + 40:
		return false
	if K.has("deck") and p.y > L.deck.position.y - 4 and p.y < L.deck.end.y + 40:
		return false
	if moat and p.y > FHT - 10:
		return false
	var q: Array = [p.y, n, p.x, 1.6 if land_ else 1.0, _dusk(p), int(land_)]
	if not fits(q, beh.filter(func(o): return o.size() < 8)) or not fits(q, fore.filter(func(o): return o.size() < 8)):
		return false
	to.append(q)
	return true
## редкие деревья, камни и кусты сверху или снизу от поля, между ними видно землю
func _rim(r: RandomNumberGenerator, y0: float, y1: float) -> void:
	var up := y1 < FHT / 2
	var to: Array = beh if up else fore
	var y := y1
	while y > y0:
		var near: bool = up and y > y1 - 50
		var x := -150 + r.randf_range(0, 60)
		while x < FWD + 170:
			var p := Vector2(x, y - r.randf_range(0, 40))
			if K.big.size() and r.randf() < ((1.0 if K.has("vale") else 0.62) if near else 0.5):
				var n: String = K.big[r.randi() % K.big.size()]
				if near and K.has("vale"):
					p.y = y1 - r.randf_range(2, 26)
				if up or p.y - _art(n)[5] > FHT + 30:
					_set_out(to, n, p.x, p.y)
			for z in 2:
				if r.randf() < 0.5:
					var n: String = K.low[r.randi() % K.low.size()]
					_set_out(to, n, p.x + r.randf_range(-52, 52), minf(y1 + 6, p.y + r.randf_range(-10, 24)))
			x += r.randf_range(78, 124)
		y -= 58

## приметная вещь у дороги, дом деревни, нива, камыш и кувшинки
func _marks(r: RandomNumberGenerator) -> void:
	if K.has("mark") and not L.get("house", "") and FWD > 330 and r.randf() < 0.75:
		var m: String = K.mark[r.randi() % K.mark.size()]
		var x = FWD * (0.80 if top_x() < FWD / 2 else 0.20)
		var y = -8.0
		if absf(x - top_x()) > K.path * 0.6 + 52:
			_clear(m, x, y, false)
			beh.append([y, m, x, 1.0, 1.0, 0])
			if m.begins_with("shroom") or m.begins_with("crystal") or m == "obelisk":
				lights.append([Vector2(x, y - 46), 110.0, 0])
	if K.has("back") and L.get("house", "") and D.land.has(L.house):
		var x = FWD * (0.2 if L.seed % 2 else 0.8)
		var big := 1.5 if K.has("vale") else 1.0  # дома великанов рядом с отрядом огромные
		_clear(L.house, x, -4.0, true, big)
		beh.append([-4.0, L.house, x, big, 1.0, 1])
	if K.has("wheat"):  # хлеб только на хуторе и у мельницы: целая нива по бокам и клин за полем
		var far_n := 5
		beh = beh.filter(func(q): return q[0] < 4 or q[0] > FHT + 22 or (q[2] > 0 and q[2] < FWD) or q[2] < -30.0 * far_n or q[2] > FWD + 30.0 * far_n)
		for y2 in range(0, int(FHT) - 20, 15):
			for z in far_n:
				for q in [-6.0 - z * 27, FWD + 6 + z * 27]:
					beh.append([y2 + 26.0 + (z % 2) * 6, "wheat%d" % ((y2 / 15 + z) % 2), q + r.randf_range(-4, 4), 1.0, 1.0 - z * 0.07, 0])
		var side_: float = 1.0 if top_x() < FWD / 2 else -1.0
		if L.get("house", ""):
			side_ = 1.0 if L.seed % 2 else -1.0
		var x3: float = top_x() + side_ * (K.path + 46)
		var x4: float = FWD + 120 if side_ > 0 else -120.0
		beh = beh.filter(func(q): return q[5] or q[0] > 4 or q[0] < -100 or (q[2] - x3) * side_ < -46)
		for z in 6:
			for k in int(absf(x4 - x3) / 27) + 1:
				var p := Vector2(x3 + side_ * k * 27 + (z % 2) * 12 + r.randf_range(-3, 3), -16.0 - z * 15)
				if not beh.any(func(q): return q[5] and absf(q[2] - p.x) < 84):
					beh.append([p.y, "wheat%d" % ((z + k) % 2), p.x, 1.0, _dusk(p), 0])
	_part()
	if moat:  # вдоль воды за нижним краем камыш и камни
		for t in 110:
			var p := Vector2(r.randf_range(-40, FWD + 40), FHT + r.randf_range(4, 62))
			var v := wet(p)
			if absf(p.x - gate) < gap + 9:
				continue
			if v > -4 and v < 14:
				fore.append([p.y, "reed%d" % (r.randi() % 4), p.x, 1.5, _dusk(p), 1])
			elif v > 18 and r.randf() < 0.16:
				var q = [p.y, "shoal%d" % (r.randi() % 3) if r.randf() < 0.3 else "lily%d" % (r.randi() % 2), p.x, 1.5, _dusk(p), 1]
				if fits(q, fore):
					fore.append(q)
	if L.pools.size() and not K.has("lava") and K.a != "ice":
		# у берега камыш купами и камни, подальше кувшинки
		var wet_: Array = []
		var reeds := 0
		for t in L.pools.size() * 90:
			var c: Vector2i = L.pools.keys()[r.randi() % L.pools.size()]
			var p = Vector2(c.x * HW / 2 + 31, c.y * HR + 40) + Vector2(r.randf_range(-48, 48), r.randf_range(-48, 48))
			var v = wet(p)
			if v < -3 or L.deck.has_area() and L.deck.grow(26).has_point(p) or on_way(p, K.path):
				continue
			if v < 9 and reeds < L.pools.size() * 5 and K.a != "snow":
				for z in r.randi_range(2, 5):
					var g = p + Vector2(r.randf_range(-15, 15), r.randf_range(-6, 6))
					var q = [g.y, "reed%d" % (r.randi() % 4), g.x, 1.5, 1.0, 1]
					if wet(g) > -5 and wet(g) < 14 and fits(q, []):
						wet_.append(q)
						reeds += 1
			elif v > 5 and wet_.size() < L.pools.size() * 6.5 and r.randf() < 0.12:
				var q = [p.y, "shoal%d" % (r.randi() % 3) if r.randf() < (0.5 if v < 16 else 0.12) else "lily%d" % (r.randi() % 2), p.x, 1.5, 1.0, 1]
				if fits(q, wet_):
					wet_.append(q)
		beh.append_array(wet_)
	if K.has("lava"):
		for c in L.pools:
			lights.append([Vector2(c.x * HW / 2 + 31, c.y * HR + 40), 120.0, 0])

## дерево, куст, камень — то, что можно сдвинуть; стены, ворота и факелы стоят на своих местах
static func loose(n: String) -> bool:
	for w in ["vlog", "vslog", "vtusks", "vhead", "vshead", "vmenhir", "snag", "vtotem", "vtent", "vaxe", "vsaxe", "shard", "driftwood", "tussock", "eggs", "oak", "fir", "maple", "deadtree", "bush", "peb", "boulder", "wheat"]:
		if n.contains(w):
			return true
	return false
## убрать деревья и камни, которые стоят на месте большой вещи
func _clear(n: String, x: float, y: float, land_: bool, k := 1.0) -> void:
	var a: Array = _art(n)
	if a[2] * k > 180:  # большая постройка: место расчищается прямоугольником
		beh = beh.filter(func(q): return q.size() > 7 or not loose(q[1]) and not q[1] in K.big + K.low or absf(q[2] - x) > a[2] * k * 0.5 + _art(q[1])[2] * 0.34 or q[0] > y + 34 or q[0] < y - 170)
		return
	var ms = shape(n, k, land_, true)
	beh = beh.filter(func(q): return q.size() > 7 or not loose(q[1]) and not q[1] in K.big + K.low or not touch(ms, Vector2(x, y), shape(q[1], q[3], q[5] > 0), Vector2(q[2], q[0])))

## картинка q не задевает ни предметы на клетках, ни картинки из l
func fits(q: Array, l: Array) -> bool:
	var s = shape(q[1], q[3], q[5] > 0, true)
	var p = Vector2(q[2], q[0])
	for a in stand(L):
		if touch(s, p, shape(a[0]), a[1]):
			return false
	for o in l:
		if absf(o[2] - q[2]) < (170 if K.has("vale") else 110) and absf(o[0] - q[0]) < (250 if K.has("vale") else 130) and touch(s, p, shape(o[1], o[3], o[5] > 0), Vector2(o[2], o[0])):
			return false
	return true
## раздвинуть край: кроны и камни не заходят на клетки и не касаются того, что стоит на поле
func _part() -> void:
	for l in [beh, fore]:
		for i in range(l.size() - 1, -1, -1):
			var q: Array = l[i]
			if q[0] < -30 or q[0] > FHT + 110 or q[2] < -90 or q[2] > FWD + 90 or not loose(q[1]):
				continue
			var way_out = -1.0 if q[2] < FWD / 2 else 1.0
			if q[0] > 12 and q[0] < FHT + 24:
				var s = shape(q[1], q[3])
				var room = 16 if q[1].begins_with("wheat") else 9
				var into: float = q[2] + (s.x + s.w) * BIT if way_out < 0 else FWD - q[2] - s.x * BIT
				q[2] += way_out * maxf(0.0, into - room)
			var n := 0
			while n < 7 and not q[1].begins_with("wheat") and not fits(q, []):
				q[2] += way_out * 6
				n += 1
			if n == 7:
				l.remove_at(i)

## мелочь под ногами: цветы, грибы, кости, лужи. Ходить не мешает
func _deco(r: RandomNumberGenerator) -> void:
	var by: Array = beh.filter(func(q): return (loose(q[1]) or q.size() < 8 and not q[1].contains("wall")) and q[0] > -10 and q[0] < FHT + 100 and q[2] > -60 and q[2] < FWD + 60)
	by.append_array(fore.filter(func(q): return (loose(q[1]) or q.size() < 8) and q[0] < FHT + 100 and q[2] > -60 and q[2] < FWD + 60))
	var most = int(L.w * L.h * 0.27)
	for i in most * 4:
		if deco.size() >= most:
			break
		var c = Vector2i(r.randi_range(0, L.w * 2 - 1), r.randi_range(0, L.h - 1))
		if not inside_(c, L.w, L.h) or L.stones.has(c) or L.pools.has(c) or L.cover.has(c) or L.high.has(c):
			continue
		var p = Vector2(c.x * HW / 2 + 31, c.y * HR + 36) + Vector2(r.randf_range(-24, 24), r.randf_range(-20, 20))
		if L.deck.has_area() and L.deck.grow(14).has_point(p):
			continue
		var near := 1e9
		for q in way.size() - 1:
			near = minf(near, Geometry2D.get_closest_point_to_segment(p, way[q], way[q + 1]).distance_to(p))
		if near < K.path * 0.75 + 8:
			continue
		var z := flare(p.y)
		if absf(p.x - z.x) < z.y + 8:
			continue
		var m: String = K.deco[r.randi() % K.deco.size()]
		var it = [p.y, m, p.x, 1.6 if D.land.has(m) else 1.0, 0.94, int(D.land.has(m))]
		var fat = shape(m, it[3], it[5] > 0, true)
		if fits(it, by) and fits(it, deco) and not L.pools.keys().any(func(o): return touch(fat, p, pool_shape(), Vector2(o.x * HW / 2 + 31, o.y * HR + 40))):
			deco.append(it)
	deco.sort_custom(func(a, b): return a[0] < b[0])

func _put(n: Node2D, l: Array) -> void:
	for q in l:
		var c = Color(q[4], q[4] * lerpf(1.02, 1, q[4]), lerpf(q[4] * 1.18, 1, q[4] * q[4]))
		var lift: float = q[6] if q.size() > 6 else 0.0
		if q[5]:
			D.land_at(n, q[1], q[2], q[0], q[3], c)
		else:
			D.field_at(n, q[1], q[2], q[0] + lift, q[3], c, q[7] if q.size() > 7 else -1e9, q[8] if q.size() > 7 else 1e9)

func _back() -> void:
	if L.is_empty():
		return
	if K.has("deck"):
		_deck()
	_put(back, deco)
	_put(back, beh)
	var hs: Array = L.high.keys()
	hs.sort_custom(func(a, b): return a.y < b.y)
	for c in hs:
		if L.high[c]:
			D.field_at(back, L.high[c], c.x * HW / 2 + 31, c.y * HR + 38)

func _deck() -> void:
	D.field_at(back, "bridge%d" % roundi((L.deck.size.y - 46) / HR), L.deck.position.x, L.deck.position.y)

func _front() -> void:
	if not L.is_empty():
		_put(front, fore)

func _process(dt: float) -> void:
	if not visible:
		return
	for b in bits:
		var p: Vector2 = b[0]
		match K.air:
			"snow": p += Vector2(14 + 10 * sin(b[1]), 46) * b[2] * dt
			"gas": p += Vector2(5 * sin(b[1] * 1.7), -13 * b[2]) * dt
			"ember": p += Vector2(8 * sin(b[1] * 2), -34 * b[2]) * dt
			"leaf", "fall": p += Vector2(20 + 16 * sin(b[1] * 1.3), 26) * b[2] * dt
			_: p += Vector2(cos(b[1] * 0.8), sin(b[1] * 1.1)) * 11 * dt
		b[1] += dt
		if p.y > FHT + 70:
			p.y = -95.0
		if p.y < -100:
			p.y = FHT + 60
		if p.x > FWD + 70:
			p.x = -65.0
		b[0] = p
	# огни, пыль и туман живут 24 раза в секунду: точкам чаще не нужно, а телефону легче
	slow += dt
	if slow >= 0.04:
		slow = fmod(slow, 0.04)
		air.queue_redraw()
		torch.queue_redraw()
		glow.queue_redraw()
	var n: int = fm.get_shader_parameter("quakes")
	heave.visible = n > 0
	if n > 0:
		heave.queue_redraw()
	tick += dt
	if tick >= 0.1 and tiles.size() and get_meta("baked", false):  # вода и лава текут 10 раз в секунду
		tick = 0.0
		whole = false
		pm.set_shader_parameter("clock", fmod(Time.get_ticks_msec() / 1000.0, 3600.0))
		pen.queue_redraw()
		bake.render_target_update_mode = SubViewport.UPDATE_ONCE

func _air() -> void:
	if L.is_empty():
		return
	var t = Time.get_ticks_msec() / 1000.0
	_sky(t)
	for q in lights:
		if q[2] == 2:
			fire(air, q[0] + Vector2(0, 2), t + q[0].x)
	for b in bits:
		var p: Vector2 = b[0].round()
		var a = 0.5 + 0.5 * sin(b[1] * 2.2)
		match K.air:
			"snow": air.draw_rect(Rect2(p, Vector2.ONE * (3 if b[2] > 1.1 else 2)), Color(1, 1, 1, 0.8))
			"fly": air.draw_rect(Rect2(p, Vector2(2, 2)), Color(0.95, 1.0, 0.5, a))
			"wisp": air.draw_rect(Rect2(p, Vector2(3, 3)), Color(0.5, 1.0, 0.85, a * 0.8))
			"gas": air.draw_rect(Rect2(p, Vector2.ONE * (3 if b[2] > 1.1 else 2)), Color(0.66, 0.92, 0.30, a * 0.55))
			"ember": air.draw_rect(Rect2(p, Vector2(2, 2)), Color(1.0, 0.55 + 0.3 * a, 0.2, 0.5 + 0.5 * a))
			"dust": air.draw_rect(Rect2(p, Vector2(2, 2)), Color(0.9, 0.85, 0.7, a * 0.3))
			_:
				var c = Color("e08a30") if K.air == "fall" else Color("a6c85a")
				air.draw_rect(Rect2(p, Vector2(4 if a > 0.5 else 2, 2)), Color(c, 0.85))
				air.draw_rect(Rect2(p + Vector2(1, 1), Vector2(2, 2)), Color(c.darkened(0.25), 0.85))

## дождь начался посреди боя
func pour() -> void:
	pm.set_shader_parameter("wetness", 1.0)
	pm.set_shader_parameter("gloom", K.get("gloom", 0.0) + 0.12)
	for m in [bm, fm]:
		m.set_shader_parameter("cloud", 0.0)
## дождь, туман, бабочки и летучие мыши
func _sky(t: float) -> void:
	if L.rain:
		for i in 80:
			var s = i * 37.7
			var x = fposmod(s * 13.1 + t * 90, FWD + 260) - 130
			var y = fposmod(s * 7.3 + t * (520 + i % 5 * 40), FHT + 300) - 190
			air.draw_line(Vector2(x, y), Vector2(x + 3, y + 15), Color(0.72, 0.84, 1.0, 0.42), 1.0)
			if i % 3 == 0:
				var k = fposmod(t * 2.2 + i * 0.37, 1.0)
				var p = Vector2(fposmod(s * 5.7 + floorf(t * 2.2 + i * 0.37) * 71, FWD), fposmod(s * 11.9 + floorf(t * 2.2 + i * 0.37) * 53, FHT))
				air.draw_rect(Rect2(p - Vector2(1 + 4 * k, 0), Vector2(2 + 8 * k, 1)), Color(0.8, 0.9, 1.0, 0.4 * (1 - k)))
	if K.has("fog"):
		for i in 9:
			var x = fposmod(i * 173.0 + t * (7 + i % 3 * 4), FWD + 460) - 230
			var y = FHT * (i * 0.37 - floorf(i * 0.37)) + 14 * sin(t * 0.3 + i)
			air.draw_texture_rect(spot, Rect2(x - 190, y - 50, 380, 100), false, Color(0.72, 0.86, 0.90, 0.24))
	if K.get("murk", 0) == 1:
		_boil(t)
	for q in flock:
		var u: float = t * q[1] + q[0]
		if K.beast == "fly":
			var p = Vector2(FWD * (0.5 + 0.46 * sin(u * 0.31 + q[0])), FHT * (0.5 + 0.44 * sin(u * 0.23 + q[2] * 9)) + 9 * sin(u * 3.1)).round()
			var c: Color = [Color("ffe070"), Color("9fd8ff"), Color("ffb0c8"), Color("fff6e0")][q[3]]
			var w = 4.0 if sin(u * 15) > 0 else 2.0
			air.draw_rect(Rect2(p + Vector2(4, 16), Vector2(5, 2)), Color(0, 0, 0.05, 0.22))
			air.draw_rect(Rect2(p - Vector2(w, 3), Vector2(w, 4)), c)
			air.draw_rect(Rect2(p + Vector2(1, -3), Vector2(w, 4)), c)
			air.draw_rect(Rect2(p - Vector2(w - 1, -1), Vector2(w - 1, 2)), c.darkened(0.25))
			air.draw_rect(Rect2(p + Vector2(1, 1), Vector2(w - 1, 2)), c.darkened(0.25))
			air.draw_rect(Rect2(p - Vector2(0, 3), Vector2(1, 6)), D.INK)
		else:  # мышь пролетает и надолго пропадает
			var k = fposmod(u * 0.11, 1.0) * 2.6
			if k < 1.0:
				var s = 1.0 if q[3] % 2 else -1.0
				var p = Vector2(FWD / 2 + s * (k - 0.5) * (FWD + 140), FHT * q[2] - 30 + 16 * sin(u * 2.7)).round()
				var w = 3.0 if sin(u * 17) > 0 else -3.0
				air.draw_rect(Rect2(p + Vector2(-2, 46), Vector2(9, 2)), Color(0, 0, 0.05, 0.25))
				air.draw_rect(Rect2(p - Vector2(2, 2), Vector2(5, 5)), Color("1c1426"))
				for z in [-1, 1]:
					air.draw_rect(Rect2(p + Vector2(z * 5 - 2, -1 - w * 0.4), Vector2(5, 3)), Color("2c2038"))
					air.draw_rect(Rect2(p + Vector2(z * 9 - 2, -1 - w), Vector2(5, 3)), Color("3c2c4c"))
				air.draw_rect(Rect2(p + Vector2(0, -1), Vector2(1, 1)), Color("ffb050"))

## ядовитые пузыри в топи: надуваются, лопаются, по воде расходится круг
func _boil(t: float) -> void:
	for c in L.pools:
		for j in 3:
			var v: float = t * (0.34 + j * 0.05) + c.x * 0.37 + c.y * 0.61 + j * 0.31
			var u := fposmod(v, 1.0)
			var h := absi(hash([floori(v), c.x, c.y, j]))
			var p := Vector2(c.x * HW / 2 + 31 + h % 45 - 22, c.y * HR + 42 + (h / 45) % 31 - 15).round()
			var m := 3.0 + h % 3 * 1.5
			if u < 0.6:
				var r := roundf(m * minf(1, u * 2.2)) + 1
				air.draw_circle(p - Vector2(0, r * 0.5), r + 1, Color("17150c"))
				air.draw_circle(p - Vector2(0, r * 0.5), r, Color("47482f"))
				air.draw_circle(p - Vector2(0.5, r * 0.5 + 0.5), r - 1.5, Color("6d7050"))
				air.draw_rect(Rect2(p - Vector2(r * 0.5, r + 0.5).round(), Vector2(2, 1)), Color("d3d6b4"))
			elif u < 0.85:
				var k := (u - 0.6) * 4
				for z in 8:
					air.draw_rect(Rect2((p + Vector2.from_angle(z * TAU / 8) * Vector2(1, 0.5) * (m + 9 * k)).round(), Vector2(2, 1)), Color(0.62, 0.64, 0.48, 1 - k))
				for z in 3:
					air.draw_rect(Rect2((p + Vector2((z - 1) * 6 * k, -10 * k + 9 * k * k - 2)).round(), Vector2(2, 2)), Color(0.72, 0.74, 0.58, 1 - k))
static func fire(n: Node2D, p: Vector2, _t: float) -> void:  # язык пламени из art/fx.png, у каждого огня свой кадр
	Battle.fx_at(n, "fire_s", Battle.loop_at("fire_s", int(p.x * 3 + p.y * 5)), p)

func _glow() -> void:
	if L.is_empty():
		return
	var t = Time.get_ticks_msec() / 1000.0
	for q in lights:
		var r: float = q[1] * 0.62 * (1 + 0.05 * sin(t * 8 + q[0].x))
		glow.draw_texture_rect(spot, Rect2(q[0] - Vector2(r, r), Vector2(r, r) * 2), false, Color(lamp, 0.42))
	if K.air in ["fly", "wisp", "ember"]:
		var c: Color = {fly = Color(0.7, 0.9, 0.25), wisp = Color(0.2, 0.8, 0.7), ember = Color(1.0, 0.4, 0.1)}[K.air]
		for b in bits:
			var a = 0.5 + 0.5 * sin(b[1] * 2.2)
			var r = 11.0 if K.air != "ember" else 8.0
			glow.draw_texture_rect(spot, Rect2(b[0] - Vector2(r - 1, r - 1), Vector2(r, r) * 2), false, Color(c, a * 0.8))
