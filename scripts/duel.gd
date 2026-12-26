extends Node
## пробные бои для баланса: --duel вход.json выход.json часть частей
func run(a: Array) -> void:
	Snd.mute = true
	var L: Array = JSON.parse_string(FileAccess.get_file_as_string(a[1]))
	var part := int(a[3])
	var parts := int(a[4])
	var out: Array = []
	var ks: Array = Field.KIND.keys()
	for i in L.size():
		if i % parts != part:
			continue
		var d: Dictionary = L[i]
		var sd: int = int(d.seed)
		seed(sd)
		var x = Battle.new()
		add_child(x)
		x.fast = true
		x.gold = int(d.get("gold", 300))
		var res := []
		x.over.connect(func(w): res.append(w))
		x.ground_plan = Field.plan(ks[sd % ks.size()], sd, d.a.size(), d.b.size(), false, [])
		x.setup(d.a, d.b, sd)
		if d.has("boss"):
			for e in x.men:
				if not e.ally and e.id == d.b[0]:
					e.tint = Color(1.25, 0.62, 0.6)
					e.mx = roundi(e.mx * d.boss[0])
					e.hp = e.mx
					e.atk_up += d.boss[1] - 1.0
					break
		x.start()
		var hp := [0.0, 0.0]
		var mx := [0.001, 0.001]
		for e in x.men + x.fallen:
			if e.life == 0 and not e.ill:
				mx[0 if e.ally else 1] += e.mx
				hp[0 if e.ally else 1] += maxi(0, e.hp)
		out.append([i, res[0] if res.size() else null, x.round_, snappedf(hp[0] / mx[0], 0.01), snappedf(hp[1] / mx[1], 0.01)])
		x.free()
	FileAccess.open(a[2] + "." + a[3], FileAccess.WRITE).store_string(JSON.stringify(out))
	get_tree().quit()
