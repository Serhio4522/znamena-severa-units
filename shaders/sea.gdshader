shader_type canvas_item;
render_mode unshaded, blend_disabled;
// Собрано из ../znamena-severa-units/art/hero/sea.glsl (tools/export.py data): править там
uniform sampler2D noise : filter_linear, repeat_enable;
uniform vec2 at;
varying vec2 wp;
// Живая вода Хозяина океана. Один и тот же текст идёт на страницу (hero/powers_sea.js) и в игру (shaders/sea.gdshader, собирает tools/export.py).
// Волна — не картинка, а рельеф: у каждой точки поля есть высота воды, луч зрения идёт сверху вниз и находит поверхность.
// kind 0 — плёнка воды на земле, 1 — сама волна (полоса поля rows, чтобы бойцы стояли внутри воды), 2 — столб воды
uniform float kind;
uniform vec2 dir;    // куда катится
uniform float tt;    // секунды от начала
uniform float hold;  // сколько поднимается на месте
uniform float go;    // сколько катится
uniform float len;   // путь
uniform float wide;  // половина ширины
uniform float tall;  // высота гребня
uniform float seed;
uniform vec2 rows;   // какие y поля рисует эта полоса

float N(vec2 q) { vec2 i = floor(q), f = fract(q); return textureLod(noise, (i + f * f * (3.0 - 2.0 * f) + 0.5) / 64.0, 0.0).r; }
float ss(float a, float b, float x) { return smoothstep(a, b, x); }
vec3 hue(float k) {
	return k < 0.13 ? vec3(0.047, 0.208, 0.408) : k < 0.30 ? vec3(0.063, 0.325, 0.561) : k < 0.50 ? vec3(0.110, 0.471, 0.698) : k < 0.68 ? vec3(0.180, 0.612, 0.780) : k < 0.86 ? vec3(0.361, 0.784, 0.863) : vec3(0.643, 0.945, 0.925);
}
vec3 froth(float k) { return k < 0.34 ? vec3(0.537, 0.780, 0.902) : k < 0.55 ? vec3(0.784, 0.933, 0.973) : vec3(1.0); }

float lead(float t) {  // где гребень
	if (t < hold) return 0.0;
	float u = (t - hold) / go;
	return u < 1.0 ? len * (0.25 * u * u + 0.75 * u) : len + 44.0 * (1.0 - exp(-(t - hold - go) * 6.0));
}
float when_(float s) {  // когда гребень прошёл эту точку
	return hold + go * (sqrt(0.5625 + clamp(s / len, 0.0, 1.0)) - 0.75) * 2.0 + max(0.0, s - len) * 0.006;
}
float swell(float t) {  // рост и падение
	return ss(hold * 0.22, hold * 1.08, t) * (1.0 - ss(hold + go * 0.86, hold + go * 1.0 + 0.24, t));
}
float curl(float t) { return ss(hold * 0.75, hold + go * 0.16, t); }

// высота воды в точке g для луча на высоте z: гребень тем сильнее вынесен вперёд, чем он выше
float high(vec2 g, float z, float L, float a, float c, out float q, out float w, out float roll) {
	float s = dot(g, dir);
	w = dot(g, vec2(-dir.y, dir.x)); q = 99.0; roll = 0.0;
	float e = 1.0 - ss(wide * 0.34, wide, abs(w) + 16.0 * (N(vec2(w / 15.0 + seed, tt * 1.3)) - 0.5));
	float d = s - L + 20.0 * w * w / (wide * wide) - 15.0 * (N(vec2(w / 23.0 + seed, tt * 0.9)) - 0.5);
	if (e <= 0.0 || d > 34.0 || d < -120.0) return -1.0;
	float A = a * e * tall * (0.74 + 0.40 * N(vec2(w / 31.0 + seed * 3.0, tt * 1.5)));
	float r = z / tall;
	q = d - c * tall * 0.42 * r * r;
	float h = q < 0.0 ? A * (0.80 * exp(-q * q / (tall * 7.0)) + 0.20 * exp(q / (tall * 0.55))) : A * (1.0 - ss(0.0, tall * 0.24 + 2.0, q));
	h += a * e * 3.2 * (N(vec2(w / 9.0, s / 11.0 + tt)) - 0.4) * ss(-90.0, -20.0, q);
	h += c * a * e * 6.5 * N(vec2(w / 5.0 + seed, q / 6.0 + tt * 7.0)) * exp(-(q + 1.0) * (q + 1.0) / 40.0);
	float b = c * a * e * tall * (0.10 + 0.36 * N(vec2(w / 8.0, d / 9.0 - tt * 8.0))) * exp(-(d - 8.0) * (d - 8.0) / 70.0);
	roll = b > h ? 1.0 : 0.0;
	return max(h, b);
}

