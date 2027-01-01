extends RefCounted
## Ум бойцов без игрока (врагов и своих в автобое) и связки врагов.
## Опасность: замахи великанов, яд, огонь, видимые капканы. Умный отходит, если это больно, глупый чаще всего стоит.
## Связки: отряд замка, где бойцы работают вместе (аркан в воду, аркан в капкан …). Игрок видит приём и может повторить.

const INK := Color("120e1c")

# ================================================================ кто насколько умён
## как часто боец замечает опасность. Звери, скелеты и великаны глупее людей, с тиром умнеют
const WIT := {beast = 0.2, skeleton = 0.15, giant = 0.3, elder = 0.55, mammoth = 0.2, gods = 0.75, spirit = 0.45, peasant = 0.55, machine = 0.0}
static var deaf: Array = []  # для проверок: чья сторона не думает, true — свои, false — враги
static var plain := false  # для проверок: отряд тот же, но приём не разыгрывают
static func wit(e) -> float:
	if e.ally in deaf:
		return 0.0
	if e.man.get("hero", false):
		return 1.0
	return clampf(WIT.get(e.u.branch, 0.7) + 0.08 * maxi(0, int(e.u.tier)) + (0.0 if e.ally else S.hard().wit), 0.0, 0.95)

## перед решением: что бойцу грозит на каждой клетке. Замечает он это или нет, решается один раз за ход
static func look(b, e) -> void:
	if e.used.get("_look", -1) != e.turns:
		e.used["_look"] = e.turns
		e.wise = randf() < wit(e)
	b.peril = threat(b, e) if e.wise else {}
	b.avoid = {}
	if e.wise and not b.ghost(e):
		for z in b.traps:
			if z.got == null and not b.ours(z, e) and (not z.hid or b.men.any(func(a): return not b.foe(a, e) and b.has(a, "see") and b.dist(a.c, z.c) <= b.has(a, "see"))):
				b.avoid[z.c] = 1

## клетка: чем кончится, если остаться на ней до следующего хода. Доля оставшихся ОЗ, а если убьёт, то больше единицы
static func threat(b, e) -> Dictionary:
	var hit := {}  # замахи: от них уходят охотнее всего
	var tick := {}  # яд и огонь
	for q in b.men:
		if q == e or q.dead or q.ill or b.stun(q):
			continue
		b.Bosses.peril(b, q, e, hit)
		if q.windup:
			var A: Dictionary = q.windup.A
			if not b.foe(q, e) and not A.R.has("all"):
				continue
			var o := {x = A.R.get("x", 1.0), area = 1, half = A.R.get("half", 0)}
			if A.R.has("flat"):
				o.flat = A.R.flat
			var n: Array = b.calc(q, e, o)
			var l: Array = b.scope(q, A, q.c, b.who(q.windup.c), q.windup.c).cells.duplicate()
			if not q.windup.c in l:
				l.append(q.windup.c)
			for c in l:
				hit[c] = hit.get(c, 0.0) + (n[0] + n[1]) / 2.0
		elif q.leap and b.foe(q, e):
			for c in b.ring(q.c, int(q.leap.r)):
				hit[c] = hit.get(c, 0.0) + 40.0
	if not b.undead(e) and not b.near(e, "antidote", false).size():
		for g in b.gases:
			if not b.ours(g, e) and not e.st.any(func(s): return s.v.has("flat") or s.v.has("pct")):  # уже отравлен: облако ничего не добавит
				for s in g.st:
					var v: Dictionary = s[2]
					tick[g.c] = maxf(tick.get(g.c, 0.0), v.get("flat", b.attack(g.by) * v.get("atk", 0.0) if g.by else 0.0) + e.mx * v.get("pct", 0.0))
	for f in b.fires:
		if not e.st.any(func(s): return s.v.has("burn")):
			tick[f.c] = tick.get(f.c, 0.0) + e.mx * b.BURN
	var sure := 0.0  # это случится, куда ни уйди
	for s in e.st:
		sure += s.v.get("flat", 0.0) + e.mx * s.v.get("pct", 0.0) + (e.mx * b.BURN if s.v.has("burn") else 0.0)
	var r := {}
	if sure >= e.hp:
		return r
	for c in hit.keys() + tick.keys():
		var a: float = hit.get(c, 0.0)
		var t: float = tick.get(c, 0.0)
		r[c] = minf(1.0, a / e.hp) * 1.3 + minf(1.0, t / e.hp) * 0.8 + (1.0 if a + t + sure >= e.hp else 0.0)
	return r

