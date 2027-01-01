class_name World
extends Node2D
## Карта похода: земля, мосты, лес, дома, отряды, ночь и туман

var map: MapGen
var cam := Vector2(700, 1900)
var zoom := 0.62
var strips: Array = []
var ground := Node2D.new()  # живой шейдер земли: пока картинка не готова и за краем карты
var bare := Node2D.new()  # готовая картинка земли
var bake := SubViewport.new()  # земля точка в точку: рисуется один раз, потом обновляется только вода
var pen := Node2D.new()
var bands: Array = []  # какие полосы земли ещё не нарисованы
var ready_ := false
var pools: Array = []  # полосы с водой
var flow := 0.0
var veil := SubViewport.new()  # туман в треть размера: его клубы и так из крупных точек
var puff := Node2D.new()
var puff_t := 0.0
var veil_at := Vector2.ZERO  # левый верхний угол картинки тумана на карте
var puff_at := Vector3.ZERO
var flat := Node2D.new()  # мосты: лежат на земле, под деревьями и отрядами
var bake2 := SubViewport.new()  # нижняя половина долины: она вдвое с лишним длиннее Севера, а картинка выше 4096 точек есть не у каждого телефона
var pen2 := Node2D.new()
const TILE := 2850
var under := Node2D.new()  # дальняя половина обводки: за домами и деревьями
var top := Node2D.new()
var embers := Node2D.new()  # тлеющие угольки: докуда видит охрана
var ember_l: Array = []  # [середина, радиус]
var ember_t := 1.0
var ember_pic: ImageTexture
var beat := 0.0
# за вратами видна соседняя карта: её земля, лес и дома, полоса в S.EDGE точек
var yon: MapGen
var ajar := false  # распахнуты ли створы на нарисованной картинке
var yon_o := Vector2.ZERO  # где её начало в точках этой карты
var yon_bed := Node2D.new()
var yon_pic := Node2D.new()
var yon_bake := SubViewport.new()
var yon_pen := Node2D.new()
var yon_top := Node2D.new()  # её лес и дома
var ym: ShaderMaterial
var loose := 0.0  # после перехода камера догоняет плавно
var dark := Node2D.new()
var mist := Node2D.new()
var gm: ShaderMaterial
var nm: ShaderMaterial
var fm: ShaderMaterial
var fog_tex: ImageTexture
var now_tex: Array = []  # прошлый и нынешний взгляд героя: один плавно переходит в другой
var now_t := 0.0
var decks: Array = []  # [картинка, где рисовать]
var birds: Array = []
var pick := -1
var hover := -1
var route: Array = []
var dot := Vector2.INF  # точка тропинки под курсором
var face := 1
var walking := false
const FIG := 0.7  # рост фигурок на карте. В бою они прежние
var tall := {}  # клетка 64x64 -> деревья, горы и дома, за которыми фигурку может быть не видно
var aside := Vector2.ZERO  # у места герой встаёт сбоку, чтобы не закрывать дом

func _ready() -> void:
	gm = ShaderMaterial.new()
	gm.shader = load("res://shaders/ground.gdshader")
	gm.set_shader_parameter("noise", load("res://art/noise.png"))
	ground.material = gm
	ground.draw.connect(_ground)
	add_child(ground)
	var bm = ShaderMaterial.new()
	bm.shader = load("res://shaders/bed.gdshader")
	bare.material = bm
	bare.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	bare.draw.connect(func():
		bare.draw_texture(bake.get_texture(), Vector2.ZERO)
		if map.H > TILE:
			bare.draw_texture(bake2.get_texture(), Vector2(0, TILE)))
	bare.visible = false
	ground.add_child(bare)
	for q in [[bake, pen, Vector2i(MapGen.OLD_W, MapGen.NORTH)], [bake2, pen2, Vector2i(2, 2)], [veil, puff, Vector2i(192, 384)]]:
		q[0].size = q[2]
		q[0].disable_3d = true
		q[0].gui_disable_input = true
		q[0].render_target_clear_mode = SubViewport.CLEAR_MODE_NEVER
		q[0].render_target_update_mode = SubViewport.UPDATE_DISABLED
		q[0].add_child(q[1])
	ym = gm.duplicate()
	yon_bed.material = ym
	yon_bed.draw.connect(func(): if yon and not yon_pic.visible: yon_bed.draw_rect(_yon_rect(), Color.WHITE))
	add_child(yon_bed)
	yon_pic.material = bm
	yon_pic.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	yon_pic.draw.connect(func(): if yon: yon_pic.draw_texture(yon_bake.get_texture(), _yon_rect().position))
	yon_bed.add_child(yon_pic)
	yon_bake.size = Vector2i(MapGen.OLD_W, S.EDGE)
	yon_bake.disable_3d = true
	yon_bake.gui_disable_input = true
	yon_bake.render_target_update_mode = SubViewport.UPDATE_DISABLED
	yon_bake.add_child(yon_pen)
	yon_pen.material = ym
	yon_pen.draw.connect(func(): if yon: yon_pen.draw_rect(_yon_rect(), Color.WHITE))
	add_child(yon_bake)
	pen2.position.y = -TILE
	for q in [pen, pen2]:
		q.material = gm
		q.draw.connect(_pen.bind(q))
	veil.transparent_bg = true
	add_child(flat)
	flat.draw.connect(_decks)
	add_child(under)
	under.draw.connect(_under)
	add_child(top)
	top.draw.connect(_top)
	embers.show_behind_parent = true
	embers.material = ShaderMaterial.new()
	embers.material.shader = load("res://shaders/ember.gdshader")
	embers.draw.connect(_embers)
	top.add_child(embers)
	add_child(dark)
	nm = ShaderMaterial.new()
	nm.shader = load("res://shaders/night.gdshader")
	dark.material = nm
	dark.draw.connect(_fill.bind(dark))
	add_child(mist)
	fm = ShaderMaterial.new()
	fm.shader = load("res://shaders/fog.gdshader")
	fm.set_shader_parameter("noise", load("res://art/noise.png"))
	fm.set_shader_parameter("world", Vector2(MapGen.OLD_W, MapGen.NORTH))
	puff.material = fm
	puff.draw.connect(func(): puff.draw_rect(Rect2(veil_at, Vector2(veil.size) * 3), Color.WHITE))
	mist.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	mist.draw.connect(func(): mist.draw_texture_rect(veil.get_texture(), Rect2(veil_at, Vector2(veil.size) * 3), false))
	add_child(bake)
	add_child(bake2)
	add_child(veil)
	RenderingServer.frame_post_draw.connect(_drawn)
	for i in 9:
		birds.append([randf() * map.WIDE, randf() * MapGen.TALL, randf_range(26, 44), randf() * 9])

func _fill(n: Node2D) -> void:
	n.draw_rect(Rect2(-700, -700, (map.W if map else MapGen.OLD_W) + 1400, (map.H if map else MapGen.NORTH) + 1400), Color.WHITE)

## что сейчас на экране, в точках карты
func _seen(more := 0.0) -> Rect2:
	var v = get_viewport_rect().size
	return Rect2((-position / zoom).floor(), (v / zoom).ceil()).grow(more)
## земля: пока картинка не готова, рисует живой шейдер; потом он остаётся только за краем карты
func _ground() -> void:
	if not ready_:
		_fill(ground)
		return
	for r in [Rect2(-700, -700, map.W + 1400, 700), Rect2(-700, map.H, map.W + 1400, 700), Rect2(-700, 0, 700, map.H), Rect2(map.W, 0, 700, map.H)]:
		ground.draw_rect(r, Color.WHITE)
func _pen(pen_: Node2D) -> void:
	if bands.size():
		pen_.draw_rect(bands[0], Color.WHITE)
		return
	var see := _seen(6)
	for q in pools:
		var c: Rect2 = q.intersection(see)
		if c.has_area():
			pen_.draw_rect(c, Color.WHITE)
## земля печётся полосами, по одной за кадр: карта открывается без рывка
func _bake() -> void:
	ready_ = false
	bare.visible = false
	ground.queue_redraw()
	bands.clear()
	for i in map.H / 285:
		bands.append(Rect2(0, 285 * i, map.W, 285))
	pen.queue_redraw()
	pen2.queue_redraw()
## попросить нарисовать землю ещё раз: в долине картинок две
func _wake(on: bool) -> void:
	var m := SubViewport.UPDATE_ONCE if on else SubViewport.UPDATE_DISABLED
	bake.render_target_update_mode = m
	bake2.render_target_update_mode = m if map and map.H > TILE else SubViewport.UPDATE_DISABLED
## полоса соседней карты, которая видна отсюда, в её точках
func _yon_rect() -> Rect2:
	if S.side().x:
		var y := maxf(0, yon.cold.y - 1100)
		return Rect2(0 if S.side().x > 0 else yon.W - S.EDGE, y, S.EDGE, minf(yon.H, yon.cold.y + 1100) - y)
	return Rect2(0, 0 if map.vale else yon.H - S.EDGE, map.W, S.EDGE)
