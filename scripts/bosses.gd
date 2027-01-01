extends RefCounted
## Хозяева мест в бою: Страж врат, Скованный Вожак, драконы и ядовитая гидра. Просьба автора 02.01.2027: один-два помощника,
## зато у самого босса свои удары, вторая форма и большая полоса здоровья сверху (рисует её arena.gd, _boss_bar).
## Ход босса: сначала падает удар по клеткам, которые он отметил знаком ⚠ круг назад, потом он ходит и бьёт как обычный боец,
## в конце отмечает новые клетки. Из отмеченных клеток можно уйти за целый круг. Все числа — в таблице KIT

const INK := Color("120e1c")
## hp, atk — во сколько раз крепче своей строки в схеме; f — имена форм; c — цвет полосы в каждой форме
const KIT := {
	strazh_vrat = {f = ["Каменная шкура", "Расколотый камень"], c = [Color("8fb4c4"), Color("38c8e0")], marks = [["line"], ["rocks", "line"]], more = {move = 1, atk = 0.15}},
	skovanny_vozhak = {f = ["На цепи", "Цепи порваны"], c = [Color("e0a83a"), Color("d8412f")], marks = [["fan"], ["lash", "fan"]], more = {move = 1, atk = 0.15}},
	ognennyy_drakon = {f = ["Хозяин огня", "Раскалённая чешуя"], c = [Color("e07a2a"), Color("ff4a24")], marks = [["rain", "dive"], ["rain", "dive"]], more = {move = 0, atk = 0.1}},
	ledyanoy_drakon = {f = ["Хозяин льда", "Ледяная броня"], c = [Color("5aa8e0"), Color("bfeaff")], marks = [["spikes"], ["spikes", "cold"]], more = {move = 0, atk = 0.1}},
	yadovitaya_gidra = {f = ["Три головы", "Новые головы"], c = [Color("7ab83a"), Color("b8e83a")], marks = [["spit", "tail"], ["spit", "tail"]], more = {move = 0, atk = 0.1}}}
const HALF := 0.5
const CHAIN := 3  # на сколько клеток от трона пускает цепь
## способности хозяев логова: у драконов и гидры они только в логове, поэтому в таблице бойцов их нет
const LAIR := {
	ognennyy_drakon = [["Огненный дождь", "firerain", "Отмечает клетки под врагами знаком ⚠. Через ход туда падает огонь: 80% урона, клетка горит 2 хода."],
		["Пике", "wing", "Отмечает прямую до 5 клеток, взлетает и через ход проносится по ней: 110% урона каждому, кто остался."],
		["Вторая форма", "fire", "На половине здоровья чешуя раскаляется: кто бьёт дракона вплотную, загорается. Огонь падает на большее число клеток."]],
	ledyanoy_drakon = [["Ледяные шипы", "h_icicles", "Отмечает круг под врагами знаком ⚠. Через ход из земли встают шипы: 85% урона и −2 клетки хода."],
		["Вторая форма", "shield", "На половине здоровья дракон одевается в лёд: броня принимает удары вместо него. Каждые 3 хода нарастает снова."],
		["Стужа", "blizzard", "Вторая форма. Отмечает всё в радиусе 2 от себя. Кто не отошёл, получает 60% урона и пропускает ход."]],
	yadovitaya_gidra = [["Ядовитый плевок", "gas", "Отмечает клетки под врагами знаком ⚠. Через ход туда летит яд: 70% урона, облако стоит 2 хода."],
		["Удар хвостом", "slow", "Отмечает клетки вокруг себя. Кто не отошёл, получает 100% урона и отлетает."],
		["Вторая форма", "heads", "На половине здоровья отрастают новые головы: кусает всех соседей сразу и лечится на 4% за ход. Если гидра горит, раны не зарастают."]]}

static func on(e) -> bool:
	return e.h.has("boss")
## босс во второй форме
static func second(e) -> bool:
	return on(e) and e.h.boss.form == 2
## делает бойца боссом: зовёт Lair.crown в начале боя
static func make(b, e) -> void:
	if not KIT.has(e.id):
		return
	e.h.boss = {form = 1, turn = 0, marks = [], was = e.hp, t = -9999.0, o = e.c, pull = 1}
	e.u = e.u.duplicate()
	e.rules.append({m = "pass", solid = 1})  # не сдвинуть, не свалить и не оглушить
	if LAIR.has(e.id):
		e.u.ab = e.u.ab + LAIR[e.id].map(func(z): return {n = z[0], icon = z[1], t = z[2], src = e.id, c = null, aim = "self", r = 0, R = {m = "pass"}, st = "new", own = 0})
## состояния, которые на босса не действуют: чужая воля и пропуск хода. Остаются яд, огонь, холод и слабость
static func deaf(e, v: Dictionary) -> bool:
	return on(e) and ["stun", "skip", "down", "own", "puppet", "taunt", "fear"].any(func(k): return v.has(k))
