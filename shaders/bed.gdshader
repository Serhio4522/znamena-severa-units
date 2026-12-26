shader_type canvas_item;
// Готовый пол поля боя на экране: одна картинка, точки ровные при любом увеличении, поверх плывут тени облаков
uniform sampler2D noise : repeat_enable, filter_linear;
uniform float cloud = 0.0;
varying vec2 wp;
varying vec4 tint;
void vertex() { wp = VERTEX; tint = COLOR; }
void fragment() {
	vec2 size = 1.0 / TEXTURE_PIXEL_SIZE;
	vec2 p = UV * size;
	vec2 seam = floor(p + 0.5);
	p = seam + clamp((p - seam) / max(fwidth(p), vec2(0.0001)), -0.5, 0.5);
	vec3 col = texture(TEXTURE, p / size).rgb;
	if (cloud > 0.0) col *= 1.0 - cloud * smoothstep(0.50, 0.62, texture(noise, wp / 1100.0 + vec2(TIME * 0.007, TIME * 0.003)).g);
	COLOR = vec4(col, 1.0) * tint;
}