func _yon_build(mat: Material) -> void:
	yon_bed.visible = yon != null
	yon_top.visible = yon != null
	yon_pic.visible = false
	yon_bed.queue_redraw()
	if yon == null:
		return
	ajar = S.door_open()
	yon_o = S.over()
	yon_bed.position = yon_o
	yon_top.position = yon_o
	for q in [["mask", yon.mask], ["trail", yon.trail], ["world", Vector2(yon.W, yon.H)], ["cold", yon.cold], ["vale", 1.0 if yon.vale else 0.0], ["snow_y", yon.snow_line], ["shift", _shift(yon)]]:
		ym.set_shader_parameter(q[0], q[1])
	yon_bake.size = Vector2i(_yon_rect().size)
	yon_pen.position = -_yon_rect().position
	yon_pen.queue_redraw()
	yon_bake.render_target_update_mode = SubViewport.UPDATE_ONCE
	var see := _yon_rect().grow(140)
	var l: Array = []
	for p in yon.props:
		if see.has_point(Vector2(p[1], p[2])):
			l.append([p[2], p])
	var pl: Array = S.g.get("other", {}).get("places", [])
	for i in yon.nodes.size():
		var n: Dictionary = yon.nodes[i]
		if n.kind != "cross" and not n.has("hollow") and see.has_point(n.p):
			l.append([n.p.y + 12, {name = _gate_pic(yon) if n.kind == "gates" else yon.look(i, 1 if yon.ROOM.has(n.kind) or pl.size() <= i else int(pl[i].owner)), x = n.p.x, y = n.p.y + 18}])
	for q in yon.extra:
		if see.has_point(Vector2(q[1], q[2])):
			l.append([q[2] + 12, {name = q[0], x = q[1], y = q[2] + 18}])
	l.sort_custom(func(a, b): return a[0] < b[0])
	yon_top.material = mat
	yon_top.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	for c in yon_top.draw.get_connections():
		yon_top.draw.disconnect(c.callable)
	yon_top.draw.connect(_strip.bind(yon_top, _pack(l), yon.vale))
	yon_top.queue_redraw()
	if yon_top.get_parent() == null:
		add_child(yon_top)
	move_child(yon_top, under.get_index() + 1 if yon.vale else top.get_index() - 1)  # долина дальше всех деревьев Севера, Север ближе
## рисунок земли по обе стороны врат один: узор не рвётся на границе
func _shift(m: MapGen) -> Vector2:
	return Vector2(S.g.seed % 997, S.g.seed % 613 - (m.H if m.vale else 0)) if m.cold.x < 0 else Vector2(S.g.seed % 997, S.g.seed % 613) + (MapGen.beyond(S.g.seed, m.form) if m.vale else Vector2.ZERO)
## врата: пока страж жив, створы закрыты
func _gate_pic(m: MapGen = map) -> String:
	if m.cold.x >= 0:
		var n: String = m.nodes[S.gates() if m == map else m.start].art
		return n + "_" if S.door_open() else n
	return "v_gates_" if S.door_open() and D.land.has("v_gates_") else "v_gates"
func _drawn() -> void:
	if yon and not yon_pic.visible and yon_bake.render_target_update_mode != SubViewport.UPDATE_DISABLED and visible:
		yon_bake.render_target_update_mode = SubViewport.UPDATE_DISABLED
		yon_pic.visible = true
		yon_pic.queue_redraw()
		yon_bed.queue_redraw()
	if bands.is_empty() or bake.render_target_update_mode == SubViewport.UPDATE_DISABLED or not visible:
		return
	_wake(false)
	bands.pop_front()
	if bands.is_empty():
		ready_ = true
		bare.visible = true
		ground.queue_redraw()
		bare.queue_redraw()
	else:
		pen.queue_redraw()
		pen2.queue_redraw()
func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_RESUMED and map:  # телефон мог забыть картинку, пока игра была свёрнута
		_bake()
## где на карте вода: полосы по 32 точки, соседние слиты
func _wet() -> void:
	pools.clear()
	var im: Image = map.mask.get_image()
	var b := im.get_data()
	var mw := im.get_width()
	var mh := im.get_height()
	for j in range(0, mh, 8):
		var from := -1
		if not map.vale and j * 4 + 32 < map.snow_line - 330 and absf(j * 4 + 16 - map.ry_(map.W / 2.0)) > 330:  # лёд стоит, перерисовывать нечего
			continue
		for i in range(0, mw + 8, 8):
			var on := false
			if i < mw:
				for z in 16:
					var u := mini(mw - 1, i + z % 4 * 2 + 1)
					var v := mini(mh - 1, j + z / 4 * 2 + 1)
					if b[(v * mw + u) * 4] > 34 or map.vale and b[(v * mw + u) * 4 + 3] > 20:
						on = true
						break
			if on and from < 0:
				from = i
			elif not on and from >= 0:
				pools.append(Rect2(from * 4, j * 4, (i - from) * 4, 32).intersection(Rect2(0, 0, map.W, map.H)))
				from = -1

func build(m: MapGen, mat: Material) -> void:
	map = m
	bake.size = Vector2i(m.W, mini(m.H, TILE))
	bake2.size = Vector2i(m.W, m.H - TILE) if m.H > TILE else Vector2i(2, 2)
	Field.soft()
	_wet()
	hover = -1
	for s in strips:
		s.hide()
		s.queue_free()
	strips.clear()
	gm.set_shader_parameter("mask", m.mask)
	gm.set_shader_parameter("trail", m.trail)
	gm.set_shader_parameter("world", Vector2(m.W, m.H))
	gm.set_shader_parameter("vale", 1.0 if m.vale else 0.0)
	gm.set_shader_parameter("snow_y", m.snow_line)
	gm.set_shader_parameter("cold", m.cold)
	been.clear()
	ember_l = []
	for q in [top, flat]:
		q.material = mat
		q.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	gm.set_shader_parameter("shift", _shift(m))
	_bake()
	yon = S.other_map() if S.twin_ready() and not S.tunnel() else null
	mat_ = mat
	_edge()
	decks.clear()
	for b in [] if m.vale else m.bridges:
		var stone = m.snowy(b[0]) or m.nodes.any(func(q): return q.kind in ["castle", "town", "gate", "church"] and q.p.distance_to(b[0]) < 230)
		decks.append(deck(b[0], b[1], b[2], m.snowy(b[0]), stone, int(b[0].x) % 997))
	flat.queue_redraw()
	tall.clear()
	for p in m.props:
		if D.land[p[0]][3] * p[3] > 24:
			_tall(p[0], Vector2(p[1], p[2]), p[3], p[2], -1)
	for i in m.nodes.size():
		if m.nodes[i].kind != "cross" and not m.nodes[i].has("hollow"):
			_tall(m.look(i, 1 if m.ROOM.has(m.nodes[i].kind) else 0), m.nodes[i].p + Vector2(0, 18), 1.0, m.nodes[i].p.y + 12, i)
	var n: int = 26 * m.H / MapGen.NORTH
	var hh = m.H / float(n)
	var lists: Array = []
	for i in n:
		lists.append([])
	for p in m.props:
		lists[clampi(int(p[2] / hh), 0, n - 1)].append([p[2], p])
	for i in m.nodes.size():
		if m.nodes[i].kind != "cross" and not m.nodes[i].has("hollow"):
			lists[clampi(int(m.nodes[i].p.y / hh), 0, n - 1)].append([m.nodes[i].p.y + 12, i])
	for q in m.extra:
		_tall(q[0], Vector2(q[1], q[2] + 18), 1.0, q[2] + 12, -1)
		lists[clampi(int(q[2] / hh), 0, n - 1)].append([q[2] + 12, {name = q[0], x = q[1], y = q[2] + 18}])
	for i in n:
		var l: Array = lists[i]
		l.sort_custom(func(a, b): return a[0] < b[0])
		var s = Node2D.new()
		s.material = mat
		s.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		s.draw.connect(_strip.bind(s, _pack(l)))
		strips.append(s)
		add_child(s)
		move_child(s, under.get_index() + 1 + i)
	_yon_build(mat)

var mat_: Material
## туман и земля соседней карты у края этой. Пока соседняя готовится, за краем просто туман
func _edge() -> void:
	var more: int = S.EDGE if yon else 0
	if yon and S.side().x:
		fm.set_shader_parameter("world", Vector2(map.W + more, map.H))
		fm.set_shader_parameter("base", Vector2(0 if S.side().x > 0 else -more, 0))
		fm.set_shader_parameter("shift", -S.over() if map.vale else Vector2.ZERO)
		_edge_()
		return
	fm.set_shader_parameter("world", Vector2(map.W, map.H + more))
	fm.set_shader_parameter("base", Vector2(0, 0 if map.vale else -more))
	fm.set_shader_parameter("shift", Vector2(0, -map.H if map.vale else 0))
	_edge_()