## здоровье текущей формы: [сколько осталось, сколько всего]
static func bar(e) -> Array:
	var half := roundi(e.mx * HALF)
	return [maxi(0, e.hp - half), e.mx - half] if e.h.boss.form == 1 else [maxi(0, e.hp), half]
## обычный удар по каменной шкуре слабее на 40%
static func hide(t, strike: bool) -> float:
	return 0.6 if strike and t.id == "strazh_vrat" and on(t) and t.h.boss.form == 1 else 1.0
## первая форма не даёт пробить себя насквозь: удар останавливается на половине, и форма меняется
static func cap(b, t, d: int) -> int:
	if on(t) and t.h.boss.form == 1:
		var left: int = t.hp - roundi(t.mx * HALF)
		if d >= left:
			_rise(b, t)
			return maxi(0, left)
	return d
static func _rise(b, e) -> void:
	var o: Dictionary = e.h.boss
	var K: Dictionary = KIT[e.id]
	o.form = 2
	o.t = b.clk
	o.marks = []
	e.atk_up += K.more.atk
	e.rules.append({m = "pass", boss2 = 1})
	e.u.move += K.more.move
	match e.id:
		"strazh_vrat":
			e.u.def = maxi(0, e.u.def - 6)
		"ledyanoy_drakon":
			ice(b, e)
		"yadovitaya_gidra":
			e.u.ab = e.u.ab.duplicate(true)
			for A in e.u.ab:
				if A.has("most"):
					A.most = 6
	if b.fast:
		return
	if e.u.sp.an.has("wake"):
		b.play(e, "wake")
	b.shake_t = b.clk
	b.say("%s: вторая форма, «%s»" % [e.name, K.f[1]])
	b.noise({strazh_vrat = "stone_hit@.6+debris+giant@.7", skovanny_vozhak = "chain*.9+armor_break@.7+giant@.7", yadovitaya_gidra = "roar_hydra"}.get(e.id, "roar_hydra@.8+whirlwind*.5"))
	b.quake(e.c, 14)
	b.fx.append({kind = "boss", n = "rise", id = e.id, c = e.c, z = 30.0, t = b.clk, ms = 1100.0, f = e.f})
static func ice(b, e) -> void:
	e.h.soak = roundi(e.mx * 0.08)
	b.add_st(e, [["shield", 0, {soak = 1}]], null)
	b.float_(e, "ледяная броня", Color("bfeaff"))

# ================================================================ ход босса
## начало хода: падает отмеченное, потом то, что делается сразу
static func before(b, e) -> void:
	var o: Dictionary = e.h.boss
	o.turn += 1
	var l: Array = o.marks
	for m in l:
		if not e.dead and not b.ended:
			await strike(b, e, m)
	o.marks = []
	if e.dead or b.ended:
		return
	if e.id == "skovanny_vozhak" and o.form == 1:
		await yank(b, e)
	if o.form == 2:
		if e.id == "ledyanoy_drakon" and o.turn % 3 == 0 and e.h.get("soak", 0) <= 0:
			ice(b, e)
		if e.id == "yadovitaya_gidra" and not e.st.any(func(s): return s.v.has("burn")):
			b.heal(e, e.mx * 0.04)
## конец хода: отмечает клетки для следующего удара
static func after(b, e) -> void:
	var o: Dictionary = e.h.boss
	var l: Array = KIT[e.id].marks[o.form - 1]
	var k: String = l[o.turn % l.size()]
	var m := aim(b, e, k)
	if m.is_empty():
		for z in l:
			if m.is_empty():
				m = aim(b, e, z)
	if m.is_empty():
		return
	m.merge({k = k if not m.has("k") else m.k, t = b.clk})
	o.marks.append(m)
	if not b.fast:
		b.noise("sense*.7@.7")
		if m.k in ["rocks", "rain", "cold"] and e.u.sp.an.has("call"):
			b.play(e, "call")
		elif m.k == "rain":
			b.play(e, "c_up" if e.u.sp.an.has("c_up") else "skill")
		await b.wait(620)

static func prey(b, e) -> Array:
	return b.men.filter(func(q): return b.foe(q, e) and not q.dead and not q.ill and not b.hidden(q, e))
static func clean(b, l: Array) -> Array:
	return l.filter(func(c): return b.inside(c) and not b.stones.has(c))
