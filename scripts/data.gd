extends Node
## Все данные и картинки игры. Готовит их tools/export.py из проекта znamena-severa-units.

const VERSION := "1.9.22"
const INK := Color("100e20")
const CREAM := Color("fff0cc")
const GOLD := Color("ffd464")
const DIM := Color("c9bfd2")
const RED := Color("ff8f7a")
const GREEN := Color("9be88a")
const BLUE := Color("9ad0ff")
const BROWN := Color("4a2c26")
const NEED := {-1: 5, 0: 10, 1: 30, 2: 60, 3: 120}  # сколько опыта до следующего тира
const TIERS := ["", "I", "II", "III", "IV"]
const HEROES := ["sorcerer", "church", "archer", "skeleton"]

var units := {}
var kids := {}
var titles := {}
var sound := {}
var ui := {}
var land := {}
var glow := {}  # огни построек долины: где, радиус, тёплый или голубой (tools/land.py)
var things := {}  # предметы поля боя
var abi := {}
var traps := {}
var roots := {}
var font: FontFile
var title: FontFile
var t_ui: Texture2D
var t_land: Texture2D
var t_abi: Texture2D
var t_field: Texture2D
var t_pic: Texture2D
var t_trap: Texture2D
var cache := {}

func js(path: String) -> Variant:
	return JSON.parse_string(FileAccess.get_file_as_string("res://data/" + path))

func _ready() -> void:
	var d: Dictionary = js("units.json")
	units = d.units
	titles = d.titles
	sound = d.sound
	ui = js("ui.json")
	land = js("land.json")
	glow = js("vale.json")
	things = js("field.json")
	abi = js("abicons.json")
	traps = js("traps.json")
	for id in units:
		var u: Dictionary = units[id]
		u.tier = int(u.tier)
		for k in ["hp", "atk", "def", "ini", "agi", "move", "range", "hire", "pay"]:
			u[k] = int(u[k]) if u[k] != null else 35 + 90 * maxi(0, int(u.tier))
		if u.parent == null:
			roots.get_or_add(u.tree, []).append(id)
		else:
			kids.get_or_add(u.parent, []).append(id)
	font = load("res://art/font.fnt")
	title = load("res://art/title.fnt")
	for f in [font, title]:
		f.fixed_size_scale_mode = TextServer.FIXED_SIZE_SCALE_ENABLED
	t_ui = load("res://art/ui.png")
	t_land = load("res://art/land.png")
	t_field = load("res://art/field.png")
	t_abi = load("res://art/abicons.png")
	t_pic = load("res://art/portraits.png")
	t_trap = load("res://art/traps.png")

func tex(id: String) -> Texture2D:
	if not cache.has(id):
		cache[id] = load("res://art/units/%s.png" % units[id].get("art", id))
	return cache[id]

func kids_of(id: String) -> Array:
	return kids.get(id, [])

## сколько ещё ступеней вырастает из бойца
func depth(id: String) -> int:
	var m := 0
	for k in kids_of(id):
		m = maxi(m, 1 + depth(k))
	return m

## тир бойца или уровень героя
func rank(u: Dictionary) -> String:
	if u.branch == "hero":
		return "уровень %d" % (u.tier + 1)
	return "тир " + TIERS[u.tier] if u.tier > 0 else "новобранец"

func family(id: String) -> String:
	return units[id].tree

# ---------------------------------------------------------------- рисование
func region(ci: CanvasItem, t: Texture2D, r: Rect2, src: Rect2, col := Color.WHITE, flip := false) -> void:
	if flip:
		ci.draw_texture_rect_region(t, Rect2(r.position, Vector2(-r.size.x, r.size.y)), src, col)
	else:
		ci.draw_texture_rect_region(t, r, src, col)

func spr(ci: CanvasItem, name: String, x: float, y: float, k := 1.0, col := Color.WHITE) -> void:
	var a: Array = ui[name]
	ci.draw_texture_rect_region(t_ui, Rect2(x, y, a[2] * k, a[3] * k), Rect2(a[0], a[1], a[2], a[3]), col)

## значок по центру точки
func ico(ci: CanvasItem, name: String, x: float, y: float, k := 1.0, col := Color.WHITE) -> void:
	if ui.has("x_" + name) and (k >= 0.85 or not ui.has("s_" + name)):  # нарисован вдвое подробнее
		var b: Array = ui["x_" + name]
		spr(ci, "x_" + name, roundf(x - b[2] / 4.0), roundf(y - b[3] / 4.0), 0.5, col)
		return
	var n = icn(name, k)
	if n[0] != "i" or k >= 0.85 and k < 1.1:
		k = 1.0  # точка в точку, без сжатия
	var a: Array = ui[n]
	spr(ci, n, roundf(x - a[2] * k / 2), roundf(y - a[3] * k / 2), k, col)
