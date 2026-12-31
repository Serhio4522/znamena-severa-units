extends Node
## Проверки ума и связок врагов:
## bash tools/run.sh --rules win ЧАСТЬ ИЗ     доля побед и длина боя: никто не думает, думают все, думают только враги
## bash tools/run.sh --rules plays ЧИСЛО       как часто удаётся каждая связка и насколько она опаснее обычного отряда той же силы
## bash tools/run.sh --rules squads            какие отряды выходят у замков
## GD="--resolution 470x1016 --position 605,25" bash tools/run.sh --rules shot папка/ chain|wards|haunt|water|...

const Mind := preload("res://scripts/mind.gd")
var main: Node
var dir := ""

func run(a: Array) -> void:
	Snd.mute = true
	S.opt.sound = false
	match a[1]:
		"win":
			win(int(a[2]), int(a[3]))
		"plays":
			plays(int(a[2]), int(a[3]))
		"duel":  # отряд через запятую против обычных своих: --rules duel 132 2 pa_arkanshchik,op_opolchenets ...
			for l in a.slice(4):
				seed(7)
				var w := 0
				var r := 0.0
				for i in 48:
					var x := fight(mine_(float(a[2]), int(a[3])), usual(float(a[2]), int(a[3])) if l == "usual" else Array(l.split(",")), ["court", "village", "scourt", "camp"][i % 4], i + 1)
					w += int(x.get_meta("win"))
					r += x.round_
					x.free()
				print("%d побед %d%% кругов %.1f сила %d  %s" % [int(a[2]), 100 * w / 48, r / 48, S.power(Array(l.split(","))) if l != "usual" else 0, l])
		"boss":  # отряд пробы и отряды попроще против стража и вожака
			for b in [S.Vale.GATE, S.Vale.THRONE]:
				for q in [main.TRIAL_MEN, ["hero_paladin_stroy", "op_latnik", "ce_rytsar_ordena", "kr_khuskarl", "luchnik", "charodey", "ce_tselitel", "op_kopeyshchik"]]:
					var w := 0
					var r := 0.0
					for i in int(a[2]):
						var x := fight(q.map(func(id): return S.man(id)), b.duplicate(), S.Lair.field(b[0]), i + 1)
						w += int(x.get_meta("win"))
						r += x.round_
						x.free()
					print(b[0], " сила ", S.power(b), " против ", S.power(q.map(func(id): return S.man(id))), ": побед ", w, " из ", a[2], ", кругов ", r / int(a[2]))
		"real":
			real(int(a[2]), int(a[3]))
		"early":  # какой ранний состав равен обычной охране: --rules early КАРТ ПЕРЕХОДОВ состав состав ...
			early(int(a[2]), int(a[3]), Array(a.slice(4)))
		"giant":  # сколько бьёт замах великана, когда враги думают и когда нет
			for md in [[true, false], []]:
				Mind.deaf = md
				var w := 0
				var dg := 0
				for i in 60:
					seed(i + 1)
					var x := fight([S.man("zhelezny_velikan")], [["op_latnik", "op_shchitnik", "luchnik"], ["ub_ten", "op_kopeyshchik", "op_opolchenets", "luchnik"], ["skelet", "skelet", "skelet_voin", "skelet_luchnik"]][i % 3], "meadow", i + 1)
					w += int(x.get_meta("win"))
					dg += x.stats.get("dodged", 0)
					x.free()
				print(md, " великан победил ", w, " из 60, ушли из-под удара ", dg)
			Mind.deaf = []
		"why":
			seed(7)
			for md in [[true, false], [true], []]:
				Mind.deaf = md
				seed(7)
				var w := 0
				for i in 24:
					var m := mine_(200.0 if a.size() > 3 else 138.0, 2)
					var x := fight(m, Array(a[2].split(",")), ["court", "village", "scourt"][i % 3], i + 1)
					w += int(x.get_meta("win"))
					if i < 6 and md.is_empty():
						print(m.map(func(q): return "%s %d/%d/%d" % [q.id, D.units[q.id].hp, D.units[q.id].atk, D.units[q.id].def]), " ", S.power(m), " победа ", x.get_meta("win"), " кругов ", x.round_, " враг ", x.men.filter(func(q): return not q.ally).map(func(q): return [q.id, q.hp, q.mx]), x.stats)
					x.free()
				print(md, " побед ", w, " из 24")
		"water":  # огонь и разлив на одной клетке не бывают
			for i in 40:
				var x := Wet.new()
				add_child(x)
				x.fast = true
				var m: Array = ["hero_mag_prilivy", "op_shchitnik", "piromant", "op_latnik"].map(func(id): return S.man(id))
				x.ground_plan = Field.plan(["vale", "meadow", "swamp", "vyard"][i % 4], i + 1, 4, 5)
				x.setup(m, ["piromant", "povelitel_plameni", "hero_mag_okean", "op_latnik", "ogneduv"], i + 1)
				x.start()
				x.free()
			print("кругов с огнём ", Wet.lit, ", с разливом ", Wet.sea, ", огонь на воде: ", Wet.bad, " (надо 0)")
		"squads":
			squads()
		"shot":
			dir = a[2]
			await shot(a[3])
	get_parent().clean()

