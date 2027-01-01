class_name Kit
extends Node2D
## Набор для экранов: кнопки, рамки, списки. Экран рисуется заново каждый кадр и тут же отмечает, куда можно нажать.

const W := 320.0
const Page = preload("res://scripts/scroll.gd")
var ui := Node2D.new()
var page: Page  # свиток, на котором рисуются окна
var H := 690.0
var OX := 0.0
var TOP := 0.0
var BOT := 0.0
var hits: Array = []
var down: Variant = null  # нажатая сейчас область
var down_at := Vector2.ZERO
var down_t := 0
var held := false
var moved := false
var scr := "menu"
var scroll := {}
var smax := {}
var modal := {}
var toast := ""
var toast_t := -9999
var pixel: ShaderMaterial
var now := 0.0
var fade := 0.0
var clip := Rect2()
var marks := {}  # где на этом кадре что стоит: по этому обучение находит кнопку
var tutor := Node2D.new()  # слой подсказок поверх свитка
var main_fn := Callable()  # что делает Enter на этом экране
var in_modal := false
var pc := not OS.has_feature("mobile")
var f_text: FontFile   # обычный с готовой обводкой: одно рисование вместо шести
var f_bold: FontFile   # жирный для кнопок и чисел
var f_boldp: FontFile  # он же без обводки, для пергамента
# перетаскивание: что подняли пальцем и куда это можно положить
var carry := {}  # {what, p — где палец, r — откуда, t}
var lands: Array = []  # места на этом кадре: {r, no, fn}. no(what) — почему нельзя, fn(what) — положить

func build_kit() -> void:
	pixel = ShaderMaterial.new()
	pixel.shader = load("res://shaders/pixel.gdshader")
	var l = CanvasLayer.new()
	l.layer = 5
	add_child(l)
	l.add_child(ui)
	ui.material = pixel
	ui.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	ui.draw.connect(_paint)
	page = Page.new()
	page.k = self
	page.material = pixel
	page.lid.material = pixel
	ui.add_child(page)
	tutor.material = pixel
	ui.add_child(tutor)
	tutor.draw.connect(_tutor)
	f_text = load("res://art/text.fnt")
	f_bold = load("res://art/bold.fnt")
	f_boldp = load("res://art/boldp.fnt")
	for f in [f_text, f_bold, f_boldp]:
		f.fixed_size_scale_mode = TextServer.FIXED_SIZE_SCALE_ENABLED

func measure() -> void:
	var v = get_viewport_rect().size
	H = v.y
	OX = roundf((v.x - W) / 2)
	ui.position = Vector2(OX, 0)
	if OS.has_feature("mobile"):
		var s = DisplayServer.get_display_safe_area()
		var w = DisplayServer.window_get_size()
		TOP = s.position.y * v.y / w.y
		BOT = maxf(0, (w.y - s.end.y) * v.y / w.y)

func mark(n: String, r: Rect2) -> void:
	r = r.intersection(clip)
	if r.has_area():
		marks[n] = marks[n].merge(r) if marks.has(n) else r
func _tutor() -> void:
	var u := ui
	ui = tutor
	teach_paint()
	ui = u
func teach_paint() -> void:
	pass

func _paint() -> void:
	marks.clear()
	hits.clear()
	lands.clear()
	main_fn = Callable()
	in_modal = false
	now = Time.get_ticks_msec() / 1000.0
	clip = Rect2(-OX, 0, W + 2 * OX, H)
	page.begin()
	paint()
	page.finish()
	tutor.queue_redraw()  # последним: свиток уже разложил свои кнопки
func paint() -> void:
	pass

## grab — что поднимется, если потянуть за эту область
func hit(r: Rect2, fn: Callable, hold := Callable(), grab := {}) -> bool:
	var q = r.intersection(clip)
	if q.size.x <= 0 or q.size.y <= 0:
		return false
	hits.append({r = q, fn = fn, hold = hold, key = r.position + r.size * 1000, grab = grab})
	return down != null and down.key == r.position + r.size * 1000 and not moved and carry.is_empty()
## сюда можно положить поднятое. Возвращает: 0 — палец не здесь, 1 — ляжет, -1 — нельзя
func land(r: Rect2, no: Callable, fn: Callable) -> int:
	if carry.is_empty():
		return 0
	lands.append({r = r, no = no, fn = fn})
	if not r.has_point(carry.p):
		return 0
	return 1 if no.call(carry.what) == "" else -1
func block(r: Rect2) -> void:
	hits.append({r = r, fn = Callable(), hold = Callable(), key = Vector2(-1, -1)})

