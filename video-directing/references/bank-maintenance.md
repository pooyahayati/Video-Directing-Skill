# Maintaining the directing bank

The source of truth for a technique is its card in [bank](bank/). The [coverage index](bank-scope.json) maps terminology to stable card IDs. The [bank guide](bank-guide.md) tells the director which book to consult and how to use it. These files travel with the skill. Looking up a technique does not require a provider account or a network connection.

## Make the smallest useful addition

For an everyday scene question, edit [scene-questions.json](scene-questions.json). Use optional `exclude` phrases for explicit incompatible choices such as a locked camera on a move recommendation. Exercise the resulting first three choices with an unseen everyday question in both languages and a nearby unrelated request. Each word group supplies alternative whole words or phrases. A query must match one phrase from every group. Keep language-specific search terms here and write the choice guidance in English. Order the alternatives by usefulness and explain their different audience effects. Test a new paraphrase, an unrelated query and the applicable destinations. The bank check validates linked card IDs. The optional `prefer` destination prioritizes a question when a long request contains multiple possible goals. Every choice in that row must work at the preferred destination. Exact technique lookup retains priority.

Keep general language separate from the test set. Try a new English and Persian paraphrase per problem with the intended destination and a three-result limit. Score a hit only after checking that the reason is usable for that brief. Include unrelated near-misses, colloquial endings and exact ID lookup. Log development retries separately from the first unseen pass. Preserve existing card IDs, terms, destinations and approved restrictions.

1. Search for the concept and its likely synonyms. Add an alias if both labels describe the same decision. Add a separate card if the director must choose a different execution, observe a different result, or avoid a different failure. A dolly in and a dolly out have different story consequences and separate IDs.
2. Place the card in the book that owns the decision. For a new topic, copy the version 1 book structure below, choose a descriptive filename, write book-level guidance and link it from the bank guide. Books are discovered automatically.
3. Give the technique an original English definition, a positive use case, a reason to switch with a workable alternative, a scene-specific direction the user could act on, and an observable check. Describe who moves, what changes, where the shadow lands or which sound crosses which picture.
4. Set output targets. An omitted card target list inherits the entire book list. An explicit list replaces it. Use both the book's guide and the card's meaning to translate physical instructions into visible or audible outcomes. Keep meter readings, provider parameters and particular equipment out of a generated shot instruction unless their actual function and availability have been established.
5. Update the coverage index when adding promised vocabulary, a new axis or a term people will ask for. Put multiple IDs under a term when it genuinely covers distinct choices. An alias on one card may be enough for a synonym. An indexed term also participates in the compatibility check. Keep old IDs when improving wording or moving a card between books. When splitting a broad card, retain its useful original meaning and ID, add the narrower cards, and extend the appropriate indices.
6. If a change depends on an external tool, check the owning model or interface documentation and record the edition or link in the relevant guide. Keep evergreen film technique separate from time-sensitive controls. Review sources on demand when editing that area. Keep directions and examples original.
7. Run the checks below. Have a fresh reader try a brief in which the choice helps and one in which it would fail. Verify the proposed direction can be followed and that the check can be applied to the intended artifact. Update the version in the skill header when distributing a new revision.

## Preserve discoverability and test transfer

For each new scene question require a viewer change, alternatives that differ in outcome and separate tests with nearby false positives. Check the first result and the first three, plus any forbidden suggestion. Keep previous wording as regression evidence after tuning. Reserve a fresh set for generalization. Test a file-only request beside a mixed file and directing request. Compare the raw first pass separately from assistant-selected IDs in the compact menu.

For the optional [shot patterns](shot-patterns.json), key each entry by an existing card ID. Supply one eligible target, a cue with simple named roles, a check using at least one of those roles, a plausible failure, one repair and a different eligible alternative. Never interpolate arbitrary expressions. Try two unrelated subjects and no stray demonstration object. The main bank check validates these links. Confirm the full [decision workflow](shot-decisions.md) still works with a general card that lacks a pattern.

Keep model instructions in the original dated profile, including its scope, route, controls, operator steps and official links. Use the Lifecycle heading only for a recovery guide. Run `python scripts/models.py --list` after editing. Keep project examples and any aggregate audience evidence separate from bank definitions.

## Version 1 book and card

This illustrative book shows the complete data shape. Check the relevant book for an existing technique before adding a card. Save books as UTF-8 JSON, one object per file. Use full English sentences in the five directing fields.