func _edge_() -> void:
	fog_tex = ImageTexture.create_from_image(_sheet(S.fog, S.twin_fog))
	fm.set_shader_parameter("fog", fog_tex)
	var im = _sheet(S.now)
	now_tex = [ImageTexture.create_from_image(im), ImageTexture.create_from_image(im)]
	S.now_new = true
## картинка тумана вместе с краем соседней карты
func _sheet(own: PackedByteArray, far := PackedByteArray()) -> Image:
	if yon == null:
		return Image.create_from_data(S.FW, S.FH, false, Image.FORMAT_L8, own)
	var e: PackedByteArray = S.edge_fog(own, far)
	if S.side().x:
		var im := Image.create(S.FW + S.EH, S.FH, false, Image.FORMAT_L8)
		var right: bool = S.side().x > 0
		im.blit_rect(Image.create_from_data(S.FW, S.FH, false, Image.FORMAT_L8, own), Rect2i(0, 0, S.FW, S.FH), Vector2i(0 if right else S.EH, 0))
		im.blit_rect(Image.create_from_data(S.EH, S.FH, false, Image.FORMAT_L8, e), Rect2i(0, 0, S.EH, S.FH), Vector2i(S.FW if right else 0, 0))
		return im
	return Image.create_from_data(S.FW, S.FH + S.EH, false, Image.FORMAT_L8, own + e if map.vale else e + own)
## мост точка в точку вдоль тропинки. Старый деревянный или каменный (у городов и в снегах): толщина, опоры в воде, перила, тень на реке
func deck(c: Vector2, way: Vector2, L: float, snow: bool, stone: bool, no: int) -> Array:
	const N := 250
	var im = Image.create(N, N, false, Image.FORMAT_RGBA8)
	var d = way if way.y <= 0 else -way
	var n = d.orthogonal()
	if n.y < 0 or absf(n.y) < 0.02 and n.x < 0:
		n = -n  # n смотрит к зрителю: этот бок видно
	var side = absf(n.y)  # насколько видно бок
	var half = 15.0 if stone else 14.0
	var o = Vector2(N / 2.0, N / 2.0 + 10).round()
	var r = RandomNumberGenerator.new()
	r.seed = no * 977 + 5
	var h = func(a: float, b: float) -> float: return fposmod(sin(a * 12.9898 + b * 78.233 + no * 3.7) * 43758.5453, 1.0)
	var put = func(p: Vector2, col: Color) -> void:
		if p.x >= 0 and p.y >= 0 and p.x < N and p.y < N:
			im.set_pixelv(Vector2i(p), col)
	var arc = 9.0 if stone else 5.0
	var lift = func(s: float) -> float: return 5.0 + arc * cos(PI * clampf(s / L, -0.5, 0.5))
	var ink = Color("0e0b10")
	var wood: Array = ["241a18", "38291f", "4d3a2a", "635038", "7d6a4c", "94835f"].map(func(q): return Color(q))
	var rock: Array = ["1a1a20", "2c2c33", "424248", "5a5a5c", "747370", "918f86"].map(func(q): return Color(q))
	if snow:
		wood = ["241f22", "3a3234", "524a4a", "6b6462", "86807c", "a19d98"].map(func(q): return Color(q))
	# столбы и сваи — круглые брёвна темнее настила, между ними провисает канат
	var log_: Array = (["221c1e", "38302f", "524641", "6c5d54", "897a6d", "b0a294"] if snow else ["1c120e", "322019", "4b3123", "664530", "845f3f", "b08a5a"]).map(func(q): return Color(q))
	var rope: Array = [Color("5a4526"), Color("a78a55"), Color("cfb57c")]
	var white: Array = [Color("8ea4b4"), Color("b9cad3"), Color("dbe6ea")]
	var P: Array = rock if stone else wood
	var wet = L / 2 - 17  # дальше этого уже берег
	# тень на воде: рваная снизу
	for y in N:
		for x in N:
			var q = Vector2(x + 0.5, y + 0.5) - o - Vector2(7, 9)
			var s = q.dot(d)
			var t = q.dot(n)
			if absf(s) < wet and absf(t) < half + 2 + 2.5 * sin(s * 0.33 + y * 0.9) and (x + y) % 2 + int(absf(t) < half - 2) > 0:
				im.set_pixel(x, y, Color(0.01, 0.03, 0.06, 0.55))
	# опоры стоят в воде
	var spans = maxi(2, int(L / 46.0))
	for i in range(1, spans + (1 if stone else 1)):
		var s = -L / 2 + L * i / float(spans + 1) * 1.0
		if absf(s) > wet - 2:
			continue
		for e in [-1, 1]:
			var top: Vector2 = o + d * s + n * (half - (1 if stone else 2)) * e - Vector2(0, lift.call(s) - 3)
			var w = 7 if stone else 4
			var foot = int(lift.call(s)) + (9 if e > 0 or side < 0.5 else 5)
			for y in range(0, foot + 1):
				for x in range(-w, w + 1):
					var edge = absi(x) == w
					var v = 3.4 - (x + w) / float(w) * 1.5 - (1.3 if y > foot - 4 else 0.0) - (1.0 if y < 4 else 0.0) + (h.call(x * 0.31 if not stone else floorf((x + (y / 4) % 2 * 3) / 6.0), floorf(y / 4.0) if stone else x) - 0.5) * 1.3
					if stone and (y % 4 == 3 or posmod(x + (y / 4) % 2 * 3, 6) == 0):
						v -= 1.2
					if not stone:  # круглое бревно, у воды мокрое
						v = 3.6 - absf(x + 1) * 0.9 - (1.4 if y > foot - 5 else 0.0) + (h.call(x, floorf(y / 5.0)) - 0.5) * 0.8
					put.call(top + Vector2(x, y), ink if edge else P[clampi(int(v), 0, 5)] if stone else log_[clampi(int(v), 0, 5)])
			for x in range(-w - 4, w + 5):  # вода вокруг опоры
				var y = foot + (1 if absi(x) < w else 0) - (1 if absi(x) > w + 1 else 0)
				if h.call(x, s) > 0.28:
					put.call(top + Vector2(x, y), Color(0.42, 0.50, 0.48))
				if h.call(x + 9, s) > 0.5 and absi(x) < w + 2:
					put.call(top + Vector2(x, y + 3), Color(0.24, 0.33, 0.34))
	# бок настила: балка под досками или каменная стенка с арками
	for i in int(L / 0.5):
		var s = -L / 2 + i * 0.5
		var low = (lift.call(s) + 4 if stone else 5.0) if side > 0.12 else 3.0
		low *= clampf((L / 2 - absf(s)) / 12.0, 0.0, 1.0)  # к берегу бок уходит в землю
		var bay = fposmod((s / L + 0.5) * (spans + 1), 1.0)
		var hole = stone and absf(s) < wet and side > 0.3
		for y in range(-1, int(low) + 1):
			var p: Vector2 = o + d * s + n * half - Vector2(0, lift.call(s) - y)
			var v = 2.6 - y * 0.16 + (h.call(floorf(s / 7.0 + (floorf(y / 4.0) if stone else 0.0) * 0.5), floorf(y / 4.0)) - 0.5) * 1.5
			if stone and (posmod(y, 4) == 3 or fposmod(s + floorf(y / 4.0) * 3.5, 7.0) < 0.8):
				v -= 1.1
			if hole and y > 4 + 9 * pow(absf(bay - 0.5) * 2.0, 2.2):
				continue
			if hole and y > 3 + 9 * pow(absf(bay - 0.5) * 2.0, 2.2):
				v = 0.0
			if not stone and y > 3:
				v = 0.0
			put.call(p, P[clampi(int(v), 0, 5)])
	# настил: каждая точка экрана ищет своё место на мосту
	for y in N:
		for x in N:
			var q = Vector2(x + 0.5, y + 0.5) - o
			var s = q.dot(d)
			if absf(s) > L / 2 + 12 or absf(q.dot(n)) > half + 18:
				continue
			for z in 2:
				s = (q + Vector2(0, lift.call(s))).dot(d)
			var t = (q + Vector2(0, lift.call(s))).dot(n)
			var col = ink
			if stone:
				if absf(t) > half or absf(s) > L / 2 - 2 + 4 * h.call(floorf(t / 5.0), 3.0):
					continue
				var row = floorf(s / 5.0)
				var u = t + (4.0 if int(row) % 2 else 0.0) + h.call(row, 1.0) * 3
				var a = fposmod(s, 5.0)
				var b = fposmod(u, 8.0)
				var v = 2.3 + h.call(row, floorf(u / 8.0)) * 1.9 - (0.9 if absf(t) > half - 5 else 0.0)
				if a < 1.0 or b < 1.0:
					v = 1.0
				elif a > 3.8 and d.y < -0.5 or b < 2.0:
					v += 0.7
				col = rock[clampi(int(v), 0, 5)]
				if h.call(row * 1.3, floorf(u / 8.0) + 40) > 0.90:
					col = col.lerp(Color("35452a"), 0.6)
			else:
				var k = floorf(s / 6.0)
				var a = fposmod(s, 6.0)
				var rag = half + 1.6 - 3.4 * h.call(k, 11.0 + signf(t))
				if absf(t) > rag or absf(s) > L / 2 - 1:
					continue
				var gone = h.call(k, 23.0) > 0.93 and absf(s) < wet
				if gone and t * (1 if h.call(k, 5.0) > 0.5 else -1) > -2:
					if a > 1.0 and a < 5.5:
						col = Color(0.03, 0.06, 0.08)
				elif a >= 1.0:
					var v = 1.7 + h.call(k, 2.0) * 1.9 + (h.call(k * 7.0 + floorf(a), floorf(t / (4.0 + 5 * h.call(k, 8.0)))) - 0.5) * 1.1
					v += 0.8 if a < 2.0 else -0.7 if a > 5.0 else 0.0
					v -= 0.8 if absf(t) > half - 4 else 0.0
					col = wood[clampi(int(v), 0, 5)]
					if absf(absf(t) - half + 5) < 0.6 and a > 2.5 and a < 3.6:
						col = ink  # гвозди
					elif h.call(floorf(s / 3.0), floorf(t / 3.0)) > 0.965:
						col = col.lerp(Color("3c4c2c"), 0.7)
			if snow and col != ink:
				var f = h.call(floorf(s / 4.0 + t * 0.21), floorf(t / 4.0)) * 0.5 + 0.5 * absf(t) / half
				if f > 0.66:
					col = white[clampi(int((f - 0.66) * 9), 0, 2)]
			# у берегов на мост нанесло земли
			var bank = (absf(s) - L / 2 + 13) / 13.0
			if bank > h.call(x * 0.37, y * 0.61) + 0.1:
				col = (Color("4b5766") if snow else Color("4a3a28")).lerp(Color("6b7887") if snow else Color("6b5539"), h.call(x, y))
			im.set_pixel(x, y, col)
	# перила: сперва дальние
	for e in [-1, 1]:
		var hi = 6.0 if stone else 10.0
		var posts = maxi(3, int(L / (30.0 if stone else 34.0)))
		var at = func(s: float) -> Vector2: return o + d * s + n * (half - 1) * e - Vector2(0, lift.call(s))
		if stone:  # низкая стенка из блоков
			var steep = absf(d.y) > 0.7
			for i in int(L / 0.5):
				var s = L / 2 - i * 0.5 if steep else -L / 2 + i * 0.5  # от дальнего конца к ближнему
				if h.call(floorf(s / 9.0), 60.0 + e) > 0.93:
					continue
				var p: Vector2 = at.call(s)
				var wide = 2 + int(2.5 * absf(d.y))
				for y in range(-int(hi) - 2, 2):
					for x in range(-wide, wide + 1):
						if absf(d.x) > 0.7 and x != 0:
							continue
						var cap = y < -int(hi) + 1
						var v = (4.0 if cap else 2.4 - (x + wide) * 0.22) + (h.call(floorf(s / 9.0), 7.0 + e) - 0.5) * 1.3 - (1.3 if fposmod(s, 9.0) < 1.0 else 0.0)
						var rim = y == 1 or (absi(x) == wide if steep else y == -int(hi) - 2)
						put.call(p + Vector2(x, y), ink if rim else white[mini(2, 1 + int(v > 4))] if snow and cap else rock[clampi(int(v), 0, 5)])
		else:
			for i in posts:  # канат от столба к столбу
				var a: Vector2 = at.call(-L / 2 + 2 + (L - 4) * i / posts) - Vector2(0, hi - 2)
				var b: Vector2 = at.call(-L / 2 + 2 + (L - 4) * (i + 1) / posts) - Vector2(0, hi - 2)
				var m = int(a.distance_to(b) * 1.5) + 1
				var flat_ = absf(d.x) > absf(d.y) * 0.6
				for z in m + 1:
					var sag = sin(PI * z / m)
					var p = (a.lerp(b, float(z) / m) + Vector2(0, 5.0 * sag) + Vector2(n.x * e * 2.5 * sag, 0)).round()
					for w in [[-1, ink], [2, ink], [0, rope[2] if z % 5 < 3 else rope[1]], [1, rope[1] if z % 5 < 3 else rope[0]]]:
						if w[1] != ink or im.get_pixelv(Vector2i(p + (Vector2(0, w[0]) if flat_ else Vector2(w[0], 0)))) not in rope:
							put.call(p + (Vector2(0, w[0]) if flat_ else Vector2(w[0], 0)), w[1])
		for i in posts + 1:
			var s = -L / 2 + 2 + (L - 4) * i / posts
			if stone and i > 0 and i < posts and i % 2:
				continue
			var p: Vector2 = at.call(s)
			var big = i == 0 or i == posts
			if not stone:
				_log(put, p.round(), 4 if big else 3, int(hi) + (4 if big else 0) + int(h.call(i, 50.0 + e) * 2), log_, rope, white if snow else [], ink)
				continue
			var w = (5 if big else 4) if stone else (3 if big else 2)
			var top = int(hi) + (6 if stone else 4) + (3 if big else 0) + int(h.call(i, 50.0 + e) * 3)
			var lean = (h.call(i, 51.0 + e) - 0.5) * 3.0 if not stone else 0.0
			for y in range(-top, 4):
				for x in range(-w, w + 1):
					var rim = absi(x) == w or y == -top or y == 3
					var cap = y < -top + (4 if stone else 3)
					var v = (4.6 if cap else 3.5) - (x + w) / float(w) * 1.4 - (1.0 if y > 0 else 0.0) + (h.call(x if not stone else floorf(y / 4.0), 70.0 + i) - 0.5) * 1.2
					if stone and posmod(y, 4) == 0 or stone and y == -top + 4:
						v -= 1.4
					put.call(p + Vector2(x + lean * -y / top, y), ink if rim else white[clampi(int(v - 2), 0, 2)] if snow and cap else P[clampi(int(v), 0, 5)])
	return [ImageTexture.create_from_image(im), (c - o).round()]

