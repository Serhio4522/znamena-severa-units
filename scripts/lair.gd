extends RefCounted
## Хозяева мест: дракон на Драконьей горе и ядовитая гидра в Гнилой топи. Один сильный зверь и подходящие ему приспешники.
## Все числа собраны здесь: во сколько раз хозяин крепче обычного и сколько золота лежит в его логове

const LORD := {
	ognennyy_drakon = {hp = 2.2, atk = 1.0, fear = 1.9, gold = 160},
	ledyanoy_drakon = {hp = 1.9, atk = 0.95, fear = 1.9, gold = 160},
	yadovitaya_gidra = {hp = 2.2, atk = 1.1, fear = 1.7, gold = 120},
	strazh_vrat = {hp = 1.0, atk = 1.0, fear = 2.0, gold = 300},  # боссы: их сила записана прямо в схеме, страница 27
	skovanny_vozhak = {hp = 1.0, atk = 1.0, fear = 2.1, gold = 600}}
const Bosses := preload("res://scripts/bosses.gd")
## помощников не больше двух: бой идёт с самим боссом (просьба автора 02.01.2027)
const FIRE := ["ognennyy_drakon", "piromant", "ogneduv"]
const ICE := ["ledyanoy_drakon", "ledyanoy_prizrak", "stuzhnik"]
const MIRE := ["yadovitaya_gidra", "ub_alkhimik", "vedun"]

## охрана места: kind dragon или hydra. few — остатки свиты в дальнем логове
static func pack(kind: String, ice: bool, few := false) -> Array:
	var l: Array = MIRE if kind == "hydra" else ICE if ice else FIRE
	return l.slice(0, 2 if few else l.size())
## поле боя хозяина
static func field(id: String) -> String:
	return {ledyanoy_drakon = "icelair", yadovitaya_gidra = "mire", strazh_vrat = "vgate", skovanny_vozhak = "vthrone"}.get(id, "lava")
## хозяин в бою крепче обычного зверя
static func crown(bt: Battle, id: String) -> void:
	for e in bt.men:
		if e.id == id and not e.ally and LORD.has(id):
			e.mx = ceili(e.mx * LORD[id].hp * S.hard().boss)
			e.hp = e.mx
			e.h.lord = 1  # этого не добивают: scripts/parting.gd
			e.atk_up += LORD[id].atk - 1.0
			Bosses.make(bt, e)
			return
## fear — пламя и яд бьют сразу многих, этого по здоровью и атаке не видно
## во сколько раз он опаснее: для подписи «слабее вас» или «сильнее вас»
static func weight(id: String) -> float:
	return sqrt(LORD[id].hp * LORD[id].atk) * LORD[id].get("fear", 1.0) if LORD.has(id) else 1.0
## старое сохранение: топи с гидрой на карте не было, а на горе сидели сразу три зверя
static func mend(S: Node) -> void:
	var l: Array = S.g.places
	for i in range(l.size(), S.map.nodes.size()):
		l.append({owner = 0, guard = S.guard(S.map.nodes[i].kind, i) if S.held(i) else [], stock = [], day = 0, done = false, bless = 0})
	for i in l.size():
		if S.perched(i) and l[i].guard.size() and l[i].guard[0] in ["ognennyy_drakon", "ledyanoy_drakon"]:
			l[i].guard = pack("dragon", S.map.ice(), S.map.nodes[i].kind != "dragon")
