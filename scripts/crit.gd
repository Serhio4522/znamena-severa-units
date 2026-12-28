class_name Crit
extends RefCounted
## Критический удар: у каждого бойца деревьев пастуха и церкви свой. Шанс 20%, урон ×1.5.
## calm — без сияния на оружии перед ударом: у бойцов тиров 0–2 удар скромный, зрелище растёт с тиром.
## n — название, w — сколько миллисекунд боец копит силу перед ударом, late — на сколько позже приходит удар (бегут звери, летит ястреб),
## shot — как выглядит снаряд (big — крупнее, pic — своя картинка, trail — цвет следа, fast — быстрее), k — что происходит в миг удара:
## size — насколько мельче росчерки у ранних тиров. [что, задержка, …]. Картинки росчерков рисует ../znamena-severa-units/art/crit.py, птиц и дракончика tools/birds.py
const CHANCE := 0.2
const X := 1.5
const LIST := {
	pa_pastukh = {n = "Щелчок пастуха", w = 180, size = 0.6, calm = 1, k = [["fx", 0, "cross_bone"], ["snd", 0, "miss_whoosh@1.5+wood_hit@1.6"]]},
	pa_ukrotitel = {n = "Фас!", w = 140, late = 340, size = 0.65, calm = 1, k = [["beast", 0, "volk", -1], ["fx", 0, "claws_red"]]},
	pa_psar = {n = "Спустить свору", w = 160, late = 420, size = 0.75, k = [["beast", 0, "volk", -1], ["fx", 0, "claws_red"], ["beast", 190, "kaban", 1], ["fx", 190, "star_steel"]]},
	pa_povelitel_stai = {n = "Вся стая", w = 240, late = 420, k = [["beast", 0, "materyy_volk", -1], ["fx", 0, "claws_red"], ["beast", 150, "materyy_volk", 1], ["fx", 150, "claws_bone", 1], ["beast", 300, "materyy_volk", -1, -20], ["fx", 300, "claws_red"], ["snd", -380, "wolf"]]},
	pa_dressirovshchik = {n = "Когти ястреба", w = 160, late = 460, size = 0.75, k = [["bird", 0, 0, -1], ["fx", 0, "claws_gold"], ["fx", 60, "star_steel"]]},
	pa_khozyain_chudovishch = {n = "Дыхание дракона", w = 200, late = 560, k = [["drake", 0], ["fx", 40, "star_fire"], ["fx", 120, "burst"], ["burn", 60], ["quake", 40, 10]]},
	pa_prashchnik = {n = "Точно в лоб", w = 210, size = 0.5, calm = 1, shot = {big = 1.3, trail = "fff0b0", fast = 1.3}, k = [["fx", 0, "star_gold"], ["snd", 0, "stone_hit@.8"]]},
	pa_shestovik = {n = "С полного размаха", w = 300, size = 0.65, calm = 1, shot = {big = 1.6, trail = "c8cfe0"}, k = [["fx", 0, "shards_stone"]]},
	pa_kamnemyot = {n = "Расколотый камень", w = 300, size = 0.8, shot = {pic = "rock_stone", trail = "9aa6c0"}, k = [["fx", 0, "star_steel"], ["fx", 60, "shards_stone"], ["snd", 60, "stone_hit@.7+stone_hit@1.2"]]},
	pa_kamneboy = {n = "Падающая скала", w = 420, late = 260, k = [["meteor", 0, "rock_big"], ["fx", 0, "shards_stone"], ["wave", 0, "wave_dust"], ["wave", 90, "wave_dust"], ["quake", 0, 26]]},
	pa_gradoboy = {n = "Три в одну точку", w = 280, size = 0.7, k = [["more", 0, 2, 167.0], ["fx", 0, "shards_stone"], ["fx", 167, "star_steel"], ["fx", 334, "shards_stone"]]},
	pa_master_grada = {n = "Каменный дождь", w = 320, k = [["hail", 0, 8], ["fx", 0, "shards_stone"], ["wave", 60, "wave_dust"], ["quake", 200, 8]]},
	pa_metkiy_prashchnik = {n = "Прямая наводка", w = 420, size = 0.75, shot = {fast = 2.4, flat = 1, trail = "dff2ff", big = 1.2}, k = [["aim", -420], ["fx", 0, "star_steel"], ["fx", 70, "cross_steel"]]},
	pa_master_prashchi = {n = "Золотой камень", w = 380, shot = {pic = "rock_gold", trail = "ffd45a"}, k = [["fx", 0, "star_gold"], ["fx", 160, "star_gold", 1, 16, -14], ["fx", 320, "star_gold", 1, -14, 6], ["fx", 330, "shards_gold"], ["snd", 160, "gold_hit@1.2"], ["snd", 320, "gold_hit@1.4"]]},
	pa_podzhigatel = {n = "Кипящая смола", w = 260, shot = {pic = "rock_fire", trail = "ff9a3c", fire = 1}, k = [["fx", 0, "burst"], ["loop", 0, "twist_fire", 640], ["fx", 0, "star_fire"], ["burn", 60], ["snd", 0, "fire_hit"]]},
	pa_metatel_bumeranga = {n = "Двойная петля", w = 240, size = 0.55, calm = 1, shot = {trail = "ffe9a8", big = 1.15}, k = [["fx", 0, "slash_gold"], ["fx", 110, "star_gold"], ["snd", 110, "wood_hit@1.3"]]},
	pa_kryuchnik = {n = "Подсечка", w = 280, size = 0.75, shot = {trail = "bcd0ee", big = 1.2}, k = [["fx", 0, "slash_steel", 1, 0, 6, 1.2], ["fling", 0, "trip", 420], ["wave", 220, "wave_dust"]]},
	pa_master_kryuka = {n = "Ножницы", w = 340, shot = {trail = "ffd45a", big = 1.3}, k = [["snip", -260, 260], ["fx", 0, "cross_steel"], ["fx", 60, "star_gold"], ["snd", 0, "sword_clash@.9"]]},
	pa_sryvatel = {n = "Вскрыть доспех", w = 340, shot = {trail = "ffd45a", big = 1.3}, k = [["fx", 0, "shards_gold"], ["fx", 0, "slash_gold", 1, 0, 0, -.5], ["snd", 0, "armor_break"]]},
	pa_vikhrevik = {n = "Смерч", w = 280, size = 0.8, shot = {trail = "7df0dc", big = 1.2}, k = [["loop", 0, "twist_aqua", 600], ["fling", 0, "spin", 560], ["snd", 0, "whirlwind"]]},
	pa_master_vikhrya = {n = "Пила ветров", w = 360, shot = {trail = "7df0dc", big = 1.4}, k = [["saw", 0, 760, 1.7], ["fx", 0, "claws_aqua"], ["fx", 220, "claws_aqua", -1], ["fx", 440, "star_aqua"], ["snd", 220, "sword_clash@1.3"], ["snd", 440, "sword_clash@1.1"]]},
	pa_ognekrut = {n = "Огненный смерч", w = 340, shot = {trail = "ff9a3c", big = 1.2, fire = 1}, k = [["loop", 0, "twist_fire", 860], ["fx", 0, "star_fire"], ["burn", 60], ["snd", 0, "fire_hit@.8"]]},
	pa_pugach = {n = "Ястреб с руки", w = 260, size = 0.85, shot = {trail = "f0dcb0"}, k = [["bird", 60, 0, -1], ["fx", 60, "claws_bone"], ["fx", 130, "claws_bone", -1]]},
	pa_yastrebnik = {n = "Два ястреба", w = 300, shot = {trail = "ffd45a", big = 1.2}, k = [["bird", 40, 1, -1], ["bird", 40, 1, 1], ["fx", 40, "claws_gold"], ["fx", 110, "claws_gold", -1], ["fx", 160, "star_gold"]]},
	pa_boevoy_metatel = {n = "Таран", w = 460, shot = {trail = "ff7a5a", big = 1.7}, k = [["fx", 0, "star_fire"], ["wave", 0, "wave_gold"], ["quake", 0, 16], ["snd", 0, "armor_hit@.7+blunt_hit@.7"]]},
	pa_kochevnik = {n = "Крест", w = 200, size = 0.6, calm = 1, k = [["fx", 0, "slash_steel"], ["fx", 110, "star_steel"], ["snd", 60, "sword_clash@1.2"]]},
	pa_likhach = {n = "Сквозь строй", w = 220, push = 3.0, size = 0.75, calm = 1, k = [["ghosts", -200, 320], ["fx", 0, "slash_red", 1, 0, 0, 0.3]]},
	pa_sabelnik = {n = "Полная луна", w = 340, size = 0.9, k = [["fx", -40, "slash_gold"], ["fx", 60, "slash_steel", -1], ["fx", 90, "star_gold"], ["snd", 90, "sword_clash@.8"]]},
	pa_burya_stepi = {n = "Буря степи", w = 380, push = 4.5, k = [["ghosts", -300, 640], ["loop", -60, "twist_dust", 760], ["fx", 0, "slash_red"], ["fx", 120, "cross_steel"], ["quake", 0, 14], ["wave", 0, "wave_dust"]]},
	pa_konnyy_luchnik = {n = "Две стрелы разом", w = 240, size = 0.5, calm = 1, shot = {trail = "fff0b0", fast = 1.3}, k = [["more", 0, 1, 167.0], ["fx", 0, "star_steel"], ["fx", 167, "star_steel"]]},
	pa_nalyotchik = {n = "Стрелы с неба", w = 300, size = 0.75, shot = {trail = "ff7a5a", fast = 1.4}, k = [["rain", 60, 4], ["fx", 0, "star_steel"]]},
	pa_arkanshchik = {n = "Рывок", w = 220, size = 0.55, calm = 1, k = [["fling", 0, "trip", 420], ["fx", 220, "star_gold"]]},
	pa_konnyy_zagonshchik = {n = "Волоком", w = 280, size = 0.75, k = [["fling", 0, "drag", 680], ["loop", 0, "twist_dust", 560], ["fx", 560, "star_gold"]]},
	pa_master_arkana = {n = "Через голову", w = 340, k = [["fling", 0, "lift", 640], ["wave", 560, "wave_gold"], ["fx", 560, "star_gold"], ["quake", 560, 20], ["snd", 560, "giant*.6"]]},
	lov_zverolov = {n = "Силок затянут", w = 200, size = 0.8, calm = 1, k = [["fx", -160, "jaws_old", 1, 0, 26]]},
	lov_kapkanshchik = {n = "Капкан в деле", w = 240, size = 0.75, calm = 1, k = [["fx", -190, "jaws", 1, 0, 26], ["snd", 0, "chain+sword_clash@.8"]]},
	lov_zhelezny = {n = "Стальная пасть", w = 280, size = 0.85, k = [["fx", -190, "jaws", 1, 0, 26], ["fx", 0, "star_steel"], ["fx", 90, "jaws", -1, 0, 26], ["snd", 0, "chain+sword_clash@.7"]]},
	lov_titanov = {n = "Копьё на титана", w = 460, late = 180, k = [["pike", 0], ["wave", 0, "wave_dust"], ["fx", 0, "star_gold"], ["quake", 0, 22], ["fx", 200, "jaws_big", 1, 0, 26]]},
	lov_brakoner = {n = "Из засады", w = 240, push = 1.5, size = 0.9, k = [["ghosts", -200, 320], ["fx", 0, "slash_green"], ["fx", 110, "slash_steel", -1], ["snd", 110, "light_steel"]]},
	lov_setochnik = {n = "Трезубец глубин", w = 380, k = [["fx", 0, "claws_aqua"], ["fx", 90, "claws_aqua", -1], ["loop", 40, "twist_aqua", 640], ["fx", 160, "star_aqua"], ["snd", 60, "sword_clash@1.1"]]},
	ce_poslushnik = {n = "Лбом", w = 140, calm = 1, push = 1.3, k = [["fx", 0, "spark_gold"], ["fling", 0, "nudge", 320], ["snd", 0, "wood_hit@.7+blunt_hit"]]},
	ce_khramovnik = {n = "Булавой снизу", w = 180, calm = 1, push = 1.2, k = [["fx", 0, "spark_steel", 1, 4, -10], ["fling", 0, "hop", 360], ["snd", 0, "blunt_hit@.7+armor_hit*.5"]]},
	ce_rytsar_ordena = {n = "Крест ордена", w = 240, calm = 1, k = [["fx", -20, "spark_steel"], ["fx", 250, "cutx"], ["fling", 250, "nudge", 340], ["snd", 250, "sword_clash@.9"]]},
	ce_paladin = {n = "Удар щитом", w = 320, push = 1.4, k = [["fx", 0, "star_gold"], ["fx", 0, "puff", 1, 0, 26], ["fling", 0, "back", 480], ["quake", 0, 5], ["snd", 0, "armor_hit@.7+gold_hit*.6@.8"]]},
	ce_svyatoy_voitel = {n = "Суд небес", w = 420, push = 1.8, k = [["fx", -50, "slash_gold", 1, 0, 0, 0.25], ["beam", -60, 620], ["fx", 0, "star_gold"], ["wave", 0, "wave_gold"], ["wave", 110, "wave_dust"], ["quake", 0, 22], ["snd", 0, "armor_hit@.6+gold_hit@.7"]]},
	ce_zashchitnik_very = {n = "Из-под щита", w = 320, push = 1.3, k = [["fx", 0, "star_steel", 1, 4, -8], ["fx", 0, "puff", 1, 0, 26], ["fling", 0, "trip", 460], ["quake", 0, 5], ["snd", 0, "armor_hit@.6+blunt_hit@.7"]]},
	ce_okhotnik_na_vedm = {n = "Серебряный кол", w = 240, calm = 1, push = 1.2, k = [["fx", 0, "spark_steel"], ["fx", 120, "spark_steel", -1, 6, -10], ["fling", 0, "nudge", 360], ["snd", 0, "light_steel@.8+blunt_hit@1.2"]]},
	ce_inkvizitor = {n = "Кольцо костра", w = 320, cast = 620, k = [["ringfire", 0], ["fx", 0, "burst"], ["burn", 60], ["quake", 0, 5], ["snd", -560, "fire_hit*.7@.8"], ["snd", 0, "fire_hit@.7"]]},
	ce_velikiy_inkvizitor = {n = "Горящий крест", w = 420, cast = 640, k = [["firepath", 0], ["holy", -455, "firecross", 1090, 0], ["wave", -300, "wave_dust"], ["fx", 0, "star_fire"], ["burn", 60], ["quake", -300, 12], ["quake", 0, 20], ["snd", -560, "fire_hit*.7"], ["snd", -300, "stone_hit@.6"], ["snd", 0, "fire_hit@.6"]]},
	ce_lekar = {n = "Полной сумкой", w = 170, calm = 1, push = 1.2, k = [["fx", 0, "spark_aqua", 1, 0, -8], ["fling", 0, "nudge", 340], ["snd", 0, "blunt_hit+sword_clash*.4@2"]]},
	ce_tselitel = {n = "Полуденный свет", w = 260, calm = 1, k = [["fx", 0, "spark_gold"], ["fx", 130, "spark_gold", -1, -8, -12], ["snd", 0, "gold_hit*.8@1.3"]]},
	ce_svyashchennik = {n = "Архангел", w = 320, cast = 560, k = [["archangel", 0], ["fx", 0, "star_gold"], ["snd", -480, "wings@.8"], ["snd", 0, "armor_hit@.8+gold_hit@1.2"]]},
	ce_svyatitel = {n = "Серафим", w = 400, cast = 500, k = [["holy", -455, "seraph", 900, 0], ["beam", -20, 700], ["fx", 0, "star_gold"], ["fx", 140, "star_fire"], ["wave", 0, "wave_gold"], ["quake", 0, 14], ["snd", -440, "wings@.7+gold_hit*.5@1.5"], ["snd", 0, "fire_hit*.8@1.2+gold_hit@.8"]]},
	ce_travnik = {n = "Царь-гриб", w = 300, cast = 420, k = [["holy", -230, "kingcap", 1070, 4], ["fling", 0, "trip", 560], ["spores", 40], ["wave", -200, "wave_dust"], ["quake", 0, 5], ["snd", -220, "stone_hit*.6@1.4"], ["snd", 0, "wood_hit@.6"]]},
	ce_zvonar = {n = "Звон под подбородок", w = 180, calm = 1, push = 1.2, k = [["fx", 0, "spark_gold", 1, 4, -10], ["fx", 90, "note_gold", 1, 14, -26], ["fling", 0, "hop", 340], ["snd", 0, "gold_hit@1.3+blunt_hit"]]},
	ce_nabatchik = {n = "Набат в упор", w = 260, calm = 1, k = [["fx", 0, "spark_gold"], ["fx", 90, "spark_gold", -1, 8, -14], ["fx", 60, "note_gold", 1, 18, -28], ["fling", 0, "nudge", 420], ["snd", 0, "gold_hit@.6+gold_heavy*.7@.6"]]},
	ce_master_kolokolov = {n = "Колокол с неба", w = 320, k = [["belldrop", 0], ["wave", 0, "wave_dust"], ["toll", 60, 2], ["quake", 0, 12], ["snd", 0, "gold_heavy@.5+giant*.5"], ["snd", 260, "gold_hit*.6@.6"]]},
	ce_pevchiy = {n = "Высокая нота", w = 260, calm = 1, k = [["fx", 40, "spark_aqua", 1, 0, -6], ["snd", 0, "gold_hit@1.9"]]},
	ce_regent_khora = {n = "Хор святых", w = 340, k = [["saints", 0, 1000, 3], ["toll", 0, 2], ["fx", 0, "star_gold"], ["snd", 0, "gold_hit@.9"], ["snd", 130, "gold_hit*.8@1.13"], ["snd", 260, "gold_hit*.8@1.35"]]},
	hero_mag = {n = "Полный оборот", w = 260, size = 0.85, k = [["fx", 0, "star_aqua"], ["wave", 0, "wave_dust"], ["fling", 0, "nudge", 380], ["snd", 0, "blunt_hit@.8+gold_hit*.6@1.6"]]},
	hero_paladin = {n = "Крест паладина", w = 260, size = 0.85, k = [["fx", 0, "cross_gold"], ["fx", 90, "star_gold"], ["fling", 0, "nudge", 360], ["snd", 0, "sword_clash@.9"]]},
	hero_luchnik = {n = "Меткий выстрел", w = 320, size = 0.8, shot = {fast = 1.8, flat = 1, trail = "fff0b0", big = 1.2}, k = [["aim", -420], ["fx", 0, "star_gold"], ["fling", 0, "nudge", 340]]},
	hero_skelet = {n = "Две зарубки", w = 260, size = 0.85, k = [["fx", 0, "cross_steel"], ["fx", 90, "star_soul"], ["fling", 0, "nudge", 360], ["snd", 0, "sword_clash@.7"]]},
}