vec4 wave(vec2 p) {
	float L = lead(tt), a = swell(tt), c = curl(tt), q, w, f, near = 9.0;
	if (a > 0.02) {
		float top = min(tall * 1.42, rows.y - p.y);
		float z = top, step_ = 2.0;
		for (int i = 0; i < 42; i++) {
			if (z < 0.5) break;
			vec2 g = vec2(p.x, p.y + z);
			if (g.y < rows.x && near > 1.9) break;                                // дальше эту воду рисует другая полоса, но контур ставим, только если за ней пусто
			float h = high(g, z, L, a, c, q, w, f);
			if (h >= z && h > 3.6) {
				if (g.y < rows.x) { near = 9.0; break; }
				z += 1.0; g.y += 1.0;                                             // уточнить
				if (high(g, z, L, a, c, q, w, f) < z) { z -= 1.0; g.y -= 1.0; h = high(g, z, L, a, c, q, w, f); }
				float s = dot(g, dir), r = z / tall;
				float n1 = N(vec2(w / 5.0 + seed, q / 6.0 + tt * 6.0)), n2 = N(g / 4.0 + vec2(0.0, tt * 9.0));
				if (f > 0.5) return vec4(froth(n2 * 0.8 + 0.12 + 0.2 * r), 1.0);
				float lip = c * ss(-11.0, -2.0, q) * ss(0.34, 0.66, r / max(0.05, a));
				if (lip * (0.45 + 0.8 * n1) > 0.44) return vec4(froth(n1 * 0.55 + n2 * 0.4 + 0.08), 1.0);
				float k;
				if (q > 0.0) {                                                   // вогнутая передняя стена: внизу темно, у гребня свет насквозь
					k = 0.06 + 0.62 * pow(clamp(r / max(0.2, a), 0.0, 1.0), 1.3) + 0.42 * (N(vec2(w / 3.5, z / 19.0 - tt * 4.5)) - 0.5);
				} else {                                                         // спина: вода стоит, а волна идёт под ней — разводы закреплены за полем
					float hx = high(g + dir * 3.0, z, L, a, c, q, w, f) - h; high(g, z, L, a, c, q, w, f);
					k = 0.34 + 0.05 * hx + 0.34 * r + 0.62 * (N(vec2(w / 5.0, s / 27.0)) - 0.5) + 0.3 * (N(g / vec2(8.0, 5.0) + tt * 1.6) - 0.5);
					float lace = abs(N(vec2(w / 8.0, s / 15.0) + seed) - 0.5);
					if (c > 0.3 && lace < 0.045 * exp(q / 34.0) * 2.0) return vec4(froth(0.45 + 0.3 * n2), 1.0);
				}
				return vec4(hue(k), 1.0);
			}
			if (h > 6.0) near = min(near, z - h);
			z -= step_;
		}
	}
	for (int j = 0; j < 22; j++) {                                               // капли срываются с гребня
		float o = float(j), r1 = N(vec2(o * 3.7, seed * 7.0)), life = 0.42 + 0.3 * N(vec2(o * 5.1, seed + 9.0));
		float x = tt / life + r1 * 5.0, b = (floor(x) - r1 * 5.0) * life, u = tt - b, r2 = N(vec2(o * 2.3 + 0.5, floor(x) * 1.7 + 0.5)), r3 = N(vec2(o * 7.9, floor(x) * 3.1 + 0.5));
		float ab = swell(b) * (0.35 + 0.65 * curl(b));
		if (b < hold * 0.4 || ab < 0.25) continue;
		vec2 g = dir * (lead(b) + 4.0 + u * (90.0 + 150.0 * r3)) + vec2(-dir.y, dir.x) * (r2 - 0.5) * 2.2 * wide;
		if (g.y < rows.x || g.y >= rows.y) continue;
		float z = tall * ab * 0.8 + u * (60.0 + 110.0 * r1) - 330.0 * u * u;
		vec2 m = abs(p - floor(vec2(g.x, g.y - z)));
		if (z > 0.0 && max(m.x, m.y) < (r3 > 0.55 ? 1.6 : 0.8)) return vec4(r2 > 0.5 ? vec3(1.0) : vec3(0.643, 0.945, 0.925), 1.0);
	}
	return near < 1.9 ? vec4(0.043, 0.145, 0.298, 1.0) : vec4(0.0);
}

