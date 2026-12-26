shader_type canvas_item;
// Пол поля боя: основной пол, второй (тропинка или мох), земля за краем, вода или лава, тени и огни.
// Дорогой шейдер, поэтому на экран он не рисует: Field печёт им картинку пола один раз, потом обновляет только воду и лаву (pen в field.gd)
uniform sampler2D fa : repeat_enable, filter_linear_mipmap;
uniform sampler2D fb : repeat_enable, filter_linear_mipmap;
uniform sampler2D fc : repeat_enable, filter_linear_mipmap;
uniform sampler2D fd : repeat_enable, filter_linear_mipmap;
uniform sampler2D way : filter_linear;    // тропа: видна и за краем поля
uniform sampler2D noise : repeat_enable, filter_linear;
uniform sampler2D mask : filter_linear;   // r второй пол, g вода, b тень, a темнота за краем
uniform vec2 org;
uniform vec2 size;
uniform vec2 shift;
uniform float lava = 0.0;
uniform float soft = 0.0;                 // край без стены: земля переходит плавно
uniform float gloom = 0.0;                // насколько темно вдали от огней
uniform vec3 tint = vec3(1.0);
uniform vec3 warm = vec3(1.0, 0.62, 0.28);
uniform vec3 lights[12];
uniform int count = 0;
uniform float neat = 0.0;                 // ковёр в зале: ровные края и кайма
uniform float wetness = 0.0;              // дождь: земля темнее и блестит
uniform float river = 0.0;                // вода течёт (поле с мостом)
uniform float frost = 0.0;                // у берега лёд
uniform float murk = 0.0;                 // 1 гнилая топь: вода чёрная с зеленью, 2 ледяная пещера: вода синяя
uniform float clock = 0.0;                // время воды и лавы: меняется несколько раз в секунду
uniform vec2 field;                       // размер поля в точках
uniform vec3 gone = vec3(0.03, 0.04, 0.07); // темнота, в которую земля уходит за краем
varying vec2 wp;
#include "res://shaders/water.gdshaderinc"
void vertex() { wp = VERTEX; }
vec4 px(sampler2D t, vec2 p) {
	vec2 w = max(fwidth(wp), vec2(0.0001));
	vec2 seam = floor(p + 0.5);
	vec2 q = seam + clamp((p - seam) / w, -0.5, 0.5);
	return textureGrad(t, q / 512.0, dFdx(wp) / 512.0, dFdy(wp) / 512.0);
}
float soften(vec2 p) {  // плавный шум без зерна
	vec2 n = floor(p);
	vec2 u = fract(p);
	u = u * u * (3.0 - 2.0 * u);
	vec4 h = fract(sin(vec4(dot(n, vec2(127.1, 311.7)), dot(n + vec2(1.0, 0.0), vec2(127.1, 311.7)), dot(n + vec2(0.0, 1.0), vec2(127.1, 311.7)), dot(n + vec2(1.0, 1.0), vec2(127.1, 311.7)))) * 43758.5453);
	return mix(mix(h.x, h.y, u.x), mix(h.z, h.w, u.x), u.y);
}
// трещины между плитами корки: x — расстояние до трещины, y — номер плиты
vec2 plates(vec2 p) {
	vec2 n = floor(p);
	float a = 9.0;
	float b = 9.0;
	float id = 0.0;
	for (int j = -1; j <= 1; j++) {
		for (int i = -1; i <= 1; i++) {
			vec2 c = n + vec2(float(i), float(j));
			vec2 h = fract(sin(vec2(dot(c, vec2(127.1, 311.7)), dot(c, vec2(269.5, 183.3)))) * 43758.5453);
			float d = distance(p, c + 0.5 + (h - 0.5) * 0.86);
			if (d < a) { b = a; a = d; id = h.x; } else if (d < b) { b = d; }
		}
	}
	return vec2(b - a, id);
}
void fragment() {
	vec2 p = wp + shift;
	vec2 f = floor(wp);
	vec4 m = texture(mask, (f - org) / size);
	float g1 = texture(noise, (f + shift) / 256.0).g - 0.5;
	float g2 = texture(noise, (f + 0.5) / 256.0).b - 0.5;
	float rag = g1 * 0.5 + g2 * 0.22;
	float grain = fract(sin(dot(mod(f + shift, 509.0), vec2(12.9898, 78.233))) * 43758.5453);
	vec4 a = px(fa, p);
	vec3 col = a.rgb;
	float hot = clamp((1.0 - a.a) * 4.0, 0.0, 1.0);
	float r = m.r + rag;
	col = mix(col, col * 0.72, smoothstep(0.30, 0.44, r) * (1.0 - smoothstep(0.50, 0.56, r)));
	vec4 b = px(fb, p + 77.0);
	float rb = smoothstep(0.47, 0.53, r);
	col = mix(col, b.rgb, rb);
	hot *= 1.0 - rb;
	float out_ = max(max(-f.x, f.x - field.x), max(-f.y, f.y - field.y - 90.0 * (1.0 - soft)));  // сколько точек за край
	float o = soft > 0.5 ? smoothstep(34.0, 64.0, out_ + rag * 90.0) : step(22.0, out_) * (1.0 - neat);
	col = mix(col, px(fc, p + 191.0).rgb * mix(0.62, 0.86, soft), o);
	hot *= 1.0 - o;
	float t0 = texture(way, (f - org) / size).r;
	float t = t0;
	float tr = smoothstep(0.47, 0.53, t);
	float worn = 1.0;
	vec3 path = px(fd, p + 33.0).rgb;
	if (neat < 0.5) {
		// тропа без ровного края: местами утоптана до земли, местами заросла, посередине бывает трава, край рассыпан комками
		vec2 e = floor(f / 2.0) * 2.0 + shift;
		worn = smoothstep(0.34, 0.64, texture(noise, e / 620.0 + 0.37).g * 0.75 + texture(noise, e / 260.0 + 0.11).b * 0.25);
		worn = mix(worn, 1.0, 0.85 * smoothstep(field.y - 210.0, field.y - 40.0, f.y));  // у выхода утоптано: видно, где уходить
		float lump = texture(noise, e / 96.0 + 0.6).g * 0.55 + texture(noise, e / 34.0).b * 0.45;
		float lone = fract(sin(dot(mod(e, 509.0), vec2(12.9898, 78.233))) * 43758.5453);
		t = t0 + g1 * 0.55 + (worn - 0.5) * 0.24;
		float bare = smoothstep(0.16, 0.86, t) * mix(0.80, 1.12, worn);
		bare -= (1.0 - worn) * 0.42 * smoothstep(0.70, 0.98, t0 + g1 * 0.3);
		float cut = mix(lump, lone, 0.30) * 0.86 + 0.10;
		tr = smoothstep(cut - 0.07, cut + 0.07, bare);
		col = mix(col, mix(col * 0.80, path, 0.30), smoothstep(0.10, 0.60, t));
		path = mix(path, col, mix(0.46, 0.06, worn));
		path *= 0.88 + 0.22 * smoothstep(0.35, 0.95, bare) + (lone - 0.5) * 0.07;
	} else {
		float thread = mod(f.x + f.y * 2.0, 4.0) < 1.0 ? 0.88 : 1.0;
		path = vec3(0.56, 0.13, 0.18) * thread * (1.0 + g2 * 0.25);
		path = t > 0.62 && t < 0.72 ? vec3(0.38, 0.07, 0.14) : path;
		path = t < 0.62 ? vec3(0.86, 0.64, 0.27) * (0.9 + 0.2 * mod(floor(f.y / 3.0), 2.0)) : path;
		path = t < 0.52 ? vec3(0.42, 0.24, 0.12) : path;
	}
	col = mix(col, path, tr);
	hot *= 1.0 - tr;
	// вода и лава
	float w = m.g + g1 * 0.22;
	if (lava > 0.5) {
		w += (soften(floor(f / 2.0) / 5.0) - 0.5) * 0.17 + (soften(floor(f / 2.0) / 14.0) - 0.5) * 0.16;  // рваный берег
	}
	float bank = smoothstep(0.30, 0.40, w);
	vec3 shore = mix(vec3(0.20, 0.24, 0.16), vec3(0.20, 0.07, 0.06), lava);
	col = mix(col, mix(col * 0.55, shore, 0.45), bank * lava);
	float wet = smoothstep(0.42, 0.46, w);
	if (lava < 0.5 && m.g > 0.01) {  // вода: m.g половина на самом берегу, 3 деления на точку
		float up = (texture(mask, (f - vec2(0.0, 6.0) - org) / size).g * 255.0 - 128.0) / 3.0;
		col = water_land(noise, col, f + shift, (m.g * 255.0 - 128.0) / 3.0, up, vec2(river, f.y), frost, clock, 1.4);
		if (murk > 1.5) col = mix(col, dot(col, vec3(0.3, 0.5, 0.2)) * vec3(0.52, 0.98, 1.45), 0.7 * (1.0 - smoothstep(0.30, 0.55, col.g)) * smoothstep(-6.0, 2.0, (m.g * 255.0 - 128.0) / 3.0 + g1 * 16.0));  // подо льдом вода синяя
		else if (murk > 0.5) {
			float deep = (m.g * 255.0 - 128.0) / 3.0 + g1 * 16.0;
			float l = dot(col, vec3(0.3, 0.5, 0.2));
			col = mix(col, vec3(0.62, 0.84, 0.44) * l * mix(1.15, 0.46, smoothstep(-1.0, 6.0, deep)), smoothstep(-12.0, 0.0, deep));
			if (deep > -1.0 && deep < 1.6 && grain > 0.3) col = vec3(0.36, 0.44, 0.24);  // пена у берега
			vec2 e = floor((f + shift) / 2.0) * 2.0;
			float weed = texture(noise, e / 150.0 + vec2(clock * 0.0010, 0.2)).g * 0.62 + texture(noise, e / 44.0 + 0.4).b * 0.38;
			if (deep > 4.0 && weed > 0.625) col = mix(vec3(0.16, 0.25, 0.09), vec3(0.40, 0.52, 0.17), step(0.5, grain) * 0.45 + smoothstep(0.625, 0.74, weed) * 0.55);  // ряска
		}
	}
	vec3 magma = vec3(0.0);
	float molten = 0.0;
	if (lava > 0.5 && w > 0.2) {
		// тяжёлая лава: тёмные плиты корки медленно плывут, между ними жар, у берега корка толще
		vec2 e = floor(f / 2.0) * 2.0;
		vec2 bend = vec2(soften(e / 24.0 + vec2(clock * 0.05, 0.0)), soften(e / 24.0 + vec2(40.0, clock * 0.06))) - 0.5;
		vec2 pl = plates((e + vec2(clock * 1.5, 4.0 * sin(clock * 0.13)) + bend * 24.0 + (vec2(soften(e / 9.0), soften(e / 9.0 + 70.0)) - 0.5) * 11.0) / vec2(33.0, 22.0));
		float heat = soften(e / 62.0 + vec2(clock * 0.03, -clock * 0.02)) * 0.7 + soften(e / 25.0 - clock * 0.03) * 0.3;
		float near = 1.0 - smoothstep(0.46, 0.66, w);
		float gap = mix(0.10, 0.60, smoothstep(0.40, 0.78, heat)) * mix(1.0, 0.5, near) * (1.0 + 0.16 * sin(clock * 1.1 + pl.y * 40.0));
		float k = pl.x / gap + (soften(e / 7.0) - 0.5) * 0.3;
		float rough = soften(e / 5.0 + pl.y * 90.0) * 0.6 + 0.4 * fract(sin(dot(mod(e, 509.0), vec2(12.9898, 78.233))) * 43758.5453);
		vec3 crust = mix(vec3(0.085, 0.050, 0.065), vec3(0.215, 0.125, 0.125), rough * 0.45 + pl.y * 0.25 + 0.30 * smoothstep(0.1, 0.7, pl.x));
		crust += vec3(0.42, 0.09, 0.03) * (1.0 - smoothstep(1.0, 1.7, k)) * 0.75;
		magma = k < 0.22 ? vec3(1.0, 0.90, 0.56) : k < 0.42 ? vec3(1.0, 0.70, 0.24) : k < 0.66 ? vec3(0.96, 0.44, 0.11) : k < 0.86 ? vec3(0.74, 0.20, 0.07) : k < 1.0 ? vec3(0.42, 0.09, 0.07) : crust;
		molten = 1.0 - smoothstep(0.7, 1.15, k);
		// жар лежит на камнях у берега
		col += vec3(0.46, 0.13, 0.03) * smoothstep(0.20, 0.42, w) * (1.0 - wet) * (0.75 + 0.25 * sin(clock * 0.9 + g1 * 12.0));
	}
	col = mix(col, magma, wet * lava);
	hot = max(hot, wet * lava * mix(0.45, 1.0, molten));
	float gl = step(0.80, texture(noise, vec2(f.x / 120.0, f.y / 60.0) + 0.3).g + 0.12 * sin(f.x * 0.05));
	col = mix(col, col * vec3(0.70, 0.76, 0.88) + gl * vec3(0.10, 0.14, 0.18), wetness);
	// тени по краям и огни
	float shade = clamp(m.b, 0.0, 1.0) * (1.0 - 0.45 * tr);
	float lit = 0.0;
	for (int i = 0; i < count; i++) {
		float d = distance(f * vec2(1.0, 1.25), lights[i].xy * vec2(1.0, 1.25)) / lights[i].z;
		lit = max(lit, clamp(1.0 - d, 0.0, 1.0));
	}
	lit = floor(lit * 9.0 + g2 * 0.9 + 0.5) / 9.0;
	float dark = max(shade * 0.72, gloom) * (1.0 - lit * 0.8);
	vec3 low = col * tint * mix(vec3(1.0), vec3(0.34, 0.40, 0.62), dark);
	low *= 1.0 - dark * 0.35;
	low += col * warm * lit * 0.62;
	col = mix(low, col * (1.05 + 0.12 * wet * lava * sin(clock * 2.0 + g1 * 9.0)), hot);
	// за краем земля ступенями уходит в темноту
	float far = m.a + (g1 * 0.45 + (grain - 0.5) * 0.10) * smoothstep(0.0, 0.2, m.a) * (1.0 - smoothstep(0.86, 1.0, m.a));
	col = mix(col, gone, clamp(floor(far * 9.0 + grain * 0.8) / 9.0, 0.0, 1.0));
	COLOR = vec4(col, 1.0);
}