func go(s: String) -> void:
	if s != scr:
		fade = 1.0
	scr = s
	scroll.erase(s)
	modal = {}
	down = null
	carry = {}
	Snd.ui("ui_tab", 0.4)
func say(s: String, bad := false) -> void:
	toast = s
	toast_t = Time.get_ticks_msec()
	if bad:
		Snd.ui("ui_error", 0.6)

func T(x: float, y: float, s: String, col := D.CREAM, k := 1, al := 0, shade := true) -> float:
	if not shade:
		return D.text(ui, x, y, s, col, k, al, false)
	var w = D.width(s, k)
	x -= roundf(w / 2) if al == 1 else w if al == 2 else 0.0
	ui.draw_string(f_text, Vector2(roundf(x), roundf(y) + 9 * k), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 10 * k, col)
	return w
func P(x: float, y: float, w: float, s: String, col := D.CREAM, al := 0, shade := true, most := 99) -> float:
	var l = D.lines(s, w)
	for i in mini(l.size(), most):
		T(x + (w / 2 if al == 1 else 0.0), y, l[i] + ("…" if i == most - 1 and l.size() > most else ""), col, 1, al, shade)
		y += 11
	return y
## жирная надпись: видна на любой кнопке. На пергаменте plain — без обводки
func B(x: float, y: float, s: String, col := D.CREAM, al := 0, plain := false) -> float:
	var w = boldw(s)
	x -= roundf(w / 2) if al == 1 else w if al == 2 else 0.0
	ui.draw_string(f_boldp if plain else f_bold, Vector2(roundf(x), roundf(y) + 11), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, col)
	return w
func boldw(s: String) -> float:
	return f_bold.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x

## кнопка: style — вид рамы и сукна (red бой, green взять, gold рост, wood дела, stone уйти, blue чудеса, scroll читать)
func btn(r: Rect2, s: String, fn: Callable, style := "wood", icon := "", on := true, big := false) -> void:
	var p := false
	if on:
		p = hit(r, fn)
	else:
		hit(r, func(): Snd.ui("ui_error", 0.5))
	if r.intersects(clip):
		marks[s if s else "i:" + icon] = r.intersection(clip)  # такая же кнопка ниже уже закрыта этой
	var c = Color.WHITE
	if on and not p and over(r):
		c = Color(1.16, 1.14, 1.08)
	D.nine(ui, "btn_" + (style if on else "dark") + ("_d" if p else ""), r, c)
	# середина лица кнопки: снизу у неё торец в три точки
	var y = r.position.y + roundf((r.size.y - 3) / 2) + (2 if p else 0)
	var k := 1.0 if big or r.size.y >= 26 else 0.75
	var iw := 0.0
	if icon:
		iw = D.icw(icon, k)
	var gap := (7.0 if big else 5.0) if icon and s else 0.0
	# самые крупные буквы, какие влезают: золотые, жирные, обычные
	var room = r.size.x - 14 - iw - gap
	var kind := 0
	var w := 0.0
	if s:
		w = D.headw(s)
		if style == "scroll" or r.size.y < 32 or not (big or r.size.x >= 200) or w > room - 8:
			kind = 1
			w = boldw(s)
			if w > room:
				kind = 2
				w = D.width(s)
	var mid = r.position.x + r.size.x / 2
	var tx = mid - w / 2
	var ix = mid - iw / 2
	if icon and s:  # надпись по середине, значок слева; не помещается — по середине стоят оба вместе
		ix = tx - gap - iw
		if ix < r.position.x + 9:
			ix = mid - (iw + gap + w) / 2
			tx = ix + iw + gap
	var side = (ix if icon and s else tx) - r.position.x
	if on and s and side > 38 and r.end.x - tx - w > 38 and D.ui.has("cap_" + style):
		for x in [r.position.x + 22, r.end.x - 22]:
			var a: Array = D.ui["cap_" + style]
			D.spr(ui, "cap_" + style, roundf(x - a[2] / 2.0), roundf(y - a[3] / 2.0), 1.0, c)
	var dull = Color.WHITE if on else Color(0.5, 0.48, 0.58)
	if icon:
		D.ico(ui, icon, ix + iw / 2, y, k, dull)
	if s == "":
		return
	match kind:
		0:
			D.head(ui, tx + w / 2, y - 11, s, 1, 1, dull)
		1:
			B(tx, y - 7, s, Color("4a2822") if style == "scroll" and on else Color("fff4d8") if on else Color("b4acbe"), 0, style == "scroll" and on)
		2:
			T(tx, y - 5, s, Color("fff4d8") if on else Color("b4acbe"))

