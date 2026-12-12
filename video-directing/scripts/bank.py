"""Browse and validate the Video Directing technique bank. Python 3.10+, standard library."""
import argparse
import json
import re
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path


BANK = Path(__file__).resolve().parents[1] / "references" / "bank"
TARGETS = {"brief", "script", "board", "still", "video", "capture", "audio", "edit", "delivery", "review"}
GROUPS = {"narrative", "look", "camera", "editing", "production", "delivery"}
LEVELS = {"project", "sequence", "scene", "shot", "join"}
FIELDS = ("meaning", "choose_when", "switch_when", "direction", "check")
QUERY_FILLER = frozenset("a an and are can could do does for how i in is it me my of on please shot should show that the to want we what when with you".split())
ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
DESTINATIONS = {
    "brief": "Use the example to state the viewer outcome, production implication and reason to choose this approach.",
    "script": "Write the action, line, observation or sound that changes what the audience understands.",
    "board": "Stage a visible instant in an actual panel for a visual board. Add an end panel or an arrow when the change or join needs it.",
    "still": "Adapt the single-frame example to the actual subject, source reference, moment and image boundaries.",
    "video": "Specify a starting state, what changes, a consistent camera relationship and an end state. For a supplied first image emphasize change.",
    "capture": "Translate the direction into an on-set position, performance or instrument task and check it on an actual take.",
    "audio": "Write a performable or recordable cue with its speaker or source, entry, exit and relationship to the picture.",
    "edit": "Identify the relevant clips or tracks, the visible or audible event and where the timeline decision occurs.",
    "delivery": "Apply the actual release canvas or exhibition requirements, then inspect the delivered version.",
    "review": "Apply the check to the relevant image, clip, track or export and distinguish observed from unverified results.",
}


class CatalogError(ValueError):
    pass


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise CatalogError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def normalized(value):
    text = unicodedata.normalize("NFKC", value).casefold()
    return " ".join(re.findall(r"[^\W_]+", text, flags=re.UNICODE))


def scene_words(text):
    # Accept Arabic keyboard forms and optional vowel marks without changing the exact index.
    text = re.sub(r"[\u064b-\u065f\u0670ـ]", "", text.translate(str.maketrans("يك", "یک")))
    return normalized(text)


def has_signal(words, phrase):
    phrase = scene_words(phrase)
    if f" {phrase} " in words:
        return True
    if not re.search(r"[\u0600-\u06ff]", phrase) or len(phrase.split()[-1]) < 3:
        return False
    # Attached possession/plural endings and the colloquial copula (منتظره).
    suffix = r"(?:م|ت|ش|مان|تان|شان|ی|ها|های|هایم|هایت|هایش|ه|ن|ان|یه|اش|مون|تون|شون)"
    return re.search(r" " + re.escape(phrase) + suffix + " ", words) is not None


def has_text(value):
    return isinstance(value, str) and bool(value.strip())


def check_strings(values, allowed=None):
    if not isinstance(values, list) or not values or not all(has_text(v) and normalized(v) for v in values):
        raise CatalogError("expected a nonempty list of strings")
    if len(set(map(normalized, values))) != len(values):
        raise CatalogError("repeated list item")
    if allowed and set(values) - allowed:
        raise CatalogError(f"unknown values {sorted(set(values) - allowed)}")


@dataclass(frozen=True)
class Entry:
    book: str
    group: str
    targets: tuple
    card: dict

    @property
    def names(self):
        return [self.card["id"], self.card["name"], *self.card.get("aliases", [])]