class Wet extends Battle:
	static var bad := 0
	static var lit := 0
	static var sea := 0
	func new_round() -> void:
		lit += int(fires.size() > 0)
		sea += int(zones.any(func(z): return z.kind == "flood"))
		bad += fires.filter(func(f): return Hero.watery(self, f.c)).size()
		super()

func fight(a: Array, b: Array, field: String, sd: int, size := []) -> Battle:
	var x = Battle.new()
	add_child(x)
	x.fast = true
	x.gold = 300
	var out := []
	x.over.connect(func(w): out.append(w))
	x.ground_plan = Field.plan(field, sd, a.size(), b.size(), false, size)
	x.setup(a, b, sd)
	x.start()
	if out.is_empty():
		print("НЕ КОНЧИЛСЯ ", a, b)
	x.set_meta("win", out.size() > 0 and out[0])
	return x

func win(part: int, parts: int) -> void:
	var ids: Array = D.units.keys().filter(func(i): return i != "katapulta")
	for mode in [["никто не думает", [true, false]], ["думают все", []], ["думают только враги", [true]]]:
		Mind.deaf = mode[1]
		seed(part * 77 + 5)
		var n := 0
		var w := 0
		var r := 0.0
		var t := 0.0
		var s := {}
		var t0 := Time.get_ticks_msec()
		for i in ids.size():
			if i % parts != part:
				continue
			for k in 2:
				seed(i * 1000 + k)
				var tier: int = maxi(0, D.units[ids[i]].tier)
				var same: Array = ids.filter(func(q): return absi(D.units[q].tier - tier) <= 1)
				var a: Array = [ids[i], ids[i] if k else same.pick_random(), same.pick_random(), same.pick_random(), "skelet"]
				var b: Array = [same.pick_random(), same.pick_random(), same.pick_random(), same.pick_random(), "volk"]
				var ks: Array = Field.KIND.keys()
				var x := fight(a, b, ks[(i * 2 + k) % ks.size()], i * 3 + k + 1, [[], [5, 6], [], [9, 9], []][(i + k) % 5])
				n += 1
				w += int(x.get_meta("win"))
				r += x.round_
				t += x.hist.size()
				for z in x.stats:
					s[z] = s.get(z, 0) + x.stats[z]
				x.free()
		print("%-20s боёв %d, побед %.1f%%, кругов %.2f, ходов %.1f, мс %d, %s" % [mode[0], n, 100.0 * w / n, r / n, t / n, (Time.get_ticks_msec() - t0) / n, s])
	Mind.deaf = []

## обычный отряд игрока той же силы
func mine_(want: float, top: int) -> Array:
	return S.fit_army([["hero_paladin", "luchnik", "op_opolchenets", "ce_poslushnik"], ["hero_luchnik", "op_strazhnik", "kr_kuznets", "ce_lekar"], ["hero_mag", "op_shchitnik", "op_shchitnik", "luchnik"], ["hero_skelet", "skelet_voin", "skelet_luchnik", "skelet"]].pick_random().duplicate(), want, top).map(func(i): return S.man(i, i.begins_with("hero")))

func usual(want: float, top: int) -> Array:
	return S.fit_army(["op_kopeyshchik", "op_opolchenets", "op_opolchenets", "luchnik", "luchnik"], want, top)
