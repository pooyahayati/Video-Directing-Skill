# Video model field guide

Use this directory when a filmmaker names a generator, needs help choosing one, or asks how to feed it images, motion, audio or JSON. Read the one matching profile. If the task is a comparison, open just the relevant alternatives. Use the profile to prepare instructions in the filmmaker's language. The filmmaker attaches files, submits requests and runs generation in their own tool.

## Select the guide offline

```text
python scripts/models.py --list
python scripts/models.py happywan
```

Select the exact ID after confirming the version and interface. The command reads the dated guide, decision, controls, steps and original links directly from the same document. Exclude recovery-only entries for new work. Confirm actual availability, permitted length, reference combinations, prompt format and sound support with the operator or the current official source. When evidence is missing, keep the setup provisional. Never copy a duration from a different host, mode or example.

For custom modes and changes see [operator evidence and recovery](revision-review.md). A provisional or outdated mode can be reviewed as a draft. Confirm the current controls before execution. For confirmed jobs put a `binding` inside the particular `tools` entry in [the editable record](production-record.md). Use one tool entry per verified mode and sound setup. This example illustrates the field names. Replace every value with confirmed facts from the job.

```json
{
  "binding": {
    "profile": "veo",
    "version": "confirmed model label",
    "interface": "confirmed host and surface",
    "checked_on": "2026-12-11",
    "method": "image-to-video",
    "audio_mode": "post",
    "prompt_format": "plain"
  }
}
```

The existing `source`, `settings`, `slots`, `slot_limits` and `lengths_s` or `range_s` remain authoritative for that mode. Use `plain` with untimed text. Use `timed` only with verified timed text and `timed_text: true`. The timing JSON is a private working record. Build any verified API request separately from the model guide. The [cut review](audience-review.md) lists assigned assets, unused slots, kept interval and paste-ready words. For existing footage supply only the edit or capture instruction. Read the linked profile again when any control changes.

When the confirmed host forbids combinations, add `"exclusive_roles": [["first_frame", "image_reference"], ["first_frame", "video_reference"]]` to the tool entry, using only pairs present in its slot map. Express all forbidden pairs in the selected mode. This is a format example. Do not infer this rule for a model or copy another host's limits.

## Identify the actual generator

1. Reuse the model name, version and surface already in the brief. If one is missing and changes the answer, ask for the model picker or a screenshot of the available controls. “Flow” identifies a workspace. “Omni Flash 1.2 in Flow web” identifies the applicable operating guide. Likewise Runway can host HappyWan, and Firefly can host partner models.
2. Choose the simplest route that produces the visible event. Real footage can finish a shot. An approved opening is often enough for image-to-video. A recurring product from a new angle may need an identity reference. Use an end frame for a specific landing the edit must keep or a verified continuity need. For a new angle match the phase of the action. For an uninterrupted view, inspect the actual outgoing frame at the edit before using it as the next opening.
3. Check the current official source for the selected version and surface when preparing a real job. Account, region, device, model revision and mode can affect inputs, audio and raw lengths. Record the observed setting or documented limit and the check date. For an unlisted version or unclear control, ask for the affected field or provide a portable draft and mark that setting open. Keep the approved film duration and image inventory intact.
4. Tell the beginner which mode to open, exactly which file goes into each used slot, which optional slots to leave empty, what length/shape/audio to select, which text to paste and which moment to inspect. Use a short still prompt only when an opening asset is genuinely missing. If the filmmaker requests JSON, give them a time-coded directing plan and the export appropriate to that surface.

## Find a profile

