extends Node
## Звуки и музыка. Запись «имя*громкость@высота+второй звук», как в art/sound/sounds.py.

var files := {}
var keep := {}  # звуки, что уже играли: второй раз с диска не читаем
const KEEP := 70
var pool: Array[AudioStreamPlayer] = []
var cur := 0
var music: AudioStreamPlayer
var now := ""
var on := true
var music_on := true
var mute := false

func _ready() -> void:
	files = D.js("sounds.json")
	for i in 14:
		var p = AudioStreamPlayer.new()
		add_child(p)
		pool.append(p)
	music = AudioStreamPlayer.new()
	add_child(music)
	music.volume_db = -11
	music.finished.connect(func(): if now != "" and music_on: music.play())

func _go(path: String, vol: float, pitch: float) -> void:
	if not on or mute or not ResourceLoader.exists(path):
		return
	var p = pool[cur]
	cur = (cur + 1) % pool.size()
	if not keep.has(path):
		if keep.size() >= KEEP:
			keep.erase(keep.keys()[0])
		keep[path] = ResourceLoader.load_threaded_get(path) if ResourceLoader.load_threaded_get_status(path) in [ResourceLoader.THREAD_LOAD_IN_PROGRESS, ResourceLoader.THREAD_LOAD_LOADED] else load(path)
	p.stream = keep[path]
	p.volume_db = linear_to_db(clampf(vol, 0.02, 1.5)) - 4.0
	p.pitch_scale = clampf(pitch, 0.4, 2.2)
	p.play()

func rec(s: Variant, vol := 1.0) -> void:
	if s == null or mute or not on:
		return
	for part in str(s).split("+", false):
		var v := 1.0
		var h := 1.0
		var n = part
		if "@" in n:
			h = float(n.get_slice("@", 1).get_slice("*", 0))
			v = float(n.get_slice("@", 1).get_slice("*", 1)) if "*" in n.get_slice("@", 1) else v
			n = n.get_slice("@", 0)
		if "*" in n:
			v = float(n.get_slice("*", 1))
			n = n.get_slice("*", 0)
		if files.has(n):
			var l: Array = files[n]
			_go("res://sound/" + l[randi() % l.size()], v * vol * float(D.sound.vol.get(n, 1.0)), h * randf_range(0.97, 1.03))

## прочитать звуки заранее, в стороне от игры
func ready_for(l: Array) -> void:
	for s in l:
		for part in str(s).split("+", false):
			for f in files.get(part.get_slice("*", 0).get_slice("@", 0), []):
				var path := "res://sound/" + str(f)
				if not keep.has(path) and ResourceLoader.exists(path):
					ResourceLoader.load_threaded_request(path)

func ui(n: String, vol := 0.8) -> void:
	_go("res://sound/u_%s.wav" % n, vol, 1.0)
func tap() -> void:
	ui("ui_tap_%d" % (randi() % 3 + 1), 0.7)
func sting(n: String) -> void:
	_go("res://sound/%s.wav" % n, 0.8, 1.0)

func play(n: String) -> void:
	if now == n:
		return
	now = n
	music.stop()
	if n != "" and music_on and not mute:
		music.stream = load("res://sound/%s.wav" % n)
		music.play()

func set_music(v: bool) -> void:
	music_on = v
	if not v:
		music.stop()
	else:
		var n = now
		now = ""
		play(n)