func ibtn(x: float, y: float, w: float, icon: String, fn: Callable, style := "wood", on := true) -> void:
	btn(Rect2(x, y, w, w), "", fn, style, icon, on)
func panel(r: Rect2, n := "panel_dark") -> void:
	D.nine(ui, n, r)
## ниша под вещь: по канту и свету видно, насколько она редкая. Чудесные и легендарные мерцают
func niche(r: Rect2, id := "", col := Color.WHITE) -> void:
	var q: int = S.Items.rank(id) if S.Items.ITEMS.has(id) else 0
	if q >= 3 and col.v > 0.8:
		var a := 0.5 + 0.5 * sin(now * 2.6 + r.position.x * 0.05)
		for i in 3:
			ui.draw_rect(r.grow(3 - i), Color(S.Items.RANK_COL[q], (0.10 + 0.13 * a) * (1.0 if q == 4 else 0.6)), true)
	D.nine(ui, "cell_%d" % q if q else "cell", r, col)
	if q >= 3 and col.v > 0.8:
		var t := fposmod(now * (0.42 if q == 4 else 0.28) + r.position.x * 0.013, 1.0)  # искра бежит по канту
		for i in 6 if q == 4 else 4:
			var u := fposmod(t - i * 0.012, 1.0) * 2 * (r.size.x + r.size.y)
			var p := Vector2(u, 1) if u < r.size.x else Vector2(r.size.x - 2, u - r.size.x) if u < r.size.x + r.size.y else Vector2(2 * r.size.x + r.size.y - u, r.size.y - 2) if u < 2 * r.size.x + r.size.y else Vector2(1, 2 * (r.size.x + r.size.y) - u)
			ui.draw_rect(Rect2(r.position + p.floor(), Vector2(2, 2) if i < 2 else Vector2.ONE), Color(1, 0.98, 0.85, 1.0 - i * 0.16))
func bar(r: Rect2, k: float, n := "hp") -> void:
	D.nine(ui, "barbox", r)
	k = clampf(k, 0, 1)
	if k > 0:
		D.nine(ui, "bar_" + n, Rect2(r.position + Vector2(2, 2), Vector2(maxf(2, roundf((r.size.x - 4) * k)), r.size.y - 4)))
func back_fill(col := Color("1d1626")) -> void:
	ui.draw_rect(Rect2(-OX, 0, W + 2 * OX, H), col)

## фон экранов: тёмная бревенчатая стена
func wall_() -> void:
	back_fill()
	var y := 0.0
	var i := 0
	while y < H:
		D.nine(ui, "beam", Rect2(-OX - 4, y, W + 2 * OX + 8, 24), Color(0.36, 0.3, 0.42) if i % 2 else Color(0.33, 0.27, 0.4))
		y += 22
		i += 1
	ui.draw_rect(Rect2(-OX, 0, W + 2 * OX, H), Color(0.07, 0.05, 0.12, 0.35))
func header(s: String, back := Callable()) -> float:
	D.nine(ui, "beam", Rect2(-OX - 4, -4, W + 2 * OX + 8, TOP + 42))
	if not toasting():  # всплывшая надпись занимает место названия
		var w = D.headw(s)
		D.head(ui, clampf(W / 2, 42 + w / 2, maxf(W / 2, W - 4 - w / 2)), TOP + 7, s)
	if back.is_valid():
		ibtn(5, TOP + 3, 32, "back", back, "red")
	return TOP + 42

## прокрутка: всё, что нарисовано между begin и end, ездит вместе
func begin(key: String, r: Rect2) -> float:
	if not scroll.has(key):
		scroll[key] = 0.0
	scroll[key] = clampf(scroll[key], 0, maxf(0, smax.get(key, 0.0)))
	clip = r
	hits.append({r = r, fn = Callable(), hold = Callable(), key = Vector2(-2, -2), scroll = key})
	return r.position.y - roundf(scroll[key])
func end(key: String, y: float) -> void:
	smax[key] = y + scroll[key] - clip.end.y + 6
	clip = Rect2(-OX, 0, W + 2 * OX, H)
## закрыть то, что вылезло за список
func cover(r: Rect2, col := Color("1d1626")) -> void:
	ui.draw_rect(r, col)

func soft_close() -> void:
	if modal.get("close", true):
		modal = {}

## где всплывает надпись: на экранах с вывеской прямо на ней, чтобы не закрывать бойцов
func toast_at() -> float:
	return TOP + 56 if scr in ["map", "menu", "battle"] else TOP + 1.0
func toasting() -> bool:
	if scr == "parting":  # сцену ничего не закрывает
		return false
	return toast != "" and Time.get_ticks_msec() - toast_t < 2400