def read_book(path):
    book = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
    book_keys = {"schema_version", "group", "title", "targets", "guide", "cards"}
    if not isinstance(book, dict) or not book_keys <= book.keys() or book.keys() - (book_keys | {"levels"}) or type(book["schema_version"]) is not int or book["schema_version"] != 1:
        raise CatalogError("expected the version 1 bank structure")
    if not has_text(book["group"]) or book["group"] not in GROUPS or not all(has_text(book[k]) for k in ("title", "guide")):
        raise CatalogError("missing title, guide or recognized group")
    check_strings(book["targets"], TARGETS)
    if "levels" in book:
        check_strings(book["levels"], LEVELS)
    if not isinstance(book["cards"], list) or not book["cards"]:
        raise CatalogError("empty cards list")
    result = []
    required = {"id", "name", *FIELDS}
    for i, card in enumerate(book["cards"], start=1):
        try:
            if not isinstance(card, dict) or not required <= card.keys() or card.keys() - (required | {"aliases", "targets", "levels", "cues", "checks"}):
                raise CatalogError("missing or unexpected card fields")
            if not all(has_text(card[k]) for k in required) or not ID.fullmatch(card["id"]):
                raise CatalogError("invalid ID or empty text field")
            if "aliases" in card:
                check_strings(card["aliases"])
            if "targets" in card:
                check_strings(card["targets"], TARGETS)
            if "levels" in card:
                check_strings(card["levels"], LEVELS)
            targets = tuple(card.get("targets", book["targets"]))
            cues = card.get("cues", {})
            if not isinstance(cues, dict) or set(cues) - set(targets) or not all(has_text(v) for v in cues.values()):
                raise CatalogError("invalid or inapplicable destination cue")
            if "still" in targets and "still" not in cues:
                raise CatalogError("a still destination needs a single-frame example")
            if "still" in targets and "video" in targets and "video" not in cues:
                raise CatalogError("a still and video pair needs a separate motion example")
            if "still" in cues and "video" in cues and normalized(cues["still"]) == normalized(cues["video"]):
                raise CatalogError("still and motion examples must describe different instructions")
            checks = card.get("checks", {})
            if not isinstance(checks, dict) or set(checks) - set(targets) or not all(has_text(v) for v in checks.values()):
                raise CatalogError("invalid or inapplicable destination check")
            if "still" in targets and "still" not in checks:
                raise CatalogError("a still destination needs a single-frame acceptance check")
            result.append(Entry(path.stem, book["group"], targets, card))
        except CatalogError as exc:
            raise CatalogError(f"card {i}: {exc}") from exc
    return book, result


def load_bank(directory):
    if not directory.is_dir():
        raise CatalogError(f"bank directory does not exist: {directory}")
    entries, books = {}, {}
    for path in sorted(directory.glob("*.json")):
        try:
            book, records = read_book(path)
            books[path.stem] = book
            for record in records:
                key = record.card["id"]
                if key in entries:
                    raise CatalogError(f"duplicate ID {key!r}, already in {entries[key].book}")
                entries[key] = record
        except (OSError, ValueError, UnicodeError) as exc:
            raise CatalogError(f"{path.name}: {exc}") from exc
    if not entries:
        raise CatalogError("no technique cards found")
    return books, entries


def load_scope(path, entries):
    """Resolve the coverage vocabulary to existing stable IDs, including compound terms."""
    data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
    if not isinstance(data, dict) or set(data) != {"schema_version", "sections"} or type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise CatalogError("expected the version 1 coverage index")
    sections = data["sections"]
    if not isinstance(sections, dict) or not sections:
        raise CatalogError("coverage index has no sections")
    terms = {}
    for section, labels in sections.items():
        if not has_text(section) or not isinstance(labels, dict) or not labels:
            raise CatalogError(f"empty coverage section {section!r}")
        for label, keys in labels.items():
            try:
                if not has_text(label) or not normalized(label):
                    raise CatalogError("empty lookup term")
                check_strings(keys)
                missing = [key for key in keys if key not in entries]
                if missing:
                    raise CatalogError("unknown card IDs: " + ", ".join(missing))
            except CatalogError as exc:
                raise CatalogError(f"{section} / {label}: {exc}") from exc
            known = terms.setdefault(normalized(label), [])
            known.extend(key for key in keys if key not in known)
    return terms


