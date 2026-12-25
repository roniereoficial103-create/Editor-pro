---
name: editorpro-news-motion
description: Build and refine vertical presenter-led news videos in Remotion with bold broadcast graphics, kinetic typography, motion design, supporting cards, and speech-synchronized editing. Use for reference analysis, motion systems, and automated news-video editing.
---

# Editor-pro News Motion

## Purpose
Create reusable, data-driven Remotion editing systems for vertical news and commentary videos. Treat reference videos as visual-language guides, not frame-by-frame templates. Use supplied scripts, transcripts, footage, and assets; never invent news facts.

## Reference style
The analyzed reference is a 42.19-second, 720x1280, 30-fps phone recording of a display. Screen reflections, perspective, moire, and capture artifacts are not design elements and must not be copied.

Observable visual traits:
- Vertical 9:16 composition.
- Presenter in a red outfit, prominent and visually dominant.
- Red, black, white, with occasional warm yellow/orange accents.
- Dramatic red studio-like background and diagonal light beams.
- Large, condensed, uppercase headline typography, sometimes layered behind or around the presenter.
- Supporting phrases and captions in lower/middle regions.
- Circular/arc typography, oversized words, graphic cards, and supporting visual inserts.
- Fast-changing graphic layouts and strong contrast.

Do not claim exact original fonts, timestamps, easing curves, or effect parameters: they cannot be reliably established from the screen recording.

## Creative rules
1. Presenter first: keep face and gestures visible; never cover eyes or mouth.
2. One primary message per beat. Supporting copy remains subordinate.
3. Motion must introduce, emphasize, connect, or transition information.
4. Captions must be accurate, readable, and synchronized to supplied speech.
5. Alternate presenter-led moments, typographic emphasis, supporting imagery, and brief information cards.
6. Maintain consistent type styles, palette, spacing, and motion presets.
7. Do not fabricate names, dates, facts, quotes, or statistics.

## Design tokens
Default canvas: 1080x1920, 9:16, 30 fps. Follow project settings if they differ.
Safe area: keep essential content roughly 8% inside horizontal edges and 10% from top/bottom.

Palette:
- Near-black #090909
- Deep red #B5121B
- Bright red #F0202B
- White #FFFFFF
- Warm accent #FFC247
- Optional caption accent #55D9E8

Typography:
- Headlines: bold/black condensed sans-serif, uppercase, tight line height.
- Supporting text: clean sans-serif, medium/semibold.
- Captions: high-contrast white; highlight only selected keywords.
- Prefer bundled font files; do not rely on fonts installed on the render host.
- Use concise headlines and avoid busy text over the presenter.

Background and graphics:
- Use dark studio textures, red gradients, diagonal beams, subtle grain, and restrained glow.
- Cards need consistent padding, clear edges, and restrained shadows.
- Circular typography is an accent; keep it short and legible.
- Supporting images need a clear subject and must not compete with the presenter.

## Motion language
Treat these as starting defaults, not measurements of the source:
- Headline entrance: opacity + scale from about 0.88 to 1 and a 20–50 px directional move; 8–14 frames; decisive ease-out.
- Keyword emphasis: scale, color, mask reveal, or brief position change; 6–10 frames; settle into a readable state.
- Presenter treatment: intentional digital push-ins only when source resolution permits. Alternate stable framing with emphasis pushes; avoid constant zoom.
- Cards: short directional entrance with opacity; remain long enough to read; clean exit or cut.
- Background: slow beam movement, restrained parallax, subtle grain; lower contrast and slower than foreground.
- Transitions: hard cuts, quick directional wipes, or short scale/blur transitions. Do not animate every cut.
- Avoid strobing, excessive particles, elastic overshoot, and competing motion.

## Workflow
1. Inspect footage, audio, transcript, supporting images, logos, and existing project conventions.
2. Divide the narration into hook, context, key points, evidence/examples, and closing.
3. Create a beat sheet with frame/time range, spoken line, headline, visual, layout, and motion intent.
4. Select only the most important words for oversized typography; retain complete readable captions.
5. Design presenter placement, safe areas, graphic layers, and supporting-media placement.
6. Implement reusable components for presenter, headline, captions, cards, background, and transitions.
7. Synchronize entrances and visual changes to speech, pauses, and emphasis.
8. Render a low-resolution preview and inspect pacing, crop, readability, and timing.
9. Validate missing media, clipped text, spelling, audio continuity, and output duration.
10. Deliver render and source changes when requested; disclose unresolved assumptions.

## Remotion implementation
- Prefer a single composition driven by a typed array of timed beats.
- Use Sequence, AbsoluteFill, interpolate, spring, and useCurrentFrame as appropriate.
- Clamp interpolations and define explicit frame ranges.
- Keep content data separate from presentation components.
- Make animation deterministic from frame number; avoid render-time randomness.
- Use staticFile() for public assets and validate all media paths.
- Preserve continuous audio across visual cuts unless intentionally changed.
- Avoid expensive full-frame effects when CSS/SVG is sufficient.
- Check installed Remotion and package versions before adding dependencies.
- Follow the repository's existing architecture rather than imposing a new one.

Suggested structure (adapt to the project):
```
src/
  Composition.tsx
  data/beats.ts
  components/
    PresenterLayer.tsx
    KineticHeadline.tsx
    CaptionLine.tsx
    InfoCard.tsx
    NewsBackground.tsx
    TransitionLayer.tsx
  styles/tokens.ts
```

Suggested beat type:
```ts
type NewsBeat = {
  id: string;
  from: number;
  duration: number;
  spokenText?: string;
  headline?: string;
  emphasisWords?: string[];
  visual?: string;
  layout: "presenter" | "headline" | "split" | "card";
  motion?: "cut" | "push" | "wipe" | "pop";
};
```
Replace all example data with the user's actual script and assets.

## Quality checklist
- Correct aspect ratio, duration, and frame rate.
- Presenter remains the visual anchor.
- Headlines are concise, spelled correctly, and phone-readable.
- Captions match supplied speech and are synchronized.
- Safe margins are respected; face and gestures remain unobstructed.
- Motion is purposeful, smooth, and consistent.
- No flicker, accidental jumps, excessive zoom, or competing animations.
- Supporting media is relevant and properly attributed when required.
- Audio is intelligible, continuous, and not clipped.
- No unsupported facts or claims were added.

## Task behavior
- For reference analysis, separate directly observable traits from implementation suggestions.
- For editing tasks, inspect assets and project structure before changing files.
- Ask only for critical missing inputs; otherwise proceed with explicit assumptions.
- Never claim a render succeeded unless it actually did.
- Never claim frame-by-frame inspection unless the footage was actually reviewed frame by frame.