static var more := {}
## все критические удары: свои и те, что пришли со страницы «Тест способностей» (data/crits.json)
static func all() -> Dictionary:
	if more.is_empty():
		more = LIST.merged(D.js("crits.json"), true)
	return more
## hero_mag_2 — тот же герой с другой способностью
static func key(id: String) -> String:
	return id.left(id.rfind("_")) if id.begins_with("hero_") and id.right(1).is_valid_int() else id

static func can(b: Battle, e: Battle.F, A: Dictionary) -> bool:
	return all().has(key(e.id)) and (A.is_empty() or A.R.get("strike", 0) and not A.has("area") and A.aim != "around")

## что происходит в миг удара T по цели q
static func go(b: Battle, e: Battle.F, q: Battle.F, T: float) -> void:
	var P: Dictionary = all()[key(e.id)]
	var taped: bool = P.k.size() > 0 and P.k[0][0] == "rec"  # всё, что видно, уже записано
	if taped:
		if key(e.id) == "hero_mag_prostranstvo":  # какие клетки рядом свободны и из чего они, запись не знает
			Storm.three(b, e, q, T)
		else:
			Hero.play(b, "crit:" + key(e.id), e, b.xy(q.c) - b.xy(e.c), T)
		if key(e.id) == "hero_mag_okean" and not b.fast:  # столб воды не записать картинками: он живой
			after(b, T, func(): Sea.geyser(b, b.xy(q.c) + Vector2(0, 4), 1080, 92))
		var own: bool = P.k.any(func(z): return z[0] == "fling")
		for z in Hero.rec("crit:" + key(e.id) + "|0").get("ev", []) if not b.fast else []:  # врага подбрасывает или трясёт
			after(b, T + z[0], func():
				if q.dead:
					return
				if z[1] == "air":
					q.h.air = [b.clk, float(z[3]), float(z[2])]
				elif not own:
					q.fling = {k = z[2], t = b.clk, ms = float(z[3]), v = (b.xy(e.c) - b.xy(q.c)).normalized()})
	b.float_(q, "Критический удар", D.GOLD)
	b.floats[-1].big = 1
	b.floats[-1].t = maxf(b.clk, T - 60)
	var mid: Vector2 = b.xy(q.c) - Vector2(0, 26)
	for z in P.k:
		if taped and not z[0] in ["snd", "quake", "fling", "burn", "more"]:
			continue
		var t: float = maxf(b.clk, T + z[1])
		match z[0]:
			"fx", "loop", "wave":
				var f: int = e.f
				var o := Vector2.ZERO
				var g := {kind = "crit", n = z[2], c = q.c, z = 6.0, t = t, rot = 0.0, s = P.get("size", 1.0)}
				if z[0] == "fx":
					f *= z[3] if z.size() > 3 else 1
					o = Vector2(z[4] * e.f if z.size() > 4 else 0, z[5] if z.size() > 5 else 0)
					g.rot = (z[6] if z.size() > 6 else 0.0) * f
				elif z[0] == "loop":
					o.y = 32
					g.ms = float(z[3])
				else:
					o.y = 26
					g.z = -8.0
				b.fx.append(g.merged({p = mid + o, f = f, ms = g.get("ms", 0.0) if g.has("ms") else b.fxd[z[2]].at.size() * 1000.0 / b.fxd[z[2]].fps}))
			"snd":
				b._later(t - b.clk, b.body(q, 0) if z[2] == "wolf" else z[2])
			"quake":
				after(b, t, func(): b.quake(q.c, z[2], true))
			"burn":
				after(b, t, func(): if not q.dead: b.add_st(q, [["fire", 1, {burn = 1}]], e))
			"beast":
				beast(b, e, q, z[2], z[3], z[4] if z.size() > 4 else 0, T + z[1])
			"bird":
				b.fx.append({kind = "bird", row = z[2], side = z[3] * e.f, c = q.c, z = 40.0, p0 = b.pos_of(e) + perch(b, e, T + z[1] - 460), p1 = mid, t = T + z[1] - 460, hit = 460.0, ms = 980.0})
				e.flew = Vector2(minf(e.flew.x, T + z[1] - 460) if e.flew.y > b.clk else T + z[1] - 460, T + z[1] + 620)
				b._later(maxf(0, T + z[1] - 380 - b.clk), "wings*.8@1.2+hawk*.6")
			"drake":
				b.fx.append({kind = "drakelet", c = q.c, z = 40.0, p0 = b.pos_of(e) + perch(b, e, T - 560), p1 = b.xy(q.c) + Vector2(-52 * e.f, -66), q1 = mid + Vector2(0, 8), t = T - 560, ms = 1500.0, f = e.f})
				e.flew = Vector2(T - 560, T + 900)
				b._later(maxf(0, T - 120 - b.clk), "roar_hydra*.8@1.5+fire_hit@.8")
			"fling":
				q.fling = {k = z[2], t = t, ms = float(z[3]), v = (b.xy(e.c) - b.xy(q.c)).normalized()}
			"more":
				var s0: Dictionary = b.shots[-1] if b.shots.size() else {}
				if s0.size():
					for i in int(z[2]):
						b.shots.append(s0.merged({t = s0.t + (z[3] if z.size() > 3 else 130.0) * (i + 1), p0 = s0.p0 + Vector2(0, 5 - 9 * i), p1 = s0.p1 + Vector2(-7 + 14 * i, 5)}, true))
			"rain", "hail":
				for i in int(z[2]):
					var a: float = i * TAU / z[2] + 0.4
					var o := Vector2(cos(a) * (12 + i % 3 * 12), sin(a) * (6 + i % 3 * 5)) + Vector2(0, 22)
					b.fx.append({kind = "fall", n = "shaft" if z[0] == "rain" else "rock_stone", c = q.c, z = o.y - 20, p = mid + o, t = t + i * 46.0 - 200, drop = 200.0, ms = 620.0})
					b._later(maxf(0, t + i * 46.0 - b.clk), "arrow_impact*.6" if z[0] == "rain" else "stone_hit*.6@1.3")
			"meteor":
				b.fx.append({kind = "fall", n = z[2], c = q.c, z = 40.0, p = mid + Vector2(0, 8), t = T - 430, drop = 430.0, ms = 450.0, slant = -90.0 * e.f})
				b._later(maxf(0, T - b.clk), "giant+stone_hit@.6")
			"pike":
				b.fx.append({kind = "fall", n = "pike", c = q.c, z = 12.0, p = mid + Vector2(0, 26), t = T - 190, drop = 190.0, ms = 900.0})
				b._later(maxf(0, T - b.clk), "armor_hit@.6")
			"saw":
				b.fx.append({kind = "saw", id = e.id, c = q.c, z = 40.0, p = mid, t = t, ms = float(z[2]), k = z[3]})
			"snip":
				for i in [-1, 1]:
					b.fx.append({kind = "snip", id = e.id, c = q.c, z = 40.0, p = mid, side = i, t = T + z[1], ms = float(z[2])})
			"aim":
				b.fx.append({kind = "aim", c = q.c, z = 40.0, p = mid + Vector2(0, -8), t = T + z[1], ms = 420.0})
			"ghosts":
				ghosts(b, e, T + z[1], z[2])
			_:
				Holy.go(b, e, q, z, T)

