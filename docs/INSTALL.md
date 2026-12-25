# Install Video Directing 0.10.0

1. Extract the skill archive. Copy the entire `video-directing` folder into `.agents/skills/` inside the project where you will make your video. Create the parent folders if needed.
2. Check that `.agents/skills/video-directing/SKILL.md` exists and that `agents/`, `assets/`, `references/` and `scripts/` sit beside that file.
3. Open your video project in Codex and start a chat in your own language.

> Use $video-directing to help me make my first short film. I want to show ____. My audience is ____. I have ____. What should I send first?

If you have no pictures, describe the subject. For a walkthrough you can read offline, open `video-directing/references/first-video.md` in the extracted folder.

For a complete example, extract the sample archive and open `one-last-drop/board-v1/storyboard.html` in your browser. The pictures, input slots and English prompts for each shot are in `one-last-drop/production.html`. Reopen `one-last-drop/production.json` to edit the project. [Download One Last Drop](https://github.com/pooyahayati/Video-Directing-Skill/releases/download/v0.10.0/one-last-drop-0.10.0.zip)

## Make a local movie

For a movement study, ask for a simple rehearsal and say where to stop. The assistant keeps principal character images for the finished look. For a direct edit, keep the production plan beside the new v2 cut. Review the selected takes and re-export any older cut list before assembly. See `video-directing/references/production-gates.md` for the workflow.

Install the [Video Tools & Skills Library 0.7.0](https://github.com/pooyahayati/Video-Library-Skills/releases/tag/v0.7.0) in the same skills root. Keep the two skill folders separate. Use an agent with permission to read the clips, run local programs and write files. It checks which tools are needed for the chosen shots. For instructions only, ask for a storyboard or a prompt instead.

> Use $video-directing. Edit these clips into a 15-second MP4 with their original sound. Check my tools and ask before downloading anything.

## Upgrading an existing project

Keep a backup of your current skill folders. Replace each complete skill with its matching download, then start a new session. Open the current project and ask which shots need a new review. Earlier plans remain readable. The director must check any missing approval keys against the actual reviewed material. Keep the linked files with the plan. Export a new cut before assembly to enable the new evidence checks.

## Recommended tools for local video

Start with Python for the local helpers, FFmpeg for editing and FFprobe for checking the result. For graphics, use Node.js with either HyperFrames or Remotion. For 3D camera work and physics, use Blender. For authorized reference downloads, consider yt-dlp only when a local clip or direct viewing is unavailable.

Open `video-directing/references/first-video.md` in the extracted skill for installation links and checks. Tell the director what you want to make and which programs you already have. It will recommend the smallest setup for your project.

## Compare different films

Extract the six-project collection and open `production-methods/report.html`. Try the umbrella or cup for a short lesson in camera placement and light. Pick a shot to review its method, sources, timing and operator instructions. The examples can stay outside the installed skill. [Download the offline collection](https://github.com/pooyahayati/Video-Directing-Skill/releases/download/v0.10.0/production-methods-0.10.0.zip)

For a quick comparison, open `production-methods/fiction/openings.html`. Watch for the first detail that catches your eye, then switch openings. Both versions use the same ending.

## Author and license

Pooya Hayati · [Website](https://pooyahayati.com/) · MIT