## столбик моста: круглое бревно со светлым спилом и двумя витками каната
func _log(put: Callable, p: Vector2, w: int, top: int, col: Array, rope: Array, snow: Array, ink: Color) -> void:
	for y in range(-top - 2, 4):
		var half = w if y > -top and y < 2 else w - 1 if y > -top - 2 and y < 3 else w - 2
		for x in range(-half, half + 1):
			var c: Color
			if absi(x) == half or y == -top - 2 or y == 3:
				c = ink
			elif y <= -top + 1:  # спил сверху
				c = snow[1 + int(x < 0)] if snow.size() else col[3] if x == 0 and y == -top else col[5]
			elif y in [-top + 4, -top + 5] or w > 3 and y in [-top + 7, -top + 8]:  # канат
				c = rope[2 if x < 0 else 1 if x < half - 1 else 0]
			else:
				c = col[clampi(4 - absi(x + 1) - int(y > 0) - int((y + x * 3) % 7 == 0), 0, 5)]
			put.call(p + Vector2(x, y), c)

func _decks() -> void:
	if map.vale:
		for b in map.bridges:
			D.land_at(flat, "v_bridge", roundf(b[0].x), roundf(b[0].y + 18))
	for b in decks:
		flat.draw_texture(b[0], b[1])

func _tall(name: String, p: Vector2, k: float, y: float, i: int) -> void:
	var a: Array = D.land[name]
	var r = Rect2(p.x - a[4] * k, p.y - a[5] * k, a[2] * k, a[3] * k)
	var q = [y, name, r, i]
	for v in range(floori(r.position.y / 64), floori(r.end.y / 64) + 1):
		for u in range(floori(r.position.x / 64), floori(r.end.x / 64) + 1):
			tall.get_or_add(Vector2i(u, v), []).append(q)
## чужой отряд у дома стоит рядом с ним, а не на крыше
func stand(p: Vector2) -> Vector2:
	for n in map.nodes:
		if n.has("art") and n.p.distance_to(p) < 24:
			return p + Vector2(-60, 34)
		if n.kind != "cross" and n.p.distance_to(p) < 24:
			return p + Vector2(-46, 16)
	return p