static func after(b: Battle, t: float, f: Callable) -> void:
	await b.until(t)
	f.call()

## зверь выбегает из-за хозяина или навстречу, кусает в миг T и убегает
static func beast(b: Battle, e: Battle.F, q: Battle.F, id: String, side: int, dy: float, T: float) -> void:
	var w: int = side * e.f
	var far: Vector2 = b.xy(q.c) + Vector2(150 * w, 8 + dy) if side > 0 else b.pos_of(e) + Vector2(-60 * e.f, 10 + dy)
	var near: Vector2 = b.xy(q.c) + Vector2(34 * w, 5 + dy * 0.4)
	b.fx.append({kind = "beast", id = id, c = q.c, z = 20.0 + dy, p0 = far, p1 = near, p2 = b.xy(q.c) + Vector2(-130 * w, 12 + dy), f = -w, t = T - 520, bite = 520.0, ms = 1150.0})
	b._later(maxf(0, T - 160 - b.clk), b.D_body(id))

static func ghosts(b: Battle, e: Battle.F, t: float, ms: float) -> void:
	await b.until(t)
	var end: float = b.clk + ms
	while b.clk < end and not e.dead:
		b.fx.append({kind = "ghost", e = e, c = e.c, z = -14.0, p = b.pos_of(e), an = e.an, i = int((b.clk - e.t0) * b.fps_of(e, e.an) / 1000.0), t = b.clk, ms = 260.0, f = e.f})
		await b.wait(45)

