shader_type canvas_item;
// Земля карты: трава, снег, осень, дороги, вода. Дорогой шейдер: World печёт им картинку один раз и потом обновляет только воду
uniform sampler2D noise : repeat_enable, filter_linear;
uniform sampler2D mask : filter_linear;      // r вода (половина — берег), g дорога, b тень леса, a осень
uniform sampler2D trail : filter_linear;     // r близость к середине тропинки, g насколько она протоптана, b река, a поперёк течения
uniform vec2 world = vec2(1500.0, 2200.0);
uniform vec2 shift = vec2(0.0);
uniform float snow_y = 420.0;                // выше этой строки снег
uniform vec2 cold = vec2(-9999.0, 0.0);        // боковые врата: точка на границе карт, вокруг неё снег
uniform float vale = 0.0;                    // Долина великанов: камень вместо травы, пропасть вместо реки, m.a — лава
uniform float dark = 0.0;                    // подземелье
uniform float clock = 0.0;                   // время воды: World меняет его 10 раз в секунду
varying vec2 wp;
#include "res://shaders/water.gdshaderinc"
void vertex() { wp = VERTEX; }
vec3 pick(vec3 a, vec3 b, vec3 c, float t) { return t < 0.5 ? mix(a, b, t * 2.0) : mix(b, c, t * 2.0 - 1.0); }
// Тропинка: край рваный комьями, ширина гуляет, где мало ходят — трава посередине или одни колеи. Только целые точки, без размытия
vec3 path(vec3 col, vec2 p, vec2 tr, vec4 mid, float grain, float s) {
	float d = (1.0 - tr.r) * 32.0;
	float wide = texture(noise, p / 150.0 + 0.21).g;
	float clod = texture(noise, p / 52.0 + 0.63).g * 0.62 + texture(noise, p / 117.0 + 0.4).r * 0.18 + grain * 0.24;
	float t = clamp(tr.g + (wide - 0.5) * 0.55 - s * 0.10, 0.0, 1.0);
	float half_ = mix(8.0, 14.5, t) + (mid.g - 0.5) * 13.0 + (wide - 0.5) * 6.0;
	float full = clamp(0.5 + (half_ - d) / 13.0, 0.0, 1.0);
	float sway = texture(noise, p / 96.0 + 0.8).g - 0.5;    // колеи гуляют порознь
	float rut = 1.0 - abs(d - 5.4 + (wide - 0.5) * 4.0 + sway * 7.0) / (3.6 + sway * 3.0);
	float worn = smoothstep(0.16, 0.50, t + sway * 0.5);
	float bare = mix(max(rut * 0.94, full * 0.50), full, worn) - (1.0 - smoothstep(1.2, 3.8, d)) * (1.0 - smoothstep(0.38, 0.74, t)) * 0.55;
	// примятая трава по сторонам
	float near = clamp(0.5 + (half_ + 5.0 - d) / 12.0, 0.0, 1.0);
	if (near > clod) col = mix(col, mix(vec3(0.33, 0.31, 0.18), vec3(0.40, 0.46, 0.55), s), near > clod + 0.25 ? 0.66 : 0.38);
	float v = bare - clod;
	if (v < 0.0) return col;
	float k = 0.40 + t * 0.22 + (mid.r - 0.5) * 0.7 + (grain - 0.5) * 0.34 - max(rut, 0.0) * 0.26 * (0.4 + wide);
	k = v < 0.07 ? min(k, 0.22) : k;                       // комья по краю темнее
	k = clamp(floor(k * 5.0) / 4.0, 0.0, 1.0);
	vec3 earth = pick(vec3(0.27, 0.21, 0.15), vec3(0.42, 0.33, 0.23), vec3(0.58, 0.47, 0.34), k);
	vec3 pack = pick(vec3(0.27, 0.27, 0.32), vec3(0.38, 0.41, 0.48), vec3(0.54, 0.60, 0.67), k);
	pack = mix(pack, vec3(0.34, 0.29, 0.26), step(0.55, rut) * step(clod, 0.52) * 0.7);   // в колее сквозь снег видна земля
	vec3 c = mix(earth, pack, smoothstep(0.35, 0.65, s + (grain - 0.5) * 0.3));
	// камешки
	vec2 cell = floor(p / 8.0);
	vec4 h = texture(noise, (cell + 0.5) / 256.0 * 7.0 + 0.11);
	float pick_ = fract(h.b * 91.7 + h.r * 37.3);
	vec2 q = p - cell * 8.0 - 2.0 - floor(fract(vec2(pick_ * 53.0, pick_ * 97.0)) * 4.0);
	if (pick_ > 0.90 && q.x >= 0.0 && q.x < 2.0 + step(0.96, pick_) && q.y >= 0.0 && q.y < 2.0) c = q.y < 1.0 ? vec3(0.60, 0.57, 0.52) : vec3(0.22, 0.20, 0.20);
	return c;
}
vec2 spot(vec2 c, float no) { vec4 h = texture(noise, (mod(c, 256.0) + 0.5) / 256.0 + no); return 0.12 + 0.76 * fract(vec2(h.b * 61.7 + h.r * 13.1, h.g * 47.3 + h.b * 29.9)); }
// Замёрзшая вода: льдины, между ними трещины, кое-где торосы и наметённый снег. Стоит неподвижно. w < 0 — здесь уже открытая вода
vec4 floe(vec2 p, float d, float cool, float grain, vec4 mid, vec4 big) {
	p += (mid.rg - 0.5) * 26.0;
	float a = 9.0;
	float b = 9.0;
	vec2 own = vec2(0.0);
	vec2 q = p / vec2(74.0, 52.0);
	for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
		vec2 c = floor(q) + vec2(float(i), float(j));
		float l = distance(c + spot(c, 0.0), q);
		if (l < a) { b = a; a = l; own = c; }
		else b = min(b, l);
	}
	float edge = (b - a) * 32.0;
	vec2 h = spot(own, 0.31);
	float hold = cool + (h.x - 0.5) * 0.5;                                  // крайние льдины откололись
	float seam = hold > 0.80 ? 0.9 : 0.9 + (0.80 - hold) * 26.0;
	if (hold < 0.42 || edge < seam && hold < 0.66) return vec4(0.0, 0.0, 0.0, -1.0);
	float drift = texture(noise, p / 310.0 + 0.45).g * 0.66 + texture(noise, p / vec2(120.0, 47.0) + 0.2).g * 0.34;   // снег лежит полосами
	float k = clamp(0.30 + h.y * 0.24 + (drift - 0.5) * 0.9 + (grain - 0.5) * 0.10 + (big.r - 0.5) * 0.3, 0.0, 0.99);
	k = floor(k * 6.0) / 5.0;
	vec3 c = pick(vec3(0.300, 0.420, 0.520), vec3(0.475, 0.590, 0.665), vec3(0.735, 0.805, 0.845), k);
	float ridge = step(0.60, spot(own, 0.57).x);                            // торос: край льдины вздыблен
	if (edge < seam) c = vec3(0.150, 0.255, 0.350);
	else if (edge < seam + 1.6) c = mix(c, vec3(0.86, 0.91, 0.93), ridge > 0.5 ? 0.9 : 0.35);
	else if (edge < seam + 4.0 && ridge > 0.5) c *= 0.80;
	float vein = abs(texture(noise, p / 190.0 + h * 3.0).g - 0.5);           // тонкие трещины внутри льдины
	if (vein < 0.006 && k < 0.75) c = mix(c, vec3(0.80, 0.87, 0.91), 0.55);
	if (d < 5.0) c = mix(c, vec3(0.215, 0.300, 0.390), d < 2.0 ? 0.75 : 0.35); // у берега лёд просел
	return vec4(c, 1.0);
}
void fragment() {
	vec2 p = floor(wp) + shift;
	vec4 big = texture(noise, p / 900.0);
	vec4 mid = texture(noise, p / 256.0 + 0.37);
	float grain = texture(noise, (floor(p) + 0.5) / 256.0).b;
	vec4 m = texture(mask, floor(wp) / world);
	float t = clamp(big.r * 0.7 + mid.g * 0.5 - 0.1 + (grain - 0.5) * 0.16, 0.0, 1.0);
	vec3 col = pick(vec3(0.15, 0.23, 0.13), vec3(0.29, 0.36, 0.17), vec3(0.42, 0.47, 0.23), t);
	vec3 fall = pick(vec3(0.23, 0.22, 0.13), vec3(0.38, 0.34, 0.17), vec3(0.51, 0.43, 0.23), t);
	if (vale > 0.5) {
		vec3 bare_ = pick(vec3(0.125, 0.130, 0.145), vec3(0.205, 0.205, 0.195), vec3(0.310, 0.295, 0.235), t);
		vec3 moss = pick(vec3(0.105, 0.135, 0.110), vec3(0.165, 0.205, 0.130), vec3(0.245, 0.275, 0.155), t);
		col = mix(bare_, moss, smoothstep(0.46, 0.58, texture(noise, p / 420.0 + 0.7).g * 0.75 + mid.r * 0.25));
		float crack = abs(texture(noise, p / 170.0 + 0.55).g - 0.5);      // трещины в камне
		if (crack < 0.008 + (grain - 0.5) * 0.010) col *= 0.62;
	} else col = mix(col, fall, m.a * 0.75);
	float s = smoothstep(-90.0, 90.0, snow_y - wp.y + (big.a - 0.5) * 340.0 + (mid.g - 0.5) * 90.0);
	float sill = vale > 0.5 ? smoothstep(-70.0, 60.0, wp.y - world.y + 170.0 + (big.a - 0.5) * 200.0 + (mid.g - 0.5) * 70.0) : 0.0;   // у врат снова снег: за ними Север
	if (cold.x > -9000.0) {                                                   // боковые врата: снег по обе стороны границы
		sill = 1.0 - smoothstep(330.0, 520.0, distance(floor(wp), cold) + (big.a - 0.5) * 260.0 + (mid.g - 0.5) * 80.0);
	}
	s = max(s, sill);
	vec3 ice = pick(vec3(0.35, 0.45, 0.54), vec3(0.55, 0.64, 0.69), vec3(0.76, 0.82, 0.85), clamp(t * 1.15 + (grain - 0.5) * 0.12, 0.0, 1.0));
	if (vale > 0.5) ice *= mix(vec3(0.80, 0.84, 0.92), vec3(1.0), sill);
	col = mix(col, ice, s * 0.92);
	col = mix(col, vec3(0.06, 0.12, 0.11) + s * vec3(0.14, 0.18, 0.24), m.b * 0.72);
	if (grain > 0.94) col *= 1.1;
	if (grain < 0.06) col *= 0.9;
	vec2 tr = texture(trail, floor(wp) / world).rg;
	if (tr.r > 0.02) col = path(col, p, tr, mid, grain, s);
	if (m.r > 0.02) {
		vec2 uv = floor(wp) / world;
		vec2 river = texture(trail, uv).ba;
		vec3 land = col;
		col = water_land(noise, col, p, (m.r - 0.5) * 64.0, (texture(mask, uv - vec2(0.0, 6.0) / world).r - 0.5) * 64.0, vec2(step(0.5, river.x), (river.y - 0.5) * 128.0), s, clock, 1.0);
		float cool = clamp((snow_y - wp.y + (big.a - 0.5) * 300.0) / 420.0 + 0.62, 0.0, 1.5);
		if (vale < 0.5 && river.x < 0.5 && cool > 0.15) {
			float d = (m.r - 0.5) * 64.0 + (mid.g - 0.5) * 12.0 + (texture(noise, p / 58.0 + 0.17).g - 0.5) * 9.0;
			vec4 f = d > 0.0 ? floe(p, d, cool, grain, mid, big) : vec4(0.0, 0.0, 0.0, -1.0);
			if (f.w > 0.0) col = f.rgb;
			else if (d > -14.0 && d <= 0.0 && cool > 0.7) col = mix(land, vec3(0.80, 0.86, 0.89), d > -3.0 ? 0.55 : 0.0);
		}
		if (vale > 0.5 && river.x > 0.5) {                                    // пропасть: край, отвесная стена и ледяная река на дне
			float rag = (mid.g - 0.5) * 16.0 + (texture(noise, p / 37.0).g - 0.5) * 8.0;
			float d = (m.r - 0.5) * 64.0 + rag;
			float top = (texture(mask, uv - vec2(0.0, 30.0) / world).r - 0.5) * 64.0 + rag;
			float low = (texture(mask, uv + vec2(0.0, 7.0) / world).r - 0.5) * 64.0 + rag;
			if (d < -7.0) col = land;
			else if (d < 0.0) col = mix(land, vec3(0.40, 0.39, 0.40), 0.55) * (d < -5.0 ? 0.62 : 1.0);
			else if (top < 0.0) {
				float seam = texture(noise, vec2(floor(p.x / 5.0) / 51.0, floor((p.y + (mid.g - 0.5) * 20.0) / 6.0) / 43.0)).b;
				float down = clamp((top + 30.0) / 30.0, 0.0, 1.0);          // 0 у самого края, 1 у воды
				col = mix(vec3(0.10, 0.10, 0.135), vec3(0.345, 0.335, 0.355), clamp(seam * 0.9 + 0.35 - down * 0.75, 0.0, 1.0));
				if (mod(floor(p.y + (mid.g - 0.5) * 20.0), 6.0) < 1.0) col *= 0.70;
				if (d < 3.0) col = vec3(0.44, 0.43, 0.44);
			} else {
				col = col * vec3(0.62, 0.86, 1.18) + vec3(0.0, 0.012, 0.030);
				if (top < 5.0) col *= 0.55;
				if (low < 3.0) col = vec3(0.075, 0.080, 0.110);               // ближний край бросает тень
			}
		}
	}
	if (vale > 0.5 && m.a > 0.02) {                                          // лава течёт под коркой
		p = floor(p / 2.0) * 2.0;
		vec2 q = p - vec2(0.0, floor(clock * 3.0) * 2.0);
		float heat = m.a * 0.80 + (texture(noise, q / 83.0).g - 0.5) * 1.10 + (texture(noise, p / 41.0 + clock * 0.01).g - 0.5) * 0.50;
		if (heat > 1.02) col = vec3(0.98, 0.70, 0.30);
		else if (heat > 0.88) col = vec3(0.88, 0.40, 0.12);
		else if (heat > 0.72) col = vec3(0.60, 0.17, 0.08);
		else if (heat > 0.40) col = vec3(0.17, 0.10, 0.115) * (grain > 0.6 ? 1.35 : 1.0);
		else col = mix(col, vec3(0.17, 0.09, 0.07), clamp(m.a * 2.2, 0.0, 0.7));
	}
	vec3 cave = pick(vec3(0.10, 0.09, 0.15), vec3(0.19, 0.18, 0.25), vec3(0.30, 0.28, 0.35), t);
	col = mix(col, cave, dark);
	COLOR = vec4(col, 1.0);
}