## всё, что стоит ближе к зрителю, чем фигурка в прямоугольнике r, рисуется поверх неё
func _cover(r: Rect2, y: float) -> bool:
	var l: Array = []
	for v in range(floori(r.position.y / 64), floori(r.end.y / 64) + 1):
		for u in range(floori(r.position.x / 64), floori(r.end.x / 64) + 1):
			for q in tall.get(Vector2i(u, v), []):
				if q[0] > y and q[2].intersects(r) and not q in l and (q[3] < 0 or map.nodes[q[3]].p.distance_to(r.get_center() + Vector2(0, 27)) > 34):  # у ворот стоят перед домом
					l.append(q)
	l.sort_custom(func(a, b): return a[0] < b[0])
	for q in l:
		var a: Array = D.land[q[1] if q[3] < 0 else art(q[3])]
		var o: Rect2 = q[2]
		var c = o.intersection(r)
		var k = a[2] / o.size.x
		top.draw_texture_rect_region(D.t_land, c, Rect2(Vector2(a[0], a[1]) + (c.position - o.position) * k, c.size * k), _dim() if q[3] < 0 and not String(q[1]).begins_with("v_") else Color.WHITE)
	return l.size() > 0

## деревья и горы между домами склеены в одну сетку: тысячи картинок рисуются за один раз
func _pack(l: Array) -> Array:
	var out: Array = []
	var v = PackedVector3Array()
	var u = PackedVector2Array()
	var n = PackedInt32Array()
	var size = Vector2(D.t_land.get_size())
	for i in l.size() + 1:
		if i == l.size() or l[i][1] is int or l[i][1] is Dictionary:
			if v.size():
				var m = ArrayMesh.new()
				var a: Array = []
				a.resize(Mesh.ARRAY_MAX)
				a[Mesh.ARRAY_VERTEX] = v
				a[Mesh.ARRAY_TEX_UV] = u
				a[Mesh.ARRAY_INDEX] = n
				m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
				out.append(m)
				v = PackedVector3Array()
				u = PackedVector2Array()
				n = PackedInt32Array()
			if i < l.size():
				out.append(l[i][1])
			continue
		var q: Array = l[i][1]
		var a: Array = D.land[q[0]]
		var o = Vector2(q[1] - a[4] * q[3], q[2] - a[5] * q[3])
		var k = v.size()
		for c in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
			var z = Vector2(a[2], a[3]) * c
			v.append(Vector3(o.x + z.x * q[3], o.y + z.y * q[3], 0))
			u.append((Vector2(a[0], a[1]) + z) / size)
		n.append_array([k, k + 1, k + 2, k, k + 2, k + 3])
	return out

## картинка места. Драконья гора и топь пустые: сам дракон и гидра шевелятся и рисуются отдельно
func art(i: int) -> String:
	if map.nodes[i].kind == "gates":
		return _gate_pic()
	if map.nodes[i].kind == "throne" and S.g.places[i].done:
		return "v_throne_"
	return map.look(i, 1 if map.ROOM.has(map.nodes[i].kind) else S.g.places[i].owner)
func _strip(s: Node2D, l: Array, dim: bool = map.vale) -> void:
	if map != S.map and yon != S.map and S.map.nodes.size() != map.nodes.size():  # карту вот-вот перестроят
		return
	for q in l:
		if q is int:
			var p: Vector2 = map.nodes[q].p
			D.land_at(s, art(q), p.x, p.y + 18, 1.0)
		elif q is Dictionary:
			D.land_at(s, q.name, q.x, q.y, 1.0)
		else:
			s.draw_mesh(q, D.t_land, Transform2D(), _dim(dim))
## в долине темнее: лес и горы приглушены, дома светятся сами
func _dim(on: bool = map.vale) -> Color:
	return Color(0.74, 0.77, 0.88) if on else Color.WHITE

func refresh() -> void:
	for s in strips:
		s.queue_redraw()
	yon_top.queue_redraw()

## точка, от которой рисуется дракон: на горе или на крыше логова
func drake_at(i: int) -> Vector2:
	return map.nodes[i].p + (Vector2(0, 18) if map.nodes[i].kind == "dragon" else Vector2(26, 27))
## огненный дракон или ледяной: у ледяного картинки начинаются с i
func coat() -> String:
	return "i" if map.ice() else ""
## побеждённый дракон поднимается и улетает. Начинается, когда игрок вернулся на карту
var fly_at := -1.0
## на карте идёт сцена ухода: до её конца ни карту, ни вкладки не трогаем
func leaving() -> bool:
	return S.g.get("drake", {}).get("off", false) or S.g.get("hydra", {}).get("off", false)
const FLY := 7.0
func drake_go() -> void:
	var t := Time.get_ticks_msec() / 1000.0
	if fly_at < 0:
		fly_at = t
		cam = map.nodes[int(S.g.drake.from)].p - Vector2(60, 60)
		Snd.sting("roar_hydra__0")
	elif t - fly_at > FLY:
		fly_at = -1.0
		S.g.drake.off = false
		S.save()
## побеждённая гидра ревёт, ныряет головами по одной и уплывает под водой. Кадры — tools/hydra.py
var dive_at := -1.0
const DIVE := [0.7, 28 / 10.0, 14 / 5.5]  # сидит, ныряет, плывёт
func hydra_go() -> void:
	var t := Time.get_ticks_msec() / 1000.0
	if dive_at < 0:
		dive_at = t
		cam = map.nodes[int(S.g.hydra.at)].p - Vector2(0, 40)
		Snd.sting("roar_hydra__0")
		for q in [1.9, 2.4, 2.9, 3.3]:
			get_tree().create_timer(q).timeout.connect(func(): Snd.rec("splash*.9"))
	elif t - dive_at > DIVE[0] + DIVE[1] + DIVE[2] + 0.4:
		dive_at = -1.0
		S.g.hydra.off = false
		S.save()
func _hydra_dive(o: Vector2, t: float) -> void:
	var s := t - dive_at if dive_at >= 0 else 0.0
	if s < DIVE[0]:
		D.land_at(top, "hydra%d" % (int(t * 4.2) % 8), o.x, o.y + 18, 1.0)
	elif s < DIVE[0] + DIVE[1]:
		D.land_at(top, "hydive%d" % mini(27, int((s - DIVE[0]) * 10.0)), o.x, o.y + 18, 1.0)
	elif s < DIVE[0] + DIVE[1] + DIVE[2]:
		var u: float = (s - DIVE[0] - DIVE[1]) / DIVE[2]
		D.land_at(top, "hyswim%d" % mini(13, int(u * 14)), roundf(o.x + 14 - 48 * u), roundf(o.y + 18 - 13 * u), 1.0)
func _drake_fly(t: float) -> void:
	var d: Dictionary = S.g.get("drake", {})
	if not d.get("off", false):
		return
	var p := drake_at(int(d.from))
	var s := clampf(t - fly_at, 0, FLY) if fly_at >= 0 else 0.0
	if s < 0.5:  # напоследок сидит и смотрит
		D.land_at(top, coat() + "drake%d" % (int(t * 3.6) % 8), p.x, p.y, 1.0)
		return
	s -= 0.5
	var u := maxf(0, s - 1.1)
	var o := Vector2(-u * u * 26 - u * 20, -30 * smoothstep(0.0, 1.3, s) - u * u * 11 - u * 14)
	var n := coat() + "fly%d" % (int(s * 11) % 8)
	var a: Array = D.land[n]
	top.draw_set_transform(p + Vector2(-a[4] + 48 + o.x, 6 + o.y * 0.72), 0, Vector2(1, 0.4))  # тень по земле
	top.draw_circle(Vector2.ZERO, 26, Color(0.02, 0.02, 0.06, 0.30 * minf(1, s)))
	top.draw_set_transform(Vector2.ZERO)
	D.land_at(top, n, roundf(p.x + o.x), roundf(p.y + o.y + sin(s * 11 * TAU / 8.0) * 3), 1.0)

## как далеко можно отойти. Без тумана — чтобы карта поместилась целиком
func far() -> float:
	if not S.open_():
		return 0.36
	var v := get_viewport_rect().size
	return minf(0.36, minf(v.x / map.W, (v.y - 150) / map.H))
