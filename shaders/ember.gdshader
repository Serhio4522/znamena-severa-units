shader_type canvas_item;
// Тлеющие угольки на карте: в красном цвете точки лежит её фаза, мерцание считает видеокарта
varying float phase;
void vertex() { phase = COLOR.r * 6.2832; }
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	vec3 hot = vec3(1.0, 0.36 + 0.2 * sin(TIME * 3.0 + phase), 0.24);
	COLOR = vec4(mix(vec3(0.063, 0.055, 0.125), hot + c.g * vec3(0.0, 0.30, 0.18), step(0.5, c.r)), c.a);
}
