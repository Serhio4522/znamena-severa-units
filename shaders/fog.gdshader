shader_type canvas_item;
render_mode blend_disabled;  // рисуется в свою картинку в треть размера (veil в world.gd)
// Туман войны. Не открыто — клубы тумана. Открыто, но сейчас не видно — приглушено. Рядом с героем и своими землями — ясно
uniform sampler2D fog : filter_linear;        // что уже открыто
uniform sampler2D noise : repeat_enable, filter_linear;
uniform vec2 world = vec2(1500.0, 2280.0);
uniform sampler2D was : filter_linear;        // что герой видел только что и видит сейчас
uniform sampler2D now : filter_linear;
uniform float turn = 1.0;
uniform vec3 eyes[14];                        // свои земли: x, y, радиус
uniform int count = 0;
uniform vec2 base = vec2(0.0);                // откуда начинаются картинки тумана: с соседней картой они длиннее своей
uniform vec2 shift = vec2(0.0);               // сдвиг клубов: по обе стороны врат туман один и тот же
varying vec2 wp;
void vertex() { wp = VERTEX; }
void fragment() {
	vec2 p = floor(wp / 3.0) * 3.0;
	vec2 uv = (p - base) / world;
	float e = texture(fog, uv).r;
	vec2 own = p;
	p += shift;
	float n1 = texture(noise, p / 820.0 + vec2(TIME * 0.0035, TIME * 0.0012)).r;
	float n2 = texture(noise, p / 330.0 - vec2(TIME * 0.0060, -TIME * 0.0020)).g;
	float grain = texture(noise, (p / 3.0 + 0.5) / 256.0).b;
	float c = n1 * 0.58 + n2 * 0.42;
	float a = 1.0 - smoothstep(0.26, 0.58, e + (c - 0.5) * 0.5);
	a = clamp(floor(a * 6.0 + grain * 0.9) / 6.0, 0.0, 1.0);
	float puff = floor((c + (grain - 0.5) * 0.05) * 9.0) / 9.0;
	vec3 mist = mix(vec3(0.070, 0.095, 0.180), vec3(0.230, 0.300, 0.440), smoothstep(0.34, 0.72, puff));
	mist += vec3(0.16, 0.19, 0.22) * smoothstep(0.05, 0.5, e) * 0.7;
	float v = smoothstep(0.08, 0.72, mix(texture(was, uv).r, texture(now, uv).r, turn) + (c - 0.5) * 0.12);
	for (int i = 0; i < count; i++) v = max(v, 1.0 - smoothstep(eyes[i].z * 0.75, eyes[i].z, distance(own, eyes[i].xy)));
	float d = (1.0 - v) * 0.42;
	d = floor(d * 14.0 + grain * 0.9) / 14.0;
	float al = a + (1.0 - a) * d;
	COLOR = vec4((mist * a + vec3(0.03, 0.06, 0.15) * (1.0 - a) * d) / max(al, 0.001), al);
}
