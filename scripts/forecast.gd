extends RefCounted
## Сколько снимет удар, если ударить сейчас. Числа считает сам бой (calc, power_of, scope, pay в battle.gd):
## боец понарошку переходит на нужную клетку и платит за удар, а потом всё возвращается, как было

## {боец: {lo, hi, why, miss, sure, may}}. c — откуда бьёт, q — цель, t — куда. why: удар не дойдёт (guard — прикроют, shield — щит, dodge — увернётся)
static func of(b: Battle, e: Battle.F, A: Dictionary, q: Battle.F, c: Vector2i, t: Vector2i) -> Dictionary:
	var keep := {}
	for k in ["c", "ran", "line", "fought", "amb", "out", "act", "mv", "xp", "spent", "atk_up", "grip", "extra"]:
		keep[k] = e.get(k)
	var cd: Dictionary = e.cd
	var used: Dictionary = e.used
	var st := {}
	for m in b.men:
		st[m] = m.st
		m.st = m.st.duplicate()
	e.cd = cd.duplicate()
	e.used = used.duplicate()
	var was := [b.gold, b.fast, b.flying, b.mul]
	b.fast = true  # без звука, цифр и искр
	var l := _count(b, e, A, q, c, t)
	for m in st:
		m.st = st[m]
	for k in keep:
		e.set(k, keep[k])
	e.cd = cd
	e.used = used
	b.gold = was[0]
	b.fast = was[1]
	b.flying = was[2]
	b.mul = was[3]
	return l

static func _count(b: Battle, e: Battle.F, A: Dictionary, q: Battle.F, c: Vector2i, t: Vector2i) -> Dictionary:
	var out := {}
	var use := not A.is_empty()
	var R: Dictionary = A.R if use else Battle.PLAIN
	if use and R.has("pw"):  # способности главных героев считают себя сами
		if c != e.c:
			e.ran += b.path(b.way, c).size()
			e.c = c
			b.settle()
		b.pay(e, A)
		e.line = 0
		for z in Hero.hits(b, e, A, e.c, q, t):
			var r: Array = b.calc(e, z[0], {x = z[1], area = 1}.merged(z[2]))
			var x: Dictionary = out.get_or_add(z[0], {lo = 0, hi = 0, why = "", miss = 0.0})
			x.lo += r[0]
			x.hi += r[1]
			x.sure = x.lo >= z[0].hp
			x.may = x.hi >= z[0].hp
		return out
	if use and (A.has("trap") or A.has("wall") or b.on_self(A) and A.aim != "around"):
		return out
	if c != e.c:
		e.ran += b.path(b.way, c).size()
		e.c = c
		e.st = e.st.filter(func(s): return not s.v.has("pavise"))
		b.settle()
	if use and A.has("dash") and q:
		var l: Variant = b.lane(e.c, q.c)
		if l != null and l.size():
			e.ran += l.size()
			e.c = l[-1]
			b.settle()
	b.pay(e, A)
	var S := A
	if not use:
		for a in e.u.ab:
			if a.R.m == "hit" and a.c != null and e.u.sp.casts.has(a.c):
				S = a
	var broad: bool = not use and not S.is_empty() and (S.has("line") or S.has("most") or S.aim == "around")
	var fly: String = e.u.sp.get("fly", {}).get("t", "")
	var pole: bool = e.u.sp.has("stub") and not e.u.sp.has("start") and fly == ""
	b.flying = Battle.dist(e.c, t) > 1 and not pole and (not use or A.aim == "shot")
	var hits: Array = []  # [кому, чем, какой по счёту, доля]
	var g := {foes = [q]}
	if b.loops(e, A):
		var i := 0
		for h in b.loop_hits(e, e.c, t):
			hits.append([h.q, A if use and h.k == 1.0 else {}, i, h.x])
			i += 1
	else:
		g = b.scope(e, A if use else (S if broad else {}), e.c, q, t)
		var twice: bool = use and fly == "back" and A.aim == "around" and R.get("x", 0) > 0.7  # вихрь в два круга
		for i in g.foes.size():
			if twice:
				hits.append([g.foes[i], {}, i, R.x * 0.5])
				hits.append([g.foes[i], A, i + g.foes.size(), 0.5])
			else:
				hits.append([g.foes[i], A if use else (S if broad else {}), i, 1.0])
	for h in hits:
		if h[0] == e or h[0] == null:
			continue
		var o := _blow(b, e, h, g)
		if o.is_empty():
			continue
		var x: Dictionary = out.get(h[0], {})
		if x.is_empty():
			out[h[0]] = o
		else:
			x.lo += o.lo
			x.hi += o.hi
			x.miss = maxf(x.miss, o.miss)
			if x.why == "" or o.why == "":
				x.why = ""
	for x in out:
		var o: Dictionary = out[x]
		for r in e.rules:  # казнь добивает раненого
			if o.why == "" and r.has("execute") and (not use or R.get("strike", 0) or R.m == "hit"):
				var full: float = b.attack(e) if x.man.get("hero", false) or x.tint != Color.WHITE else float(x.mx)
				for k in ["lo", "hi"]:
					if x.hp - o[k] > 0 and x.hp - o[k] < x.mx * r.execute:
						o[k] = mini(x.hp, o[k] + int(full)) if full >= x.mx else o[k] + roundi(full)
		o.sure = o.lo >= x.hp and o.miss <= 0 and o.why == ""
		o.may = o.hi >= x.hp and o.why == ""
	return out

