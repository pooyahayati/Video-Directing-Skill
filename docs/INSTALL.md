# Install Video Directing 0.2.0

1. Extract the skill archive. Copy the entire `video-directing` folder into `.agents/skills/` inside the project where you will make your video. Create the parent folders if needed.
2. Check that `.agents/skills/video-directing/SKILL.md` exists and that `agents/`, `references/` and `scripts/` sit beside that file.
3. Open your video project in Codex and start a chat in your own language.

> Use $video-directing to help me make my first short film. I want to show ____. My audience is ____. I have ____. What should I send first?

If you have no pictures, describe the subject. For a walkthrough you can read offline, open `video-directing/references/first-video.md` in the extracted folder.

For a complete example, extract the sample archive and open `one-last-drop/board-v1/storyboard.html` in your browser. The pictures, input slots and English prompts for each shot are in `one-last-drop/production/guide.html`. [Download One Last Drop](https://github.com/pooyahayati/Video-Directing-Skill/releases/download/v0.2.0/one-last-drop-0.2.0.zip)

## Using the current source checkout

For the newer per-shot handoff, copy the complete checkout's `video-directing/` into the same skill location, including `assets/`. The standalone examples live outside the installed skill. Open `examples/production-methods/report.html` in the checkout to review each method, file, prompt and cut.

## Author and license

Pooya Hayati · [Website](https://pooyahayati.com/) · MIT
