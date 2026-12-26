extends Node2D
## Древний свиток, на котором показываются окна. Рисунки делает tools/scroll.py.
## Каждый кадр окно кладут заново: put(). Новое окно вкатывается свёрнутым и разворачивается, убранное быстро сворачивается.
## Нажатие, пока он разворачивается, раскрывает его сразу. Содержимое рисует body, ему кажется, что он рисует на обычном экране (Kit.ui)

const W := 320.0
const IN := 130.0  # вкатился
const OUT := 170.0  # свернулся
var k: Node
var book: Texture2D
var J: Dictionary
var want := {}
var last := {}
var t0 := -99999.0
var out0 := -1.0
var k0 := 1.0  # насколько был развёрнут, когда начал сворачиваться
var leaf := Node2D.new()  # лист с надписями: виден только между валиками
var lid := Node2D.new()  # валики и печать поверх листа

func _init() -> void:
	book = load("res://art/scroll.png")
	J = D.js("scroll.json")
	add_child(leaf)
	add_child(lid)
	leaf.draw.connect(_leaf)
	lid.draw.connect(_lid)
	for n in [leaf, lid]:
		n.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	visible = false

## показать окно: y и h — где лист, slow — неспешно, с чувством (описания); обычные вопросы раскрываются быстрее
func put(key: String, y: float, h: float, body: Callable, slow := true) -> void:
	want = {key = key, y = y, h = h, body = body, ms = 500.0 if slow else 260.0}
func begin() -> void:
	want = {}
func finish() -> void:
	var now := float(Time.get_ticks_msec())
	if want.size():
		if last.is_empty() or out0 >= 0 or last.key != want.key:
			if last.is_empty() or last.key != want.key or now - out0 > OUT:
				t0 = now
				Snd.rec("paper*.9@.85" if want.ms > 300 else "paper*.5@1.1")
			out0 = -1.0
		last = want
	elif last.size():
		if out0 < 0:
			k0 = open()
			out0 = now
			Snd.rec("paper*.4@1.3")
		if now - out0 > OUT:
			last = {}
			out0 = -1.0
	visible = last.size() > 0
	leaf.queue_redraw()
	lid.queue_redraw()

func ready_() -> bool:
	return last.size() > 0 and out0 < 0 and Time.get_ticks_msec() - t0 >= IN + last.ms
func skip() -> void:
	t0 = -99999.0
## развёрнут от 0 до 1
func open() -> float:
	if last.is_empty():
		return 0.0
	if out0 >= 0:
		var v := clampf((Time.get_ticks_msec() - out0) / (OUT * 0.8), 0, 1)
		return k0 * (1.0 - v * v)
	var u := clampf((Time.get_ticks_msec() - t0 - IN) / last.ms, 0, 1)
	return 1.0 - pow(1.0 - u, 2.6)
## насколько затемнить всё позади
func dim() -> float:
	return clampf((Time.get_ticks_msec() - t0) / 220.0, 0, 1)

func art(ci: CanvasItem, n: String, x: float, y: float, col := Color.WHITE) -> void:
	var a: Array = J[n]
	ci.draw_texture_rect_region(book, Rect2(x, y, a[2], a[3]), Rect2(a[0], a[1], a[2], a[3]), col)
## лист без валиков: клочок для карточки
func card(ci: CanvasItem, r: Rect2) -> void:
	var a: Array = J.card
	ci.draw_texture_rect_region(book, r, Rect2(a[0], a[1], a[2], a[3]))
## неподвижный развёрнутый свиток на экране
func flat(ci: CanvasItem, y: float, h: float, seed_ := 3) -> void:
	_sheet(ci, y, h, seed_)
	_rods(ci, y, y + h, 0, 1)

func _sheet(ci: CanvasItem, y: float, h: float, seed_: int, a := 1.0) -> void:
	var q: Array = J.sheet
	var from: float = absi(seed_) % maxi(1, int(q[3] - h)) if h < q[3] else 0.0
	var x := roundf((W - q[2]) / 2)
	while h > 0:
		var p := minf(h, q[3] - from)
		ci.draw_texture_rect_region(book, Rect2(x, y, q[2], p), Rect2(q[0], q[1] + from, q[2], p), Color(1, 1, 1, a))
		y += p
		h -= p
		from = 0.0
func _rods(ci: CanvasItem, y0: float, y1: float, thick: int, turn: int) -> void:
	art(ci, "rod%d%d" % [thick, turn % 4], 0, roundf(y0) - 13)
	art(ci, "rod%d%d" % [thick, 3 - turn % 4], 0, roundf(y1) - 13)
	art(ci, "seal", 236, roundf(y1) - 15)

func _leaf() -> void:
	if last.is_empty():
		return
	var o := open()
	var mid: float = last.y + last.h / 2
	var vis: float = roundf(last.h * o / 2) * 2
	position.y = 0.0
	if out0 < 0:  # вкатывается сверху
		var u := clampf((Time.get_ticks_msec() - t0) / IN, 0, 1)
		position.y = roundf(-90 * (1 - u) * (1 - u))
	RenderingServer.canvas_item_set_custom_rect(leaf.get_canvas_item(), true, Rect2(-600, mid - vis / 2, W + 1200, maxf(1, vis)))
	RenderingServer.canvas_item_set_clip(leaf.get_canvas_item(), true)
	if vis < 2:
		if out0 < 0:
			_wait_hit()
		return
	_sheet(leaf, last.y, last.h, hash(last.key))
	if out0 >= 0:
		return
	var n: int = k.hits.size()
	var was: Node2D = k.ui
	k.ui = leaf
	last.body.call()
	k.ui = was
	var full := ready_()
	if not full:
		k.hits.resize(n)
		_wait_hit()
		var u := clampf((Time.get_ticks_msec() - t0 - IN) / last.ms, 0, 1)
		if u < 0.8:  # чернила проступают
			_sheet(leaf, last.y, last.h, hash(last.key), 1.0 - smoothstep(0.2, 0.8, u))
func _wait_hit() -> void:
	k.hits.append({r = Rect2(-k.OX, 0, W + 2 * k.OX, k.H), fn = skip, hold = Callable(), key = Vector2(-7, -7)})

func _lid() -> void:
	if last.is_empty():
		return
	var o := open()
	var mid: float = last.y + last.h / 2
	var half: float = maxf(roundf(last.h * o / 2), 5.0)
	var thick := clampi(int((1.0 - o) * 3.6 + 0.2), 0, 3)
	lid.modulate.a = 1.0
	if out0 >= 0:
		lid.modulate.a = 1.0 - clampf((Time.get_ticks_msec() - out0 - OUT * 0.75) / (OUT * 0.25), 0, 1)
	_rods(lid, mid - half, mid + half, thick, int(half / 5.0))
