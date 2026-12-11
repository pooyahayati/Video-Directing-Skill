# Grok Imagine Video

Grok Imagine Video API, 1.5 generation profile · Documentation checked 2026-12-11.

## Choose this route

Use image generation from an opening still for a composed clip, a reference image to guide identity, or an extension for a verified continuous exit. The current guide distinguishes `grok-imagine-video-1.5` from the earlier model.

## Inputs and controls

The 1.5 REST generation route exposes `image` for the first frame, `last_frame` for an endpoint and `reference_images` for visual guidance. `keyframes` accepts up to four interior images with `timestamp_s` on a one-third-second grid. Use an interior anchor only if that specific image must be reached inside the kept part.

Select duration, aspect and resolution supported by the exact model and mode. Use image references that the interface can read. A `beats` array in a director's plan is never a substitute for documented keyframes. Follow the dedicated extension route with its video input when continuing a take.

## Give the filmmaker these steps

For a beginner using a host, name the visible image or reference control and avoid promising timestamp input unless shown. For a developer, give the REST fields for the selected operation, valid timestamp positions and the motion paragraph. After submission use its request ID to retrieve the result.

## Example motion prompt

> The roller crosses the paper from left to right in one pass. Its shadow leads the edge slightly. The black mark appears just behind the roller; pause when the complete curve is visible.

## Check the take

Inspect the visible curve at the edit point. A timed image can anchor a composition, while the path and texture still need a take review. Remove a redundant timestamp when it interrupts the roll.

## Official sources

- [Grok API generation, references, timed keyframes and extension](https://docs.x.ai/developers/model-capabilities/video/generation)
- [Earlier Grok Imagine Video model card](https://docs.x.ai/developers/models/grok-imagine-video)