## ширина значка на экране
func icw(name: String, k := 1.0) -> float:
	if ui.has("x_" + name) and (k >= 0.85 or not ui.has("s_" + name)):
		return ui["x_" + name][2] / 2.0
	var n := icn(name, k)
	return ui[n][2] * (k if n[0] == "i" else 1.0)
## маленький значок вместо сжатого, если он нарисован
func icn(name: String, k := 1.0) -> String:
	return "s_" + name if k < 0.85 and ui.has("s_" + name) else "i_" + name

## растяжимая рамка: углы не тянутся, середина повторяется
## Собирается один раз в свою картинку и дальше рисуется одним вызовом: так экраны не тормозят на телефоне
var frames := {}
var ui_img: Image
func nine(ci: CanvasItem, name: String, r: Rect2, col := Color.WHITE) -> void:
	var w := ceili(r.size.x)
	var h := ceili(r.size.y)
	if w <= 0 or h <= 0:
		return
	var key := "%s %d %d" % [name, w, h]
	var t: Texture2D = frames.get(key)
	if t == null:
		if frames.size() > 400:
			frames.clear()
		t = _frame9(ui[name], w, h)
		frames[key] = t
	ci.draw_texture_rect_region(t, r, Rect2(0, 0, r.size.x, r.size.y), col)
func _frame9(a: Array, w: int, h: int) -> Texture2D:
	if ui_img == null:
		ui_img = t_ui.get_image()
		if ui_img.is_compressed():
			ui_img.decompress()
		ui_img.convert(Image.FORMAT_RGBA8)
	var im := Image.create_empty(w, h, false, Image.FORMAT_RGBA8)
	var sx := [a[4], a[2] - a[4] - a[6], a[6]]
	var sy := [a[5], a[3] - a[5] - a[7], a[7]]
	var dx := [a[4], maxi(0, w - int(a[4]) - int(a[6])), a[6]]
	var dy := [a[5], maxi(0, h - int(a[5]) - int(a[7])), a[7]]
	var y0 := 0
	var v0 := int(a[1])
	for j in 3:
		var x0 := 0
		var u0 := int(a[0])
		for i in 3:
			var sw := int(sx[i])
			var sh := int(sy[j])
			var yy := 0
			while yy < int(dy[j]) and sh > 0:
				var hh := mini(sh, int(dy[j]) - yy)
				var xx := 0
				while xx < int(dx[i]) and sw > 0:
					var ww := mini(sw, int(dx[i]) - xx)
					im.blend_rect(ui_img, Rect2i(u0, v0, ww, hh), Vector2i(x0 + xx, y0 + yy))
					xx += ww
				yy += hh
			x0 += int(dx[i])
			u0 += sw
		y0 += int(dy[j])
		v0 += int(sy[j])
	return ImageTexture.create_from_image(im)

func text(ci: CanvasItem, x: float, y: float, s: String, col := CREAM, k := 1, al := 0, shade := true) -> float:
	var w = font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 10 * k).x
	if al == 1:
		x -= roundf(w / 2)
	elif al == 2:
		x -= w
	var p = Vector2(roundf(x), roundf(y) + 9 * k)
	if shade:  # тёмная обводка: читается на любом фоне
		var ink = Color(0.05, 0.03, 0.09, 0.92 * col.a)
		for o in [Vector2(k, 0), Vector2(-k, 0), Vector2(0, -k), Vector2(0, k), Vector2(k, k)]:
			ci.draw_string(font, p + o, s, HORIZONTAL_ALIGNMENT_LEFT, -1, 10 * k, ink)
	ci.draw_string(font, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, 10 * k, col)
	return w

func width(s: String, k := 1) -> float:
	return font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 10 * k).x

## разбить на строки по ширине
func lines(s: String, w: float) -> PackedStringArray:
	var out = PackedStringArray()
	for par in s.split("\n"):
		var line := ""
		for word in par.split(" "):
			var t = word if line == "" else line + " " + word
			if width(t) > w and line != "":
				out.append(line)
				line = word
			else:
				line = t
		out.append(line)
	return out

func para(ci: CanvasItem, x: float, y: float, w: float, s: String, col := CREAM, al := 0, shade := true, most := 99) -> float:
	var l = lines(s, w)
	for i in mini(l.size(), most):
		text(ci, x + (w / 2 if al == 1 else 0.0), y, l[i] + ("…" if i == most - 1 and l.size() > most else ""), col, 1, al, shade)
		y += 11
	return y

func head(ci: CanvasItem, x: float, y: float, s: String, al := 1, k := 1, col := Color.WHITE) -> void:
	var w = title.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 20 * k).x
	if al == 1:
		x -= roundf(w / 2)
	elif al == 2:
		x -= w
	ci.draw_string(title, Vector2(roundf(x), roundf(y) + 18 * k), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 20 * k, col)