## куда придётся удар вида k: {k, cells, c}. Пусто — бить некого
static func aim(b, e, k: String) -> Dictionary:
	var foes := prey(b, e)
	if foes.is_empty():
		return {}
	var two: bool = e.h.boss.form == 2
	var count := func(l: Array) -> int: return foes.filter(func(q): return q.c in l).size()
	var best := {}
	match k:
		"line", "dive":  # прямая в ту из шести сторон, где больше врагов
			for w in b.WAYS:
				var l: Array = []
				var c: Vector2i = e.c + w
				while l.size() < 5 and b.inside(c) and not b.stones.has(c):
					l.append(c)
					c += w
				var n: int = count.call(l)
				if n > best.get("n", 0) or n and n == best.get("n", 0) and l.size() > best.cells.size():
					best = {k = k, cells = l, c = l[-1], w = w, n = n}
			if best and k == "line":  # ключ широкий: у конца прямой задевает и соседние клетки
				for w in b.WAYS:
					var c: Vector2i = e.c + best.w + w
					if b.dist(c, e.c) == 1 and not c in best.cells and b.inside(c) and not b.stones.has(c):
						best.cells.append(c)
			if best and k == "dive":
				var free: Array = best.cells.filter(func(c): return b.vacant(c))
				if free.is_empty():
					return {}
				best.c = free[-1]
		"fan":  # пол-круга перед собой на две клетки
			for w in b.WAYS:
				var d: Vector2 = (b.xy(e.c + w) - b.xy(e.c)).normalized()
				var l: Array = clean(b, b.ring(e.c, 2)).filter(func(c): return c != e.c and (b.xy(c) - b.xy(e.c)).normalized().dot(d) > 0.45)
				var n: int = count.call(l)
				if n > best.get("n", 0):
					best = {k = k, cells = l, c = e.c + w, w = w, n = n}
		"lash":  # кольцо вокруг: вплотную безопасно
			var l: Array = clean(b, b.ring(e.c, 3)).filter(func(c): return b.dist(c, e.c) > 1)
			if count.call(l):
				best = {k = k, cells = l, c = e.c}
		"cold", "tail":
			var l: Array = clean(b, b.ring(e.c, 2 if k == "cold" else 1)).filter(func(c): return c != e.c)
			if count.call(l):
				best = {k = k, cells = l, c = e.c}
		"rocks", "rain", "spit":  # под ногами у разных врагов
			foes.shuffle()
			var n := (5 if two else 4) if k == "rain" else 4 if k == "rocks" else 4 if two else 3
			var l: Array = foes.slice(0, n).map(func(q): return q.c)
			if k != "spit":  # и рядом с ними: уйти в соседнюю клетку тоже не всегда выход
				for c in l.duplicate().slice(0, 2):
					var near: Array = clean(b, b.ring(c, 1)).filter(func(z): return not z in l and z != e.c)
					if near.size():
						l.append(near.pick_random())
			best = {k = k, cells = l, c = l[0]}
		"spikes":  # круг там, где врагов гуще всего
			var l: Array = []
			for z in (2 if two else 1):
				var o := {n = 0}
				for q in foes:
					if not q.c in l:
						var r: Array = clean(b, b.ring(q.c, 1)).filter(func(c): return c != e.c)
						var n: int = r.filter(func(c): return not c in l and b.who(c) and b.foe(b.who(c), e)).size()
						if n > o.n:
							o = {n = n, r = r, c = q.c}
				if o.n:
					l.append_array(o.r.filter(func(c): return not c in l))
					best = {k = k, cells = l, c = o.c}
	return best