| Family | Documented surface or version | Decision the profile helps make |
| --- | --- | --- |
| [Google Veo](video-models/veo.md) | Flow Lite / Cloud Veo 3.1 | Discrete clip lengths, frame generation and asset references. |
| [Google Gemini Omni](video-models/gemini-omni.md) | Omni Flash 1.2 in Flow / Gemini developer route | Frames vs Ingredients, web availability and duration by subscription. |
| [Runway Gen and Aleph](video-models/runway.md) | Gen-4.5 / Aleph 2.0 | Create from a still or edit movement already present in a video. |
| [Kling](video-models/kling.md) | Kling VIDEO 3.0 / Kling 4.0 | Single take, identity Element, reference choreography or explicit cuts. |
| [ByteDance Seedance](video-models/seedance.md) | Seedance 2.5 / ModelArk | First-frame aspect, multimodal references and shot length. |
| [MiniMax Hailuo](video-models/minimax-hailuo.md) | Official MiniMax CLI / Hailuo variants and H3 | Pick the model that accepts the actual opening, ending or subject. |
| [Alibaba Wan](video-models/wan.md) | Wan 3.0 / Model Studio | Frame or reference task on the cloud model. |
| [Alibaba HappyHorse](video-models/happyhorse.md) | HappyHorse 1.1 / Model Studio | Select the separate text, first-image or reference model ID. |
| [Alibaba HappyWan](video-models/happywan.md) | HappyWan and Prime / Model Studio; hosted Runway web | Mutually exclusive frame and reference inputs, sound and a worked API body. |
| [Luma Ray](video-models/luma-ray.md) | Ray 3.2 / Luma Agents | Opening/ending anchors versus timed guide frames. |
| [Adobe Firefly Video](video-models/adobe-firefly.md) | Adobe's own Firefly web model | Check which camera and reference controls remain enabled with keyframes. |
| [Pika](video-models/pika.md) | Pika 2.5 / Pikaframes | Select ordinary photo animation or a deliberate sequence of transitions. |
| [PixVerse](video-models/pixverse.md) | PixVerse Platform | Identify the generation operation and use the uploaded image ID. |
| [Vidu](video-models/vidu.md) | Vidu Platform / Q series and 2.0 | Named subjects, first image, or a supported ordered start/end operation. |
| [Midjourney Video](video-models/midjourney.md) | Animate Manually / web | Motion amplitude, looping and extending a five-second base clip. |
| [Grok Imagine Video](video-models/grok-imagine.md) | Grok API / 1.5 | Distinguish references, a first image and timed interior keyframes. |
| [Lightricks LTX Video](video-models/ltx-video.md) | LTX-2 local pipelines | Map a desired moment to a supported conditioning frame and audio route. |
| [Tencent HunyuanVideo](video-models/hunyuanvideo.md) | HunyuanVideo-1.5 local inference | Select the i2v checkpoint, input path, frame count and export rate. |
| [Higgsfield DoP](video-models/higgsfield-dop.md) | Higgsfield Standard / DoP presets | Pair one opening picture with a particular camera path. |

**Retired models.** For an old project use [Amazon Nova Reel](video-models/nova-reel.md) or the [OpenAI Sora archive](video-models/sora-archive.md). The profiles explain which assets to recover, how to preserve the edit, and how to migrate a shot. Keep retired products out of new generation recommendations.

## Deliver the shot in the form the tool accepts

For a complete film, apply this profile to the [editable production record](production-record.md) and render the [offline handoff](production-handoff.md). Reuse its asset roles, timing and action beats when preparing the operator's prompt.

For each generated shot, align the export with the [shot packet](shot-packets.md). Put the following in a table for a sequence or in a single card for a one-shot request.

| Give the filmmaker | Contents |
| --- | --- |
| Shot and engine | Sequence/shot ID and title, exact model/version, surface and generation mode. |
| Set on the tool | Supported raw duration, aspect/orientation, available output size, and agreed sound setting or post route. |
| Attach | Filename → actual slot. Identify identity, motion and sound references separately. State which supplied files are for visual checks only. Record an explicit reason for any requested end image. |
| Paste | One prompt for the shot. Use observable action, camera movement or intentional lock, lighting through the action and what should be visible before the cut. For a supported structured model use its documented sequence fields. |
| Keep in the edit | Target duration, proposed raw in/out, placement in the film, trim handles and join. After reviewing a take add the actual source range. |
| Check next | One specific frame, gesture, light change or sync condition in the kept range. Ask for the take or the first moment that went wrong. |

**How JSON changes the handoff.** A directing plan may include timed beats, rationale, lighting and acceptance. A web text box receives a short motion paragraph derived from that plan. A documented API consumes its own request body, types and uploaded media identifiers. Timing words in text are targets for the performance. Only claim explicit image-time control where the selected interface documents it. See [Omni in Flow](video-models/gemini-omni.md), [HappyWan's JSON request](video-models/happywan.md) and [Grok's timed keyframes](video-models/grok-imagine.md) for three different exports.

For example, the edit needs two seconds from a three-second raw take of a pendant being lifted. During the first quarter second each hand already holds an end. The links straighten, then the centre clears the velvet and remains in upward motion at the planned cut of 2.25 seconds. Keep the final 0.75 seconds for settling. In Flow Frames attach one opening and describe the lift in prose. In HappyWan frame generation send one typed first-frame asset and, if sound is to be added in post, request silent output. For either tool keep the product-detail photo for visual comparison. Review the real cut before using it to continue a shot.

## Keep the directory current

Update the matching family file when a model, interface or accepted input changes. Name the provider and host separately, date the check and link to a provider help page, request reference, release note or official inference repository. Distinguish preview, account-dependent, retired and locally installed surfaces where applicable. If two modes use different inputs or timing limits, give them separate operating instructions. Keep one usable, original prompt, a review criterion, a fallback, and concrete file-to-slot guidance in each active profile. Cross-check sample API bodies against the dated example, including incompatible fields. Recheck the index and beginner links after moving a file.

For a new family, agree its inclusion with the skill owner before adding it. A new version of an approved family can be documented in its existing profile. Move retired routes into the archive list, retain evidence for old projects, and recheck the link from an extracted skill folder.
