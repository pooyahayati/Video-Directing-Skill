![Six stages of AI filmmaking follow a linocut print from brief to final film. The storyboard becomes a generated still, then a moving shot on an editing timeline with sound.](docs/assets/video-directing-cover.jpg)

# Video Directing Skill

Turn an idea, a photo, a voice recording or an existing script into a plan you can film or generate. This Codex skill guides you in your language. It helps you choose a story, plan each shot and write separate prompts for still images and video. You can also ask for help with just one shot, a music cue or a dub.

## Get started

1. Download `video-directing-0.1.0.zip` from the [release page](https://github.com/pooyahayati/Video-Directing-Skill/releases/tag/v0.1.0) and extract it.
2. In your video project, create `.agents/skills/` if needed. Copy the entire `video-directing` folder into it. You should now have `.agents/skills/video-directing/SKILL.md` alongside the skill's `references/`, `scripts/` and `agents/` folders. [Codex skill locations](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)
3. Open that project in Codex and start a chat. Try the message below in your own language.

> Use $video-directing to help me make a 20-second video about my first pottery class. I have a photo of the finished cup and a short clip of it on the wheel. I want a friend to see how it was made. What should I send first?

With this message, expect the director to ask for the photo and clip, or for a short description of each. Tell it which moment your friend should see. If the clip shows the potter shaping the rim, that real action can become the middle of the film and the photo can show the result.

To try the skill directly from the download, open the extracted folder in Codex and ask it to use `video-directing/SKILL.md` for your project.

## Make your first video

Tell the director who will watch, what you want them to see or feel, and what you already have. If you have no footage yet, a sentence is enough. If you already have a script or storyboard, send it and say which part you want help with.

1. **Choose a story.** The director uses your material to suggest openings and endings. Pick one or ask for a recommendation.
2. **Plan the shots.** Read the script and storyboard. Each shot has an ID, so you can ask for a change such as “Keep the opening, but show both hands in the second shot.”
3. **Make and review a take.** For a shot that needs generation, you get the input to use, a prompt to copy and a detail to check. Bring back the take or describe the first moment that went wrong. The director can then help with the cut, music, narration or dubbing.

## Look up a technique

Ask a practical question such as “How do I light clear glass against a dark background?” or “Give me a still prompt and a motion prompt for a face turning toward a window.” The technique bank covers 604 entries in 24 collections in version 0.1.0. Each card explains when to use a technique, when to switch, how to direct it and what to check.

## Documentation

| What you want to do | Guide |
| --- | --- |
| Know what to send and what happens next | [Your first video, step by step](video-directing/references/first-video.md) |
| Write a scene and turn it into shots and prompts | [Story and staging](video-directing/references/story-and-staging.md) · [Storyboards and shot prompts](video-directing/references/shot-packets.md) |
| Choose a camera, lighting, performance or editing technique | [Directing with the technique bank](video-directing/references/bank-guide.md) |
| Place music and sound, record a dub or assemble the cut | [Sound, dubbing and editing](video-directing/references/sound-and-edit.md) |
| Understand or extend the released skill | [Project guide](docs/PROJECT.md) · [Maintaining the bank](video-directing/references/bank-maintenance.md) |
| See the proposed improvements and how to assess them | [Development roadmap](docs/ROADMAP.md) |

## Author and license

Pooya Hayati · [Website](https://pooyahayati.com/) · MIT