## удар по отмеченным клеткам
static func strike(b, e, m: Dictionary) -> void:
	var l: Array = m.cells
	var hit := func() -> Array: return b.men.filter(func(q): return b.foe(q, e) and not q.dead and q.c in l)
	var ms := 1000.0 / 12.0
	b.look = {e = e, l = [e.c, m.c]}
	match m.k:
		"line", "fan":
			await b.face(e, signi(m.c.x - e.c.x))
			if not b.fast:
				b.play(e, "slam")
				b.noise("melee_swing@.45+giant*.5@.7")
			await b.wait(5.2 * ms)
			b.noise("quake+explosion_big*.7@.8+stone_hit@.6")
			var s: Array = l.duplicate()
			s.sort_custom(func(x, y): return b.dist(x, e.c) < b.dist(y, e.c))
			for c in s:
				var at: float = (b.dist(c, e.c) - 1) * 70.0
				_fx(b, "crack", c, at, {id = e.id})
				if not b.fast:
					b.quakes.append({c = c, t = b.clk + at, h = 20.0})
			b.shake_t = b.clk
			await b.wait(150)
			for q in hit.call():
				if _hurt(b, e, q, 1.2 if m.k == "line" else 1.0):
					if m.k == "line":
						b.add_st(q, [["stun", 1, {stun = 1}]], e)
					else:
						b.shove(q, e.c, e, 0.3)
			await b.wait(430)
		"lash":
			if not b.fast:
				b.play(e, "lash")
				b.noise("chain+whirlwind*.5@1.2")
				b.fx.append({kind = "boss", n = "chains", c = e.c, z = 60.0, t = b.clk + 2 * ms, ms = 6.5 * ms, f = e.f})
			await b.wait(4.5 * ms)
			b.noise("chain@.85+armor_hit*.7")
			for c in l:
				_fx(b, "spark", c, 0.0)
			for q in hit.call():
				_hurt(b, e, q, 0.8)
			await b.wait(420)
		"rocks":
			if not b.fast:
				b.noise("rolling+debris")
				for i in l.size():
					b.fx.append({kind = "boss", n = "rock", c = l[i], z = 40.0, t = b.clk + i * 60.0, drop = 420.0, ms = 1500.0})
			await b.wait(440)
			b.noise("stone_hit@.7+quake*.8")
			b.shake_t = b.clk
			for q in hit.call():
				if _hurt(b, e, q, 1.0):
					b.add_st(q, [["slow", 1, {move = -1}]], e)
			await b.wait(360)
		"rain":
			if not b.fast:
				for i in l.size():
					b.fx.append({kind = "boss", n = "fire", c = l[i], z = 40.0, t = b.clk + i * 60.0, drop = 400.0, ms = 900.0})
				b.noise("fire_hit@.8+roar_hydra*.3@1.4")
			await b.wait(420)
			b.noise("explosion_big*.7+fire_hit")
			b.shake_t = b.clk
			for q in hit.call():
				_hurt(b, e, q, 0.8)
			for c in l:
				if not Hero.watery(b, c) and not b.pools.has(c):
					b.fires.append({c = c, n = 2, t = b.clk, ally = e.ally})
			await b.wait(380)
		"dive":
			await b.face(e, signi(m.c.x - e.c.x))
			var c: Vector2i = m.c if b.vacant(m.c) else e.c
			for z in l:
				if b.vacant(z) and not b.vacant(m.c):
					c = z
			var d := 620.0
			if not b.fast:
				e.h.soar = [b.clk, d]
				b.noise("whirlwind*.8@1.1+roar_hydra*.6@1.2")
			if c != e.c:
				b.slide(e, c, d)
			await b.wait(d * 0.6)
			for z in l:
				_fx(b, "gust", z, b.dist(z, m.c) * 10.0)
			for q in hit.call():
				if _hurt(b, e, q, 1.1):
					b.add_st(q, [["slow", 1, {move = -1}]], e)
			await b.wait(d * 0.4 + 200)
			e.h.boss.o = e.c
		"spikes":
			if not b.fast:
				b.play(e, "attack_down")
				b.noise("ice_hit*.8+stone_hit*.6")
			await b.wait(4 * ms)
			for c in l:
				_fx(b, "ice", c, b.dist(c, m.c) * 60.0, {drop = 120.0})
			b.shake_t = b.clk
			await b.wait(130)
			for q in hit.call():
				if _hurt(b, e, q, 0.85):
					b.add_st(q, [["frost", 1, {move = -2}]], e)
			await b.wait(400)
		"cold":
			if not b.fast:
				b.play(e, "skill")
				b.noise("whirlwind+ice_hit*.6")
				b.fx.append({kind = "boss", n = "storm", c = e.c, z = 60.0, t = b.clk, ms = 1100.0})
			await b.wait(480)
			for q in hit.call():
				if _hurt(b, e, q, 0.6):
					b.add_st(q, [["stun", 1, {stun = 1}]], e)
			await b.wait(450)
		"spit":
			if not b.fast:
				b.play(e, "attack_side")
				for c in l:
					b.fx.append({kind = "boss", n = "venom", c = c, o = b.pos_of(e) + Vector2(20 * e.f, -60), z = 60.0, t = b.clk + 260, drop = 360.0, ms = 800.0})
				b.noise("snake_lunge+venom_splash*.5")
			await b.wait(620)
			b.noise("venom_splash@.8")
			for q in hit.call():
				_hurt(b, e, q, 0.7)
			for c in l:
				if not b.pools.has(c):
					b.gases.append({c = c, n = 2, ally = e.ally, by = e, st = [["poison", 2, {pct = 0.05}]]})
			b.Mind.poured(b, e, hit.call())
			await b.wait(350)
		"tail":
			if not b.fast:
				b.play(e, "attack_side")
				b.noise("melee_swing@.5+roar_hydra*.4")
				b.fx.append({kind = "boss", n = "tail", c = e.c, z = 50.0, t = b.clk + 150, ms = 520.0, f = e.f})
			await b.wait(430)
			b.noise("blunt_hit@.7+splash*.6")
			for q in hit.call():
				if _hurt(b, e, q, 1.0):
					b.shove(q, e.c, e, 0.25)
			await b.wait(400)
	if not e.dead and not b.fast and e.an in ["slam", "lash", "attack_side", "attack_down", "skill"]:
		await b.wait(maxf(0.0, e.t0 + b.ms_of(e, e.an) - b.clk))
		b.play(e, "idle")