static func _blow(b: Battle, a: Battle.F, h: Array, g: Dictionary) -> Dictionary:
	var t: Battle.F = h[0]
	var A: Dictionary = h[1]
	var use := not A.is_empty()
	var R: Dictionary = A.R if use else Battle.PLAIN
	var o := {}
	if use and R.has("mimic"):
		var L: Dictionary = b.last.get(not a.ally, {})
		if L.is_empty() or not L.R.has("x") and not L.R.has("flat"):
			return {}
		o = {x = L.R.x * R.mimic, area = 1} if L.R.has("x") else {x = R.mimic, flat = L.R.flat, area = 1}
	elif use and R.has("over"):
		o = {x = R.x, strike = 1}
	elif not (R.m == "hit" or R.has("x") or R.has("flat") or R.has("xs")):
		return {}
	else:
		b.mul = h[3]
		o = b.power_of(a, A, h[2])
		b.mul = 1.0
	var reps: int = 1 + maxi(0, int(A.cnt) - g.foes.size()) if use and A.has("cnt") and h[2] == 0 else 1
	var area: bool = o.get("area", 0)
	var why := ""
	var close: bool = not area and a.u.range == 1 and Battle.dist(a.c, t.c) == 1 and not b.stun(t) and not b.sunk(t)
	if b.guard_for(a, t, o):
		return {lo = 0, hi = 0, why = "guard", miss = 0.0}
	if b.flying and not area and not o.get("breach", 0) and not o.get("hook", 0) and a.u.kind != "magic" and b.bulwark(a, t):
		return {lo = 0, hi = 0, why = "shield", miss = 0.0}
	if close and b.has(t, "slip") and t.u.agi > a.u.agi and b.ring(t.c, 1).any(func(c): return b.vacant(c)):
		return {lo = 0, hi = 0, why = "dodge", miss = 0.0}
	if b.sum(t, "block") and not o.get("breach", 0):  # щит примет первый удар
		reps -= 1
		why = "shield"
	elif close and b.has(t, "parry") and not (a.uid if b.has(t, "parryAll") else 0) in t.par:
		reps -= 1
		why = "dodge"
	if reps < 1:
		return {lo = 0, hi = 0, why = why, miss = 0.0}
	var r: Array = b.calc(a, t, o)
	return {lo = r[0] * reps, hi = r[1] * reps, why = "", miss = maxf(0, b.has(t, "dodge") + b.sum(t, "dodge")) + b.sum(a, "blind") if not area else 0.0}