## отойти с опасной клетки или, умирая, за спины своих. best — лучшее из того, что боец мог бы сделать вместо этого
static func flee(b, e, w: Dictionary, best: Dictionary) -> Dictionary:
	var here: float = b.peril.get(e.c, 0.0)
	var val: float = best.s
	if best.t == "skip" or best.t == "use" and (not best.has("q") or best.A.has("trap")):
		val -= here
	var free: Array = w.keys().filter(func(c): return not w[c].busy or c == e.c)
	if here >= 0.12:
		var to: Vector2i = e.c
		var ts := 1e9
		var want := 2 if e.u.range < 2 else 4
		for c in free:
			var s: float = b.peril.get(c, 0.0) * 10.0 + w[c].n * 0.25 + 0.15 * absi(b.min_foe(c, e) - want) - (0.3 if b.cover.has(c) else 0.0)
			if s < ts:
				ts = s
				to = c
		if to != e.c and b.peril.get(to, 0.0) < here - 0.1 and -b.peril.get(to, 0.0) > val:
			b.stats.dodged = b.stats.get("dodged", 0) + 1
			return {t = "move", c = to}
	# умирает: за своих, поближе к лекарю. Не больше двух раз за бой, и если не может никого добить
	if e.hp < e.mx * 0.25 and e.used.get("_run", 0) < 2 and val < 0.9 and not e.ill and not b.undead(e) and not (b.has(e, "frenzy") or b.has(e, "rage") or b.has(e, "leech") or b.has(e, "anger")):
		var pals: Array = b.men.filter(func(a): return a != e and not b.foe(a, e) and not a.ill and a.hp > a.mx * 0.35)
		var close: int = b.min_foe(e.c, e)
		if pals.size() and close <= 3:
			var doc = null
			for a in pals:
				if a.u.ab.any(func(A): return A.R.has("heal")):
					doc = a
			var to: Vector2i = e.c
			var ts := -1e9
			for c in free:
				var m: int = b.min_foe(c, e)
				var s: float = minf(m, 5) + 0.6 * pals.filter(func(a): return b.min_foe(a.c, e) < m and b.dist(a.c, c) <= 3).size() - b.peril.get(c, 0.0) * 10.0 - (b.dist(c, doc.c) * 0.8 if doc else 0.0) + (0.5 if b.cover.has(c) else 0.0)
				if s > ts:
					ts = s
					to = c
			if to != e.c and b.min_foe(to, e) > close:
				e.used["_run"] = e.used.get("_run", 0) + 1
				b.stats.ran = b.stats.get("ran", 0) + 1
				return {t = "move", c = to, ran = 1}
	return {}