vec4 film(vec2 p) {  // вода на земле: заводь, из которой встаёт волна, след за ней и пенный накат в конце
	float s = dot(p, dir), w = dot(p, vec2(-dir.y, dir.x)), L = lead(tt);
	float n = N(p / 21.0 + seed), m = N(p / 7.0 + seed), e = wide * (0.97 + 0.0) - abs(w) + 26.0 * (n - 0.5) + 9.0 * (m - 0.5);
	float k0 = ss(0.0, hold * 0.8, tt), pool = 1.0 - length(vec2((s + 2.0) / (30.0 * k0 + 1.0), w / (wide * 0.98 * k0 + 1.0))) + 0.34 * (n - 0.5) + 0.16 * (m - 0.5);
	float tip = L + 9.0 - 20.0 * w * w / (wide * wide) + 26.0 * (N(vec2(w / 13.0 + seed, 3.0)) - 0.5) * ss(hold + go * 0.8, hold + go + 0.2, tt) - s;
	float age = tt - (s < 0.0 ? hold + 0.12 : when_(s)), dry = 1.12 - age / 1.15 - 0.62 * n - 0.36 * m, P = -1.0, edge = 9.0;
	if (tt > hold * 0.6 && s > 0.0) { edge = min(min(e, tip), dry * 26.0); P = edge; }
	float pd = tt < hold + 0.2 ? pool : min(pool, dry);
	if (pd * 26.0 > P) { P = pd * 26.0; edge = P; }
	if (P <= 0.0) {
		float damp = 1.0 - age / 2.1;
		return (s > 0.0 || pool > 0.0) && min(e, tip) > 0.0 && damp > 0.0 && tt > hold && age > 0.0 ? vec4(0.03, 0.09, 0.16, 0.30 * min(1.0, damp * 2.0)) : vec4(0.0);
	}
	if (edge < 1.7) return vec4(froth(0.4 + 0.5 * m), 0.95);
	float fresh = exp(-max(0.0, age) * 2.1) * ss(hold * 0.8, hold * 1.2, tt);
	float net = abs(N(p / 9.0 + vec2(tt * 0.5, seed)) - 0.5) + 0.6 * abs(N(p / 5.0 - vec2(seed, tt * 0.7)) - 0.5);
	if (net < 0.034 + 0.17 * fresh) return vec4(froth(0.22 + 0.5 * m + 0.2 * fresh), 0.92);
	float r = tt < hold * 1.1 && s < 34.0 ? 0.5 + 0.5 * sin(length(vec2(s * 1.6, w * 0.7)) * 0.42 - tt * 13.0) : 0.4;
	return vec4(hue(0.26 + 0.24 * r + 0.34 * N(p / vec2(9.0, 4.0) + tt * 1.4)), edge < 5.0 ? 0.72 : 0.86);
}