## сдвиг цели, которую дёрнули, подняли или закрутили
static func fling(g: Dictionary, clk: float) -> Vector2:
	var u: float = (clk - g.t) / g.ms
	if u < 0 or u >= 1:
		return Vector2.ZERO
	match g.k:
		"trip":  # подбросило и уронило в сторону рывка
			return g.v * 20.0 * sin(PI * u) + Vector2(0, -26.0 * sin(PI * minf(1, u * 2)))
		"spin":
			return Vector2(sin(u * TAU * 3) * 11, -20.0 * sin(PI * u))
		"drag":
			return Vector2(sin(u * TAU) * 30, (1 - cos(u * TAU)) * 9 - 5 * absf(sin(u * TAU * 3)))
		"lift":  # взлетел дугой и грохнулся
			return g.v * 16.0 * sin(PI * u) + Vector2(0, -74.0 * sin(PI * pow(u, 0.72)))
	return Holy.fling(g, u)

## откуда срывается питомец: где он нарисован на этом кадре удара
static func perch(b: Battle, e: Battle.F, t: float) -> Vector2:
	var l: Array = e.u.sp.get("perch", [])
	var v: Array = l[clampi(int((t - e.t0) * b.fps_of(e, "crit") / 1000.0), 0, l.size() - 1)] if e.an == "crit" and l.size() else [-16, -44]
	return Vector2(v[0] * e.f, v[1])