# ================================================================ связки
## id, k — во сколько раз отряд слабее обычной охраны (приём и быстрые бойцы сами по себе опасны), кто нужен (варианты состава), кем дополнить, в каких местах, что кричат. wet — на поле нужна вода
const PLAYS := [
	{id = "water", k = 0.72, wet = 1, core = [["poltergeyst"], ["pa_arkanshchik"], ["pa_konnyy_zagonshchik"]], fill = ["op_opolchenets", "luchnik", "op_shchitnik", "pa_kochevnik", "op_kopeyshchik", "op_latnik", "pa_shestovik"], at = ["castle", "town", "gate", "camp", "tower"]},
	{id = "snare", k = 0.75, core = [["lov_zverolov", "poltergeyst"], ["lov_zverolov", "pa_arkanshchik"], ["lov_kapkanshchik", "pa_arkanshchik"], ["lov_zhelezny", "pa_arkanshchik"], ["lov_brakoner", "pa_konnyy_zagonshchik"], ["lov_setochnik", "pa_konnyy_zagonshchik"]], fill = ["op_opolchenets", "luchnik", "pa_prashchnik", "op_kopeyshchik", "okhotnik", "lovchiy"], at = ["castle", "town", "camp", "tower", "gate"]},
	{id = "gas", k = 0.75, core = [["ub_alkhimik", "poltergeyst"], ["ub_alkhimik", "pa_arkanshchik"], ["ub_alkhimik", "kr_vyshibala"], ["ub_master_yadov", "kr_vyshibala"]], fill = ["ub_nayomnik", "ub_ten", "op_opolchenets", "op_shchitnik", "ub_otravitel"], at = ["castle", "town", "camp", "village", "dungeon"]},
	{id = "back", k = 0.7, core = [["kr_molotoboets", "ub_ten"], ["kr_molotoboets", "ub_nindzya"], ["kr_shchitolom", "ub_nochnoy"]], fill = ["ub_nayomnik", "op_opolchenets", "luchnik", "ub_ten", "op_shchitnik", "kr_rubaka"], at = ["castle", "town", "camp", "village", "gate"]},
	{id = "cage", k = 0.7, core = [["op_tyuremshchik", "ogneduv"], ["op_palach", "piromant"]], fill = ["op_opolchenets", "op_strazhnik", "luchnik", "op_kopeyshchik", "charodey", "op_latnik"], at = ["castle", "town", "gate", "tower"]},
	{id = "cover", k = 0.95, core = [["op_strazhnik", "luchnik"], ["op_gvardeets", "arbaletchik"], ["op_gvardeets", "tyazhely_arbaletchik"], ["op_griden", "snayper"]], fill = ["luchnik", "op_opolchenets", "op_shchitnik", "arbaletchik", "op_latnik"], at = ["castle", "town", "gate", "tower"]},
	{id = "bell", k = 1.0, core = [["ce_zvonar", "op_opolchenets", "op_opolchenets"], ["ce_nabatchik", "op_kopeyshchik", "op_shchitnik"]], fill = ["op_opolchenets", "kr_krestyanin", "op_kopeyshchik", "op_shchitnik", "luchnik"], at = ["castle", "town", "village", "church", "gate"]},
	{id = "pyre", k = 0.75, core = [["ogneduv", "pa_arkanshchik"], ["ogneduv", "poltergeyst"], ["piromant", "buynyy_dukh"]], fill = ["charodey", "op_opolchenets", "op_shchitnik", "prizrak", "luchnik", "ogonyok"], at = ["tower", "dungeon", "cairn", "den"]}]
const DRAGS := ["water", "snare", "gas", "pyre"]
const HOME := {camp = ["snare", "gas"]}  # что в этом месте любят больше всего: в лагере живут ловцы
const TRIES := 2  # больше двух раз за бой приём не разыгрывают

static func by_id(id: String) -> Dictionary:
	for P in PLAYS:
		if P.id == id:
			return P
	return {}

## настоящая сила отряда против противника с атакой a и бронёй d: броня вычитается из каждого удара, поэтому один
## латник стоит нескольких ополченцев, а не вдвое дороже, как считает S.power
static func might(l: Array, a: float, d: float) -> float:
	var s := 0.0
	for id in l:
		var u: Dictionary = D.units[id]
		s += sqrt(u.hp * a / maxf(a * 0.2, a - u.def) * maxf(u.atk * 0.2, u.atk - d) * (1.15 if u.range > 1 else 1.0))
	return s * sqrt(maxf(1, l.size()))

