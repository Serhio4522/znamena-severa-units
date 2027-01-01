extends RefCounted
## Главные злодеи: три героя, которых игрок не выбрал. Каждый начинает слабым, растёт вместе с игроком и выбирает ветку под его отряд.
## Поля злодея в S.g.foes: k — чей он (номер в S.FOES, хозяин мест = k + 2), boss — держит главный замок, army[0] — сам герой.

const START := [["op_opolchenets", "ce_poslushnik"], ["luchnik", "op_opolchenets"], ["uchenik_kolduna", "op_opolchenets"], ["skelet", "ogonyok"]]  # с кем начинает
const NEW := [["op_opolchenets", "ce_poslushnik", "op_opolchenets", "luchnik"], ["luchnik", "luchnik", "op_opolchenets", "ub_nayomnik"], ["uchenik_kolduna", "op_opolchenets", "ogonyok", "op_opolchenets"], ["skelet", "skelet", "ogonyok", "uchenik_kolduna"]]  # кого нанимает
const WEEK := [34.0, 58.0, 110.0, 190.0, 300.0, 430.0, 560.0, 700.0, 850.0]  # сила отряда по неделям, если игрок сам не растёт
const PART := [0.72, 0.86, 1.04]  # какую долю силы игрока догоняет: двое бродячих и хозяин замка
const DAYS := [0, 10, 22, 36, 52]  # раньше этих дней следующий тир приходит только вслед за героем игрока

## когда ветка хороша: m у игрока много бойцов, s много стрелков, h крепкая броня, f быстрые, t мало, но сильные, u нежить, w злодей слабее игрока
const WHEN := {
	hero_paladin_obet = "sw", hero_paladin_svet = "um", hero_paladin_kara = "th", hero_paladin_bastion = "s", hero_paladin_zastupnik = "tw", hero_paladin_vrachuyushchiy = "m", hero_paladin_svetonosets = "u", hero_paladin_sokrushitel = "mh", hero_paladin_natisk = "st",
	hero_paladin_nepreklonny = "wt", hero_paladin_styag = "m", hero_paladin_brat = "f", hero_paladin_mstitel = "t", hero_paladin_zhizn = "w", hero_paladin_svetoch = "m", hero_paladin_zarya = "s", hero_paladin_nechist = "u", hero_paladin_rassekayushchiy = "m", hero_paladin_vershitel = "ht", hero_paladin_stroy = "ms", hero_paladin_poedinshchik = "t",
	hero_luchnik_metkiy_glaz = "ts", hero_luchnik_lesnoy = "fw", hero_luchnik_zacharovannyy = "mh", hero_luchnik_dalniy = "h", hero_luchnik_bystraya = "mf", hero_luchnik_dymnyy = "sw", hero_luchnik_drug_zverey = "m", hero_luchnik_ognennyy = "mu", hero_luchnik_lunnyy = "f",
	hero_luchnik_golovy = "t", hero_luchnik_naskvoz = "mh", hero_luchnik_skorostrel = "m", hero_luchnik_steregushchiy = "f", hero_luchnik_nevidimyy = "s", hero_luchnik_lis = "w", hero_luchnik_volchiy = "s", hero_luchnik_sokoly = "h", hero_luchnik_podryvnik = "m", hero_luchnik_feniks = "wu", hero_luchnik_ledyanoy = "f", hero_luchnik_svyazuyushchiy = "t",
	hero_mag_prostranstvo = "ms", hero_mag_stikhii = "mf", hero_mag_chernoknizhnik = "th", hero_mag_portaly = "s", hero_mag_glyby = "hm", hero_mag_voda = "f", hero_mag_vremya = "tw", hero_mag_zemlya = "ms", hero_mag_zhnets = "m", hero_mag_proklyatiya = "th",
	hero_mag_vrata = "s", hero_mag_skovyvayushchiy = "tf", hero_mag_sotryasatel = "m", hero_mag_zemlya_hoz = "h", hero_mag_lyod = "f", hero_mag_mgnoveniya = "t", hero_mag_vspyat = "w", hero_mag_kamen = "s", hero_mag_golemy = "m", hero_mag_provodnik = "u", hero_mag_poglotitel = "m", hero_mag_lom_volya = "t",
	hero_skelet_mechnik = "tm", hero_skelet_budyashchiy = "mw", hero_skelet_knyaz = "sf", hero_skelet_stuzha = "f", hero_skelet_pyushchiy = "t", hero_skelet_polkovodets = "m", hero_skelet_nosyashchiy = "sw", hero_skelet_uzhas = "mf", hero_skelet_pokoy = "tw",
	hero_skelet_sklep = "f", hero_skelet_iney = "m", hero_skelet_krov_knyaz = "t", hero_skelet_kosar = "m", hero_skelet_druzhina = "m", hero_skelet_sobiratel = "h", hero_skelet_kurgan = "s", hero_skelet_yozh = "f", hero_skelet_vopyashchiy = "m", hero_skelet_vzglyad = "t", hero_skelet_vechnyy_knyaz = "t", hero_skelet_cherep = "m"}