static func _hurt(b, e, q, x: float) -> bool:
	return b.hit_on(e, q, {x = x, area = 1}) >= 0 and not q.dead
static func _fx(b, n: String, c: Vector2i, late := 0.0, more := {}) -> void:
	if not b.fast:
		b.fx.append({kind = "boss", n = n, c = c, z = -4.0 if n == "crack" else 8.0, t = b.clk + late, ms = 900.0}.merged(more, true))

## рывок цепи: самого дальнего врага притягивает вплотную. Раз в два хода
static func yank(b, e) -> void:
	var o: Dictionary = e.h.boss
	o.pull -= 1
	if o.pull > 0:
		return
	var l := prey(b, e).filter(func(q): return b.dist(q.c, e.c) in [3, 4, 5, 6] and not b.has(q, "solid"))
	l.sort_custom(func(x, y): return b.dist(x.c, e.c) > b.dist(y.c, e.c))
	var free: Array = b.ring(e.c, 1).filter(func(c): return b.vacant(c))
	if l.is_empty() or free.is_empty():
		return
	o.pull = 3
	var q = l[0]
	free.sort_custom(func(x, y): return b.dist(x, q.c) < b.dist(y, q.c))
	b.look = {e = e, l = [e.c, q.c]}
	await b.face(e, signi(q.c.x - e.c.x))
	if not b.fast:
		b.play(e, "yank")
		b.noise("chain@.9")
		b.fx.append({kind = "boss", n = "hook", c = e.c, z = 60.0, e = e, q = q, t = b.clk + 170, ms = 920.0})
	await b.wait(430)
	_hurt(b, e, q, 0.5)
	if not q.dead:
		b.slide(q, free[0], 300.0, e)
		b.float_(q, "цепь", Color("f0c85a"))
	b.noise("armor_hit*.8+chain*.6@1.2")
	await b.wait(560)
	if not b.fast and not e.dead:
		b.play(e, "idle")
## пока цепь цела, от трона далеко не уйти
static func tied(b, e, c: Vector2i) -> bool:
	return e.id == "skovanny_vozhak" and on(e) and e.h.boss.form == 1 and b.dist(c, e.h.boss.o) > CHAIN
## кто ударил раскалённого дракона вплотную, загорается
static func struck(b, a, t) -> void:
	if second(t) and t.id == "ognennyy_drakon" and not a.dead and b.dist(a.c, t.c) == 1:
		b.add_st(a, [["fire", 2, {burn = 1}]], t)
## чем грозят отмеченные клетки тому, кто думает сам
static func peril(b, q, e, hit: Dictionary) -> void:
	if on(q) and b.foe(q, e):
		for m in q.h.boss.marks:
			for c in m.cells:
				hit[c] = hit.get(c, 0.0) + b.attack(q)

# ================================================================ картинка
## под бойцами: отмеченные клетки и цепи от трона
static func under(b) -> void:
	for e in b.men:
		if not on(e):
			continue
		var o: Dictionary = e.h.boss
		for m in o.marks:
			var u := clampf((b.clk - m.t) / 300.0, 0, 1)
			var p := 0.5 + 0.5 * sin(b.clk / 210.0)
			b.zone(m.cells, Color(1.0, 0.16, 0.10, (0.24 + 0.14 * p) * u), Color(1, 0.45, 0.3, 0.55 * u), Color(1, 0.55, 0.3, u), 0.3)
		if e.id == "skovanny_vozhak" and not e.dead:
			chains(b, e)
## знак ⚠ над отмеченной клеткой: рисуется поверх бойцов, мелкий, чтобы не закрывать лица
static func over(b) -> void:
	for e in b.men:
		if on(e):
			for m in e.h.boss.marks:
				var k := clampf((b.clk - m.t) / 260.0, 0, 1)
				for c in m.cells:
					sign_(b, b.flat(c) + Vector2(0, 19), k)
static func sign_(b, p: Vector2, k: float) -> void:
	p = p.round()
	var s := 0.6 + 0.4 * k
	var P := PackedVector2Array([p + Vector2(0, -10) * s, p + Vector2(10, 7) * s, p + Vector2(-10, 7) * s])
	b.draw_colored_polygon(P, INK)
	b.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -7) * s, p + Vector2(7, 5) * s, p + Vector2(-7, 5) * s]), Color("ffc83a"))
	b.draw_rect(Rect2(p + Vector2(-1, -3), Vector2(2, 4)), INK)
	b.draw_rect(Rect2(p + Vector2(-1, 2), Vector2(2, 2)), INK)