func toast_paint() -> void:
	var t = Time.get_ticks_msec() - toast_t
	if t > 2400 or toast == "" or scr == "parting" or self.get("bt") and self.bt.parting:
		return
	var l = D.lines(toast, 214)
	var w := 0.0
	for s in l:
		w = maxf(w, D.width(s))
	var big = l.size() == 1 and boldw(toast) < 224
	if big:
		w = boldw(toast)
	var h = l.size() * 11 + 17
	var y = toast_at() + maxf(0, (38 - h) / 2) - maxf(0, 1.0 - t / 160.0) * 30
	var r = Rect2(roundf(W / 2 - w / 2) - 14, roundf(y), w + 28, h)
	if r.position.x < 40 and w < 236 and not scr in ["map", "menu", "battle"]:
		r.position.x = 40  # кнопка «Назад» остаётся видна
	panel(r)
	if big:
		B(r.get_center().x, r.position.y + 7, toast, Color("ffe9a8"), 1)
	else:
		P(r.position.x + 14, r.position.y + 9, w, toast, D.CREAM, 1)

func modal_paint() -> void:
	if modal.is_empty():
		return
	in_modal = true
	clip = Rect2(-OX, 0, W + 2 * OX, H)
	hits.append({r = clip, fn = soft_close, hold = Callable(), key = Vector2(-3, -3)})
	var l = D.lines(modal.get("text", ""), 236)
	var bs: Array = modal.get("btns", [])
	var h: float = 60 + (l.size() * 11 + 6 if modal.get("text", "") else 0) + modal.get("ph", 0.0) + (bs.size() * 38 + 6 if bs.size() else 12)
	var y = roundf((H - h) / 2)
	if bs.size() and not modal.has("name"):
		main_fn = bs[clampi(modal.get("enter", 0), 0, bs.size() - 1)][1]
	var news := bs.size() < 2  # описание, а не вопрос
	page.put(str(modal.title), y, h, modal_body.bind(modal, y, h), news)
	ui.draw_rect(Rect2(-OX, 0, W + 2 * OX, H), Color(0.03, 0.02, 0.07, 0.62 * page.dim()))
func modal_body(m: Dictionary, y: float, h: float) -> void:
	var bs: Array = m.get("btns", [])
	if bs.size():  # без кнопок окно закрывает любое нажатие
		block(Rect2(12, y - 10, W - 24, h + 20))
	D.head(ui, W / 2, y + 11, m.title)
	page.art(ui, "line", 52, y + 35)
	y += 49
	if m.has("paint"):
		m.paint.call(y)
		y += m.get("ph", 0.0)
	if m.get("text", ""):
		y = P(42, y, 236, m.text, D.BROWN, 1, false) + 6
	for b in bs:
		btn(Rect2(50, y, 220, 34), b[0], b[1], b[2] if b.size() > 2 else "wood", b[3] if b.size() > 3 else "")
		y += 38

# ---------------------------------------------------------------- касания
func at_ui(p: Vector2) -> Vector2:
	return p - Vector2(OX, 0)
func find(p: Vector2) -> Variant:
	for i in range(hits.size() - 1, -1, -1):
		if hits[i].r.has_point(p):
			return hits[i]
	return null
func scroll_at(p: Vector2) -> String:
	for i in range(hits.size() - 1, -1, -1):
		if hits[i].r.has_point(p):
			if hits[i].has("scroll"):
				return hits[i].scroll
	return ""
func empty_press(_p: Vector2) -> void:
	pass
func empty_tap(_p: Vector2) -> void:
	pass
func empty_hold(_p: Vector2) -> void:
	pass
func right_tap(_p: Vector2) -> void:
	pass
func name_edit() -> bool:
	return false
## клавиши: Enter и пробел нажимают главную кнопку окна, Esc — назад
func key(k: int, echo: bool, _phys: int) -> bool:
	if echo:
		return false
	if k == KEY_ESCAPE or k == KEY_BACKSPACE:
		go_back()
		return true
	if k in [KEY_ENTER, KEY_KP_ENTER, KEY_SPACE] and main_fn.is_valid():
		Snd.tap()
		main_fn.call()
		return true
	return false
## курсор над областью и её можно нажать
func over(r: Rect2) -> bool:
	return pc and r.has_point(mouse) and (modal.is_empty() or in_modal)
func drag(_d: Vector2) -> void:
	pass
func wheel(_k: float, _p: Vector2) -> void:
	pass