static func root(id: String) -> String:
	return "_".join(id.split("_").slice(0, 2))
## чей герой у игрока: номер в S.FOES
static func mine() -> int:
	for k in S.FOES.size():
		if S.FOES[k].base == root(S.g.get("hero", "")):
			return k
	return -1

static func make(k: int, node: int, boss: bool, wait: float) -> Dictionary:
	var l: Array = [S.FOES[k].base]
	l.append_array(START[k])
	return {k = k, node = node, next = -1, pos = 0.0, at = [], mode = "", army = l, alive = true, wait = wait, boss = boss}

## что сейчас за отряд у игрока: доли от 0 до 1
static func look(v: Dictionary) -> Dictionary:
	var l: Array = S.g.squad
	var n := maxf(1.0, l.size())
	var part := func(ok: Callable) -> float: return l.filter(ok).size() / n
	var top: int = l.reduce(func(a, f): return maxi(a, D.units[f.id].tier), 0)
	return {m = clampf((n - 2) / 5.0, 0, 1), s = part.call(func(f): return D.units[f.id].range > 1), h = part.call(func(f): return D.units[f.id].def >= 4 + D.units[f.id].tier * 2), f = part.call(func(f): return D.units[f.id].ini >= 8),
		t = 1.0 if n <= 3 and top > 0 else 0.55 if n <= 4 else 0.2, u = part.call(func(f): return D.units[f.id].branch in ["skeleton", "spirit"] or String(f.id).begins_with("hero_skelet")), w = 0.8 if S.power(v.army) < S.power(S.g.squad) * 0.8 else 0.1}
## ветка по обстановке: лучшая для нынешнего отряда игрока, случай решает только между равными
static func pick(v: Dictionary) -> String:
	var l: Array = D.kids_of(v.army[0])
	var see := look(v)
	var best := ""
	var top := -1.0
	for id in l:
		var tags: String = WHEN.get(id, "")
		var s := 0.35 if tags == "" else 0.0
		for c in tags:
			s += see[c] / tags.length()
		s += randf() * 0.2
		if s > top:
			top = s
			best = id
	return best

## чего злодей хочет достичь сегодня
static func goal(v: Dictionary) -> float:
	var w: float = (S.g.day - 1) / 7.0
	var i: int = mini(int(w), WEEK.size() - 2)
	var own: float = lerpf(WEEK[i], WEEK[i + 1], clampf(w - i, 0, 1))
	var rank: int = 2 if v.get("boss") else v.k % 2
	var land: int = S.g.places.filter(func(p): return p.owner == v.k + 2).size()
	return maxf(own * (1.5 if v.get("boss") else 1.0), float(S.g.get("peak", 0.0)) * (PART[rank] + minf(0.2, land * 0.02))) * S.hard().foe

