extends RefCounted
## Очертания карты. У каждого похода своя фигура с бухтами и мысами: на Севере за берегом море, в долине стена гор.
## Левый и правый край записаны через каждые 10 точек высоты, остальное досчитывает land()

const STEP := 10
const KINDS := ["ромб", "полумесяц", "песочные часы", "клин", "перевёрнутый клин", "змея", "сапог", "овал"]
const WAIST := 880.0  # уже этого суша не бывает: иначе негде ходить
var W: float
var H: float
var kind := ""
var vale := false
var left := PackedFloat32Array()
var right := PackedFloat32Array()
var lean := [PackedFloat32Array(), PackedFloat32Array()]  # насколько берег пологий: до наклонного края ближе, чем по прямой вбок
var rag := FastNoiseLite.new()

func _init(seed: int, w: float, h: float) -> void:
	W = w
	H = h
	rag.seed = seed + 401
	rag.frequency = 0.011
	rag.fractal_octaves = 3
## Север: фигура, на ней бухты и мысы
var exit := 0  # у какого края врата: 0 вверху, 1 справа, 2 внизу, 3 слева
var woods := false  # за краем лес, и только одна сторона выходит к морю
var gate := 0.0  # высота врат, если они сбоку
func north(seed: int, exit_: int) -> void:
	exit = exit_
	var r := RandomNumberGenerator.new()
	r.seed = seed * 131 + 17
	kind = KINDS[r.randi() % KINDS.size()]
	var flip := r.randf() < 0.5
	var q := r.randf_range(0.38, 0.62)
	var ph := r.randf_range(-0.6, 0.6)
	var bites: Array = []  # [сторона, где, насколько вглубь, ширина]. Меньше нуля — мыс
	for k in 7:
		bites.append([r.randi() % 2, r.randf_range(0.14, 0.90) * H, r.randf_range(120, 280) if k < 4 else -r.randf_range(110, 200), r.randf_range(70, 150)])
	for i in int(H / STEP) + 1:
		var t := i * STEP / H
		var a := 0.03
		var b := 0.97
		match kind:
			"ромб":
				var k := 0.25 + 0.23 * (t / q if t < q else (1 - t) / (1 - q))
				a = 0.5 - k
				b = 0.5 + k
			"полумесяц":
				a = 0.03 + 0.38 * pow(sin(PI * t), 1.5)
				b = 0.98 - 0.16 * pow(2 * t - 1, 2)
			"песочные часы":
				var k := 0.47 - 0.24 * exp(-pow((t - q) / 0.17, 2))
				a = 0.5 - k
				b = 0.5 + k
			"клин":
				a = 0.26 - 0.23 * t
				b = 0.74 + 0.23 * t
			"перевёрнутый клин":
				a = 0.03 + 0.24 * t
				b = 0.97 - 0.24 * t
			"змея":
				var c := 0.5 + 0.19 * sin(TAU * t * 1.15 + ph)
				a = c - 0.29
				b = c + 0.29
			"сапог":
				a = 0.03 + 0.10 * t
				b = lerpf(0.60, 0.97, smoothstep(q - 0.13, q + 0.13, t))
			"овал":
				var k := 0.47 * sqrt(maxf(0.1, 1 - pow((t - 0.5) / 0.60, 2)))
				a = 0.5 - k
				b = 0.5 + k
		if flip:
			var z := a
			a = 1 - b
			b = 1 - z
		a *= W
		b *= W
		for s in bites:
			var d: float = s[2] * exp(-pow((i * STEP - s[1]) / s[3], 2))
			if s[0]:
				b -= d
			else:
				a += d
		if t > 0.93:  # нижние углы круглые
			var k := pow((t - 0.93) / 0.07, 2) * 190
			a += k
			b -= k
		if t < 0.07 and exit:
			var k := pow((0.07 - t) / 0.07, 2) * 190
			a += k
			b -= k
		left.append(a)
		right.append(b)
	_settle(WAIST)
	if woods:
		_bay(r)
## где у карты море: одна сторона или угол, напротив врат его не бывает
var bay := Vector2.ZERO
var bay_r := Vector2.ONE
func _bay(r: RandomNumberGenerator) -> void:
	var at := []
	for k in 2:
		if exit != (3 if k == 0 else 1):
			for y in [0.16, 0.5, 0.74, 1.0]:
				at.append(Vector2(W * k, H * y))
	at.append(Vector2(W * 0.5, H))
	if exit:
		at.append(Vector2(W * 0.5, 0))
	bay = at[r.randi() % at.size()]
	bay_r = Vector2(1500, r.randf_range(560, 840))
	if bay.x > 0 and bay.x < W:
		bay_r = Vector2(r.randf_range(640, 860), 620)
	elif bay.y >= H:
		bay_r = Vector2(1250, r.randf_range(700, 1000))
	if exit == 0 and bay.y < H * 0.3:  # у верхних врат суша
		bay.y += 260