## звенья цепи от p до q, провисает на sag
static func links(b, p: Vector2, q: Vector2, sag: float, gold := true) -> void:
	var n := maxi(2, int(p.distance_to(q) / 9.0))
	var was := p
	for i in n + 1:
		var k := float(i) / n
		var v := (p.lerp(q, k) + Vector2(0, sin(k * PI) * sag)).round()
		if i:
			var m := ((v + was) / 2.0).round()
			var a := (v - was).angle()
			b.draw_set_transform(m, a)
			if i % 2:
				b.draw_rect(Rect2(-7, -4, 14, 8), INK)
				b.draw_rect(Rect2(-5, -2, 10, 4), Color("e0a83a") if gold else Color("868c90"))
				b.draw_rect(Rect2(-5, -2, 10, 1), Color("fff0b0") if gold else Color("c2c6bc"))
				b.draw_rect(Rect2(-2, 0, 4, 1), INK)
			else:
				b.draw_rect(Rect2(-6, -2, 12, 4), INK)
				b.draw_rect(Rect2(-5, -1, 10, 2), Color("b07a24") if gold else Color("565c66"))
			b.draw_set_transform(Vector2.ZERO)
		was = v
## кольца, вбитые у подножия трона
static func rings(b) -> Array:
	var x: float = b.xy(Vector2i(b.COLS - 1, 0)).x + (31.0 if b.COLS % 2 == 0 else 0.0)
	return [Vector2(x - 46, -16), Vector2(x + 46, -16)]
static func chains(b, e) -> void:
	var o: Dictionary = e.h.boss
	var R := rings(b)
	var p: Vector2 = b.pos_of(e)
	for i in 2:
		var s := -1.0 if i == 0 else 1.0
		b.draw_circle(R[i], 6, INK)
		b.draw_circle(R[i], 4, Color("868c90"))
		b.draw_circle(R[i], 2, INK)
		var leg := p + Vector2(s * 20, -4)
		if o.form == 1:
			links(b, R[i], leg, clampf(64.0 - R[i].distance_to(leg) * 0.25, 4, 50))
		else:  # порванные лежат на земле
			links(b, R[i], R[i] + Vector2(s * 22, 34), 6)
			links(b, leg, leg + Vector2(s * 20 - 6 * e.f, 9), 5)
## дракон в пике: насколько он выше земли
static func soar(b, e) -> float:
	if not e.h.has("soar"):
		return 0.0
	var k: float = (b.clk - e.h.soar[0]) / e.h.soar[1]
	if k >= 1:
		e.h.erase("soar")
		return 0.0
	return sin(k * PI) * 46.0
static func px(b, p: Vector2, s: float, c: Color) -> void:
	b.draw_rect(Rect2((p - Vector2(s, s) / 2).round(), Vector2(s, s)), c)
