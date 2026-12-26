shader_type canvas_item;
// Ровные пиксели при любом увеличении: края точек сглаживаются на долю экранного пикселя
varying vec4 tint;
void vertex() { tint = COLOR; }
void fragment() {
	vec2 size = 1.0 / TEXTURE_PIXEL_SIZE;
	vec2 p = UV * size;
	vec2 w = max(fwidth(p), vec2(0.0001));
	vec2 seam = floor(p + 0.5);
	p = seam + clamp((p - seam) / w, -0.5, 0.5);
	COLOR = texture(TEXTURE, p / size) * tint;
}