## сколько точек до края моря: внутри больше нуля. Море начинается там, где кончается суша, а по бокам его сменяет лес
func sea(p: Vector2) -> float:
	if not woods:
		return 999.0
	var q := (p - bay) / bay_r
	var d := (1 - q.length()) * minf(bay_r.x, bay_r.y)
	return d + rag.get_noise_2d(p.x * 0.5 + 300, p.y * 0.5) * 150 if absf(d) < 260 else d
## долина: стены гор то подходят к дорогам, то отступают. near — на сколько можно подойти: [слева, справа] через каждые 10 точек
func valley(seed: int, near: Array) -> void:
	vale = true
	var r := RandomNumberGenerator.new()
	r.seed = seed * 137 + 29
	var n := FastNoiseLite.new()
	n.seed = seed + 77
	n.frequency = 0.0021
	for i in int(H / STEP) + 1:
		if exit:  # у боковых врат гряда толще
			var k := 1 - smoothstep(300, 620, absf(i * STEP - gate))
			near[0 if exit == 1 else 1][i] = lerpf(near[0 if exit == 1 else 1][i], minf(400, near[0][i]) if exit == 1 else maxf(W - 400, near[1][i]), k)
		var u := clampf(0.55 + n.get_noise_2d(i * STEP, 0) * 1.7, 0, 1)
		var v := clampf(0.55 + n.get_noise_2d(i * STEP, 900) * 1.7, 0, 1)
		if exit:
			var k := 1 - smoothstep(300, 620, absf(i * STEP - gate))
			if exit == 1:
				u = maxf(u, k)
			else:
				v = maxf(v, k)
		left.append(lerpf(50, near[0][i], u))
		right.append(W - lerpf(50, W - near[1][i], v))
	_settle(0)
## рваный край, не слишком узко, наверху хватает места вратам
func _settle(waist: float) -> void:
	var n := left.size()
	for i in n:
		var y := i * STEP
		var a := left[i] + rag.get_noise_2d(50, y * 0.6) * 85
		var b := right[i] + rag.get_noise_2d(950, y * 0.6) * 85
		if waist > 0:
			if woods and exit and absf(y - gate) < 340:  # у врат суша доходит до самого края карты
				if exit == 1:
					b = lerpf(W - 40, b, smoothstep(200, 340, absf(y - gate)))
				else:
					a = lerpf(40, a, smoothstep(200, 340, absf(y - gate)))
			if y < 420 and exit == 0:
				a = minf(a, W / 2 - 380)
				b = maxf(b, W / 2 + 380)
			var lack := waist - (b - a)
			if lack > 0:
				a -= lack / 2
				b += lack / 2
			if a < 36:
				b = maxf(b, 36 + waist)
			if b > W - 36:
				a = minf(a, W - 36 - waist)
		left[i] = clampf(a, 36, W - 36)
		right[i] = clampf(b, 36, W - 36)
	for l in [left, right]:  # сгладить ступеньки
		var was: PackedFloat32Array = l.duplicate()
		for i in n:
			var s := 0.0
			for k in range(-3, 4):
				s += was[clampi(i + k, 0, n - 1)]
			l[i] = s / 7
	for k in 2:
		var l: PackedFloat32Array = [left, right][k]
		for i in n:
			lean[k].append(1 / sqrt(1 + pow((l[mini(n - 1, i + 3)] - l[maxi(0, i - 3)]) / (6.0 * STEP), 2)))
func side(y: float, k: int) -> float:
	var l: PackedFloat32Array = right if k else left
	var u := clampf(y / STEP, 0, l.size() - 1.001)
	return lerpf(l[int(u)], l[int(u) + 1], u - int(u))
func slope(y: float, k: int) -> float:
	return maxf(0.45, lean[k][clampi(int(y / STEP), 0, lean[k].size() - 1)])
## нижний и верхний берега тоже неровные
func _rough(x: float, no: float) -> float:
	return clampf(0.5 + rag.get_noise_2d(x * 0.22, no) * 1.3, 0, 1) * 74
## сколько точек от p до края суши: внутри больше нуля, за краем меньше
func land(p: Vector2) -> float:
	var i := clampi(int(p.y / STEP), 0, left.size() - 1)
	var d := minf((p.x - side(p.y, 0)) * lean[0][i], (side(p.y, 1) - p.x) * lean[1][i])
	if not vale:
		d = minf(d, H - 64 - p.y - _rough(p.x, 5000))
		d = minf(d, p.y - 56 - _rough(p.x, 7000)) if exit else maxf(d, 150 - p.y)  # за верхними вратами сплошная земля: там уже горы долины
	return d + rag.get_noise_2d(p.x * 1.7, p.y * 1.7) * 26 if absf(d) < 90 else d