## отряд со связкой для места kind или пусто. ref — обычная охрана этого места: связка не сильнее её
## top — потолок тира, hall — бой пойдёт в зале, воды там нет
static func squad(kind: String, ref: Array, top: int, hall := false) -> Array:
	var l: Array = []
	var a := 0.0
	var d := 0.0
	for id in ref:
		a += float(D.units[id].atk) / ref.size()
		d += float(D.units[id].def) / ref.size()
	var want := might(ref, a, d)
	var early: float = [0.85, 0.85, 0.75, 1.0, 1.2][clampi(top, 0, 4)]  # у деревни свои ещё слабы, приём там бьёт больнее; замерено: --rules real
	for P in PLAYS:
		if not kind in P.at or P.has("wet") and hall:
			continue
		for k in P.core.size():
			var core: Array = P.core[k]
			if core.all(func(id): return D.units.has(id) and D.units[id].tier <= top) and might(core, a, d) <= want * early * P.k * 1.08:
				l.append([P, core])
	if l.is_empty():
		return []
	var love: Array = l.filter(func(q): return q[0].id == HOME.get(kind, [""])[0])
	if love.size() and randf() < 0.75:
		l = love
	var id: String = l.pick_random()[0].id  # сначала приём, потом состав: у кого составов больше, тот не чаще
	l = l.filter(func(q): return q[0].id == id)
	l.sort_custom(func(x, y): return might(x[1], a, d) < might(y[1], a, d))
	want *= early * l[0][0].k
	var core: Array = l[-1][1] if randf() < 0.6 else l.pick_random()[1]
	var r: Array = core.duplicate()
	var fill: Array = l[0][0].fill.filter(func(q): return D.units.has(q) and D.units[q].tier <= top)
	for n in 40:
		if might(r, a, d) >= want * 0.92 or r.size() >= 8:
			break
		var q: Array = r + [fill.pick_random()]
		if might(q, a, d) <= want * (1.06 if r.size() > 1 else 1.2):
			r = q
	# места кончились, а силы мало: добавленных повышают
	for n in 30:
		if might(r, a, d) >= want * 0.85 or r.size() <= core.size():
			break
		var j := randi_range(core.size(), r.size() - 1)
		var up: Array = D.kids_of(r[j]).filter(func(q): return not D.units[q].tag and D.units[q].tier <= mini(top, 3))
		if up.size():
			r[j] = up.pick_random()
	return r if r.size() > 1 and might(r, a, d) > want * 0.8 else []

## какая связка есть в этом отряде: из нескольких та, где занято больше бойцов
static func find(ids: Array) -> Dictionary:
	var r := {}
	var n := 0
	for P in PLAYS:
		for core in P.core:
			var left := ids.duplicate()
			var ok := true
			for id in core:
				if id in left:
					left.erase(id)
				else:
					ok = false
			if ok and core.size() > n:
				n = core.size()
				r = P
	return r

## связке нужна вода: у середины поля, в стороне от тропы, появляется пруд
static func dig(b, foes: Array) -> void:
	var L: Dictionary = b.ground_plan
	if b.pools.size() or L.get("kind", "") in ["hall", "crypt", "lava", "vthrone", "vforge"] or L.h < 8 or not L.has("cover"):
		return
	var P := find(foes.map(func(m): return m.id if m is Dictionary else m))
	if not P.has("wet"):
		return
	var r := RandomNumberGenerator.new()
	r.seed = int(L.get("seed", 1)) * 13 + 5
	var side := 1 if r.randf() < 0.5 else -1
	for t in 60:
		var y := r.randi_range(L.h / 2 - 2, L.h / 2 + 1)
		var x := clampi(int(L.w) + side * r.randi_range(2, 4), 2, L.w * 2 - 4)
		if (x + y) % 2:
			x += 1
		var c := Vector2i(x, y)
		var cells: Array = [c, c + Vector2i(2, 0), c + Vector2i(1, 1), c + Vector2i(-1, 1) if r.randf() < 0.5 else c + Vector2i(3, 1)]
		if t > 25:
			cells.pop_back()
		if t % 3 == 2:
			side = -side
		if cells.all(func(q): return b.inside(q) and not b.stones.has(q) and not b.cover.has(q) and not b.high.has(q) and q.y > 2 and q.y < L.h - 3):
			for q in cells:
				L.pools[q] = 1
			if Field.joined(L):
				return
			for q in cells:
				L.pools.erase(q)

