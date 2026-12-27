class_name Sea
extends Node2D
## Живая вода магов: волна, её след на земле и столб. Форма считается шейдером shaders/sea.gdshader на каждом шаге, картинок нет.
## Текст шейдера общий с «Тестом способностей»: ../znamena-severa-units/art/hero/sea.glsl, в игру его кладёт tools/export.py
const STEP := 42.0  # мс между кадрами воды
const ROW := 54.0
static var grain: ImageTexture
var b: Battle
var kind := 1  # 1 волна, 2 столб
var o: Vector2  # откуда
var n := Vector2.RIGHT
var hold := 0.4
var go := 1.5
var len_ := 300.0
var wide := 88.0
var tall := 42.0
var t0 := 0.0
var was := -1
var view := SubViewport.new()  # полосы волны одна под другой
var bed := SubViewport.new()  # след на земле
var ground := Node2D.new()
var box := Rect2()
var bars: Array = []  # полоса на ряд поля: {a, r: где на поле, on, q: прямоугольник в view}
var foot := 0.0

static func noise() -> ImageTexture:
	if grain == null:
		var d := PackedByteArray()
		var k := 12345
		for i in 4096:
			k = (k * 1103515245 + 12345) & 0xffffffff
			d.append((k >> 16) & 255)
		grain = ImageTexture.create_from_image(Image.create_from_data(64, 64, false, Image.FORMAT_R8, d))
	return grain

## волна от точки a в сторону v
static func wave(b_: Battle, a: Vector2, v: Vector2, l: float, q := {}) -> void:
	var w := Sea.new()
	w.b = b_
	w.o = a.round()
	w.n = v
	w.len_ = l
	for k in q:
		w.set(k, q[k])
	w.t0 = b_.clk + q.get("late", 0.0)
	w.start()
## столб воды бьёт из точки a
static func geyser(b_: Battle, a: Vector2, ms: float, h: float) -> void:
	var w := Sea.new()
	w.b = b_
	w.kind = 2
	w.o = a.round()
	w.hold = 0.0
	w.go = ms / 1000.0
	w.wide = 17.0
	w.tall = h
	w.t0 = b_.clk
	w.start()
## через сколько мс после начала движения гребень пройдёт s
static func reach(l: float, go_: float, s: float) -> float:
	return go_ * 2000.0 * (sqrt(0.5625 + clampf(s / l, 0, 1)) - 0.75)

func paint(v: SubViewport, k: float) -> ColorRect:
	var r := ColorRect.new()
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/sea.gdshader")
	var q := {noise = noise(), kind = k, dir = n, hold = hold, go = go, len = len_, wide = wide, tall = tall, seed = foot, rows = Vector2(-9999, 9999)}
	for z in q:
		m.set_shader_parameter(z, q[z])
	r.material = m
	v.add_child(r)
	return r

func start() -> void:
	foot = float(randi() % 60)
	b.add_child(self)
	for v in [view, bed]:
		v.transparent_bg = true
		v.disable_3d = true
		v.render_target_update_mode = SubViewport.UPDATE_DISABLED
		add_child(v)
	var z0 := b.xy(Vector2i.ZERO).y
	if kind == 2:
		view.size = Vector2i(148, int(tall) + 52)
		bars = [{r = Rect2(-74, -tall - 34, 148, tall + 52), q = Rect2(0, 0, 148, tall + 52), on = true, c = paint(view, 2.0)}]
		bars[0].c.size = bars[0].q.size
		bars[0].c.material.set_shader_parameter("at", bars[0].r.position)
		b.fx.append({kind = "sea", s = self, i = 0, c = Vector2i.ZERO, z = o.y - z0 - 7, t = t0, ms = go * 1000 + 420})
		return
	var s := Vector2(-n.y, n.x)
	var e := Vector2(absf(s.x) * wide + 24, absf(s.y) * wide + 24)
	var tip := n * (len_ + 56)
	box = Rect2(Vector2(minf(0, tip.x), minf(0, tip.y)) - e - n.abs() * 44, Vector2.ZERO).expand(Vector2(maxf(0, tip.x), maxf(0, tip.y)) + e + n.abs() * 44)
	box = Rect2(box.position.floor(), box.size.ceil())
	bed.size = Vector2i(box.size)
	var p := paint(bed, 0.0)
	p.size = box.size
	p.material.set_shader_parameter("at", box.position)
	bars.append({c = p})
	var W := ceilf(2 * (absf(n.x) * 74 + e.x))
	var H := ceilf(ROW + tall * 2.1)
	var base := z0 - o.y + ROW * floorf((box.position.y - z0 + o.y) / ROW)
	var a := base + 3
	var i := 1
	while a < box.end.y:
		bars.append({a = a, on = false, r = Rect2(0, 0, W, H), q = Rect2(0, (i - 1) % 7 * H, W, H), c = paint(view, 1.0)})
		bars[i].c.visible = false
		bars[i].c.position = bars[i].q.position
		bars[i].c.size = bars[i].q.size
		bars[i].c.material.set_shader_parameter("rows", Vector2(a, a + ROW))
		b.fx.append({kind = "sea", s = self, i = i, c = Vector2i.ZERO, z = o.y + a + ROW / 2 - z0, t = t0, ms = (hold + go) * 1000 + 500})
		a += ROW
		i += 1
	view.size = Vector2i(int(W), int(H) * mini(7, i - 1))
	ground.show_behind_parent = true
	ground.draw.connect(func(): ground.draw_texture(bed.get_texture(), o + box.position))
	b.add_child(ground)

func lead(t: float) -> float:
	if t < hold:
		return 0.0
	var u := (t - hold) / go
	return len_ * (0.25 * u * u + 0.75 * u) if u < 1 else len_ + 44 * (1 - exp(-(t - hold - go) * 6))

func _process(_d: float) -> void:
	var t := b.clk - t0
	if t > (hold + go) * 1000 + (420 if kind == 2 else 2100):
		queue_free()
		ground.queue_free()
		return
	var k := int(t / STEP)
	if k == was or t < 0:
		return
	was = k
	var tt := k * STEP / 1000.0
	for z in bars:
		z.c.material.set_shader_parameter("tt", tt)
	view.render_target_update_mode = SubViewport.UPDATE_ONCE
	if kind == 2:
		return
	bed.render_target_update_mode = SubViewport.UPDATE_ONCE
	ground.queue_redraw()
	var c := n * lead(tt)
	for i in range(1, bars.size()):
		var z: Dictionary = bars[i]
		var far := absf(n.y) * 74 + absf(n.x) * wide + 24
		z.on = z.a < c.y + far and z.a + ROW > c.y - far and tt < hold + go + 0.5
		z.c.visible = z.on
		if z.on:
			z.r.position = Vector2(floorf(c.x - z.r.size.x / 2), floorf(z.a - tall * 2.1))
			z.c.material.set_shader_parameter("at", z.r.position)

## кусок воды на своей глубине, между бойцами
func show_bar(i: int) -> void:
	var z: Dictionary = bars[i]
	if z.on and was >= 0:
		b.draw_texture_rect_region(view.get_texture(), Rect2(o + z.r.position, z.r.size), z.q)