## новый день: герой злодея поднимается вслед за героем игрока, отряд набирает силу понемногу
static func day(v: Dictionary) -> void:
	var u: Dictionary = D.units[v.army[0]]
	var led: int = D.units[S.hero().id].tier
	var due: int = DAYS.filter(func(d): return S.g.day >= d).size() - 1
	if u.tier < 4 and u.tier < maxi(led, due):
		if S.g.day >= int(v.get("grew", 0)) + 2:  # не чаще раза в два дня, поэтому чуть отстаёт
			var id := pick(v)
			if id != "":
				v.army[0] = id
				v.grew = S.g.day
				if S.g.day > 1:
					S.say("Слухи: %s теперь %s" % [S.FOES[v.k].name, D.units[id].name])
	if S.worn(v) < 0.7:  # побитый отряд не растёт: сперва залечит раны у себя
		return
	var want: float = minf(goal(v), S.power(v.army) * 1.22 + 6)
	for n in 6:
		if S.power(v.army) >= want:
			break
		var l: Array = range(1, v.army.size()).filter(func(i): return D.units[v.army[i]].tier <= D.units[v.army[0]].tier and D.kids_of(v.army[i]).size())
		if v.army.size() < mini(8, 4 + S.g.day / 5) and (l.is_empty() or randf() < 0.45):
			v.army.append(NEW[v.k].pick_random())
		elif l.size():
			l.sort_custom(func(a, b): return D.units[v.army[a]].tier < D.units[v.army[b]].tier)
			var i: int = l[randi() % mini(2, l.size())]
			v.army[i] = D.kids_of(v.army[i]).pick_random()
		else:
			break
	v.army = [v.army[0]] + S.vary(v.army.slice(1), D.units[v.army[0]].tier)

## куда идти: к ближайшему месту, которое ещё не его и которое ему по силам. Возвращает соседнее место или -1
static func aim(v: Dictionary, limit: int) -> int:
	var busy: Array = S.g.foes.filter(func(o): return not is_same(o, v) and o.alive).map(func(o): return [o.node, o.next])
	var ok := func(i: int) -> bool: return i != S.map.start and not S.map.nodes[i].has("secret") and not S.map.nodes[i].kind in ["dragon", "hydra", "gates"] and S.map.nodes[i].r <= limit and not S.quiet(i) and not busy.any(func(b): return i in b)
	var first := {v.node: -1}
	var q := [v.node]
	var far := {v.node: 0.0}
	var best := -1
	var top := INF
	var force: float = S.power(v.army, S.hurt(v))
	var ill: bool = S.worn(v) < 0.8  # ранен: сначала домой лечиться, если дом недалеко
	var bed := -1
	var near_ := INF
	while q.size():
		var n: int = q.pop_front()
		if far[n] >= 5:
			continue
		for e in S.map.adj[n]:
			var i: int = e[0]
			if first.has(i) or not ok.call(i):
				continue
			first[i] = i if n == v.node else first[n]
			far[i] = far[n] + 1
			q.append(i)
			if ill and S.g.places[i].owner == v.k + 2 and S.map.nodes[i].kind in S.REST and far[i] < near_:
				near_ = far[i]
				bed = first[i]
			if S.INCOME.has(S.map.nodes[i].kind) and S.g.places[i].owner != v.k + 2:
				var p: Dictionary = S.g.places[i]
				if p.guard.size() and p.owner != 1 and S.power(p.guard, S.hurt(p)) > force * 1.6:
					continue
				var s: float = far[i] + randf() * 0.8 + (2.5 if p.owner > 1 else -0.6 if p.owner == 1 else 0.0)
				if s < top:
					top = s
					best = first[i]
	return bed if bed >= 0 else best

## поход из прежней версии: были барон, лучник, колдун и скелет, каждый становится своим героем
static func mend() -> void:
	if S.g.foes.is_empty() or S.g.foes[0].has("boss"):
		return
	var own: int = mine()
	for v in S.g.foes:
		v.boss = v.k == 0
	if own == 0:  # барон держит главный замок, поэтому он берёт имя другого злодея
		var l: Array = S.g.foes.filter(func(v): return v.k != 0)
		l.sort_custom(func(a, b): return int(a.alive) < int(b.alive))
		if l.size():
			S.g.foes.erase(l[0])
			S.g.foes[0].k = l[0].k
			_give(0, l[0].k)
	elif own > 0:
		S.g.foes = S.g.foes.filter(func(v): return v.k != own)
		_give(own, -2)
	for v in S.g.foes:
		if not String(v.army[0]).begins_with("hero_"):
			var led: int = maxi(D.units[S.hero().id].tier, DAYS.filter(func(d): return S.g.day >= d).size() - 1)
			v.army = [S.FOES[v.k].base] + v.army.slice(0, 7)
			for t in led:
				var id := pick(v)
				if id != "":
					v.army[0] = id
static func _give(from: int, to: int) -> void:
	for p in S.g.places:
		if p.owner == from + 2:
			p.owner = to + 2