## бойцы уже на местах: запомнить связку, защитника поставить рядом со стрелком
static func setup(b) -> void:
	b.play_ = {}
	if plain or b.wing.size():  # в тройном бою не до приёмов
		return
	var foes: Array = b.men.filter(func(e): return not e.ally)
	var P := find(foes.map(func(e): return e.id))
	if P.is_empty() or P.has("wet") and b.pools.is_empty():
		return
	b.play_ = {id = P.id, n = 0}
	if P.id == "back":  # молот начинает круг, убийца сразу за ним: иначе жертва очнётся раньше, чем он до неё дойдёт
		var top := 0.0
		for e in foes:
			if b.has(e, "prey"):
				top = maxf(top, b.ini(e))
		for e in foes:
			if b.has(e, "stun") and b.ini(e) <= top:
				e.bon = e.bon.duplicate()
				e.bon.ini = e.bon.get("ini", 0) + int(top - b.ini(e)) + 1
	if P.id == "cover":
		var shots: Array = foes.filter(func(e): return e.u.range > 1)
		shots.sort_custom(func(x, y): return b.attack(x) > b.attack(y))
		for g in foes.filter(func(e): return b.arr(e, "body").size() > 0):
			if shots.is_empty():
				break
			var a = shots.pop_front()
			for d in [2, -2]:
				var c: Vector2i = a.c + Vector2i(d, 0)
				var o = b.who(c)
				if b.vacant(c) and not b.pools.has(c) or o and not o.ally and o != g and not o in shots:
					if o:
						o.c = g.c
						o.at = b.xy(o.c)
					g.c = c
					g.at = b.xy(c)
					g.ward = a
					break

static func held(b, q) -> bool:
	return b.stun(q) or b.snared(q) or b.sunk(q) or b.sum(q, "move") <= -2
static func can(b, e, id := "") -> bool:
	return not e.ally and b.play_.size() > 0 and b.play_.n < TRIES and (id == "" or b.play_.id == id)

static func binds(A: Dictionary) -> bool:  # кандалы и всё, что держит на месте
	return A.size() > 0 and A.R.get("st", []).any(func(s): return s[2].get("move", 0) <= -2 or s[2].has("stun"))
## есть ли свой, подходящий под ok, который в свой ход дотянется до q
static func mate(b, e, q, ok: Callable) -> bool:
	return b.men.any(func(a): return a != e and not b.foe(a, e) and not a.ill and not b.stun(a) and ok.call(a) and b.dist(a.c, q.c) <= a.u.move + a.u.range)

## m походит раньше, чем q очнётся: оглушение держится до его хода
static func sooner(b, m, q) -> bool:
	var l: Array = b.order()
	if q in l:
		return m in l and l.find(m) < l.find(q)
	return m in l or m.u.ini > q.u.ini
## насколько худо станет q на клетке c по милости e
static func trouble(b, e, q, c: Vector2i) -> float:
	if b.pools.has(c) and not b.afloat(q):
		return 0.35 if b.pit() == "bog" else 0.75
	var z: Dictionary = b.trap_at(c)
	if z and b.ours(z, e) and not b.ghost(q):
		return 0.45 + minf(0.5, float(z.dmg) / q.hp)
	if not b.undead(q) and gas_at(b, c, e) > gas_at(b, q.c, e):  # снаружи внутрь или с края в середину
		return 0.9 if can(b, e, "gas") else 0.4
	if b.fires.any(func(f): return f.c == c and f.get("ally", e.ally) == e.ally) and not q.st.any(func(s): return s.v.has("burn")):
		return 0.35
	return 0.0
