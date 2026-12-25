![Six stages of AI filmmaking follow a linocut print from brief to final film. The storyboard becomes a generated still, then a moving shot on an editing timeline with sound.](docs/assets/video-directing-cover.jpg)

# Video Directing Skill

Turn an idea, a photo, a voice recording or an existing script into a plan or a finished video. This Codex skill acts as your writer, visual designer and director. Choose a handoff for your own tool or let a coding agent with local execution build, render and review the movie. The skill guides you in your language. It helps you choose a story, plan each shot and write separate prompts for still images and video. You can also ask for help with just one shot, a music cue or a dub.

## Choose your result

- **Make a film here.** “Use $video-directing. Edit these clips into a 15-second film with their original sound. Deliver the MP4.” For an original animation, describe what changes on screen and whether the agent may install anything.
- **Learn from a reference.** “Study this video link. Keep the rhythm of its reveal, use my product and make a new film.” Share an accessible clip and your goal. The [reference guide](video-directing/references/reference-video.md) explains what the director can verify.
- **Use your own generator.** Ask for a storyboard and shot prompts. You run the selected model.

For [local production](video-directing/references/local-production.md), install the [Video Tools & Skills Library 0.7.0](https://github.com/pooyahayati/Video-Library-Skills/releases/tag/v0.7.0) alongside this skill. Start with `$video-directing`. The library checks your tools, helps inspect reference media and assembles reviewed shots. Storyboards and prompt handoffs work independently.

## Approve a moving preview first

Video Directing 0.10.0 tracks the board, source take and trial for each shot. If you replace an image or reject a take, the director explains which shots need another look and which can continue. See [shot review and recovery](video-directing/references/revision-review.md) and [staged approvals](video-directing/references/production-gates.md).

For direct assembly use Video Tools & Skills Library 0.7.0. Keep the approved plan, linked files and v2 cut together. Review affected shots and export a fresh cut to enable the new file and silence checks.

Try “Show me the movement with simple models first. Keep my character photos for the final look. Stop after the preview.” The director checks what you approved, tests the camera and contact in Blender, and asks about the hardest shot before making the others. Existing footage can go straight to a scoped edit. An exact logo or hallmark can stay on the original plate while the reflection moves separately.

## Get started

1. Download and extract the [Video Directing 0.10.0 skill archive](https://github.com/pooyahayati/Video-Directing-Skill/releases/download/v0.10.0/video-directing-0.10.0.zip).
2. In your video project, create `.agents/skills/` if needed. Copy the entire `video-directing` folder into it, including `SKILL.md`, `agents/`, `assets/`, `references/` and `scripts/`. [Codex skill locations](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)
3. Open that project in Codex and start a chat. Try the message below in your own language.

> Use $video-directing to help me make a 20-second video about my first pottery class. I have a photo of the finished cup and a short clip of it on the wheel. I want a friend to see how it was made. What should I send first?

With this message, expect the director to ask for the photo and clip, or for a short description of each. Tell it which moment your friend should see. If the clip shows the potter shaping the rim, that real action can become the middle of the film and the photo can show the result.

Open [the rainy-night reveal](examples/production-methods/rain/walkthrough.md) to see how a camera move reveals a second character. Try [the cup lighting exercise](examples/production-methods/crescent/walkthrough.md) to see a raised detail emerge from shadow. Both examples use simulated tool settings.

In the storyboard, start with Pictures only to review the sequence. Switch to Director’s notes to see each shot’s purpose and which images belong in the video tool. Open the production page when you are ready to set up a shot. To move or revise the work, keep the full [portable project](video-directing/references/production-record.md#move-or-reopen-a-project) and reopen its editable `production.json`.

Try “I like the story, but the opening is weak.” The director compares two ways to start the same story, traces what the viewer should notice and checks whether the shot instructions preserve the chosen action. To see the difference, open `production-methods/fiction/openings.html` in the [offline examples](https://github.com/pooyahayati/Video-Directing-Skill/releases/download/v0.10.0/production-methods-0.10.0.zip).

Use the [video model field guide](video-directing/references/video-models.md) to check which inputs your tool accepts. The [offline production handoff](video-directing/references/production-handoff.md) lists the files, settings, prompt or recording steps, and the moment to inspect for each shot.

## Recommended tools for local video

For a script, storyboard or prompts, start with your idea. For a finished file, ask the director to check your setup. Pick the row that fits your film.

| I want to | Recommended tools to install or reuse |
| --- | --- |
| Edit clips and check the exported movie | **Python** runs the helpers. **FFmpeg** cuts and mixes. **FFprobe** checks the streams and timing. |
| Animate graphics, titles or data | Add **Node.js** and choose **HyperFrames** for HTML scenes or **Remotion** for React compositions. |
| Build a 3D scene, move a camera or simulate a collision | Add **Blender** for modeling, lighting, physics and rendering. |
| Study an online reference | Use a supplied clip first. Add **yt-dlp** only when a permitted download is necessary. |

[Installation links and first checks for all eight tools](video-directing/references/first-video.md#recommended-tools-for-local-video)

> Use $video-directing. I want to make a local video about ____. Check what is available, recommend the tools I need and tell me what each will do. Ask before downloading anything.

## Make your first video

Tell the director who will watch, what you want them to see or feel, and what you already have. If you have no footage yet, a sentence is enough. If you already have a script or storyboard, send it and say which part you want help with.

1. **Pick the idea and approve its brief.** With an open topic you get at least three different stories. Choose one, then review its first event, promised ending, style, setting and required material.
2. **Set the format and make a visual board.** Tell the director where the film will play, how long it should run, what your tool can generate and what you want to hear. The director plans each beat, shows an actual numbered storyboard and asks which pictures to change or approve.
3. **Make and review a take.** Each generated shot has a recommended method, named input slots, a motion paragraph to paste and a moment to inspect. A tool's eight-second clip can supply a one-second insert. Bring back the take or the first moment that went wrong.

## Look up a technique

You can describe a scene problem in everyday words, such as “Show hesitation without dialogue.” The director compares ways to make the decision visible and adapts one to your scene. You can also ask a practical question such as “How do I light clear glass against a dark background?” or “Give me a still prompt and a motion prompt for a face turning toward a window.” The bank contains 638 techniques in 29 collections across the filmmaking workflow. Of these, 387 include a shot-specific motion cue and a check for the resulting clip. Each card explains when to use its technique, when to switch and what to check in its intended output.

Try “I want the audience to hear the next room before we see it, using only the two clips I have.” The director can match the question to a technique, preserve your constraints and tell you what to check. See [shot decisions](video-directing/references/shot-decisions.md) and [review a project](video-directing/references/audience-review.md) for worked examples.

## Documentation

| What you want to do | Guide |
| --- | --- |
| Compare the method, required inputs and actual operator text in different kinds of films | [Six beginner projects](examples/production-methods/README.md) with picture boards, editable records and per-shot production pages. [Download the offline collection](https://github.com/pooyahayati/Video-Directing-Skill/releases/download/v0.10.0/production-methods-0.10.0.zip) |
| Know what to send and what happens next | [Your first video, step by step](video-directing/references/first-video.md) |
| Go from approved pictures to the operator's next step | [Production handoff](video-directing/references/production-handoff.md) · [Editable record and offline page builder](video-directing/references/production-record.md). Each shot shows its method, necessary files, tool settings, editable timing, prompt or recording/edit instruction, and a visible check. |
| Know where a reference goes and what to paste in a particular video tool | [Video model field guide](video-directing/references/video-models.md). For example, ask “I use HappyWan in Runway and have one product photo. How do I set up this shot?” |
| Follow one film from three ideas to a visual board and prompts | [One Last Drop, a worked beginner project](examples/one-last-drop/README.md) · [Download the offline example](https://github.com/pooyahayati/Video-Directing-Skill/releases/download/v0.10.0/one-last-drop-0.10.0.zip) |
| Write a scene and turn it into shots and prompts | [Story and staging](video-directing/references/story-and-staging.md) · [Storyboards and shot prompts](video-directing/references/shot-packets.md) |
| Design a missing location and deliver a board with actual pictures | [Production design](video-directing/references/production-design.md) · [Visual storyboard](video-directing/references/visual-storyboard.md) |
| Choose a camera, lighting, performance or editing technique | [Directing with the technique bank](video-directing/references/bank-guide.md) |
| Place music and sound, record a dub or assemble the cut | [Sound, dubbing and editing](video-directing/references/sound-and-edit.md) |
| Understand or extend the skill | [Project guide](docs/PROJECT.md) · [Maintaining the bank](video-directing/references/bank-maintenance.md) |
| See the proposed improvements and how to assess them | [Development roadmap](docs/ROADMAP.md) |

For an edit that must wait for your approval, try [the three-cut tutorial and a rejected transfer](examples/production-methods/decision-review/README.md). Both examples open on hold. The director keeps the technical record and asks only for the next visible decision.

## Author and license

Pooya Hayati · [Website](https://pooyahayati.com/) · MIT
