// Extend the station at each end with the open valley between the crane
// and planet. Reflect only that interval, keeping the deck level.
fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let east = input.params.x > 0.0;
    let d = select(1.0 - input.uv.x, input.uv.x, east);
    let y = input.uv.y;
    let valley_x = 0.36 + abs(fract(d + select(0.48, 0.07, east)) - 0.5) * 0.52;
    // Continue the silhouettes across the join without reflecting equipment.
    let margin = select(0.003, 0.02, y < 0.28 && !east);
    let inset = clamp(d, 0.5 * sprite_texel_size().x, margin);
    let border = sample_sprite(vec2<f32>(select(inset, 1.0 - inset, east), y));
    let valley = sample_sprite(vec2<f32>(valley_x, y));
    return mix(border, valley, smoothstep(0.0, 0.026, d));
}