func _process(dt: float) -> void:
	if not visible or map == null:
		return
	if yon == null and S.map == map and S.twin_ready() and not S.tunnel():  # соседняя карта готова: врата и край долины появляются
		yon = S.other_map()
		_edge()
		_yon_build(mat_)
		if not map.vale and pick == S.gates() and cam.y < get_viewport_rect().size.y / 2 / zoom + 5:  # герой смотрит на врата: теперь они видны целиком
			if not S.side().x:
				cam.y = map.nodes[pick].p.y + 90
	if yon and ajar != S.door_open():  # страж пал: створы распахнулись
		ajar = S.door_open()
		_yon_build(mat_)
	var v = get_viewport_rect().size
	var wing := 0.0
	if yon and S.side().x:  # у боковых врат камера заходит за край вбок
		wing = 460.0 * clampf(2.2 - absf(cam.y - map.cold.y) / 300.0, 0, 1) * S.side().x
	cam.x = clampf(cam.x, minf(v.x / 2 / zoom, map.W / 2.0) + minf(0, wing), maxf(map.W - v.x / 2 / zoom, map.W / 2.0) + maxf(0, wing))
	var past := 420.0 if yon and not S.side().x else 0.0  # за врата камера заглядывает к соседям
	var cy := clampf(cam.y, v.y / 2 / zoom - 60 / zoom - (0.0 if map.vale else past), map.H - v.y / 2 / zoom + 120 / zoom + (past if map.vale else 0.0))
	loose = maxf(0, loose - dt)
	cam.y = lerpf(cam.y, cy, minf(1, dt * 4)) if loose > 0 else cy
	scale = Vector2(zoom, zoom)
	position = (v / 2 - cam * zoom).round()
	for b in birds:
		b[0] += b[2] * dt
		b[1] += sin(b[3] + b[0] * 0.01) * 9 * dt
		if b[0] > map.W + 60:
			b[0] = -60.0
			b[1] = randf() * map.H
	_tread(S.hero_pos())
	var at: Dictionary = map.nodes[S.g.node]
	aside = aside.lerp(Vector2(50, 16 if not at.has("art") else 34) if not S.out() and at.kind != "cross" and not walking else Vector2.ZERO, minf(1, dt * 7))
	# фигурки и следы: на ходу каждый кадр, на месте 30 раз в секунду
	beat += dt
	if walking or beat > 0.03:
		beat = 0.0
		top.queue_redraw()
		under.queue_redraw()
	ember_t += dt
	if ember_t > 0.2:
		ember_t = 0.0
		_watchers()
	var t: float = S.g.tod
	var a = smoothstep(0.62, 0.74, t) * (1.0 - smoothstep(0.93, 1.0, t))
	dark.visible = a > 0.01
	nm.set_shader_parameter("power", a)
	nm.set_shader_parameter("hero", S.hero_pos())
	mist.visible = not S.open_()
	if S.fog_new:
		S.fog_new = false
		fog_tex.update(_sheet(S.fog, S.twin_fog))
	now_t = minf(1, now_t + get_process_delta_time() / 0.16)
	if S.now_new and now_t >= 1:
		S.now_new = false
		now_t = 0.0
		now_tex.reverse()
		now_tex[1].update(_sheet(S.now))
		fm.set_shader_parameter("was", now_tex[0])
		fm.set_shader_parameter("now", now_tex[1])
	fm.set_shader_parameter("turn", now_t)
	var eyes = PackedVector3Array()
	for i in S.g.places.size():
		if S.g.places[i].owner == 1 and eyes.size() < 14:
			eyes.append(Vector3(map.nodes[i].p.x, map.nodes[i].p.y, 215))
	fm.set_shader_parameter("count", eyes.size())
	eyes.resize(14)
	fm.set_shader_parameter("eyes", eyes)
	if bands.size():
		_wake(true)
	else:
		flow += dt
		if flow >= 0.1 and ready_:  # вода течёт 10 раз в секунду
			flow = 0.0
			gm.set_shader_parameter("clock", fmod(Time.get_ticks_msec() / 1000.0, 3600.0))
			pen.queue_redraw()
			pen2.queue_redraw()
			_wake(true)
	# туман: каждый кадр только пока карта едет или открывается новое, иначе 12 раз в секунду
	puff_t += dt
	var here := Vector3(position.x, position.y, zoom)
	if mist.visible and (puff_t > 0.08 or here != puff_at or now_t < 1):
		puff_t = 0.0
		puff_at = here
		var need := Vector2i((v / zoom / 3).ceil()) + Vector2i(12, 12)
		if veil.size.x < need.x or veil.size.y < need.y:
			veil.size = Vector2i((need.x / 32 + 1) * 32, (need.y / 32 + 1) * 32)
		veil_at = ((-position / zoom - Vector2(12, 12)) / 3).floor() * 3
		veil.canvas_transform = Transform2D(0, Vector2(1 / 3.0, 1 / 3.0), 0, -veil_at / 3)
		mist.queue_redraw()
		puff.queue_redraw()
		veil.render_target_update_mode = SubViewport.UPDATE_ONCE

func to_screen(p: Vector2) -> Vector2:
	return position + p * zoom
func to_world(p: Vector2) -> Vector2:
	return (p - position) / zoom
func sees(p: Vector2) -> bool:
	return S.sees(p)

## обводка на земле. Дальняя половина уходит за дом (рисует under), ближняя остаётся перед ним
func ring(p: Vector2, r: float, col: Color, w := 5.0) -> void:
	_arc(top, 0, p, r, col, w)
func _arc(n: Node2D, a: float, p: Vector2, r: float, col: Color, w: float) -> void:
	n.draw_set_transform(p + Vector2(0, 14), 0, Vector2(1, 0.45))
	n.draw_arc(Vector2.ZERO, r, a, a + PI, 24, Color(D.INK, col.a), w + 4)
	n.draw_arc(Vector2.ZERO, r, a, a + PI, 24, col, w)
	n.draw_set_transform(Vector2.ZERO)
## все обводки сейчас: [где, радиус, цвет, толщина]
func rings() -> Array:
	var t = Time.get_ticks_msec() / 1000.0
	var l: Array = []
	if hover >= 0 and hover != pick:
		l.append([_mid(hover), _wide(hover) - 4, Color(1, 1, 1, 0.75), 3.0])
	if pick >= 0:
		l.append([_mid(pick), _wide(pick) + 2 + 3 * sin(t * 4), Color(1, 0.85, 0.35, 0.95), 5.0])
	if dot != Vector2.INF:
		l.append([dot - Vector2(0, 14), 17.0, Color(1, 1, 1, 0.8), 3.0])
	return l
## дом целиком внутри обводки: у Драконьей горы она шире
func _wide(i: int) -> float:
	if map.nodes[i].has("hollow"):
		return 78.0
	if map.nodes[i].has("art"):
		return D.land[map.nodes[i].art][2] * 0.5 + 6
	return {"cross": 36.0, "dragon": 106.0, "hydra": 122.0}.get(map.nodes[i].kind, 62.0)
func _mid(i: int) -> Vector2:
	return map.nodes[i].p - Vector2(0, 46 if map.nodes[i].kind == "hydra" else 0)
func _under() -> void:
	_steps()
	for q in rings():
		_arc(under, PI, q[0], q[1], q[2], q[3])

## след сапога: подошва и каблук. a — куда идут, side — левый или правый
func print_(q: Vector2, a: float, side: int, col: Color, k := 1.0) -> void:
	var o := q + Vector2.from_angle(a + PI / 2) * Vector2(1, 0.7) * 4.6 * side
	under.draw_set_transform_matrix(Transform2D(Vector2(1, 0), Vector2(0, 0.72), o) * Transform2D(a + 0.12 * side, Vector2.ZERO))
	for z in SOLE:
		under.draw_rect(Rect2(z[0] * k, z[1] * k, z[2] * k, z[3] * k), col)
const SOLE := [[-6.0, -2.0, 4.0, 4.0], [-1.0, -2.0, 2.0, 4.0], [1.0, -3.0, 5.0, 6.0], [6.0, -2.0, 1.0, 4.0]]
const STRIDE := 15.0
var been: Array = []  # следы за героем: [где, угол, нога, когда]
var gone := 0.0
var last_p := Vector2.INF
var foot := 1
## герой прошёл ещё немного: за ним остаются отпечатки и поднимается пыль
func _tread(p: Vector2) -> void:
	if last_p == Vector2.INF or last_p.distance_to(p) > 90:  # новый поход или перенос
		last_p = p
		been.clear()
		return
	var d := last_p.distance_to(p)
	if d < 0.5:
		return
	gone += d
	if gone >= STRIDE:
		gone = fmod(gone, STRIDE)
		foot = -foot
		been.append([p, (p - last_p).angle(), foot, Time.get_ticks_msec()])
		if been.size() > 40:
			been.pop_front()
	last_p = p
