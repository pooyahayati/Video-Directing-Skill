# Video Directing project guide

Video Directing helps first-time filmmakers decide what to show, what material to use and what to make next. Someone with an approved script, existing footage or a question about a single technique can enter at that point. Version 0.10.0 includes the installable skill and two separate downloads with offline examples. [Release downloads](https://github.com/pooyahayati/Video-Directing-Skill/releases/tag/v0.10.0) · [Quick start](../README.md#get-started)

## Produce a local movie

Use the [approval and transfer guide](../video-directing/references/production-gates.md) to choose between a scoped edit, an articulated rehearsal and production. Keep the scope of each approval with the shot. Compare one high-risk action against a matched appearance target before spending on the rest. The library checks v2 cut lists against the approved plan before running the edit.

The historical 0.8.0 comparison exercise checks pursuit continuity, a protected hallmark, identity after an obstruction and a silent screen edit. For the current release use [the paired check below](#verify-a-paired-release-candidate). To inspect the historical comparison, run `python tests/compare_workflows.py PATH_TO_0_8_0_SOURCE PATH_TO_LIBRARY_SOURCE NEW_OUTPUT_FOLDER` from this repository with FFmpeg and FFprobe installed. Use fresh output outside both repositories. The script uses simulated decisions and the bundled tutorial footage. It measures workflow behavior, without scoring the creative quality of a generated film.

Version 0.10.0 supports an [agent-built film](../video-directing/references/local-production.md) and a [timed reference analysis](../video-directing/references/reference-video.md). The director owns the creative decisions and reviewed cut. The [companion library 0.7.0](https://github.com/pooyahayati/Video-Library-Skills/releases/tag/v0.7.0) checks prerequisites and supports sampling, direct assembly and technical inspection. An agent needs actual file and execution access.

## From a scene question to a shot decision

Try [scene decisions](../video-directing/references/shot-decisions.md) and [audience review](../video-directing/references/audience-review.md). All tools below work offline with the Python standard library. For an external handoff, the operator confirms the interface and runs the chosen video model.

```text
python video-directing/scripts/bank.py search "I want to hear the next room before I see it" --target edit --limit 3 --json
python video-directing/scripts/bank.py bind grazing-light
python video-directing/scripts/models.py --list
python video-directing/scripts/review.py examples/production-methods/rain/production.json
```

A direct hit, a reasoned choice from the eligible menu, a structural pass and an audience response answer different questions. Record them separately when comparing versions.

## Visual direction and handoff

The [visual direction guide](../video-directing/references/visual-direction.md) connects camera, light and performance to a change in audience understanding. Try the [two new illustration exercises](../examples/production-methods/README.md#visual-direction-exercises) with the pictures alone, then compare their operator pages. The [production record](../video-directing/references/production-record.md) describes the checks for cut changes, frame holds, input roles and board freshness, plus how to package a project for another device.

## What the filmmaker takes away

| Starting material | What the director can deliver |
| --- | --- |
| An idea, a few assets or a description | An audience goal, an asset review and at least three different story ideas when the concept is open. |
| A selected idea or an approved script | A selected-concept brief for approval, production constraints and an actual visual storyboard in edit order. An already approved script enters at the first missing production decision. |
| A selected shot or reference image | A single-frame image prompt, motion instructions for a clip, or an edit direction for usable footage. Each comes with a detail to check. A structured shot plan is available in JSON. |
| A voice track, music, or a rough cut | A cue sheet, narration or timed dubbing lines as needed, and an edit plan that distinguishes time in the source clip from time on the finished timeline. |

The director works in the filmmaker's language. A user can request English prompts while keeping spoken dialogue in Persian. When a file is private or unavailable, the filmmaker can describe it. The director records which details come from that account. A generated take can be reviewed once the clip is available.

## A worked beginner project

In [One Last Drop](../examples/one-last-drop/README.md), a simulated first-time filmmaker starts with a yellow paper boat and no source images. Follow the actual concept, brief and picture approvals, then open the illustrated storyboard and use the shot packets. The three edit windows last one, five and six seconds. Each uses part of a planned eight-second take.

## How a scene becomes a usable shot

For a selected story with an open beginning, compare the first event and the question it raises. Keep the ending fixed. The [silent fiction comparison](../examples/production-methods/fiction/openings.html) reuses the pictures in the collection. Open one version before reading the notes. The [creative review guide](../video-directing/references/creative-review.md) explains how to check pace, attention at the cut, continuity of light and staging. Its two review passes fit within the existing board and handoff steps.

Suppose a potter pulls a thumb away from a newly shaped rim. If an existing clip shows that moment, the director can give an editor a cue to cut on the release. If a still photograph is the starting point, the image prompt describes the thumb touching the rim at one instant. The motion prompt describes the thumb lifting while the shape of the rim holds. The review question is whether the rim keeps its shape when contact ends.

The same distinction applies to tool settings. The skill can deliver a model-independent plan. The director prepares the exact inputs and controls for the selected interface. The filmmaker submits the request in their own tool. The [shot guide](../video-directing/references/shot-packets.md) includes a planning JSON example, reference roles and take-review instructions.

For work across chats, keep the confirmed choices, asset and shot IDs, open question and next action together. A filmmaker can bring this summary back with the selected take. The offline builders check panel files, asset roles and edit/source intervals. The screen tutorial carries measured recording trims into a finished cut. Reviewing returned generator footage with a first-time filmmaker remains on the [roadmap](ROADMAP.md).

## Where changes belong

| Project material | Maintained location |
| --- | --- |
| Repeat the novice production trials | [Six project handoffs](../examples/production-methods/README.md) cover fiction, screen recording, animation, music, a wordless encounter and a product reveal. |
| Entry rules, stages and handoffs for the AI director | [Skill instructions](../video-directing/SKILL.md) |
| Openings, rhythm, attention and comparison of the operator text with the board | [Creative review](../video-directing/references/creative-review.md) and [linked board check](../video-directing/references/production-record.md#compare-an-editable-board) |
| Methods, asset roles, continuity and operator handoff | [Production decisions](../video-directing/references/production-handoff.md), [record format](../video-directing/references/production-record.md) and [offline HTML builder](../video-directing/scripts/production.py). Keep the skill's `assets/` directory when copying the skill. |
| Model-specific inputs, prompt examples, settings and retired routes | [Video model field guide](../video-directing/references/video-models.md) and its dated provider profiles. |
| What a beginner sends and receives at each stage | [Filmmaker walkthrough](../video-directing/references/first-video.md) and [instructions for the director](../video-directing/references/guided-workflow.md) |
| Technique definitions, directing examples and acceptance checks | [Bank books](../video-directing/references/bank/) and [coverage index](../video-directing/references/bank-scope.json). Follow the [bank maintenance guide](../video-directing/references/bank-maintenance.md) when changing a card or alias. |
| Locations, look selection and visual panel delivery | [Production design](../video-directing/references/production-design.md), [visual storyboard guide](../video-directing/references/visual-storyboard.md) and [offline panel assembler](../video-directing/scripts/storyboard.py) |
| Offline lookup and validation | [Bank browser](../video-directing/scripts/bank.py) |
| Public presentation and attribution | The English [repository README](../README.md) shows the stages of AI filmmaking in an illustrated cover above the title. Its final **Author and license** section credits Pooya Hayati, links to his website and names the [MIT license](../LICENSE). |

The installable unit is the entire `video-directing/` folder. Keep references used by the agent inside it so links still resolve when that folder is copied into another project. The skill archive includes the license and the [offline installation guide](INSTALL.md) as its README. One Last Drop and the six-project collection each have their own download.

## Working with companion skills

| When another skill helps | What to hand off and what to bring back |
| --- | --- |
| A shot needs a missing angle or an identity reference | Give the [Character Sheet Skill](https://github.com/pooyahayati/Character-Sheet-Skill) the existing reference, required angle and features to preserve. Use the selected view as an input to the affected shot. |
| A planned shot needs a practical production tool | Give the [Video Tools & Skills Library](https://github.com/pooyahayati/Video-Library-Skills) the source assets, intended action, constraints and acceptance check. Bring the recommended route, prerequisites and resulting take back to the shot plan as applicable. |

Both companions are optional and distributed separately. An existing reference photo, a simpler camera angle or a manual filming instruction can also complete a handoff.

## Check the bank locally

Run these commands from the **repository root** with Python 3.10 or later. The browser uses the Python standard library. The Markdown and JSON guides can also be read directly.

```sh
python video-directing/scripts/bank.py check --motion-coverage
python video-directing/scripts/bank.py show butterfly-lighting --target still
python video-directing/scripts/bank.py show butterfly-lighting --target video
```

The first command checks the books, their indexed terms and explicit video cues and checks. The two lookups illustrate why the output destination matters. The still asks for a short shadow centered under the nose. The video starts in that pose and describes how the shadow moves when the face turns. To assess the creative result, compare the actual image or clip with the check returned for its destination.

## Verify a paired release candidate

Use the [held examples](../examples/production-methods/decision-review/README.md) to check what a beginner sees. The [revision guide](../video-directing/references/revision-review.md) explains how a decision follows only the matching material. Older approvals without current keys need an actual review.

Before releasing either runtime, unpack the two **actual** candidate archives in separate clean folders. Use Python 3.10 or later, FFmpeg and FFprobe on PATH. From the directing repository run the checks below. Each skill path ends at the directory containing its own SKILL.md. The integrated test builds local media in temporary storage and never contacts a model.

```sh
python -B -m unittest discover -s tests -v
python -B video-directing/scripts/bank.py check --motion-coverage
python -B tests/pair_check.py DIRECTOR_SKILL_DIR LIBRARY_SKILL_DIR --output evidence.json
```

Record both revisions and package hashes. Use a fresh evidence filename. Require every boolean in the report to pass. Use `--observe` only when measuring a previous version. The [validation workflow](../.github/workflows/validate.yml) runs directing checks on pushes and pull requests. For the paired job, dispatch it with a reviewed full companion commit ID. It uses rebuilt test packages. Rerun against the exact release downloads before declaring them verified. These checks cover file, decision, cue, sound and routing behavior. They do not measure audience retention or prove that a provider will execute a prompt accurately.
