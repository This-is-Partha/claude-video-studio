# Scene Kit: Premium PBR Visuals

## Stage (Three.js/WebGL default; 2D puppet variant for horror if chosen)
- Gradient sky shader rendered to cube render target -> background + PMREM
  environment (IBL). Warm dark ground hemisphere so undersides aren't sky-lit.
- One soft-shadow directional "sun" (or moon/practical for horror), kept
  behind camera; facing the light blows the frame to haze.
- Fog matched to horizon color; ground/water planes extend past fog far so
  no hard edge shows. Reflective water with procedural normal map, never flat.
- Every lit mesh castShadow + receiveShadow (opt out only for transparent FX).

## Materials
- meshStandardMaterial / meshPhysicalMaterial with seeded procedural canvas
  textures (512px, RepeatWrapping, anisotropy 8) + matching bump/roughness.
- Coloured metal: texture OR color tint, never both (multiplies to black).
  Metalness ~0.2 unless true chrome.
- Scale long structures to 30-60 m so camera distances stay cinematic.

## Post stack (in order)
1. GTAO ambient occlusion (skip see-through FX to avoid grey ghosts)
2. Depth of field (focus on subject; subtle, never blur the payoff)
3. HDR bloom, threshold >= 2.5 (only sun glints/lamps bloom, not the sky)
4. ACES tone mapping
5. Grade: exposure/saturation/contrast/vignette per mode
   (explainer bright-clean, horror desaturated-teal, music aurora-violet)

## Particles & atmosphere
- Dust motes (horror interiors), rain/snow, sparks, steam/spray (flattened
  translucent patches, depthWrite false — never round spheres), embers,
  aurora ribbons (music), floating pollen/fireflies.
- Particle count budgeted by fps tier (see render-qa.md); use instancing.

## Characters
- Explainer: no characters by default; machines/structures are the actors.
- Horror: full-body articulated characters (arms/hands/legs, walk/sit/stand,
  held props) in textured rooms; close-up bust only for 2-3s reaction inserts.
  Unique character DNA per story: face shape, build, hair, beard, glasses,
  outfit, palette randomized from story seed.
- Human villain = cold smirk, normal eyes. Real ghost = sinister/possessed
  treatment. Never mix them up.
- Music: abstract hero object/logo-free visualizer, beat-reactive.

## Overlays
- Part-name tags: short uppercase pills, spring pop-in 4 frames before their
  word, fade out at beat end. Keep out of caption safe band.
- Captions: 1-5 words/beat, bold, outline or translucent pill; accent color
  for keywords, red only for danger/payoff words.