## следы ложатся на землю, под деревья и дома: впереди светятся те, по которым предстоит пройти, позади гаснут пройденные
func _steps() -> void:
	var now := Time.get_ticks_msec()
	been = been.filter(func(q): return now - q[3] < 7000)
	for q in been:
		var f: float = 1.0 - (now - q[3]) / 7000.0
		var snow: bool = map.snowy(q[0])
		print_(q[0], q[1], q[2], Color(Color("5f7f9c") if snow else Color("120c0a"), 0.62 * minf(1, f * 1.6)))
		var u: float = (now - q[3]) / 620.0
		if u < 1:  # пыль или снег из-под сапога
			under.draw_set_transform(q[0] - Vector2.from_angle(q[1]) * 5 * u - Vector2(0, 7 * u), 0, Vector2(1, 0.7))
			for z in [Vector2(-4, 0), Vector2(4, 1), Vector2(0, -3)]:
				under.draw_circle(z * (1 + u), 2.5 + 3.5 * u, Color(Color("dcebf4") if snow else Color("a08a68"), 0.34 * (1 - u)))
	var way: Array = [S.hero_pos()] + (Array(S.trail) if S.trail.size() else route)
	if way.size() > 1:
		var all := 0.0
		for i in way.size() - 1:
			all += way[i].distance_to(way[i + 1])
		var u := STRIDE * 1.2  # считаем от цели: пока герой идёт, следы стоят на месте
		var n := 0
		var back := 0.0
		for i in range(way.size() - 1, 0, -1):
			var L: float = way[i].distance_to(way[i - 1])
			var a: float = (way[i] - way[i - 1]).angle()
			while u < L:
				var ahead := all - back - u
				if ahead > 12:
					var glow := pow(maxf(0, cos((ahead - now * 0.11) * TAU / 210)), 6)  # тёплый свет бежит от героя к цели
					var q: Vector2 = way[i].move_toward(way[i - 1], u)
					var side := 1 if n % 2 else -1
					var near := clampf((ahead - 12) / 20, 0, 1)
					print_(q, a, side, Color(0.05, 0.03, 0.04, 0.8 * near), 1.7)
					print_(q, a, side, Color(Color("dcb264").lerp(Color("fff6cc"), glow), (0.86 + 0.14 * glow) * near), 1.18)
				u += STRIDE
				n += 1
			u -= L
			back += L
	under.draw_set_transform(Vector2.ZERO)
## угольки вокруг охраны: рисуются только когда круг сменился, мерцают в шейдере
func _embers() -> void:
	if ember_pic == null:
		var im := Image.create(11, 7, false, Image.FORMAT_RGBA8)
		var rows := ["...kkkkk...", ".kkkrrrkkk.", "kkrrrrrrrkk", "kkrrrwrrrkk", "kkrrrrrrrkk", ".kkkrrrkkk.", "...kkkkk..."]
		for y in 7:
			for x in 11:
				var c: String = rows[y][x]
				if c != ".":
					im.set_pixel(x, y, Color(0, 0, 0, 0.55) if c == "k" else Color(1, 1 if c == "w" else 0, 0, 0.9))
		ember_pic = ImageTexture.create_from_image(im)
	for q in ember_l:
		var n := int(q[1] / 4.5)
		for k in n:
			var p: Vector2 = q[0] + Vector2.from_angle(k * TAU / n) * q[1]
			embers.draw_texture(ember_pic, (p - Vector2(5, 3)).round(), Color(fposmod(k * 1.7, TAU) / TAU, 0, 0))
func _watchers() -> void:
	var hp := S.hero_pos()
	var l: Array = []
	for i in map.nodes.size():
		if map.nodes[i].p.distance_to(hp) < 420 and S.hostile(i) and S.scouted(i) and sees(map.nodes[i].p):
			l.append([map.nodes[i].p, S.watch(i).y])
	if l != ember_l:
		ember_l = l
		embers.queue_redraw()

## рост фигурки. В долине отряд игрока кажется маленьким рядом с великанами, боссы крупнее всех
func fig(id: String) -> float:
	var b: String = D.units[id].branch
	return FIG * D.slim(id) * (2.1 if b == "boss" else 1.5 if b in D.GIANTS and map.vale else 0.9 if map.vale else 1.0)
## окна, факелы и жаровни долины: каждый огонь дышит сам по себе
func _lights(i: int, t: float) -> void:
	var n: Dictionary = map.nodes[i]
	var o: Vector2 = n.p
	if n.has("hollow"):  # само здание стоит на соседней карте
		if yon == null:
			return
		o = yon.nodes[yon.start].p + yon_o
	for q in D.glow[n.art]:
		_light(o + Vector2(q[0], q[1]), q[2], q[3], t)
func _light(p: Vector2, r: float, warm: float, t: float) -> void:
	var u := 0.5 + 0.3 * sin(t * 5.1 + p.x) + 0.2 * sin(t * 11.7 + p.y * 1.3)
	var k: float = r * (1.05 + 0.10 * u)
	top.draw_texture_rect(Field.spot, Rect2(p - Vector2(k, k), Vector2(k, k) * 2), false, Color(1.0, 0.56, 0.20, 0.20 + 0.10 * u) if warm > 0 else Color(0.30, 0.85, 1.0, 0.20 + 0.12 * u))
	if r > 16:  # искры
		for j in 2:
			var s := fposmod(t * (0.5 + 0.13 * j) + p.x * 0.17 + j * 0.5, 1.0)
			top.draw_rect(Rect2((p + Vector2(sin(s * 6 + p.y) * 4, -s * r * 0.9)).round(), Vector2(1, 1) * (2 if s < 0.5 else 1)), Color(1.0, 0.72 - s * 0.3, 0.3, 1 - s) if warm > 0 else Color(0.6, 0.95, 1.0, 1 - s))
func _man(q: Array, p: Vector2, col: Color, t: float) -> void:
	if q[4]:
		var n: int = D.units[q[1]].sp.an.walk.size()
		D.frame(top, q[1], "walk", int(t * 11) % n, p, fig(q[1]), q[3] < 0, col)
	else:
		D.idle(top, q[1], p, fig(q[1]), q[3] < 0, col)
## над ледяной горой позёмка: ветер сдувает снег с вершины
func _frost(o: Vector2, t: float) -> void:
	for j in 8:
		var u := fposmod(t * 0.13 + j / 8.0, 1.0)
		var q := (o + Vector2(u * 74 - 10, sin(t * 0.6 + j * 2.4) * 5 + u * u * 26 - 4)).round()
		var r := 2 + int(u * 7)
		top.draw_rect(Rect2(q - Vector2(r * 2, r), Vector2(r * 4, r * 2)), Color(0.86, 0.94, 1.0, 0.24 * (1 - u) * minf(1, u * 8)))
	for j in 12:
		var u := fposmod(t * 0.24 + j * 0.37, 1.0)
		top.draw_rect(Rect2((o + Vector2(sin(j * 5.0) * 26 + u * 60, 6 + cos(j * 3.0) * 12 + u * 40)).round(), Vector2(2, 2)), Color(0.94, 0.98, 1.0, 0.9 * (1 - u)))
## топь живёт: гидра шевелит головами, пузыри лопаются, по воде тянется туман
const POOL := [Vector2(-52, -34), Vector2(-24, -12), Vector2(18, -16), Vector2(44, -28), Vector2(62, -44), Vector2(-66, -46), Vector2(2, -6), Vector2(34, -8)]
func _mire(i: int, t: float) -> void:
	var o: Vector2 = map.nodes[i].p
	var full: bool = S.lord(i) != ""
	if full:
		D.land_at(top, "hydra%d" % (int(t * 4.2) % 8), o.x, o.y + 18, 1.0)
	elif S.g.get("hydra", {}).get("off", false) and int(S.g.hydra.at) == i:
		_hydra_dive(o, t)
	for j in POOL.size():
		var u := fposmod(t * 0.42 + j * 0.383, 1.0)
		var k := floorf(t * 0.42 + j * 0.383)
		var q: Vector2 = (o + POOL[j] + Vector2(sin(k * 7.3 + j) * 9, cos(k * 5.1 + j) * 3)).round()
		if u < 0.55:
			var r := 1.0 + floorf(u * 5.5)
			for z in [[r + 1, r, "17150c"], [r, r + 1, "17150c"], [r, r - 1, "6d7050"], [r - 1, r, "6d7050"]]:
				top.draw_rect(Rect2(q - Vector2(z[0], r + z[1]), Vector2(z[0], z[1]) * 2), Color(z[2]))
			top.draw_rect(Rect2(q - Vector2(r - 1, r * 2 - 2), Vector2.ONE), Color("d3d6b4"))
		elif u < 0.8:
			var r := 3.0 + (u - 0.55) * 20
			for z in 6:
				top.draw_rect(Rect2((q + Vector2.from_angle(z * TAU / 6) * Vector2(r, r * 0.5) - Vector2(0, 2)).round(), Vector2(2, 1)), Color(0.62, 0.64, 0.48, (0.8 - u) * 4))
	if Field.spot:
		for j in 6:
			var u := fposmod(t * 0.035 + j / 6.0, 1.0)
			var q := o + Vector2(-120 + u * 240, -46 + (j * 29) % 56 + sin(t * 0.5 + j) * 4)
			top.draw_texture_rect(Field.spot, Rect2(q - Vector2(52, 15), Vector2(104, 30)), false, Color(0.62, 0.80, 0.52, 0.34 * sin(u * PI)))