func plays(n: int, only: int) -> void:
	for step in [[95.0, 1], [132.0, 2], [192.0, 2], [320.0, 3], [480.0, 4]].slice(only, only + 1):
		print("--- сила ", step[0], ", тир до ", step[1])
		var by := {}
		seed(7)
		for i in n * 8:
			var want: float = step[0]
			var l: Array = Mind.squad("castle", usual(want, step[1]), step[1])
			var id: String = Mind.find(l).get("id", "?") if l.size() else "нет"
			if by.get(id, [0])[0] >= n or l.is_empty():
				by.get_or_add(id, [0, 0, 0, 0.0, 0.0, {}])
				continue
			var m := mine_(want, step[1])
			var q: Array = by.get_or_add(id, [0, 0, 0, 0.0, 0.0, {}])
			Mind.plain = true
			var x0 := fight(m.duplicate(true), l, ["court", "village", "scourt", "camp"][i % 4], i + 1)
			q[5].plain = q[5].get("plain", 0) + int(x0.get_meta("win"))
			x0.free()
			Mind.plain = false
			var x := fight(m, l, ["court", "village", "scourt", "camp"][i % 4], i + 1)
			q[0] += 1
			q[1] += int(x.get_meta("win"))
			q[2] += int(x.play_.get("n", 0) > 0)
			q[3] += x.round_
			q[4] += S.power(l) / want
			for z in l:
				q[5][z] = q[5].get(z, 0) + 1
			x.free()
		var w := 0
		var r := 0.0
		for i in n * 2:
			var l: Array = usual(step[0], step[1])
			var x := fight(mine_(step[0], step[1]), l, ["court", "village", "scourt", "camp"][i % 4], i + 1)
			w += int(x.get_meta("win"))
			r += x.round_
			x.free()
		print("  обычный отряд: побед %d%%, кругов %.1f" % [100 * w / (n * 2), r / n / 2])
		for id in by:
			var q: Array = by[id]
			if q[0]:
				print("  %-7s боёв %d, побед игрока %d%% (без приёма %d%%), связка удалась в %d%%, кругов %.1f, сила %.2f" % [id, q[0], 100 * q[1] / q[0], 100 * q[5].plain / q[0], 100 * q[2] / q[0], q[3] / q[0], q[4] / q[0]])

## настоящая охрана карт: то же место с обычным отрядом и с отрядом со связкой, против одних и тех же своих
func real(maps: int, hop: int) -> void:
	var trick: Dictionary = S.TRICK.duplicate()
	var by := {}
	for sd in maps:
		seed(sd + 1)
		Mind.plain = false
		S.fresh("hero_paladin", false, sd + 1)
		for i in S.map.nodes.size():
			var k: String = S.map.nodes[i].kind
			if S.map.hops(i) != hop or not trick.has(k):
				continue
			var ref: Array = []
			for t in 30:  # обычная охрана без приёма
				ref = S.guard(k, i)
				if Mind.find(ref).is_empty():
					break
			var l: Array = Mind.squad(k, ref, S.cap(i))
			if ref.is_empty() or l.is_empty():
				by.get_or_add("нет пары", [0, 0, 0, 0, 0.0, 0.0])[0] += 1
				if ref.size():
					var at_ := 0.0
					var de := 0.0
					for z in ref:
						at_ += float(D.units[z].atk) / ref.size()
						de += float(D.units[z].def) / ref.size()
					print("    ", k, " ", int(S.power(ref)), " настоящая ", int(Mind.might(ref, at_, de)), " аркан+крестьянин ", int(Mind.might(["pa_arkanshchik", "kr_krestyanin"], at_, de)), " аркан ", int(Mind.might(["pa_arkanshchik"], at_, de)), " ", ref)
				continue
			var id: String = Mind.find(l).id
			for t in 3:
				var m := mine_(S.budget(i) * 1.15, maxi(2, S.cap(i)))
				var f: String = ["court", "village", "scourt"][t]
				var x := fight(m.duplicate(true), ref, f, sd * 9 + t + 1)
				var y := fight(m, l, f, sd * 9 + t + 1)
				for z in [id, "все"]:
					var q: Array = by.get_or_add(z, [0, 0, 0, 0, 0.0, 0.0])
					q[0] += 1
					q[1] += int(x.get_meta("win"))
					q[2] += int(y.get_meta("win"))
					q[3] += int(y.play_.get("n", 0) > 0)
					q[4] += x.round_
					q[5] += y.round_
				x.free()
				y.free()
	print("--- переходов ", hop)
	for z in by:
		var q: Array = by[z]
		print("  %-9s боёв %d, побед: обычная охрана %d%%, со связкой %d%%; приём вышел в %d%%, кругов %.1f и %.1f" % [z, q[0], 100 * q[1] / q[0], 100 * q[2] / q[0], 100 * q[3] / q[0], q[4] / q[0], q[5] / q[0]])