## насколько глубоко в облаке стороны e клетка c: 0 снаружи, больше — ближе к середине
static func gas_at(b, c: Vector2i, e) -> int:
	var on := func(z: Vector2i) -> bool: return b.gases.any(func(g): return g.c == z and g.ally == e.ally)
	return 1 + b.WAYS.filter(func(w): return on.call(c + w)).size() if on.call(c) else 0
static func shove_to(b, q, from: Vector2i) -> Vector2i:
	var d: Vector2 = (b.flat(q.c) - b.flat(from)).normalized()
	var to := Vector2i(-1, -1)
	var l: Array = b.WAYS.map(func(w): return q.c + w)
	l.sort_custom(func(x, y): return (b.flat(x) - b.flat(q.c)).normalized().dot(d) > (b.flat(y) - b.flat(q.c)).normalized().dot(d))
	for c in l.slice(0, 3):
		if b.vacant(c) or b.open_pit(c) and not b.afloat(q):
			return c
	return to

## откуда бросать аркан или толкать, чтобы цель угодила в воду, капкан или облако: {c — откуда, v — чего это стоит}
static func drag(b, e, A: Dictionary, q, w: Dictionary, c0: Vector2i) -> Dictionary:
	var r := {c = c0, v = 0.0}
	if not (e.wise and (e.ally or b.play_.get("n", 0) < TRIES) or can(b, e) and b.play_.id in DRAGS) or not b.foe(e, q) or q.ill or held(b, q) or b.has(q, "solid") or q.u.move == 0:
		return r
	var pull: bool = A.size() > 0 and A.R.has("pull")
	var far: int = int(A.r) if A.size() else b.reach_r(e)
	var bs := 0.0
	for c in w:
		if w[c].busy and c != e.c:
			continue
		var d: int = b.dist(c, q.c)
		var to := Vector2i(-1, -1)
		if pull:
			if d < 2 or d > far:
				continue
			to = b.pull_to(e, q, c)
		elif A.has("dash"):
			if d < b.near_(A) or d > int(A.dash) + 1 or b.lane(c, q.c) == null:
				continue
			to = shove_to(b, q, q.c + (c - q.c) / d)
		else:
			if d < 1 or d > far or far > 1 and b.screened(c, q.c):
				continue
			to = shove_to(b, q, c)
		if to.x < 0:
			continue
		var v := trouble(b, e, q, to)
		if v > 0 and v - w[c].n * 0.02 - b.peril.get(c, 0.0) > bs:
			bs = v - w[c].n * 0.02 - b.peril.get(c, 0.0)
			r = {c = c, v = v}
	return r

## поправка к ценности удара или способности A по q с клетки c: опасность клетки и своя роль в связке
static func lure(b, e, A: Dictionary, q, c: Vector2i, s: float) -> float:
	var v: float = -b.peril.get(c, 0.0)
	if v < 0 and A.is_empty() and b.calc(e, q, {x = 1.0, strike = 1})[0] >= q.hp:  # верное добивание не упускает
		v *= 0.0 if q.windup else 0.4
	if A.size() and A.R.has("windup") and e.wise and not held(b, q):
		v -= s * 0.5  # замах увидят и отойдут
	if not e.ally and b.play_.size():
		match b.play_.id:
			"back":
				if b.has(e, "prey") and b.stun(q):
					v += 1.2
				elif b.has(e, "stun") and mate(b, e, q, func(a): return b.has(a, "prey") and sooner(b, a, q)):  # глушит того, до кого дотянется убийца
					v += 0.35
				elif b.has(e, "prey") and mate(b, e, q, func(a): return b.has(a, "stun")):
					v += 0.15
			"cage":
				if A.size() and (A.has("burn") or A.has("gas")) and held(b, q):
					v += 0.6
				elif binds(A) and not held(b, q) and mate(b, e, q, func(a): return a.u.ab.any(func(z): return z.has("burn"))):
					v += 0.3
			"bell":
				if b.play_.get("focus") == q and b.play_.get("until", 0) >= b.round_:
					v += 0.3
			"cover":
				if e.ward and not e.ward.dead and not b.beside_c(c, e.ward.c):
					v -= 0.35
	return v

