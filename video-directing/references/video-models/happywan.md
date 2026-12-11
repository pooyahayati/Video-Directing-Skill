# Alibaba HappyWan

Alibaba Cloud Model Studio API and HappyWan in Runway web · Documentation checked 2026-12-11.

## Choose this route

Choose frame mode for an exact opening, reference mode for a new view of a known subject, edit for changes to a supplied take, or extension for a continuous join. Confirm the model label: HappyWan, Wan and HappyHorse have distinct operating profiles. `happywan` and `happywan-prime` share supported functions in the documented Alibaba API.

## Inputs and controls

In Model Studio each media entry has a `type` and a `url`. Frame mode accepts `first_frame`, `last_frame` or the two together. Reference mode accepts `reference_image`, `reference_video` and `reference_audio`, which can be combined with each other. Frame inputs and reference inputs are mutually exclusive in this API. In reference mode address attachments as `Image 1`, `Video 1`, `Audio 1` in order within each type.

Ordinary generation accepts an integer duration of 2–45 seconds, or `-1` for automatic length. For post-only sound the API offers `audio: false`. Edits require automatic duration; consult the separate extension rules before timing a continuation. A returned last frame represents the raw end. If the edit cuts earlier, extract that actual outgoing frame instead.

## Give the filmmaker these steps

In Runway select **HappyWan**, add media using the controls displayed for that host, choose length and paste the action. In Model Studio select the workspace region and either the frame or reference route. For a single start image leave all reference slots empty; keep quality-only pictures beside the editor. On returning a clip, inspect the first critical gesture before preparing the remaining shots.

## Example motion prompt

> Each hand already holds an end of the chain. They rise together; its centre leaves the velvet last. The camera follows the lowest pair of stones just far enough for their shadow to separate. Keep the links joined as the pendant continues upward.

## Check the take

For a new camera angle in reference mode, use a reference prompt such as “Image 1 defines the necklace. Video 1 supplies the hand tempo. In a new side view, lift the pendant into the window light.” Drop either attachment when its contribution can be described. Check the connector against the product photograph at the intended cut.

## Example API request body

For the Model Studio asynchronous video-synthesis endpoint in the user's workspace region. Replace the illustrative image URL with an authorized, provider-readable asset. The response is a task ID for polling. Check the linked reference for headers and the regional endpoint.

```json
{
  "model": "happywan",
  "input": {
    "prompt": "The two ends rise at the same pace. Keep the central ring visible as its shadow leaves the velvet.",
    "media": [{"type": "first_frame", "url": "https://example.com/approved-opening.jpg"}]
  },
  "parameters": {
    "reference_task_type": "auto",
    "duration": 3,
    "audio": false
  }
}
```

## Official sources

- [Alibaba model card](https://help.aliyun.com/en/model-studio/happywan)
- [Model Studio request schema, media combinations and examples](https://www.alibabacloud.com/help/en/model-studio/happywan-video-generation-api-reference)
- [Alibaba's HappyWan prompting guide for camera, lighting and reference roles](https://docs.modelstudio.console.alibabacloud.com/en/model-studio/happywan-video-generation-prompt-guide)
- [Runway's hosted HappyWan workflow](https://runway.com/product/happywan)
