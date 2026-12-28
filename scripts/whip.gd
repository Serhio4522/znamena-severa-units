class_name Whip
extends Node2D
## Водяной хлыст магов воды: столб встаёт из воды или озерца, отводится назад и хлещет. Гнётся углами от основания к кончику.
## Рисунок тот же, что в «Тесте способностей» (../znamena-severa-units/art/hero/powers_mag.js, whipPose), точки красит shaders/whip.gdshader.
const N := 46
var b: Battle
var S: Vector2
var G: Vector2
var K := 1.0
var up := 520.0
var t0 := 0.0
var pond := false
var L := 0.0
var d := 1.0
var A := PackedFloat32Array()  # углы столба в миг удара, от вертикали к цели
var drops: Array = []
var water := Node2D.new()  # тело и пена
var puddle := Node2D.new()  # озерцо, под бойцами

static func soft(x: float) -> float:
	return smoothstep(0.0, 1.0, x)
static func rnd(i: int, s: int) -> float:
	return fposmod(sin(i * 12.9898 + s * 78.233) * 43758.5453, 1.0)

static func strike(b_: Battle, S_: Vector2, G_: Vector2, K_: float, f: int, H: float, pond_: bool) -> void:
	var w := Whip.new()
	w.b = b_
	w.S = S_.round()
	w.G = G_.round()
	w.K = K_
	w.up = minf(560, H - 30)
	w.t0 = b_.clk + H - w.up
	w.pond = pond_
	w.d = signf(G_.x - S_.x) if G_.x != S_.x else float(f)
	w.curve()
	w.spray()
	for n in [w.water, w.puddle]:
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/whip.gdshader")
		m.set_shader_parameter("bog", 1.0 if b_.pit() == "bog" else 0.0)
		m.set_shader_parameter("foot", w.S)
		m.set_shader_parameter("rad", Vector2(21, 8) * K_)
		n.material = m
	b_.add_child(w)
	w.add_child(w.water)
	w.puddle.show_behind_parent = true
	b_.add_child(w.puddle)
	w.water.draw.connect(w._water)
	w.puddle.draw.connect(w._puddle)

func curve() -> void:
	var T := G + Vector2(-2 * d, -12)
	var top := minf(S.y, T.y) - (92 + S.distance_to(T) * 0.22) * K
	var P := [S, Vector2(S.x - 10 * d, top + 18), Vector2(T.x - (T.x - S.x) * 0.12 - 6 * d, top - 26 * K), T]
	var q := PackedVector2Array()
	var l := PackedFloat32Array([0.0])
	for i in 161:
		var u := i / 160.0
		var w := 1.0 - u
		q.append(w * w * w * P[0] + 3 * w * w * u * P[1] + 3 * w * u * u * P[2] + u * u * u * P[3])
		if i:
			l.append(l[i - 1] + q[i].distance_to(q[i - 1]))
	L = l[160]
	var p := PackedVector2Array()
	var j := 0
	for i in N + 1:
		var w := L * i / N
		while j < 159 and l[j + 1] < w:
			j += 1
		p.append(q[j].lerp(q[j + 1], clampf((w - l[j]) / maxf(0.001, l[j + 1] - l[j]), 0, 1)))
	var o := 0.0
	for i in N:
		var v := p[i + 1] - p[i]
		o += angle_difference(o, atan2(v.x * d, -v.y))
		A.append(o)

func pose(t: float) -> Array:
	var h := t - up
	var grow := clampf(t / (up * 0.5), 0, 1)
	var len_ := 1.0 - pow(1.0 - grow, 2.6)
	var cock := soft((t - up * 0.22) / (up * 0.42))
	var fall := clampf((h - 150) / 420.0, 0, 1)
	var P := PackedVector2Array()
	var R := PackedFloat32Array()
	var p := S
	for i in N + 1:
		var q := float(i) / N
		R.append(maxf(1.6, K * ((8.8 * pow(1 - q, 0.9) + 3.6 - 1.2 * q) + 7 * exp(-q * 15) + 0.8 * exp(-pow((1 - q) * 11, 2))) * (1 + 0.09 * sin(q * 19 - t * 0.024)) * (0.45 + 0.55 * clampf(grow * 2.2 - q * 0.6, 0, 1)) * (1 - 0.3 * fall)))
		P.append(p)
		if i == N:
			break
		var sway := 0.2 * sin(q * 5.2 - t * 0.011) * (1 - q * 0.3)
		var back := -(0.06 + 2.75 * pow(q, 2.1)) + 0.1 * sin(q * 8 - t * 0.014)
		var v := lerpf(lerpf(sway, back, cock), A[i], pow(clampf((h + 215 - q * 105) / 110.0, 0, 1), 1.7))
		if h > 0:
			v += 0.48 * sin(h * 0.03 - q * 5) * exp(-h / 140.0) * q * (1 - q)
		p += Vector2(sin(v) * d, -cos(v)) * L / N * len_
	if fall:
		for i in range(1, N + 1):
			P[i].y = minf(lerpf(S.y, G.y, float(i) / N), P[i].y + 230 * fall * fall * (0.75 + 0.5 * rnd(i / 3, 5)))
	return [P, R]