const SLOP := 9.0  # меньше этого рука просто дрогнула, это всё ещё нажатие
var fingers := {}
var mouse := Vector2(-999, -999)  # где курсор: на телефоне его нет
var pan := false
var pan_at := Vector2.ZERO
var pan_moved := false
var skey := ""
func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed:
			fingers[e.index] = e.position
			if fingers.size() > 1:
				carry = {}
				moved = true
				held = true
		else:
			fingers.erase(e.index)
	if e is InputEventScreenDrag:
		if fingers.size() == 2 and fingers.has(e.index):
			var o: Vector2 = fingers[fingers.keys()[0] if fingers.keys()[1] == e.index else fingers.keys()[1]]
			var a = o.distance_to(fingers[e.index])
			var b = o.distance_to(e.position)
			if a > 10:
				wheel(b / a, (o + e.position) / 2)
		fingers[e.index] = e.position
	if e is InputEventMouseButton:
		var p = at_ui(e.position)
		if e.button_index == MOUSE_BUTTON_WHEEL_UP or e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			if e.pressed:
				var k = scroll_at(p)
				if k:
					scroll[k] = scroll.get(k, 0.0) + (-36 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 36)
				else:
					wheel(1.1 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1 / 1.1, e.position)
		elif e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed:
				down = find(p)
				down_at = p
				down_t = Time.get_ticks_msec()
				held = false
				moved = false
				skey = scroll_at(p)
				if down == null:
					down = {key = Vector2(-9, -9), fn = Callable(), hold = Callable(), empty = true}
			elif down != null:
				var d = down
				down = null
				if carry:
					put_down(p, d)
					return
				if moved or held:
					return
				if d.has("empty"):
					empty_tap(p)
				elif d.fn.is_valid():
					Snd.tap()
					d.fn.call()
		elif e.button_index in [MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE]:
			pan = e.pressed
			pan_at = p
			if not e.pressed and e.button_index == MOUSE_BUTTON_RIGHT and not pan_moved:
				right_tap(p)
			pan_moved = false
	if e is InputEventMouseMotion:
		mouse = at_ui(e.position)
		if pan:
			if mouse.distance_to(pan_at) > SLOP:
				pan_moved = true
			if pan_moved:
				drag(e.relative)
	if e is InputEventKey and e.pressed and not name_edit():
		if key(e.keycode if e.keycode else e.physical_keycode, e.echo, e.physical_keycode):
			get_viewport().set_input_as_handled()
	if e is InputEventMouseMotion and down != null:
		var p = at_ui(e.position)
		if carry:
			carry.p = p
			carry.far = carry.far or p.distance_to(down_at) > SLOP
			return
		if not moved and p.distance_to(down_at) > SLOP:
			moved = true
			var q = p - down_at
			if down.get("grab", {}) and fingers.size() < 2 and (skey == "" or absf(q.x) > absf(q.y)):
				lift(p, true)
				return
		if moved and fingers.size() < 2:
			if skey == "tape":  # лента ходов ездит вбок
				scroll[skey] = scroll.get(skey, 0.0) - e.relative.x
			elif skey:
				scroll[skey] -= e.relative.y
			elif down.has("empty") or down.has("pan"):
				drag(e.relative)
## поднять то, на чём палец
func lift(p: Vector2, far: bool) -> void:
	carry = {what = down.grab, p = p, r = down.r, t = Time.get_ticks_msec(), far = far}
	Snd.ui("ui_tab", 0.5)
## палец отпустили: положить туда, где он сейчас. Подержали и не сдвинули — это обычное нажатие
func put_down(p: Vector2, d: Dictionary) -> void:
	var c := carry
	carry = {}
	if not c.far:
		if d.fn.is_valid():
			Snd.tap()
			d.fn.call()
		return
	for i in range(lands.size() - 1, -1, -1):
		var q: Dictionary = lands[i]
		if q.r.has_point(p):
			var no: String = q.no.call(c.what)
			if no == "":
				Snd.ui("ui_tab", 0.8)
				q.fn.call(c.what)
			elif no != "-":
				say(no, true)
			return
func hold_check() -> void:
	if down != null and down.get("grab", {}) and not moved and not held and carry.is_empty() and Time.get_ticks_msec() - down_t > 230:
		lift(down_at, false)
		return
	if down != null and not moved and not held and Time.get_ticks_msec() - down_t > 420:
		if down.has("empty"):
			held = true
			empty_hold(down_at)
		elif down.hold.is_valid():
			held = true
			down.hold.call()
func _notification(w: int) -> void:
	if w == NOTIFICATION_WM_GO_BACK_REQUEST:
		go_back()
func go_back() -> void:
	pass