func _top() -> void:
	if map != S.map:
		return
	var t = Time.get_ticks_msec() / 1000.0
	var hp = S.hero_pos()
	var see := _seen(190)
	for q in map.extra:
		if see.has_point(Vector2(q[1], q[2])) and S.lit(Vector2(q[1], q[2])):
			for z in D.glow[q[0]]:
				_light(Vector2(q[1] + z[0], q[2] + z[1]), z[2], z[3], t)
	# дым из труб
	for i in map.nodes.size():
		var k: String = map.nodes[i].kind
		if map.nodes[i].has("art"):
			if S.known(i) and see.has_point(map.nodes[i].p):
				_lights(i, t)
		elif k in ["village", "town", "tavern", "hut", "field"] and S.known(i):
			for j in 4:
				var u = fposmod(t * 0.22 + j * 0.25 + i * 0.37, 1.0)
				var q: Vector2 = map.nodes[i].p + Vector2(8 + sin(t + j * 2.0 + i) * 3 + u * 14, -34 - u * 34)
				var r = 3 + int(u * 4)
				top.draw_rect(Rect2((q - Vector2(r, r)).round(), Vector2(r * 2, r * 2)), Color(0.86, 0.86, 0.9, 0.34 * (1 - u)))
		elif k == "hydra" and S.known(i):
			_mire(i, t)
		elif k == "dragon" and map.ice() and S.known(i):
			_frost(map.nodes[i].p + Vector2(6, -100), t)
		elif k == "dragon" and S.known(i):  # дым и искры над Драконьей горой
			var o: Vector2 = map.nodes[i].p + Vector2(6, -100)
			for j in 7:
				var u = fposmod(t * 0.11 + j / 7.0, 1.0)
				var q = o + Vector2(sin(t * 0.7 + j * 2.4) * 4 + u * u * 46, -u * 62)
				var r = 3 + int(u * 9)
				top.draw_rect(Rect2((q - Vector2(r, r)).round(), Vector2(r * 2, r * 2)), Color(0.13, 0.10, 0.13, 0.42 * (1 - u) * minf(1, u * 8)))
			for j in 5:
				var u = fposmod(t * 0.35 + j * 0.21, 1.0)
				var q = (o + Vector2(sin(j * 5.0 + t) * 9 + u * 16, 4 - u * 44)).round()
				top.draw_rect(Rect2(q, Vector2(2, 2)), Color(1.0, 0.62 - u * 0.3, 0.2, 1 - u))
	# Visible frontier beacons distinguish charted roads from unexplored fog.
	for i in map.nodes.size():
		if S.known(i) and not S.scouted(i) and map.nodes[i].kind == "cross":
			var q: Vector2 = map.nodes[i].p - Vector2(0, 9 + sin(t * 3 + i) * 2)
			var pts = PackedVector2Array([q + Vector2(0,-9), q + Vector2(6,0), q + Vector2(0,9), q + Vector2(-6,0)])
			top.draw_colored_polygon(pts, Color("d8a84c"))
			top.draw_polyline(PackedVector2Array([pts[0],pts[1],pts[2],pts[3],pts[0]]), D.INK, 3)
	for q in rings():
		ring(q[0], q[1], q[2], q[3])
	# куда идём: следы рисует _steps, здесь только обводка цели
	var way: Array = [hp] + (Array(S.trail) if S.trail.size() else route)
	if way.size() > 1:
		if pick < 0:
			ring(way[-1] - Vector2(0, 14), 22 + 3 * sin(t * 4), Color(1, 0.85, 0.35, 0.95), 4)
			_arc(top, PI, way[-1] - Vector2(0, 14), 22 + 3 * sin(t * 4), Color(1, 0.85, 0.35, 0.95), 4)
	# отряды: [где, кто, цвет, куда смотрит, идёт ли, враг ли]
	var l: Array = []
	for q in S.walkers():
		if sees(q[0]):
			l.append([stand(q[0]), q[1], q[2], q[3], q[4] and walking, q[5], q[6]])
	for i in map.nodes.size():  # в долине охрану видно: великан стоит у своего дома, босс загородил дорогу
		var n: Dictionary = map.nodes[i]
		if n.has("art") and S.hostile(i) and S.scouted(i) and see.has_point(n.p):
			var lord: bool = S.lord(i) != ""
			var p: Vector2 = n.p + (Vector2(0, 10 if n.has("hollow") else 58) if lord else Vector2(D.land[n.art][2] * 0.5 * (1 if i % 2 else -1), 26))
			l.append([p, S.g.places[i].guard[0], Color.WHITE, 1 if hp.x > p.x else -1, false, -1, ""])
	l.append([hp + aside, S.hero().id, Color.WHITE, face, walking, 0])
	l.sort_custom(func(a, b): return a[0].y < b[0].y)
	for q in l:
		var p: Vector2 = q[0]
		var f: Array = D.units[q[1]].sp.fr[D.units[q[1]].sp.an.idle[0]]
		top.draw_set_transform(p + Vector2(0, 1), 0, Vector2(1, 0.42))
		top.draw_circle(Vector2.ZERO, 15 * maxf(1.0, fig(q[1]) / FIG / D.slim(q[1])), Color(0, 0.01, 0.04, 0.5))
		if q[5] == 0:  # своего героя видно сразу
			top.draw_arc(Vector2.ZERO, 19, 0, TAU, 28, D.INK, 5)
			top.draw_arc(Vector2.ZERO, 19, 0, TAU, 28, Color("d8b060"), 2.5)
		top.draw_set_transform(Vector2.ZERO)
		_man(q, p, q[2], t)
		if _cover(Rect2(p.x - 26, p.y - 54, 52, 55), p.y) and q[5] == 0:
			_man(q, p, Color(1, 1, 1, 0.4), t)  # герой за деревом чуть просвечивает
		if q[5] > 0:
			var n = "s_battle" if q[5] == 1 else "s_flagfoe"
			var a: Array = D.ui[n]
			D.spr(top, n, roundf(p.x - a[2] * 0.6), roundf(p.y + f[5] * fig(q[1]) - a[3] * 1.2 - 3 + sin(t * 3 + p.x) * 1.5), 1.2)
			if q[6]:  # «!» — гонится за героем, белый флажок — убегает
				var c = (p + Vector2(15, f[5] * fig(q[1]) - 13 - absf(sin(t * 6)) * 3)).round()
				var hunt: bool = q[6] == "hunt"
				for r in ([[0, 0, 4, 9], [0, 11, 4, 4]] if hunt else [[0, 0, 2, 15], [2, 0, 10, 7]]):
					top.draw_rect(Rect2(c + Vector2(r[0] - 2, r[1] - 2), Vector2(r[2] + 4, r[3] + 4)), D.INK)
				for r in ([[0, 0, 4, 9], [0, 11, 4, 4]] if hunt else [[0, 0, 2, 15], [2, 0, 10, 7]]):
					top.draw_rect(Rect2(c + Vector2(r[0], r[1]), Vector2(r[2], r[3])), Color("ff5a3c") if hunt else Color("f4f0e4") if r[0] else Color("a87444"))
	for i in map.nodes.size():  # дракон на своей горе: спокойно дышит, из ноздрей дымок
		if S.perched(i):
			var n = coat() + "drake%d" % (int(t * 3.6) % 8)
			var a: Array = D.land[n]
			var p: Vector2 = drake_at(i)
			D.land_at(top, n, p.x, p.y, 1.0)
			for j in 3:
				var u = fposmod(t * 0.42 + j / 3.0, 1.0)
				if fposmod(t, 6.0) < 3.6:
					var q = (p - Vector2(a[4], a[5]) + Vector2(1 - u * 13, a[3] * 0.56 - u * 7 + sin(t * 2 + j) * 1.5)).round()
					var r = 1 + int(u * 3)
					top.draw_rect(Rect2(q - Vector2(r, r), Vector2(r * 2, r * 2)), Color(Color(0.78, 0.90, 0.96) if map.ice() else Color(0.55, 0.52, 0.52), 0.4 * (1 - u)))
	_drake_fly(t)
	# птицы
	for b in birds:
		var w = int(t * 7 + b[3]) % 4
		for e in [-1, 1]:
			var y = [-3, 0, 2, 0][w]
			top.draw_rect(Rect2(roundf(b[0]) + (2 if e > 0 else -6), roundf(b[1]) + y, 4, 2), Color(0.12, 0.12, 0.2, 0.75))
			top.draw_rect(Rect2(roundf(b[0]) + (6 if e > 0 else -9), roundf(b[1]) + y * 1.8, 3, 2), Color(0.12, 0.12, 0.2, 0.75))
		top.draw_rect(Rect2(roundf(b[0]) - 2, roundf(b[1]), 4, 3), Color(0.12, 0.12, 0.2, 0.75))