func headw(s: String, k := 1) -> float:
	return title.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 20 * k).x

func land_at(ci: CanvasItem, name: String, x: float, y: float, k := 1.0, col := Color.WHITE) -> void:
	if not land.has(name):
		return
	var a: Array = land[name]
	ci.draw_texture_rect_region(t_land, Rect2(x - a[4] * k, y - a[5] * k, a[2] * k, a[3] * k), Rect2(a[0], a[1], a[2], a[3]), col)

## предмет поля боя (art/field.png), точка опоры в x, y
## x0 и x1 — оставить только часть картинки между ними (проход в скале)
func field_at(ci: CanvasItem, name: String, x: float, y: float, k := 1.0, col := Color.WHITE, x0 := -1e9, x1 := 1e9) -> void:
	var a: Array = things[name]
	var l = roundf(x) - a[4] * k
	var u = maxf(l, x0)
	var v = minf(l + a[2] * k, x1)
	if v > u:
		ci.draw_texture_rect_region(t_field, Rect2(u, roundf(y) - a[5] * k, v - u, a[3] * k), Rect2(a[0] + (u - l) / k, a[1], (v - u) / k, a[3]), col)

## насколько боец крупный по правилам. Звери нарисованы сразу большими, поэтому их scale = 1, а рост лежит в bulk
static func bulk(sp: Dictionary) -> float:
	return sp.get("bulk", sp.scale)
## множитель для меню и карты: крупный зверь там не больше остальных
func slim(id: String) -> float:
	var sp: Dictionary = units[id].sp
	return sp.scale / bulk(sp)

var cut := 1e9  # ниже этой черты боец не рисуется: он стоит в воде
## кадр бойца; p — точка на земле под ним
var little := 1.0  # в долине великанов все, кроме самих великанов, нарисованы мельче: ставит бой на время своего рисования
func frame(ci: CanvasItem, id: String, an: String, i: int, p: Vector2, k := 1.0, flip := false, col := Color.WHITE) -> void:
	var sp: Dictionary = units[id].sp
	if not sp.an.has(an):
		an = "idle"
		i = 0
	if little < 1 and an != "arrow" and not units[id].branch in GIANTS:
		k *= little
	var l: Array = sp.an[an]
	var f: Array = sp.fr[l[clampi(i, 0, l.size() - 1)]]
	var x: float = p.x + (-(f[4] + f[2]) if flip else f[4]) * k
	var h: float = minf(f[3] * k, cut - p.y - f[5] * k)
	if h > 0:
		region(ci, tex(id), Rect2(x, p.y + f[5] * k, f[2] * k, h), Rect2(f[0], f[1], f[2], h / k), col, flip)

## спокойная стойка с морганием
func idle(ci: CanvasItem, id: String, p: Vector2, k := 1.0, flip := false, col := Color.WHITE, seed := 0.0) -> void:
	var sp: Dictionary = units[id].sp
	var t = Time.get_ticks_msec() / 1000.0 + seed
	var n: int = sp.an.idle.size()
	var i = int(t * sp.anims.idle[0]) % n
	if sp.an.has("blink") and int(t / 3.7 + seed) != int((t - 0.14) / 3.7 + seed):
		frame(ci, id, "blink", 0, p, k, flip, col)
	else:
		frame(ci, id, "idle", i, p, k, flip, col)

## портрет: боец стоит в рамке целиком, а крылья, секира и туча выходят из неё вверх (tools/portraits.py)
func pic(ci: CanvasItem, id: String, r: Rect2, col := Color.WHITE, flip := false) -> void:
	var n = int(units[id].sp.pic)
	var up := r.size.y * 14 / 64
	region(ci, t_pic, Rect2(r.position - Vector2(0, up), r.size + Vector2(0, up)), Rect2(n % 17 * 64, n / 17 * 78, 64, 78), col, flip)

## портрет в рамке цвета тира
func slot(ci: CanvasItem, id: String, r: Rect2, col := Color.WHITE, frame_ := "") -> void:
	nine(ci, frame_ if frame_ != "" else "slot_%d" % clampi(units[id].tier, 0, 4), r, col)
	pic(ci, id, r.grow(-4), col)

const GIANTS := ["giant", "elder", "mammoth", "boss"]  # кого не сдвинуть, не поднять и не закрыть от его камней
func ab_icon(ci: CanvasItem, name: String, x: float, y: float, k := 1.0, col := Color.WHITE) -> void:
	var n = int(abi.get(name, 5))
	ci.draw_texture_rect_region(t_abi, Rect2(roundf(x - 8 * k), roundf(y - 8 * k), 16 * k, 16 * k), Rect2(n % 64 * 32, n / 64 * 32, 32, 32), col)