static func draw(b, g: Dictionary) -> void:
	var t: float = b.clk - g.t
	if t < 0:
		return
	var u: float = clampf(t / g.ms, 0, 1)
	var p: Vector2 = b.flat(g.c)
	var fade := clampf((1 - u) * 3, 0, 1)
	match g.n:
		"crack":  # трещины по земле, из них вылетают осколки
			var hot: Color = Color("38c8e0") if g.id == "strazh_vrat" else Color("f0c85a")
			for i in 5:
				var a := i * TAU / 5 + float(hash(g.c) % 60) / 60.0
				var L := 27.0 * clampf(t / 110.0, 0, 1)
				var q := p + Vector2(cos(a), sin(a) * 0.8) * L * 0.5 + Vector2(sin(a * 3) * 3, 0)
				var r := p + Vector2(cos(a + 0.24), sin(a + 0.24) * 0.8) * L
				b.draw_polyline(PackedVector2Array([p, q, r]), Color(INK, fade), 5)
				b.draw_polyline(PackedVector2Array([p, q, r]), Color(hot, fade * clampf(1.4 - u * 2, 0, 1)), 2)
			for i in 7:
				var k := clampf(t / 520.0, 0, 1)
				if k < 1:
					var a := i * 0.9 + 0.3
					var v := p + Vector2(cos(a) * 30 * k, sin(a) * 12 * k - sin(k * PI) * (26 + i * 5 % 17))
					px(b, v, 7 - i % 3, INK)
					px(b, v, 5 - i % 3, Color("7c8492") if i % 2 else Color("a8aeb4"))
		"rock":
			var k: float = clampf(t / g.drop, 0, 1)
			if k < 1:
				b.draw_set_transform(p + Vector2(0, 6), 0, Vector2(1, 0.45))
				b.draw_circle(Vector2.ZERO, 8 + 14 * k, Color(0.03, 0.05, 0.08, 0.2 + 0.25 * k))
				b.draw_set_transform(Vector2.ZERO)
				b.draw_set_transform(p + Vector2(0, -6 - 330 * (1 - k * k)), t * 0.006 * (1 if (g.c.x / 2) % 2 else -1))
				D.frame(b, "skalolom", "arrow", 0, Vector2.ZERO, 1.5)
				b.draw_set_transform(Vector2.ZERO)
			else:  # раскололся
				var z: float = (t - g.drop) / (g.ms - g.drop)
				if z < 0.16:
					b.draw_set_transform(p + Vector2(0, -6), g.drop * 0.006 * (1 if (g.c.x / 2) % 2 else -1))
					D.frame(b, "skalolom", "arrow", 0, Vector2.ZERO, 1.5)
					b.draw_set_transform(Vector2.ZERO)
				for i in 12:
					var a := i * TAU / 12 + 0.2
					var w := minf(1, z * 2.4)
					var v := p + Vector2(cos(a) * (12 + 24 * w), sin(a) * (6 + 12 * w) - sin(w * PI) * (14 + i * 7 % 20) + 4)
					var s := (9.0 - i % 4) * clampf((1 - z) * 2, 0, 1)
					px(b, v, s + 2, INK)
					px(b, v, s, [Color("646c78"), Color("8a929c"), Color("4a505c")][i % 3])
					px(b, v - Vector2(s / 4, s / 4), s / 2, Color("a8b0b8"))
		"fire":
			var k: float = clampf(t / g.drop, 0, 1)
			if k < 1:
				b.draw_set_transform(p + Vector2(0, 6), 0, Vector2(1, 0.45))
				b.draw_circle(Vector2.ZERO, 6 + 12 * k, Color(0.03, 0.05, 0.08, 0.35))
				b.draw_set_transform(Vector2.ZERO)
				var q := p + Vector2(0, -300 * (1 - k * k))
				for i in 6:
					b.fx_at(b, "fire_n" if i > 2 else "fire_s", int(t / 60.0) + i, q + Vector2(sin(t * 0.03 + i) * 3, -i * 11), Color(1, 1, 1, 1 - i * 0.13))
				px(b, q, 14, INK)
				px(b, q, 11, Color("ec6a1c"))
				px(b, q + Vector2(1, 1), 6, Color("ffe08a"))
			else:
				var z: float = (t - g.drop) / (g.ms - g.drop)
				for i in 10:
					var a := i * TAU / 10
					b.fx_at(b, "fire_s", int(t / 60.0) + i, p + Vector2(cos(a) * 30 * z, sin(a) * 14 * z + 6), Color(1, 1, 1, 1 - z))
		"ice":  # шипы встают из земли и рассыпаются
			var up: float = clampf(t / g.drop, 0, 1)
			var go := clampf((t - 620) / 260.0, 0, 1)
			for i in [0, 4, 1, 3, 2]:
				var x: float = [-19, -10, 0, 10, 19][i]
				var h: float = [19, 30, 42, 32, 21][i] * up * (1 - go)
				var y: float = p.y + [6, 9, 12, 9, 6][i]
				if h < 3:
					continue
				var lean: float = x * 0.35
				b.draw_colored_polygon(PackedVector2Array([Vector2(p.x + x - 7, y), Vector2(p.x + x + lean, y - h - 3), Vector2(p.x + x + 7, y)]), INK)
				b.draw_colored_polygon(PackedVector2Array([Vector2(p.x + x - 5, y - 1), Vector2(p.x + x + lean, y - h), Vector2(p.x + x + 5, y - 1)]), Color("3c86c0"))
				b.draw_colored_polygon(PackedVector2Array([Vector2(p.x + x - 5, y - 1), Vector2(p.x + x + lean, y - h), Vector2(p.x + x, y - 1)]), Color("a8e4fa"))
		"gust":
			for i in 5:
				var k := clampf((t - i * 30) / 420.0, 0, 1)
				if k > 0 and k < 1:
					var v := p + Vector2((i - 2) * 9 + (k - 0.5) * 30, 8 - sin(k * PI) * 8 - i % 2 * 5)
					px(b, v, 9 * (1 - k) + 2, Color(0.75, 0.7, 0.62, 0.7 * (1 - k)))
		"spark":
			for i in 6:
				var a := i * TAU / 6 + 0.3
				var k := clampf(t / 260.0, 0, 1)
				if k < 1:
					px(b, p + Vector2(cos(a), sin(a) * 0.7) * (6 + 22 * k), 4 * (1 - k) + 1, Color("fff0b0") if i % 2 else Color("e0a83a"))
		"chains":  # два обрывка цепи летят по кругу
			var R := 166.0
			for s in 2:
				var a: float = (t / g.ms * 2.6 + s * 0.5) * TAU * g.f
				for j in 3:  # след
					b.draw_set_transform(p - Vector2(0, 20), 0, Vector2(1, 0.86))
					b.draw_arc(Vector2.ZERO, R * (0.94 - j * 0.16), a - 1.1 * g.f, a, 20, Color(1, 0.86, 0.45, 0.16 * fade), 7)
					b.draw_set_transform(Vector2.ZERO)
				var q := p + Vector2(0, -20) + Vector2(cos(a), sin(a) * 0.86) * R
				links(b, p + Vector2(cos(a) * 24, -20 + sin(a) * 18), q, 6)
				px(b, q, 15, INK)
				px(b, q, 11, Color("e0a83a"))
				px(b, q - Vector2(2, 2), 4, Color("fff0b0"))
		"hook":
			if g.q == null or g.e.dead:
				return
			var A: Vector2 = b.pos_of(g.e) + Vector2(16 * g.e.f, -34)
			var B: Vector2 = b.pos_of(g.q) - Vector2(0, 22)
			var k := clampf(t / 250.0, 0, 1)
			if t > 660:
				return
			links(b, A, A.lerp(B, k), 10 * (1 - k))
			var q := A.lerp(B, k)
			b.draw_arc(q, 12, 0, TAU, 14, INK, 7)
			b.draw_arc(q, 12, 0, TAU, 14, Color("e0a83a"), 3)
		"venom":
			var k: float = clampf(t / g.drop, 0, 1)
			if k < 1:
				var q: Vector2 = g.o.lerp(p - Vector2(0, 8), k) - Vector2(0, sin(k * PI) * 60)
				for i in 4:
					var w: Vector2 = g.o.lerp(p - Vector2(0, 8), maxf(0, k - i * 0.05)) - Vector2(0, sin(maxf(0, k - i * 0.05) * PI) * 60)
					px(b, w, 11 - i * 2, INK)
					px(b, w, 8 - i * 2, Color("7cc82c") if i else Color("c0f060"))
				px(b, q - Vector2(2, 2), 3, Color("f4ffc8"))
			else:
				var z: float = (t - g.drop) / (g.ms - g.drop)
				for i in 9:
					var a := i * TAU / 9
					px(b, p + Vector2(cos(a) * 28 * z, sin(a) * 12 * z - sin(z * PI) * (12 + i % 3 * 6)), 6 * (1 - z) + 1, Color("c0f060") if i % 2 else Color("3c8018"))
		"tail":
			var a0: float = u * TAU * g.f
			b.draw_set_transform(p - Vector2(0, 8), 0, Vector2(1, 0.72))
			for z: Array in [[15.0, INK], [11.0, Color("3e5a24")], [5.0, Color("8ab04a")]]:
				b.draw_arc(Vector2.ZERO, 58, a0 - 1.5 * g.f, a0, 22, Color(z[1], fade), z[0])
			b.draw_set_transform(Vector2.ZERO)
		"storm":
			for i in 40:
				var a := i * 2.4 + t * 0.006 * (1 + i % 3 * 0.3)
				var r := (20 + i * 31 % 118) * clampf(u * 4, 0, 1)
				var v := p + Vector2(cos(a) * r, sin(a) * r * 0.8 - 14)
				px(b, v, 2 + i % 3, Color(0.85, 0.96, 1, 0.9 * fade))
			for j in 3:
				b.draw_set_transform(p - Vector2(0, 12), 0, Vector2(1, 0.8))
				b.draw_arc(Vector2.ZERO, 46 + j * 38, t * 0.008 + j * 2, t * 0.008 + j * 2 + 2.2, 18, Color(0.75, 0.93, 1, 0.5 * fade), 5 - j)
				b.draw_set_transform(Vector2.ZERO)
		"rise":  # смена формы: вспышка кольцом и то, что осыпалось с босса
			var c: Color = KIT[g.id].c[1]
			b.draw_set_transform(p - Vector2(0, 2), 0, Vector2(1, 0.5))
			b.draw_arc(Vector2.ZERO, 20 + 120 * sqrt(u), 0, TAU, 40, Color(c, fade * 0.9), 9 * (1 - u) + 1)
			b.draw_set_transform(Vector2.ZERO)
			for i in 16:
				var a := i * TAU / 16 + 0.1
				var k := clampf(t / 700.0, 0, 1)
				if k < 1:
					var v := p + Vector2(cos(a) * (20 + 64 * k), -44 + sin(a) * 30 * k + 60 * k * k - 26 * sin(k * PI))
					var col: Color = {strazh_vrat = Color("969c9e"), skovanny_vozhak = Color("e0a83a"), ognennyy_drakon = Color("ff8a3a"), ledyanoy_drakon = Color("bfeaff")}.get(g.id, Color("8ab04a"))
					px(b, v, 10 - i % 4, INK)
					px(b, v, 7 - i % 4, col)