static var bare: Texture2D
static var bare_n := {}
## питомец улетел с плеча: хозяин стоит без него, art/bare.png
static func alone(b: Battle, e: Battle.F, p: Vector2, k: float, col: Color) -> bool:
	if bare == null:
		bare = load("res://art/bare.png")
		bare_n = JSON.parse_string(FileAccess.get_file_as_string("res://data/bare.json"))
	if not bare_n.has(e.id):
		return false
	if e.an == "crit" and e.u.sp.an.has("crit_bare"):  # бьёт своим критом, только без питомца
		var A: Array = e.u.sp.anims.crit_bare
		var t: float = b.clk - e.t0
		var z: float = e.pause_at * 1000.0 / A[0]
		if e.pause > 0 and t > z:
			t = maxf(z + 1, t - e.pause)
		if t * A[0] / 1000.0 < e.u.sp.an.crit_bare.size():
			D.frame(b, e.id, "crit_bare", int(t * A[0] / 1000.0), p, k, e.f < 0, col)
			return true
	var n: int = D.units[e.id].sp.an.idle.size()
	var i: int = int((Time.get_ticks_msec() / 1000.0 + e.seed) * D.units[e.id].sp.anims.idle[0]) % n
	D.region(b, bare, Rect2(p.x - (84 if e.f < 0 else 76) * k, p.y - 108 * k, 160 * k, 160 * k), Rect2(i * 160, int(bare_n[e.id + "_empty" if b.shots.any(func(s): return s.id == e.id and s.kind in ["loop", "back"] and b.clk < s.t + s.ms * (2 if s.kind == "loop" else 1)) and bare_n.has(e.id + "_empty") else e.id]) * 160, 160, 160), col, e.f < 0)
	return true