## защитник из связки держится возле стрелка
static func post(b, e, w: Dictionary) -> Dictionary:
	if e.ally or b.play_.get("id", "") != "cover" or e.ward == null or e.ward.dead or e.ward.u.range < 2:
		return {}
	if b.beside(e, e.ward):
		return {t = "skip"}
	for d in [2, -2]:
		var c: Vector2i = e.ward.c + Vector2i(d, 0)
		if e.mv > 0 and w.has(c) and not w[c].busy and b.peril.get(c, 0.0) < 0.2:
			return {t = "move", c = c}
	return {}

## капкан без напарника: на дороге у того, кто ближе всех, между ним и самым слабым из своих
static func ambush(b, e, l: Array) -> Vector2i:
	var foes: Array = b.men.filter(func(q): return b.foe(q, e) and not q.ill and not b.ghost(q) and not held(b, q))
	var pals: Array = b.men.filter(func(a): return not b.foe(a, e) and not a.ill)
	if foes.is_empty() or pals.is_empty():
		return l[0]
	var best: Vector2i = l[0]
	var bs := 1e9
	for c in l:
		var s := 1e9
		for q in foes:
			for a in pals:
				var d: int = b.dist(q.c, c)
				var off: int = d + b.dist(c, a.c) - b.dist(q.c, a.c)  # 0: клетка лежит прямо на пути
				s = minf(s, off * 0.8 + absf(d - 1.5) * 0.5 + float(a.hp) / a.mx * 0.6 + b.dist(q.c, a.c) * 0.15)
		if s < bs:
			bs = s
			best = c
	return best
## чего стоит помощь своему: броню тому, кого вот-вот ударят, силу тому, кто бьёт больнее всех
static func aid(b, e, A: Dictionary, q) -> float:
	var R: Dictionary = A.R
	var near: int = b.min_foe(q.c, q)
	if near > 4 or q.st.any(func(z): return R.has("st") and z.i == R.st[0][0]):
		return 0.02
	var s := 0.28 if near <= 3 else 0.12
	if not e.wise or not R.has("st"):
		return s
	var v: Dictionary = R.st[0][2]
	if v.has("def") or v.has("inn") or v.has("dodge"):
		s += 0.12 * (1.0 - float(q.hp) / q.mx) + 0.06 * mini(3, b.men.filter(func(z): return b.foe(z, q) and b.dist(z.c, q.c) <= 2).size())
	elif v.has("next") or v.has("out"):
		var top := 1.0
		for a in b.men:
			if not b.foe(a, e):
				top = maxf(top, b.attack(a))
		s += 0.3 * b.attack(q) / top - 0.15
		if q.fought:  # уже ударил: сила на один удар ему пригодится не скоро
			s -= 0.08
	return s
## куда поставить капкан: в двух шагах от врага, чтобы было откуда затащить
static func trap_cell(b, e, l: Array) -> Vector2i:
	if not can(b, e, "snare"):
		return ambush(b, e, l)
	var p: Array = b.men.filter(func(a): return not b.foe(a, e) and a.u.ab.any(func(A): return A.R.has("pull")))
	if p.is_empty():
		return l[0]
	var best: Vector2i = l[0]
	var bs := 1e9
	for c in l:
		var s: float = absi(b.min_foe(c, e) - 2) + b.dist(c, p[0].c) * 0.1
		if s < bs:
			bs = s
			best = c
	return best

# ---------------------------------------------------------------- связка сработала: только считаем, слов над бойцами нет
static func cheer(b, e, word: String) -> void:
	b.stats[word] = b.stats.get(word, 0) + 1
	b.play_.n += 1