vec4 spout(vec2 p) {  // столб: p — от точки, где он бьёт; вверх отрицательный y. tall — высота, go — сколько стоит, wide — толщина
	float up = ss(0.0, 0.17, tt) * (1.0 + 0.10 * sin(min(tt, 0.5) * 12.0) * exp(-tt * 5.0)), down = ss(go - 0.26, go, tt);
	float H = tall * up * (1.0 - 0.55 * down) * (1.0 + 0.05 * (N(vec2(tt * 7.0, seed)) - 0.5)), y = -p.y, x = p.x + 5.0 * (N(vec2(y / 26.0 - tt * 5.0, seed)) - 0.5) * ss(0.0, 40.0, y);
	float t0 = down * tall * 0.75;                                                // в конце струя отрывается от земли и падает
	float r = wide * (0.62 + 0.30 * N(vec2(y / 11.0 - tt * 15.0, seed + 5.0))) + wide * 1.1 * exp(-max(y, 0.0) / 7.0) + wide * 0.8 * ss(H - 34.0, H - 4.0, y);
	float edge = 0.0, k = 0.0, side = x < 0.0 ? 3.0 : 11.0;
	// шапка: вода расходится, заворачивает вниз и рвётся на капли
	float ax = abs(x), R = wide * 2.75 * ss(0.05, 0.32, tt) * (1.0 - 0.3 * down), arc = H + 7.0 - 26.0 * pow(ax / R, 2.4) + 7.0 * (N(vec2(x / 6.0 + seed, tt * 8.0)) - 0.5);
	float hang = H - 14.0 - 30.0 * ss(0.25, 1.0, ax / R) * ss(0.12, 0.45, tt) - 34.0 * N(vec2(x / 5.0 + side, tt * 1.2)) * ss(0.2, 0.6, tt);
	bool cap = ax < R && y < arc && y > hang;
	float fall = N(vec2(x / 3.2 + side, y / 17.0 + tt * 6.5));
	if (cap && y < H - 18.0 && ax > r) cap = fall > 0.34 + 0.4 * (1.0 - ss(hang, H - 12.0, y));
	bool jet = ax < r && y > t0 && y < H;
	if (y < -9.0 || y > H + 16.0) jet = false;
	if (cap && (ax > r || y > H - 12.0)) {
		if (arc - y < 6.0 + 5.0 * fall) return vec4(froth(0.3 + 0.75 * N(p / 4.0 + vec2(0.0, tt * 7.0))), 1.0);
		return vec4(fall > 0.68 ? froth(fall) : hue(0.18 + 0.62 * fall + 0.10 * ss(0.0, -R, x)), 1.0);
	}
	if (jet) {
		float s = N(vec2(x / 3.0 + seed, y / 24.0 - tt * 13.0)), v = x / r;
		if (1.0 - abs(v) < 0.12) return vec4(0.047, 0.208, 0.408, 1.0);
		if (s > 0.72 || abs(v) > 0.7 && s > 0.52) return vec4(froth(s - 0.1), 1.0);
		return vec4(hue(0.52 - 0.34 * v + 0.75 * (s - 0.5)), 1.0);
	}
	// подножие: клокочущая пена кольцом
	float a = ss(0.02, 0.2, tt) * (1.0 - ss(go - 0.05, go + 0.35, tt)), b = 11.0 * a * (0.45 + 0.9 * N(vec2(p.x / 6.0 + seed, tt * 6.0)));
	float o = 1.0 - pow(p.x / (wide * 2.6), 2.0), by = p.y - 9.0 * sqrt(max(o, 0.0));
	if (o > 0.0 && by < 0.0 && p.y > 4.0 - b - 6.0 * o * a && a > 0.05) return vec4(froth(0.02 + 0.85 * N(p / 4.5 + vec2(0.0, tt * 5.0)) + 0.03 * -by), 1.0);
	for (int j = 0; j < 30; j++) {                                               // брызги
		float i = float(j), r1 = N(vec2(i * 3.7, seed * 7.0)), life = 0.5 + 0.35 * r1, q = tt / life + r1 * 7.0, bt = (floor(q) - r1 * 7.0) * life, u = tt - bt;
		float r2 = N(vec2(i * 2.3 + 0.5, floor(q) * 1.7 + 0.5)), r3 = N(vec2(i * 5.9, floor(q) * 2.9 + 0.5));
		if (bt < 0.0 || bt > go) continue;
		bool low = j > 17;
		vec2 c = low ? vec2((r2 - 0.5) * 2.0 * wide * 1.6 + (r2 - 0.5) * u * 190.0, 4.0 - u * (90.0 + 120.0 * r3) + 260.0 * u * u) : vec2((r2 - 0.5) * wide * 2.0 + (r2 - 0.5) * u * 230.0, -tall * ss(0.0, 0.17, bt) - u * (40.0 + 90.0 * r3) + 330.0 * u * u);
		vec2 m = abs(p - floor(c));
		if (c.y < 12.0 && max(m.x, m.y) < (r3 > 0.5 ? 1.6 : 0.8)) return vec4(r1 > 0.45 ? vec3(1.0) : vec3(0.643, 0.945, 0.925), 1.0);
	}
	if (ax < r + 1.6 && y > t0 && y < H) return vec4(0.043, 0.145, 0.298, 1.0);
	return vec4(0.0);
}

vec4 sea(vec2 p) { return kind < 0.5 ? film(p) : kind < 1.5 ? wave(p) : spout(p); }

void vertex() { wp = VERTEX; }
void fragment() { COLOR = sea(floor(wp) + at); }