func early(maps: int, hop: int, ways: Array) -> void:
	S.TRICK_ON = false
	var n := 0
	var w := []
	w.resize(ways.size() + 1)
	w.fill(0)
	var up := w.duplicate()
	for sd in maps:
		seed(sd + 1)
		S.fresh("hero_paladin", false, sd + 1)
		for i in S.map.nodes.size():
			var k: String = S.map.nodes[i].kind
			if S.map.hops(i) != hop or not k in ["castle", "town", "camp", "gate"]:
				continue
			var ref: Array = S.guard(k, i)
			n += 1
			var m := mine_(S.budget(i) * 1.15, maxi(2, S.cap(i)))
			for z in w.size():
				var x := fight(m.duplicate(true), ref if z == 0 else Array(ways[z - 1].split(",")), ["court", "village", "scourt"][n % 3], n + 1)
				w[z] += int(x.get_meta("win"))
				up[z] += int(x.play_.get("n", 0) > 0)
				x.free()
	print("--- переходов ", hop, ", боёв ", n, ": обычная охрана ", 100 * w[0] / maxi(1, n), "%")
	for z in ways.size():
		print("  %d%% (приём в %d%%) %s" % [100 * w[z + 1] / maxi(1, n), 100 * up[z + 1] / maxi(1, n), ways[z]])
	S.TRICK_ON = true

func squads() -> void:
	seed(3)
	S.fresh("hero_paladin", false, 5)
	var n := {}
	for i in S.map.nodes.size():
		var g: Array = S.g.places[i].guard
		var k: String = S.map.nodes[i].kind
		if g.size() and k != "cross":
			var id: String = Mind.find(g).get("id", "")
			n.get_or_add(k, [0, 0])[0] += 1
			n[k][1] += int(id != "")
			print("%-8s переходов %s сила %d из %d %s %s" % [k, S.map.hops(i), S.power(g), S.budget(i), id, g.map(func(q): return D.units[q].name)])
	print(n)

## снимок поля вокруг клетки c
func grab(b, c: Vector2i, w := 380.0, h := 300.0) -> Image:
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	var f: float = im.get_width() / get_viewport().get_visible_rect().size.x
	var tr: Transform2D = b.get_global_transform_with_canvas()
	var z: float = tr.get_scale().x * f
	var p: Vector2 = tr * b.xy(c) * f
	var out := Image.create(int(w * z), int(h * z), false, im.get_format())
	out.blit_rect(im, Rect2i(int(p.x - w / 2 * z), int(p.y - h * 0.6 * z), int(w * z), int(h * z)), Vector2i.ZERO)
	return out
func strip(l: Array, name: String, cols := 5) -> void:
	if l.is_empty():
		return
	var w: int = l[0].get_width()
	var h: int = l[0].get_height()
	var out := Image.create(w * cols, h * ceili(l.size() / float(cols)), false, l[0].get_format())
	for i in l.size():
		out.blit_rect(l[i], Rect2i(0, 0, w, h), Vector2i(i % cols * w, i / cols * h))
	out.save_png(dir + name + ".png")
## n кадров через step мс боя
func film(b, c: Vector2i, n: int, step: float, w := 380.0, h := 300.0) -> Array:
	var l: Array = []
	var next: float = b.clk
	var t0 := Time.get_ticks_msec()
	while l.size() < n and is_instance_valid(b) and Time.get_ticks_msec() - t0 < 25000:
		if b.clk >= next:
			l.append(await grab(b, c, w, h))
			next += step
		else:
			await get_tree().process_frame
	return l
func stage(mine: Array, foes: Array, field := "meadow", sd := 5, bare := true):
	main.battle(mine.map(func(i): return S.man(i)), foes, {field = field, seed = sd, title = "Бой"}, func(_a, _b): pass)
	await get_tree().create_timer(0.2).timeout
	var b = main.bt
	if bare:
		for k in ["stones", "cover", "pools", "high"]:
			b[k].clear()
	return b
func put(b, e, c: Vector2i, hp := 0) -> void:
	e.c = c
	e.at = b.xy(c)
	e.mt = -1
	e.born = -9999
	if hp:
		e.hp = hp
		e.mx = maxi(e.mx, hp)
