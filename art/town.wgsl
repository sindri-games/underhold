// Each working facade has one animated light source. Keep the flicker
// local to the glass, fire or neon so the steel shell stays still.
fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let p = input.local_uv;
    let t = input.time;
    var rgb = input.color.rgb;
    if input.params.x > 0.0 {
        let fire = 1.0 - smoothstep(0.04, 0.18, distance(p, vec2<f32>(0.38,0.74)));
        let flicker = 0.12 * sin(t * 9.0) + 0.08 * sin(t * 17.0 + p.x * 25.0);
        rgb += vec3<f32>(1.0,0.48,0.08) * fire * (0.13 + flicker);
    } else if input.params.y > 0.0 {
        // The steam on the cup sign lights from bottom to top.
        if p.y < 0.245 && p.x > 0.45 && p.x < 0.6 && rgb.r > 0.45 {
            rgb *= 0.8 + 0.4 * sin(t * 3.8 + p.y * 30.0);
        }
    } else {
        // Tiny bubbles travel up the three transparent oxygen cylinders.
        if p.y > 0.60 && p.y < 0.75 && p.x > 0.50 && p.x < 0.90 && rgb.g > 0.38 {
            let column = floor(p.x * 48.0);
            let phase = fract(sin(column * 32.6) * 843.0);
            let bubble = fract(p.y * 5.0 + phase + t * (0.24 + phase * 0.35));
            if bubble < 0.043 && phase > 0.28 { rgb += vec3<f32>(0.55,0.4,0.3); }
        }
    }
    return vec4<f32>(rgb,input.color.a);
}
