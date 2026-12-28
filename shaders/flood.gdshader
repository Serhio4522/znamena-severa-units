shader_type canvas_item;
// Разлив: та же вода, что в реке, вытекает из берега точками. high — сколько точек воде течь до этого места
#include "res://shaders/water.gdshaderinc"
uniform sampler2D noise : repeat_enable, filter_linear;
uniform sampler2D high : filter_linear;  // r путь воды, g рисовать ли тут
uniform sampler2D bed : filter_nearest;
uniform sampler2D mask : filter_linear;
uniform vec2 org;
uniform vec2 size;
uniform vec2 at;
uniform vec2 span;
uniform vec2 shift;
uniform float lv = 0.0;  // докуда дошла вода
uniform float run = 0.0;  // 1 только хлынула, 0 стоит
uniform float river = 0.0;
uniform float frost = 0.0;
uniform float murk = 0.0;
uniform float clock = 0.0;
varying vec2 wp;
float reach(vec2 p) {
	float d = texture(high, (p - at) / span).r * 306.0;
	return d * (0.72 + 0.56 * texture(noise, p / 170.0 + 0.3).g) + (texture(noise, p / 60.0).g - 0.5) * 20.0 * step(0.5, d);
}
void vertex() { wp = VERTEX; }
void fragment() {
	vec2 p = floor(wp) + 0.5;
	if (texture(high, (p - at) / span).g < 0.5) discard;
	float old = (texture(mask, (p - org) / size).g * 255.0 - 128.0) / 3.0;
	if (old > 40.0) discard;
	float D = lv - reach(p);
	float up = lv - reach(p - vec2(0.0, 6.0));
	if (D < -13.0) discard;
	vec3 land = texture(bed, (p - org) / size).rgb;
	vec3 col = water_land(noise, land, p + shift, D, up, vec2(river, p.y), frost, clock, 1.4);
	col = murky(noise, col, p + shift, D + (texture(noise, (p + shift) / 256.0).g - 0.5) * 16.0, murk, fract(sin(dot(mod(p + shift, 509.0), vec2(12.9898, 78.233))) * 43758.5453), clock);
	float grain = texture(noise, (floor(p) + 0.5) / 256.0).b;
	float lip = texture(noise, p / 23.0 + vec2(clock * 0.3, 0.0)).g;
	if (run > 0.02 && D > 0.0 && D < 3.0 + run * 11.0 * lip) col = mix(col, murk > 0.5 && murk < 1.5 ? vec3(0.55, 0.60, 0.30) : vec3(0.80, 0.93, 0.92), 0.45 + 0.5 * step(0.45, grain));  // пенный край бегущей воды
	COLOR = vec4(col, 1.0);
}