func turn_of(b, e, sec := 20.0) -> bool:  # ждать, пока спросят игрока за e
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < sec * 1000:
		if b.waiting:
			if b.cur == e:
				return true
			b.chosen.emit({t = "skip"})
		await get_tree().process_frame
	return false

func shot(what: String) -> void:
	S.opt.sound = false
	seed(4)
	if what.get_slice(":", 0) in Mind.PLAYS.map(func(P): return P.id):  # water:pa_arkanshchik — с этим бойцом
		await play_shot(what.get_slice(":", 0), what.get_slice(":", 1) if ":" in what else "")
	else:
		await call("shot_" + what)

## добил и сразу бьёт следующего
func shot_chain() -> void:
	var b = await stage(["kr_berserk"], ["op_latnik", "op_latnik", "op_latnik"])
	var e = b.men.filter(func(m): return m.ally)[0]
	var q: Array = b.men.filter(func(m): return not m.ally)
	put(b, e, Vector2i(4, 4))
	put(b, q[0], Vector2i(6, 4), 1)
	put(b, q[1], Vector2i(7, 3), 900)
	put(b, q[2], Vector2i(4, 8), 900)
	print("ход игрока ", await turn_of(b, e))
	put(b, q[0], e.c + Vector2i(2, 0), 1)
	put(b, q[1], e.c + Vector2i(4, 0), 900)
	put(b, q[2], e.c + Vector2i(-2, 0), 900)
	b.chosen.emit({t = "hit", q = q[0], at = q[0].c, c = e.c})
	var l: Array = await film(b, e.c, 10, 140)
	var ok := await turn_of(b, e, 5)
	print("после добивания снова спросили: ", ok, " chaining ", b.chaining, " действий ", b.cur.act, " шагов ", b.cur.mv, " цели ", b.prey_near(e).map(func(m): return m.name))
	l.append_array(await film(b, e.c, 3, 200))
	var c0: Vector2i = e.c
	b.chosen.emit({t = "move", c = e.c + Vector2i(1, 1)})
	await get_tree().create_timer(0.4).timeout
	print("пойти нельзя: стоит на месте ", e.c == c0, ", ждёт ", b.waiting)
	var hp: int = q[1].hp
	b.chosen.emit({t = "hit", q = q[1], at = q[1].c, c = e.c + Vector2i(2, 0)})
	l.append_array(await film(b, c0, 7, 160))
	await get_tree().create_timer(1.0).timeout
	print("второй удар: ", hp, " -> ", q[1].hp, ", ход кончился ", b.cur != e or not b.chaining)
	strip(l, "chain")

## щиты Бастиона
func shot_wards() -> void:
	var b = await stage(["op_bastion", "luchnik", "op_latnik"], ["op_latnik"])
	b.ended = true
	var m: Array = b.men.filter(func(x): return x.ally)
	put(b, m[0], Vector2i(5, 5))
	put(b, m[1], Vector2i(3, 5))
	put(b, m[2], Vector2i(7, 5))
	put(b, b.men.filter(func(x): return not x.ally)[0], Vector2i(8, 4), 300)
	var A: Dictionary = m[0].u.ab.filter(func(x): return x.R.has("block") or x.R.has("cover") or x.n.begins_with("Щиты"))[0]
	b.auto = false
	b.perform(m[0], A, null, m[0].c)
	strip(await film(b, m[0].c, 20, 125, 260, 200), "wards")
	b.hit_on(b.men.filter(func(x): return not x.ally)[0], m[2], {x = 1.0, strike = 1})
	strip(await film(b, m[2].c, 5, 110, 260, 200), "wards2")

## Неупокоенный залезает в цель, сидит, вылетает
func shot_haunt() -> void:
	for id in ["neupokoennyy", "oderzhimyy_dukh"]:
		for side in [1, -1]:
			var b = await stage([id], ["op_latnik" if side > 0 else "luchnik", "luchnik"])
			b.ended = true
			var e = b.men.filter(func(x): return x.ally)[0]
			var q: Array = b.men.filter(func(x): return not x.ally)
			put(b, e, Vector2i(5 - 2 * side, 5))
			put(b, q[0], Vector2i(5 + 2 * side, 5), 200)
			put(b, q[1], Vector2i(5, 9))
			e.f = side
			var A: Dictionary = e.u.ab.filter(func(x): return x.R.get("st", []).any(func(z): return z[2].has("own")))[0]
			b.perform(e, A, q[0], q[0].c)
			var l: Array = await film(b, Vector2i(5, 5), 15, 90, 300, 190)
			l.append_array(await film(b, Vector2i(5, 5), 5, 260, 300, 190))
			print(id, " держит: ", load("res://scripts/haunt.gd").busy(b, e))
			for z in q[0].st:
				if z.v.has("own"):
					load("res://scripts/haunt.gd").leave(b, q[0])
			q[0].st = q[0].st.filter(func(z): return not z.v.has("own"))
			l.append_array(await film(b, Vector2i(5, 5), 10, 100, 300, 190))
			strip(l, "haunt_%s%d" % [id, side])

