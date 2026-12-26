shader_type canvas_item;
// Ночь: темно везде, кроме круга света у героя
uniform vec2 hero;
uniform float power = 1.0;
varying vec2 wp;
void vertex() { wp = VERTEX; }
void fragment() {
	float d = distance(floor(wp / 4.0) * 4.0, hero) + 8.0 * sin(TIME * 2.0);
	float a = smoothstep(150.0, 340.0, d) * 0.72 + 0.10;
	vec3 c = mix(vec3(0.35, 0.18, 0.05), vec3(0.03, 0.05, 0.17), smoothstep(80.0, 260.0, d));
	COLOR = vec4(c, a * power);
}