static func moved(b, by, q, was: Vector2i) -> void:
	if by == null or not b.foe(by, q) or not can(b, by) or not b.play_.id in DRAGS:
		return
	if b.pools.has(q.c) and not b.afloat(q):
		cheer(b, by, b.pit())
	elif not b.ghost(q) and b.trap_at(q.c) and b.ours(b.trap_at(q.c), by):
		cheer(b, by, "trap")
	elif not b.undead(q) and gas_at(b, q.c, by) > gas_at(b, was, by):
		cheer(b, by, "gas")
	elif b.fires.any(func(f): return f.c == q.c and f.get("ally", false) == by.ally) and not b.fires.any(func(f): return f.c == was):
		cheer(b, by, "fire")
## приём «оглуши и добей»: раз за бой оглушение срабатывает наверняка, если убийца дотянется до той же цели
static func sure(b, a, q) -> bool:
	if q.dead or b.play_.has("sure") or not can(b, a, "back") or not b.foe(a, q) or not mate(b, a, q, func(m): return b.has(m, "prey") and sooner(b, m, q)):
		return false
	b.play_.sure = 1
	return true
static func struck(b, a, t) -> void:
	if b.foe(a, t) and can(b, a, "back") and b.has(a, "prey") and b.stun(t):
		cheer(b, a, "back")
static func shielded(b, g, t) -> void:
	if can(b, g, "cover") and t.u.range > 1:
		cheer(b, g, "cover")
static func poured(b, e, l: Array) -> void:
	if can(b, e, "cage") and l.any(func(q): return b.foe(q, e) and held(b, q)):
		cheer(b, e, "cage")
## колокол: все наваливаются на того, кого проще добить
static func rang(b, e, A: Dictionary) -> void:
	if not A.has("ally") or A.aim != "around" or not can(b, e, "bell"):
		return
	var mates: Array = b.men.filter(func(a): return not b.foe(a, e) and a != e)
	var l: Array = b.men.filter(func(q): return b.foe(q, e) and not b.hidden(q, e) and not q.ill and mates.any(func(a): return b.dist(a.c, q.c) <= a.u.move + a.u.range))
	if l.is_empty() or mates.size() < 2:
		return
	l.sort_custom(func(x, y): return x.hp + b.armor(x) * 5 < y.hp + b.armor(y) * 5)
	b.play_.focus = l[0]
	b.play_.until = b.round_ + 1
	cheer(b, e, "bell")

## пузырь с репликой: клочок пергамента с чёрной кромкой, p — точка на земле под бойцом
static func bubble(ci: CanvasItem, p: Vector2, s: String, u: float, tall: float, wide: float) -> void:
	var w := roundf(D.width(s)) + 12
	var up := roundf(4 * minf(1, u * 8))
	var a := clampf((1 - u) * 6, 0, 1)
	var x := roundf(clampf(p.x - w / 2, 2, wide - w - 2))
	var y := roundf(p.y - tall - 34 - up)
	for q in [[x - 2, y, w + 4, 16, INK], [x, y - 2, w, 20, INK], [x, y, w, 16, Color("e8d5a4")], [x, y, w, 2, Color("fff2cc")], [x, y + 14, w, 2, Color("b8925c")]]:
		ci.draw_rect(Rect2(q[0], q[1], q[2], q[3]), Color(q[4], a))
	for i in 4:  # хвостик к говорящему
		ci.draw_rect(Rect2(roundf(p.x) - 6 + i, y + 16 + i * 2, 12 - i * 2, 2), Color(INK, a))
		if i < 3:
			ci.draw_rect(Rect2(roundf(p.x) - 4 + i, y + 15 + i * 2, 8 - i * 2, 2), Color(Color("e8d5a4") if i else Color("b8925c"), a))
	D.text(ci, x + 6, y + 3, s, Color(Color("3a1c14"), a), 1, 0, false)