## настоящий бой отряда со связкой: кадры до и после реплики
func play_shot(id: String, need := "") -> void:
	for sd in range(1, 14):
		seed(sd)
		var foes: Array = []
		for t in 60:
			foes = Mind.squad("castle", usual(620.0 if id == "hammer" else 300.0, 4 if id == "hammer" else 3), 4 if id == "hammer" else 3)
			if foes.size() and Mind.find(foes).id == id and (need == "" or need in foes):
				break
			foes = []
		if foes.is_empty():
			print("нет отряда ", id)
			return
		var b = await stage(["op_latnik", "luchnik", "op_shchitnik", "hero_paladin"], foes, ["court", "village", "scourt"][sd % 3], sd, false)
		b.auto = true
		b.speed = 4.0 if id == "back" else 1.5
		var l: Array = []
		var next := 0.0
		var after := -1
		var who_ = null
		var t0 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t0 < 24000 and is_instance_valid(b) and not b.ended:
			if b.clk >= next:
				next = b.clk + 170
				await RenderingServer.frame_post_draw
				var im := get_viewport().get_texture().get_image()
				im.resize(im.get_width() * 3 / 4, im.get_height() * 3 / 4, Image.INTERPOLATE_BILINEAR)
				l.append(im)
				if after < 0 and l.size() > 7:
					l.pop_front()
				if after >= 0:
					after += 1
					if after == 5:
						break
				elif b.fx.any(func(g): return g.kind == "shout"):
					after = 0
			else:
				await get_tree().process_frame
		if after >= 0:
			print(id, " зерно ", sd, " ", foes, " ", b.play_.n, " ", b.stats)
			strip(l, "play_" + id + need, 6)
			b.ended = true
			return
		print("  мимо, зерно ", sd, " ", foes, " кругов ", b.round_, " ", b.play_, " ", b.stats, " кончился ", b.ended)
		b.ended = true
	print("не разыграли ", id)

## великан замахнулся: кто отходит
func shot_windup() -> void:
	var b = await stage(["zhelezny_velikan"], ["op_latnik", "op_latnik", "luchnik"])
	var e = b.men.filter(func(x): return x.ally)[0]
	var q: Array = b.men.filter(func(x): return not x.ally)
	print("ход ", await turn_of(b, e))
	put(b, q[0], e.c + Vector2i(2, 0))
	put(b, q[1], e.c + Vector2i(1, -1))
	put(b, q[2], e.c + Vector2i(6, 0))
	var A: Dictionary = e.u.ab.filter(func(x): return x.R.has("windup"))[0]
	b.chosen.emit({t = "use", A = A, q = q[0], c = e.c})
	strip(await film(b, e.c, 20, 330, 420, 330), "windup")
	print(b.stats)

## обмен местами со своим
func shot_swap() -> void:
	var b = await stage(["op_strazhnik", "kr_viking"], ["op_latnik"])
	var m: Array = b.men.filter(func(x): return x.ally)
	put(b, m[0], Vector2i(4, 6))
	put(b, m[1], Vector2i(7, 5))
	put(b, b.men.filter(func(x): return not x.ally)[0], Vector2i(8, 0), 900)
	print("ход игрока ", await turn_of(b, m[0]))
	m[1].done = false
	b.way = b.route(m[0])
	print("цена ", b.trade(m[0], m[1], b.way).n, " нельзя: «", b.trade_no(m[0], m[1], b.way), "»")
	b.chosen.emit({t = "swap", q = m[1]})
	strip(await film(b, Vector2i(5, 5), 8, 110), "swap")
	print(m[0].c, m[1].c, " ходит ещё ", b.cur == m[0], " шагов ", m[0].mv, " долг ", m[1].owe)
