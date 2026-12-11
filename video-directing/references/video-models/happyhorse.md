# Alibaba HappyHorse

HappyHorse 1.1 in Alibaba Cloud Model Studio · Documentation checked 2026-12-11.

## Choose this route

Choose the task-specific model: `happyhorse-1.1-t2v` for text, `happyhorse-1.1-i2v` for an opening photo, or `happyhorse-1.1-r2v` for images defining subjects in a new composition.

## Inputs and controls

Use the i2v image as the first frame. In r2v supply the selected identity or product images with their roles; say which features persist and which viewpoint changes. Keep an editor-only comparison image out of the media list. Do not promise a final-frame field for the first-frame-only model.

The official table lists 3–15 seconds and sound for these 1.1 variants. Request a length compatible with the user's cap. Choose audio in the selected interface or plan a separate mix. If a fixed endpoint is necessary, propose a supported alternative from the catalogue.

## Give the filmmaker these steps

On the HappyHorse reference API, match the ordered media array with literal tags such as `[Image 1]` and `[Image 2]`. For example, “Use [Image 1] for the box and [Image 2] for the embossed mark. Track the window reflection across the mark.” Use a single tag if the first picture already shows both details.

In the console select the ID for your task. For a product photo already composed for this shot use i2v and attach it once. For a new front view switch to r2v and give the product's most informative view. Select length, then paste the matching text.

## Example motion prompt

> The camera holds close to the box. A hand tips it gently toward the window until the stamp comes into relief. The lid remains shut and the embossed line stays in focus.

## Check the take

Look at the stamp as the light reaches it and at the final angle. If the reference has been copied as the opening composition against the brief, confirm the r2v model was selected.

## Official sources

- [HappyHorse model IDs, generation modes and output limits](https://www.alibabacloud.com/help/en/model-studio/video-generate-edit-model/)
- [HappyHorse reference route and ordered tags](https://www.alibabacloud.com/help/en/model-studio/happyhorse-reference-to-video-api-reference/)