static var birds: Texture2D
static func bird(b: Battle, row: int, i: int, p: Vector2, f: int, rot := 0.0, a := 1.0) -> void:
	if birds == null:
		birds = load("res://art/birds.png")
	b.draw_set_transform(p.round(), rot * f, Vector2(f, 1))
	b.draw_texture_rect_region(birds, Rect2(-32, -32, 64, 64), Rect2(i * 64, row * 64, 64, 64), Color(1, 1, 1, a))
	b.draw_set_transform(Vector2.ZERO)

static func shade(b: Battle, p: Vector2, r: float) -> void:
	b.draw_set_transform(p.round(), 0, Vector2(1, 0.4))
	b.draw_circle(Vector2.ZERO, r, Color(0, 0, 0, 0.3))
	b.draw_set_transform(Vector2.ZERO)

static func draw(b: Battle, g: Dictionary) -> void:
	var t: float = b.clk - g.t
	if t < 0 or t > g.ms:
		return
	var u: float = t / g.ms
	match g.kind:
		"crit":
			var m: Dictionary = b.fxd[g.n]
			b.draw_set_transform(g.p.round(), g.rot, Vector2(g.f, 1) * g.get("s", 1.0))
			b.fx_at(b, g.n, int(t * m.fps / 1000.0), Vector2.ZERO, Color(1, 1, 1, clampf((1 - u) * 5, 0, 1)), true)
			b.draw_set_transform(Vector2.ZERO)
		"beast":
			var sp: Dictionary = D.units[g.id].sp
			var fps: float = sp.anims.attack_side[0]
			var land: float = g.bite - (sp.anims.attack_side[2] + 0.3) * 1000.0 / fps
			var a: float = clampf(minf(t / 120.0, (g.ms - t) / 200.0), 0, 1)
			var p: Vector2 = g.p0.lerp(g.p1, smoothstep(0.0, 1.0, minf(1, t / g.bite))) if t < g.bite + 170 else g.p1.lerp(g.p2, (t - g.bite - 170) / (g.ms - g.bite - 170))
			var bite: bool = t > land and t < g.bite + 170
			shade(b, p, 17)
			D.frame(b, g.id, "attack_side" if bite else "walk", int((t - land) * fps / 1000.0) if bite else int(t / 55.0) % sp.an.walk.size(), p.round(), sp.scale, g.f < 0, Color(1, 1, 1, a))
		"bird":  # снялся, набрал высоту, сложил крылья и ударил, ушёл вверх
			var top: Vector2 = g.p1 + Vector2(62 * g.side, -84)
			var v: float = g.hit
			var f: int = -g.side
			if t < v * 0.62:
				var k: float = t / (v * 0.62)
				bird(b, g.row, int(t / 60.0) % 6, g.p0.lerp(top, smoothstep(0.0, 1.0, k)) + Vector2(0, -26 * sin(PI * k)), signi(int(top.x - g.p0.x)) if absf(top.x - g.p0.x) > 6 else f)
			elif t < v:
				var k: float = (t - v * 0.62) / (v * 0.38)
				bird(b, g.row, 6, top.lerp(g.p1 + Vector2(10 * g.side, -8), k * k), f, 0.7)
			elif t < v + 130:
				bird(b, g.row, 7, g.p1 + Vector2(10 * g.side, -8), f)
			else:
				var k: float = (t - v - 130) / (g.ms - v - 130)
				bird(b, g.row, int(t / 55.0) % 6, g.p1 + Vector2(10 * g.side, -8) + Vector2(-150 * g.side * k, -110 * k), f, -0.3, clampf((1 - k) * 3, 0, 1))
		"drakelet":  # поднялся над хозяином, вдохнул и дохнул огнём
			var p: Vector2 = g.p0.lerp(g.p1, smoothstep(0.0, 1.0, clampf(t / 400.0, 0, 1))) + Vector2(0, sin(t / 90.0) * 2)
			var a := 1.0
			if t > 1120:
				var k: float = (t - 1120) / (g.ms - 1120)
				p = g.p1.lerp(g.p0, smoothstep(0.0, 1.0, k))
				a = clampf((1 - k) * 4, 0, 1)
			var fire: bool = t > 520 and t < 1060
			bird(b, 2, 6 if t > 380 and t <= 520 else 7 if fire else int(t / 70.0) % 6, p, g.f if t < 1120 else -g.f, 0.0, a)
			if fire:
				var m: Vector2 = p + Vector2(19 * g.f, 0)
				var d: Vector2 = g.q1 - m
				for i in 15:
					var k: float = fposmod(i / 15.0 + t / 300.0, 1.0)
					if k * 240.0 > t - 520:
						continue
					var o: Vector2 = d.orthogonal().normalized() * sin(i * 2.7 + t * 0.02) * 9.0 * k
					b.fx_at(b, "fire_s" if k < 0.35 else "fire_n" if k < 0.75 else "fire_m", int(t / 70.0) + i, m + d * k + o + Vector2(0, 8 + 8 * k), Color(1, 1, 1, clampf((1060 - t) / 120.0, 0, 1)))
		"fall":
			var k: float = clampf(t / g.drop, 0, 1)
			var p: Vector2 = g.p + Vector2(g.get("slant", 0.0) * (1 - k), -270.0 * (1 - k * k))
			var a: float = clampf(minf(t / 60.0, (g.ms - t) / 160.0), 0, 1)
			if k < 1:
				shade(b, g.p + Vector2(0, 6), 5 + 12 * k)
			b.fx_at(b, g.n, int(t / 60.0) if k < 1 else 0, p, Color(1, 1, 1, a))
		"saw":
			for i in 3:
				b.draw_circle(g.p.round(), 26.0 * g.k * (1 - i * 0.2), Color(1, 1, 1, 0.07))
			b.draw_set_transform(g.p + Vector2(cos(t * 0.02) * 5, sin(t * 0.027) * 4), t * 0.045, Vector2.ONE * g.k)
			D.frame(b, g.id, "arrow", 0, Vector2.ZERO, 1.0, false, Color(1, 1, 1, clampf((1 - u) * 5, 0, 1)))
			b.draw_set_transform(Vector2.ZERO)
			for i in 6:  # искры
				var v := Vector2.from_angle(i * 1.05 + int(t / 60.0) * 0.8)
				b.draw_rect(Rect2((g.p + v * (12 + fmod(t * 0.2 + i * 9, 30.0))).round(), Vector2(3, 3)), Color("fff2c0"))
		"snip":
			b.draw_set_transform(g.p + Vector2(74 * g.side * (1 - u * u), -8 * sin(PI * u)), g.side * (1.2 - 1.6 * u) , Vector2(-g.side * 1.35, 1.35))
			D.frame(b, g.id, "arrow", 0, Vector2.ZERO, 1.0)
			b.draw_set_transform(Vector2.ZERO)
		"aim":
			var r := 34.0 - 20.0 * u
			for i in 4:
				var v := Vector2.from_angle(i * PI / 2 + u * 1.5)
				for w in [[7.0, Color("16182c")], [3.0, Color("ff5a4a")]]:
					b.draw_line((g.p + v * r).round(), (g.p + v * (r + 11)).round(), w[1], w[0])
			b.draw_rect(Rect2(g.p.round() - Vector2(2, 2), Vector2(4, 4)), Color("ff5a4a"))
		"hover":  # ястреб кружит над местом кругами и падает вниз
			var up: float = 460.0
			var at := func(z: float) -> Vector2:
				var w: float = g.turn + z * 0.0075
				return g.p1 + Vector2(cos(w) * g.r, -62 + sin(w) * g.r * 0.36)
			if t < g.hit:
				shade(b, g.p1 + Vector2(cos(g.turn + t * 0.0075) * g.r, 26 + sin(g.turn + t * 0.0075) * g.r * 0.36), 11)
			if t < g.hit - 190:
				var p: Vector2 = at.call(t)
				var v: Vector2 = at.call(t + 30) - p
				if t < up:
					var q: Vector2 = g.p0.lerp(at.call(up), smoothstep(0.0, 1.0, t / up)) + Vector2(0, -22 * sin(PI * t / up))
					v = at.call(up) - g.p0
					p = q
				bird(b, g.row, int(t / 65.0) % 6, p, 1 if v.x >= 0 else -1)
			elif t < g.hit:
				var k: float = (t - g.hit + 190) / 190.0
				var p: Vector2 = at.call(g.hit - 190)
				bird(b, g.row, 6, p.lerp(g.p1 + Vector2(0, -6), k * k), 1 if p.x < g.p1.x else -1, 0.7)
			elif t < g.hit + 150:
				bird(b, g.row, 7, g.p1 + Vector2(0, -8), g.f)
			else:
				var k: float = (t - g.hit - 150) / (g.ms - g.hit - 150)
				bird(b, g.row, int(t / 60.0) % 6, (g.p1 + Vector2(0, -8)).lerp(g.p0, smoothstep(0.0, 1.0, k)) + Vector2(0, -40 * sin(PI * k)), 1 if g.p0.x > g.p1.x else -1, 0.0, clampf((1 - k) * 6, 0, 1))
		"ghost":
			D.frame(b, g.e.id, g.an, g.i, g.p.round(), g.e.u.sp.scale, g.f < 0, Color(1.2, 1.0, 0.8, 0.42 * (1 - u)))
		"glint":  # сила копится на оружии
			for i in 7:
				var k: float = fposmod(u * 1.6 + i / 7.0, 1.0)
				var v := Vector2.from_angle(i * 0.9 + 0.4) * 34.0 * (1 - k)
				b.draw_rect(Rect2((g.p + v).round() - Vector2(1, 1), Vector2(3, 3)), Color("fff2b0", k))
			b.fx_at(b, "star_gold", 0 if u < 0.8 else 1, g.p, Color(1, 1, 1, 0.55 + 0.45 * u))
