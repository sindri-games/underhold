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
    let scene = mix(border, valley, smoothstep(0.0, 0.026, d));
    // Resampling skips the sprite's tint, so a blackout arrives as a parameter.
    let lit = 1.0 - input.params.y;
    return vec4<f32>(scene.rgb * vec3<f32>(lit, lit, min(1.0, lit * 1.12)), scene.a);
}
