// Вода карты и поля боя: берег из мокрой грязи и камешков, рваная кромка, прилив и отлив, волны, пена, лёд. Только целые точки.
// p точка земли, D сколько точек от берега внутрь воды (на суше меньше нуля), up то же на 6 точек выше,
// gain во сколько раз вода светлее, flow.x река это или нет, flow.y поперёк течения, s снег 0..1
vec3 water_land(sampler2D ns, vec3 land, vec2 p, float D, float up, vec2 flow, float s, float t, float gain) {
	if (D < -24.0) return land;
	float grain = texture(ns, (floor(p) + 0.5) / 256.0).b;
	float clod = texture(ns, p / 58.0 + 0.17).g * 0.62 + texture(ns, p / 131.0 + 0.5).g * 0.22 + grain * 0.16;
	float big = texture(ns, p / 230.0 + 0.3).g - 0.5;
	float ice_on = step(0.5, s + (clod - 0.5) * 0.5);
	float d = D + (clod - 0.5) * 17.0 + big * 9.0;
	float tide = sin(t * 0.62 + big * 7.0 + p.x * 0.006) * 4.2 + sin(t * 1.37 + p.y * 0.021 + clod * 3.0) * 1.0;
	float e = d + tide;
	vec3 col = land;
	// берег: сухая грязь, у воды мокрая, комьями уходит в траву
	float shore = (d + 18.0 + big * 14.0) / 15.0;
	if (shore > clod * 1.25 - 0.10) {
		float k = clamp(0.62 + (clod - 0.5) * 1.1 + (grain - 0.5) * 0.4 - step(-6.5 + (grain - 0.5) * 3.0, d) * 0.36 - step(-1.5, e) * 0.16, 0.0, 1.0);
		k = floor(k * 4.0 + 0.5) / 4.0;
		vec3 mud = mix(vec3(0.13, 0.12, 0.10), vec3(0.40, 0.35, 0.25), k);
		vec3 slush = mix(vec3(0.26, 0.31, 0.38), vec3(0.60, 0.67, 0.72), k);
		col = mix(mud, slush, ice_on);
		vec2 cell = floor(p / 6.0);
		vec4 h = texture(ns, (cell * 5.0 + 0.5) / 256.0 + 0.07);
		float r = fract(h.b * 87.3 + h.r * 31.7);
		vec2 q = p - cell * 6.0 - floor(fract(vec2(r * 53.0, r * 97.0)) * 3.0);
		vec2 z = vec2(2.0 + step(0.92, r) * 2.0, 2.0 + step(0.96, r));
		if (r > 0.74 && q.x >= 0.0 && q.x < z.x && q.y >= 0.0 && q.y < z.y) col = q.y < 1.0 ? vec3(0.50, 0.49, 0.46) : q.y < z.y - 1.0 ? vec3(0.34, 0.34, 0.34) : vec3(0.17, 0.17, 0.18);
	} else if (shore > clod * 1.25 - 0.55) {
		col = mix(col, vec3(0.20, 0.21, 0.13) + ice_on * vec3(0.22, 0.27, 0.33), 0.40);  // сырая примятая трава
	}
	if (e <= 0.0) return col;
	// глубина ступенями, у самого берега просвечивает дно
	float shoal = smoothstep(0.55, 0.80, texture(ns, vec2(p.x / 330.0 + 0.6, mix(p.y / 210.0, flow.y / 120.0, flow.x))).g);
	float deep = e / 27.0 - shoal * 0.42;
	float k = floor(clamp(deep + (clod - 0.5) * 0.50 + (grain - 0.5) * 0.16, 0.0, 0.99) * 5.0);
	vec3 w = k < 1.0 ? vec3(0.225, 0.300, 0.265) : k < 2.0 ? vec3(0.150, 0.258, 0.262) : k < 3.0 ? vec3(0.112, 0.222, 0.255) : k < 4.0 ? vec3(0.080, 0.182, 0.228) : vec3(0.060, 0.145, 0.198);
	if (k < 1.0 && clod > 0.52) w = mix(w, col, 0.45);
	// берег сверху бросает тень на воду
	if (up + (clod - 0.5) * 17.0 + big * 9.0 + tide < 1.0) w *= 0.62;
	// волны: короткие штрихи. На реке плывут по течению, на озере качаются
	vec2 a = mix(p, vec2(p.x - floor(t * 15.0), flow.y), flow.x);
	float row = floor(a.y / 4.0);
	float rh = fract(sin(row * 12.9898) * 43758.5453);
	a.x += (1.0 - flow.x) * floor(sin(t * 0.55 + rh * 6.3) * 7.0) + rh * 211.0;
	float dash = texture(ns, vec2(a.x / mix(64.0, 150.0, flow.x), (row * 7.0 + 0.5) / 256.0)).g + 0.07 * sin(t * 1.1 + rh * 6.3 + p.x * 0.02) * (1.0 - flow.x);
	float line = floor(mod(a.y, 4.0)) - floor(rh * 3.0);
	float hard = smoothstep(2.0, 9.0, e);
	if (dash > 0.64 && line == 0.0) w += vec3(0.055, 0.085, 0.090) * (dash > 0.72 ? 1.7 : 1.0) * hard;
	if (dash > 0.62 && line == 1.0) w *= 0.84;
	if (flow.x > 0.5 && shoal > 0.35 && dash > 0.60 && line == 2.0 && grain > 0.35) w = mix(w, vec3(0.52, 0.60, 0.58), 0.6);  // рябь на перекате
	// блики
	vec2 gc = floor((p + vec2(floor(t * 1.5), 0.0)) / 5.0);
	float g = fract(sin(dot(gc, vec2(41.3, 289.1))) * 9137.3);
	if (g > 0.965 && sin(t * 1.9 + g * 900.0) > 0.86 && mod(floor(p.x + floor(t * 1.5)), 5.0) < 2.0 && mod(floor(p.y), 5.0) < 1.0 && e > 5.0) w = vec3(0.56, 0.68, 0.70);
	// накат: полоска пены идёт к берегу и рассыпается
	float ph = fract(t * 0.17 + big * 2.0 + p.x * 0.0021);
	float ring = abs(e - (12.0 * (1.0 - ph) + 1.0));
	float lace = texture(ns, p / 41.0 + vec2(t * 0.012, 0.3)).g * 0.7 + grain * 0.3;
	if (ring < 0.9 && lace > 0.60 - ph * 0.12) w = mix(w, vec3(0.42, 0.51, 0.50), 0.30 + ph * 0.35);
	if (e < 1.7 && lace > 0.52) w = lace > 0.60 ? vec3(0.42, 0.49, 0.46) : vec3(0.31, 0.38, 0.36);
	else if (e < 3.4 && lace > 0.58) w = mix(w, vec3(0.40, 0.47, 0.45), 0.5);
	// лёд у берега: стоит на месте, край обломан
	if (ice_on > 0.5) {
		float edge = 7.0 + big * 30.0 + (clod - 0.5) * 22.0 - flow.x * 2.0;
		float c = abs(texture(ns, p / 88.0 + 0.71).g - 0.5);
		if (d < edge) {
			w = clod > 0.55 ? vec3(0.62, 0.71, 0.77) : vec3(0.52, 0.62, 0.70);
			if (c < 0.012) w = vec3(0.30, 0.42, 0.52);
			if (d > edge - 1.8) w = vec3(0.76, 0.84, 0.88);
		} else if (d < edge + 2.2) w *= 0.55;
		else if (texture(ns, (p + vec2(floor(t * 2.0) * (0.3 + flow.x * 3.0), 0.0)) / 74.0 + 0.2).g > 0.74 - (0.06 - deep * 0.05) + (1.0 - flow.x) * 0.055 * smoothstep(14.0, 31.0, d)) w = vec3(0.56, 0.66, 0.73);  // льдинки
	}
	return w * gain;
}