```json
{
  "schema_version": 1,
  "group": "camera",
  "title": "Foreground staging",
  "levels": ["scene", "shot"],
  "targets": ["board", "still", "video"],
  "guide": "Place foreground elements relative to the camera and the subject. Watch for the moment they cover a story detail.",
  "cards": [
    {
      "id": "foreground-parting-reveal",
      "name": "Foreground parting reveal",
      "aliases": ["Opening a foreground screen"],
      "targets": ["board", "video"],
      "cues": {
        "board": "In the first panel two curtains hide the floor. In the next panel the gap reveals a bent knee and the loose shoe.",
        "video": "Two curtains part slowly in the foreground. The performer behind them is already tying a loose shoe. Hold the camera in its seat."
      },
      "checks": {
        "board": "Can the viewer locate the shoe through the gap only in the second panel?",
        "video": "Does the shoe become visible because the curtain opens while the camera remains still?"
      },
      "meaning": "A nearby obstruction parts within the shot and exposes action already taking place behind it.",
      "choose_when": "The viewer should discover what a character has been hiding without cutting to a new viewpoint.",
      "switch_when": "If the initial partial view reveals the clue too early, start fully occluded or plan a separate reaction insert.",
      "direction": "From a fixed seat in the wings, let the two curtain panels part just enough to expose the actor tying a loose shoe.",
      "check": "The knot is hidden at first and becomes legible only after the panels part. The camera stays in its original position."
    }
  ]
}
```

- A book requires `schema_version`, `group`, `title`, `targets`, `guide` and `cards`. The optional `levels` list assigns its default decision level. Groups are `narrative`, `look`, `camera`, `editing`, `production` and `delivery`.
- A card requires `id`, `name`, `meaning`, `choose_when`, `switch_when`, `direction` and `check`. It can add `aliases`, `targets`, `levels`, `cues` and `checks`. Use lowercase ASCII words or digits separated by single hyphens for IDs. Names and aliases preserve normal English spelling.
- Decision levels are `project`, `sequence`, `scene`, `shot` and `join`. List the levels at which selecting this choice changes the work. Card-level lists replace the book defaults.
- `cues` maps an applicable target to an English example. Give each still target a single instant and each video target a change through time. For other destinations the reader uses an explicit cue when supplied or combines the main direction with destination guidance. Review defaults to the observable check.
- `checks` refines the success condition for individual destinations. Each still check must be judged from one frame. Each video check identifies what to inspect during the take or at its join. Other destinations use the main observable check unless they have an override.
- Targets are `brief`, `script`, `board`, `still`, `video`, `capture`, `audio`, `edit`, `delivery` and `review`. Use `capture` for an on-set instruction, `edit` for a timeline decision and `review` for an inspection. For an image prompt, include only what can be pictured in one instant.
- The index has `schema_version` and `sections`. Each section maps English terms to a nonempty list of current IDs. Stable IDs take precedence in `show`. A compound index term can return several complete cards in a `choices` array. Use a single ID for a precise shot decision.

This example maps a compound camera term to two separate cards.

```json
{
  "schema_version": 1,
  "sections": {
    "Camera language and shot design": {
      "Dolly In / Out": ["dolly-in", "dolly-out"]
    }
  }
}
```

## Verify a revision

Run from the skill folder. Substitute the path of any installed Python 3.10+ interpreter for `python` if needed.

```text
python scripts/bank.py check
python scripts/bank.py check --motion-coverage
python scripts/bank.py topics
python scripts/bank.py show rembrandt-lighting
python scripts/bank.py show rembrandt-lighting --target video
python scripts/bank.py show "Dolly In / Out"
python scripts/bank.py search "shadow" --group look --target still
python scripts/bank.py check --baseline "../previous-skill/references/bank"
```

The check rejects duplicate JSON keys or IDs, empty directing fields, invalid destinations, dangling coverage references and unknown schema versions. Comparison with a previous bank detects removed card IDs, normalized lookup names, aliases and destinations. If the previous bank has an adjacent versioned scope index, the check also catches lost term-to-card mappings. For a staged or relocated candidate, supply the global paths before the command.

```text
python scripts/bank.py --bank "../candidate/references/bank" --scope "../candidate/references/bank-scope.json" check
```

Use `check --motion-coverage` for current bank changes, including in combination with `--baseline`. Every card eligible for video gets a dedicated motion cue and a check the filmmaker can apply over time. For a light, name what should happen to the shadow or highlight as the subject or camera moves. For a camera path, check a spatial landmark at the start and the landing. Retain the plain version 1 structural check for older banks.

A successful structure check does not evaluate the filmmaking advice. For a lighting change, read one card as an operator planning the setup and one as a generator receiving only the visual result. For a narrative change, try turning the direction into an actual beat and test whether the audience could tell that anything changed. For a new schema version, update the reader, migrate the books and scope together, and test against a copy of the previous release before distribution.

## Subject-specific choices

Use optional `subject_terms` only when a technique has a narrow physical or material requirement. List whole phrases, including natural Persian alternatives. The check looks for an observable anchor in the action and operator cue. For an intentional analogy, describe the effect on this subject with `technique_effect.id`, `cue` and `witness`. Test a genuine use, an unrelated subject, a paraphrase and a deliberate analogy. Do not copy the same rule to every card or claim that a keyword proves a convincing shot. Add retrieval cases in `tests/scene_cases.json`. Check for a relevant result within three suggestions and respect the user's locks.
