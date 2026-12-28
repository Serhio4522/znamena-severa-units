shader_type canvas_item;
// Водяной хлыст, его озерцо и пена у основания: точка за точкой, как в «Тесте способностей» (art/hero/powers_mag.js)
// COLOR.r: 0 тело (UV.x путь от основания, UV.y поперёк -1..1, COLOR.g радиус/32), 1 озерцо, 0.5 пена (UV — место от середины в радиусах)
uniform float t = 0.0;  // мс от начала
uniform float h = 0.0;  // мс от удара
uniform float fall = 0.0;
uniform float len = 100.0;
uniform float k = 1.0;  // у озерца и пены: сколько показать
uniform vec2 foot;
uniform vec2 rad;
varying vec2 wp;
uniform float bog = 0.0;  // 1 — хлыст из болотной тины
#define OUT (bog > 0.5 ? vec3(0.063, 0.078, 0.043) : vec3(0.043, 0.133, 0.247))
#define FOAM (bog > 0.5 ? vec3(0.784, 0.792, 0.525) : vec3(0.949, 0.988, 1.0))
#define FOAM2 (bog > 0.5 ? vec3(0.682, 0.706, 0.384) : vec3(0.69, 0.863, 0.941))
vec3 tone(float x) {
	if (bog > 0.5) return x < 0.24 ? vec3(0.129, 0.145, 0.067) : x < 0.44 ? vec3(0.224, 0.220, 0.094) : x < 0.64 ? vec3(0.314, 0.333, 0.122) : x < 0.84 ? vec3(0.416, 0.471, 0.169) : vec3(0.557, 0.604, 0.259);
	return x < 0.24 ? vec3(0.071, 0.247, 0.42) : x < 0.44 ? vec3(0.106, 0.353, 0.557) : x < 0.64 ? vec3(0.165, 0.494, 0.706) : x < 0.84 ? vec3(0.282, 0.659, 0.831) : vec3(0.549, 0.839, 0.925);
}
float hash(vec2 p) {
	p = fract(p * vec2(0.1031, 0.1030));
	p += dot(p, p.yx + 33.33);
	return fract((p.x + p.y) * p.x * 7.13);
}
float wav(vec2 p, float s) {
	p += s * 17.0;
	vec2 i = floor(p);
	vec2 f = p - i;
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}
void vertex() { wp = VERTEX; }
void fragment() {
	vec2 at = floor(wp) + 0.5;
	vec2 d = at - wp;
	vec2 s = vec2(d.x / dFdx(wp).x, d.y / dFdy(wp).y);
	vec2 u = UV + dFdx(UV) * s.x + dFdy(UV) * s.y;
	vec2 dir = normalize(vec2(dFdx(UV).y / dFdx(wp).x, dFdy(UV).y / dFdy(wp).y) + 1e-6);  // куда растёт v
	vec3 col;
	if (COLOR.r < 0.25) {
		float r = COLOR.g * 32.0;
		float q = u.x / len;
		float v = u.y;
		float over = max(0.0, (u.x - len) / r);
		float av = max(abs(v), length(vec2(v, over)) * step(0.001, over));
		float e = (1.0 - av) * r;
		if (e < 0.0) discard;
		vec2 b = (at - foot) / (rad * 0.8);
		if (b.y > 0.0 && q < 0.3 && dot(b, b) > 1.0) discard;
		float f = u.x - t * 0.2;
		if (fall > 0.0 && wav(at / vec2(5.0, 9.0), 13.0) * 0.65 + wav(vec2(at.x / 14.0, f / 18.0), 17.0) * 0.35 < fall * 1.02) discard;
		float edge = wav(vec2(f / 6.5, v > 0.0 ? 30.0 : 10.0), 11.0);
		if (e < 1.15) col = OUT;
		else if (e < 2.2 + 2.6 * edge * r / 11.0 && edge > 0.56 - 0.2 * q || q > 0.93 && wav(vec2(f / 5.0, v * 3.0 + 4.0), 21.0) > 0.42 || h > -150.0 && h < 120.0 && q > 0.55 && wav(vec2(f / 9.0, v * 4.0), 23.0) > 0.74) col = e < 2.1 ? FOAM2 : FOAM;
		else {
			float lit = -v * dot(dir, vec2(0.5, 0.62));
			float tw = fract(f / 40.0 + v * 0.42);
			col = tone(0.47 + 0.42 * lit + (wav(vec2(f / 20.0, v * 2.7 + 9.0), 3.0) - 0.5) * 0.62 + (tw < 0.17 ? 0.3 : tw < 0.27 ? -0.2 : 0.0));
		}
	} else if (COLOR.r > 0.75) {
		float a = atan(u.y, u.x);
		float z = length(u) + (wav(vec2(cos(a), sin(a)) * 2.2 + 9.0, 41.0) - 0.5) * 0.34;
		float ry = rad.y * 2.0 * k;
		if (z > 1.04) discard;
		if (z > 1.0 - 0.9 / ry) col = vec3(0.094, 0.149, 0.11);
		else if (z > 1.0 - 3.0 / ry) col = wav(at / vec2(4.0, 3.0) + vec2(0.0, t * 0.004), 43.0) > 0.45 ? FOAM2 : tone(0.7);
		else {
			float w = sin(z * 15.0 - t * 0.016) + (wav(at / vec2(9.0, 4.0) + vec2(0.0, t * 0.003), 45.0) - 0.5) * 1.5;
			col = tone(w > 1.05 ? 0.9 : w > 0.62 ? 0.7 : w > -0.35 ? 0.5 : 0.3);
		}
	} else {
		float z = wav(vec2(atan(u.y, u.x) * 3.2 + 20.0, t * 0.006), 31.0) * 0.55 + wav(at / vec2(5.0, 4.0) - vec2(0.0, t * 0.012), 33.0) * 0.45;
		float x = (1.0 - abs(length(u) - 0.86) / 0.42) * 0.6 + z * 0.75 - 0.72 + 0.2 * (k - 1.0);
		if (x <= 0.0) discard;
		col = x < 0.045 ? tone(0.3) : x < 0.12 ? FOAM2 : FOAM;
	}
	COLOR = vec4(col, 1.0);
}