// гнилая топь (murk 1) и вода подо льдом (murk 2): поверх water_land, у поля и у разлива одинаково. deep — точек от берега внутрь
vec3 murky(sampler2D ns, vec3 col, vec2 p, float deep, float kind, float grain, float t) {
	if (kind > 1.5) col = mix(col, dot(col, vec3(0.3, 0.5, 0.2)) * vec3(0.52, 0.98, 1.45), 0.7 * (1.0 - smoothstep(0.30, 0.55, col.g)) * smoothstep(-6.0, 2.0, deep));  // подо льдом вода синяя
	else if (kind > 0.5) {
		float l = dot(col, vec3(0.3, 0.5, 0.2));
		col = mix(col, vec3(0.62, 0.84, 0.44) * l * mix(1.15, 0.46, smoothstep(-1.0, 6.0, deep)), smoothstep(-12.0, 0.0, deep));
		if (deep > -1.0 && deep < 1.6 && grain > 0.3) col = vec3(0.36, 0.44, 0.24);  // пена у берега
		vec2 e = floor((p) / 2.0) * 2.0;
		float weed = texture(ns, e / 150.0 + vec2(t * 0.0010, 0.2)).g * 0.62 + texture(ns, e / 44.0 + 0.4).b * 0.38;
		if (deep > 4.0 && weed > 0.625) col = mix(vec3(0.16, 0.25, 0.09), vec3(0.40, 0.52, 0.17), step(0.5, grain) * 0.45 + smoothstep(0.625, 0.74, weed) * 0.55);  // ряска
	}
	return col;
}
