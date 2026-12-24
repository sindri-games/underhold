// The echo wears the pilot's own suit. Keep the silhouette and the visor
// and let everything between them fall into the dark.
fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let t = input.time;
    let c = input.color.rgb;
    let light = dot(c, vec3<f32>(0.3, 0.55, 0.15));
    let visor = smoothstep(0.12, 0.45, c.b - c.r);
    let row = floor(input.local_uv.y * 64.0);
    let tear = step(0.86, fract(sin(row * 12.9 + floor(t * 11.0) * 4.7) * 437.5));
    var rgb = mix(vec3<f32>(0.035, 0.01, 0.09), vec3<f32>(0.42, 0.17, 0.86), light);
    rgb = mix(rgb, vec3<f32>(1.0, 0.78, 1.0), visor);
    let pulse = 0.84 + 0.16 * sin(t * 9.0 + row * 0.35);
    return vec4<f32>(rgb * pulse, input.color.a * (1.0 - 0.7 * tear));
}