func spray() -> void:
	var big := K > 1
	var add := func(t: float, q: float, v: Vector2, z: int, ms: float) -> void:
		var i := roundi(q * N)
		var a: Vector2 = pose(t)[0][i]
		drops.append({t = t, p = a, v = (pose(t + 12)[0][i] - a) / 12.0 * 0.55 + v, z = z, ms = ms, g = lerpf(S.y, G.y, q) + 8})
	for i in 12:
		add.call(20.0 + i * 20, 0.0, Vector2((rnd(i, 1) - 0.5) * 0.22, -0.16 - 0.16 * rnd(i, 2)), 2 + int(i % 3 == 0), 520.0)
	for i in (18 if big else 12):
		add.call(up - 190 + i * (10 if big else 14), 0.45 + 0.55 * rnd(i, 3), Vector2((rnd(i, 4) - 0.5) * 0.1, (rnd(i, 5) - 0.6) * 0.12), 2 + int(i % 3 == 0), 420.0)
	for i in (40 if big else 24):
		var a := (rnd(i, 6) - 0.5) * 2.6
		var s := (0.1 + 0.24 * rnd(i, 7)) * (1.15 if big else 0.9)
		drops.append({t = up + rnd(i, 8) * 40, p = G + Vector2((rnd(i, 9) - 0.5) * 20, -14), v = Vector2(sin(a), -cos(a) * 1.25) * s, z = 2 + i % 2 + int(big and i % 5 == 0), ms = 620.0, g = G.y + 8 + rnd(i, 3) * 8})
	for i in 18:
		add.call(up + 170 + i * 15, rnd(i, 11), Vector2((rnd(i, 12) - 0.5) * 0.08, 0.02), 2 + int(i % 4 == 0), 420.0)

func _process(_dt: float) -> void:
	var t: float = b.clk - t0
	if t > up + 900:
		puddle.queue_free()
		queue_free()
		return
	var h := t - up
	water.material.set_shader_parameter("t", t)
	water.material.set_shader_parameter("h", h)
	water.material.set_shader_parameter("fall", clampf((h - 150) / 420.0, 0, 1))
	water.material.set_shader_parameter("k", clampf(t / 160.0, 0, 1) * (1 - clampf((h - 330) / 220.0, 0, 1)))
	puddle.material.set_shader_parameter("t", t)
	puddle.material.set_shader_parameter("k", _open(t))
	water.queue_redraw()
	puddle.queue_redraw()
	queue_redraw()
func _open(t: float) -> float:
	return minf(soft((t + 60) / 260.0), soft((up + 900 - t) / 420.0))

func _tri(n: Node2D, P: PackedVector2Array, U: PackedVector2Array, C: PackedColorArray, I: PackedInt32Array) -> void:
	RenderingServer.canvas_item_add_triangle_array(n.get_canvas_item(), I, P, C, U)
func _oval(n: Node2D, r: Vector2, edge: float, c: Color, from := -1.0) -> void:
	var P := PackedVector2Array()
	var U := PackedVector2Array()
	for q in [Vector2(-1, from), Vector2(1, from), Vector2(1, 1), Vector2(-1, 1)]:
		U.append(Vector2(q.x * edge, q.y * edge))
		P.append(S + r * U[-1])
	_tri(n, P, U, PackedColorArray([c, c, c, c]), PackedInt32Array([0, 1, 2, 0, 2, 3]))
func _puddle() -> void:
	var t: float = b.clk - t0
	if pond and _open(t) > 0.05:
		_oval(puddle, Vector2(40, 16) * K * _open(t), 1.25, Color(1, 0, 0))

func _water() -> void:
	var t: float = b.clk - t0
	var h := t - up
	if t < 0:
		return
	if h < 550:
		_oval(water, Vector2(21, 8) * K, 1.4, Color(0.5, 0, 0))
	if h < 570:
		var q := pose(t)
		var P: PackedVector2Array = q[0]
		var R: PackedFloat32Array = q[1]
		var v := PackedVector2Array()
		var U := PackedVector2Array()
		var C := PackedColorArray()
		var I := PackedInt32Array()
		var s := 0.0
		for i in N + 2:
			var j := mini(i, N)
			var a := P[maxi(0, j - 1)]
			var z := P[mini(N, j + 1)]
			var tan_ := (z - a).normalized() if z.distance_to(a) > 0.01 else Vector2.UP
			var r := R[j]
			var p := P[j]
			if i > N:  # круглая голова за последней точкой
				p += tan_ * (r + 1)
			if i:
				s += p.distance_to(P[i - 1])
			var nrm := Vector2(-tan_.y, tan_.x) * (r + 1.5)
			for k in [-1, 1]:
				v.append(p + nrm * k)
				U.append(Vector2(s, k * (r + 1.5) / r))
				C.append(Color(0, r / 32.0, 0))
			if i:
				var o := i * 2
				I.append_array([o - 2, o - 1, o, o - 1, o + 1, o])
		water.material.set_shader_parameter("len", s - R[N] - 1)
		_tri(water, v, U, C, I)
	if h < 550:  # ближняя половина пены поверх столба
		_oval(water, Vector2(21, 8) * K, 1.4, Color(0.5, 0, 0), 0.0)

func _draw() -> void:  # брызги
	var C: Array = [Color("10140b"), Color("8e9a42"), Color("50551f"), Color("c8ca86")] if b.pit() == "bog" else [Color(0.043, 0.133, 0.247), Color(0.549, 0.839, 0.925), Color(0.165, 0.494, 0.706), Color(0.949, 0.988, 1.0)]
	var t: float = b.clk - t0
	for q in drops:
		var u: float = t - q.t
		if u < 0 or u > q.ms:
			continue
		var p: Vector2 = (q.p + q.v * u + Vector2(0, 0.00052 * u * u)).round()
		var z: int = q.z - int(u > q.ms * 0.7)
		if p.y > q.g or z < 1:
			continue
		if z > 2:
			draw_rect(Rect2(p + Vector2(1, 1), Vector2(z, z)), C[0])
		draw_rect(Rect2(p, Vector2(z, z)), C[1])
		draw_rect(Rect2(p + Vector2(0, z - 1), Vector2(z, 1)), C[2])
		if z > 1:
			draw_rect(Rect2(p, Vector2.ONE), C[3])
