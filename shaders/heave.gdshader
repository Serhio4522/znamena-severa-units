shader_type canvas_item;
// Удар о землю: клетка встаёт столбиками, верх сдвинут вверх, под ним видна земля в разрезе. Рисуется только над поднятыми клетками
uniform vec4 quake[19];                   // клетки, которые сейчас подняты: середина и высота
uniform int quakes = 0;
uniform sampler2D bed : filter_linear;    // готовый пол
uniform sampler2D noise : repeat_enable, filter_linear;
uniform float cloud = 0.0;                // тени облаков, как в bed.gdshader
uniform vec2 org;
uniform vec2 size;
uniform vec3 dirt = vec3(0.36, 0.25, 0.17);
varying vec2 wp;
void vertex() { wp = VERTEX; }
void fragment() {
	float wall = 0.0;
	float up_ = 0.0;
	for (int i = 0; i < quakes; i++) {
		vec2 d = floor(wp) - quake[i].xy;
		if (abs(d.x) > 31.0 || abs(d.y) > 70.0) continue;
		float b = floor(d.x / 7.0);
		float h = floor(quake[i].z * (0.62 + 0.62 * fract(sin(b * 12.9898 + quake[i].x * 0.7) * 43758.5453)));
		float half_ = 36.0 - abs(d.x) * 0.58;
		if (abs(d.y + h) <= half_) {
			wall = 0.0;
			up_ = h;
		} else if (d.y > 0.0 && d.y + h > half_ && d.y <= half_) {
			wall = 1.0 + (d.y + h - half_) / 24.0;
			up_ = h;
		}
	}
	if (up_ < 0.5) discard;
	vec3 col;
	if (wall > 0.5) {
		float g = fract(sin(dot(floor(wp / 3.0), vec2(12.9898, 78.233))) * 43758.5453);
		col = mix(dirt, dirt * 0.45, clamp(wall - 1.0, 0.0, 1.0)) * (0.8 + 0.4 * g);
		col = fract(floor(wp.x - quake[0].x) / 7.0) < 0.14 ? col * 0.6 : col;
	} else {
		col = textureLod(bed, (floor(wp) + vec2(0.5, 0.5 + up_) - org) / size, 0.0).rgb * (1.0 + min(0.22, up_ * 0.014));
		if (cloud > 0.0) col *= 1.0 - cloud * smoothstep(0.50, 0.62, texture(noise, wp / 1100.0 + vec2(TIME * 0.007, TIME * 0.003)).g);
	}
	COLOR = vec4(col, 1.0);
}