def load_questions(directory, entries):
    path = directory.parent / "scene-questions.json"
    if not path.is_file() and directory.resolve() != BANK.resolve():
        return []  # Older standalone banks only have a vocabulary index.
    questions = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
    if not isinstance(questions, list) or not questions:
        raise CatalogError("expected a nonempty scene question list")
    for row in questions:
        if not isinstance(row, dict) or set(row) - {"prefer", "exclude"} != {"question", "signals", "choices"} or not has_text(row["question"]):
            raise CatalogError("invalid scene question")
        if not isinstance(row["signals"], list) or not row["signals"]:
            raise CatalogError(f"missing word groups for {row['question']}")
        if "exclude" in row:
            check_strings(row["exclude"])
        for group in row["signals"]:
            check_strings(group)
        choices = row["choices"]
        if not isinstance(choices, dict) or len(choices) < 2 or any(key not in entries or not has_text(reason) for key, reason in choices.items()):
            raise CatalogError(f"scene question needs distinct known choices and reasons: {row['question']}")
        if "prefer" in row and any(row["prefer"] not in entries[key].targets for key in choices):
            raise CatalogError(f"all choices must support the preferred destination: {row['question']}")
    return questions


def operational_query(words):
    """Distinguish file operations and ordinary opening hours from scene design."""
    return any(s in words for s in (
        " opening hours ", " what time does ", " store hours ", " قیمت گوشی ",
        " upload ", " uploading ", " بارگذاری ", " آپلود ", " ذخیره کنم ", " ذخیره کردن ",
        " camera settings for ", " camera brands ", " equal parts ", " دو قسمت مساوی ",
        " file format ", " file size ", " audio files together ", " save the file ",
    ))


def scene_choices(query, questions, target=None):
    """Match at least one whole phrase in every meaning group; prefer more specific matches."""
    words = " " + scene_words(query) + " "
    if operational_query(words):
        return {}
    found = {}
    for row in questions:
        if any(has_signal(words, phrase) for phrase in row.get("exclude", [])):
            continue
        sizes = [max((len(phrase.split()) for phrase in group if has_signal(words, phrase)), default=0)
                 for group in row["signals"]]
        if min(sizes) == 0:
            continue
        # When a long request contains several problems, rank the requested task first.
        preferred = target is not None and row.get("prefer") == target
        specificity = (preferred, len(sizes), sum(sizes))
        for order, (key, reason) in enumerate(row["choices"].items()):
            if key not in found or specificity > found[key][0]:
                found[key] = (specificity, order, reason)
    return found


def describe(entry, books, target=None):
    card, book = entry.card, books[entry.book]
    levels = card.get("levels", book.get("levels", []))
    result = {"book": entry.book, "group": entry.group, "guide": book["guide"],
              **card, "levels": levels, "targets": entry.targets}
    if target:
        specific = card.get("cues", {}).get(target)
        default = card["check"] if target == "review" else card["direction"]
        check = card.get("checks", {}).get(target, card["check"])
        result = {key: result[key] for key in ("id", "name", "levels", "meaning", "choose_when", "switch_when")}
        result.update(target=target, adapt=DESTINATIONS[target], cue=specific or default, check=check)
    return result


def rank(query, entry):
    names = [normalized(n) for n in entry.names]
    if query in names:
        return 100
    tokens = set(query.split())
    if any(tokens <= set(name.split()) for name in names):
        return 80
    card = entry.card
    relevant = normalized(" ".join([*entry.names, entry.book, entry.group, card["meaning"], card["choose_when"]]))
    vocabulary = set(relevant.split())
    if tokens <= vocabulary:
        return 40
    content = tokens - QUERY_FILLER
    return 30 if content and content <= vocabulary else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bank", type=Path, default=BANK, help="directory with version 1 JSON books")
    parser.add_argument("--scope", type=Path, help="coverage index, default: bank-scope.json beside the bank directory")
    subs = parser.add_subparsers(dest="action", required=True)
    subs.add_parser("topics", help="list books and directing notes")
    search = subs.add_parser("search", help="find candidates by words or a technique name")
    search.add_argument("query")
    search.add_argument("--group", choices=sorted(GROUPS))
    search.add_argument("--target", choices=sorted(TARGETS))
    search.add_argument("--limit", type=int, default=12)
    show = subs.add_parser("show", help="read a card or the choices for an indexed compound term")
    show.add_argument("term")
    show.add_argument("--target", choices=sorted(TARGETS), help="return only instructions applicable to this destination")
    check = subs.add_parser("check", help="validate all books and optionally detect lost IDs")
    check.add_argument("--baseline", type=Path, help="previous version's bank directory")
    check.add_argument("--motion-coverage", action="store_true", help="require an explicit motion cue and video check for every video destination")
    args = parser.parse_args()
    books, entries = load_bank(args.bank)
    scope_path = args.scope or args.bank.parent / "bank-scope.json"
    terms = load_scope(scope_path, entries) if scope_path.is_file() else {}
    if not terms and (args.scope or args.action == "check"):
        raise CatalogError(f"coverage index does not exist: {scope_path}")
    if args.action == "check":
        load_questions(args.bank, entries)
        if args.motion_coverage:
            for entry in entries.values():
                if "video" in entry.targets and any("video" not in entry.card.get(field, {}) for field in ("cues", "checks")):
                    raise CatalogError(f"{entry.card['id']}: a video destination needs its own motion cue and temporal check")
        if args.baseline:
            _, old = load_bank(args.baseline)
            missing = sorted(old.keys() - entries.keys())
            if missing:
                raise CatalogError("removed stable IDs: " + ", ".join(missing))
            for key, previous in old.items():
                current = entries[key]
                if not set(previous.targets) <= set(current.targets):
                    raise CatalogError(f"removed destination on {key}")
                if not set(map(normalized, previous.names)) <= set(map(normalized, current.names)):
                    raise CatalogError(f"lost lookup name or alias on {key}")
            old_index = args.baseline.parent / "bank-scope.json"
            if old_index.is_file():
                for term, previous in load_scope(old_index, old).items():
                    lost = set(previous) - set(terms.get(term, []))
                    if lost:
                        raise CatalogError(f"coverage mapping removed for {term}: " + ", ".join(sorted(lost)))
        print(f"OK: {len(entries)} unique cards in {len(books)} books; {len(terms)} indexed lookup terms")
    elif args.action == "topics":
        for key, book in books.items():
            print(f"{key} [{book['group']}] {book['title']} ({len(book['cards'])})\n  {book['guide']}")
    elif args.action == "show":
        term = normalized(args.term)
        direct = entries.get(args.term.strip())
        if direct:
            matches = [direct]
        elif term in terms:
            matches = [entries[key] for key in terms[term]]
        else:
            matches = [e for e in entries.values() if term in map(normalized, e.names)]
        if args.target and matches:
            eligible = [e for e in matches if args.target in e.targets]
            if not eligible:
                available = sorted({t for e in matches for t in e.targets})
                raise CatalogError(f"{args.term} has no {args.target} direction; destinations: " + ", ".join(available))
            matches = eligible
        if len(matches) > 1 and term in terms:
            print(json.dumps({"term": args.term, "choices": [describe(e, books, args.target) for e in matches]},
                             indent=2, ensure_ascii=False))
            return 0
        if len(matches) != 1:
            options = ", ".join(e.card["id"] for e in matches) or "try search"
            raise CatalogError(f"{len(matches)} exact matches: {options}")
        print(json.dumps(describe(matches[0], books, args.target), indent=2, ensure_ascii=False))
    else:
        query = normalized(args.query)
        if not query or args.limit < 1:
            parser.error("search needs words and a positive limit")
        choices = scene_choices(args.query, load_questions(args.bank, entries), args.target)
        candidates = []
        for e in entries.values():
            if args.group and e.group != args.group or args.target and args.target not in e.targets:
                continue
            score = 100 if e.card["id"] in terms.get(query, []) else rank(query, e)
            specificity, order, reason = choices.get(e.card["id"], ((False, 0, 0), 0, ""))
            if reason:
                score = max(score, 90)
            if score:
                candidates.append((-score, tuple(-s for s in specificity), order, e.card["id"], e, reason))
        if not candidates:
            if operational_query(" " + scene_words(args.query) + " "):
                print("No scene suggestion. Check the tool or file operation separately.")
            else:
                print("No matches. Describe one visible change, use a technique name or browse topics.")
            return 1
        for _, _, _, key, e, reason in sorted(candidates)[:args.limit]:
            print(f"{key} [{e.book}] {e.card['name']} — {reason or e.card['meaning']}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        print(f"Bank error: {error}", file=sys.stderr)
        sys.exit(2)
