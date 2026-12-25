"""Browse and validate the Video Directing technique bank. Python 3.10+, standard library."""
import argparse
import json
import re
import sys
import unicodedata
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from directing import bind, excluded, load_patterns, locks_in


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


@lru_cache(maxsize=8192)
def signal_forms(phrase):
    """Cache public vocabulary only. Keep free-form user queries out of this cache."""
    text = scene_words(phrase)
    last = text.split()[-1]
    if re.search(r"[\u0600-\u06ff]", last):
        suffixes = "م ت ش مان تان شان ی ها های هایم هایت هایش ه ن ان یه اش مون تون شون هام هاش هاشون هست".split()
        return text, suffixes if len(last) >= 3 else ()
    # Common plural and inflected forms. Limit this to whole words and keep exact IDs untouched.
    return text, ("s", "ed", "ing") if len(last) >= 4 and last.isascii() else ()


def has_signal(words, phrase):
    stem, endings = signal_forms(phrase)
    if f" {stem} " in words:
        return True
    if not endings or " " + stem not in words:
        return False
    return any(f" {stem}{suffix} " in words for suffix in endings)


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
            if not isinstance(card, dict) or not required <= card.keys() or card.keys() - (required | {"aliases", "targets", "levels", "cues", "checks", "subject_terms"}):
                raise CatalogError("missing or unexpected card fields")
            if not all(has_text(card[k]) for k in required) or not ID.fullmatch(card["id"]):
                raise CatalogError("invalid ID or empty text field")
            if "subject_terms" in card:
                check_strings(card["subject_terms"])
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


def scene_text(query):
    """Preserve art direction in a mixed file question without routing file-only requests."""
    words = " " + scene_words(query) + " "
    if not operational_query(words):
        return words
    clauses = re.split(r"[,،;؛.?!؟\n]|\b(?:and then|then|also|بعدش|سپس)\b", query, flags=re.I)
    parts = [" " + scene_words(c) + " " for c in clauses]
    # Keep a mixed clause if it describes actual picture or sound behavior.
    evidence = (r"\b(?:reflection|glare|reflections|unreadable|shadow|shadows|rack focus|"
                r"focus shift|synchronise|sync|flicker|highlight|texture|ambience|"
                r"بازتاب|انعکاس|درخشش|فوکوس|سایه|خوانا|برق|سینک|نورپردازی|بافت)\b")
    kept = [c.strip() for c in parts if not operational_query(c) or re.search(evidence, c)]
    return " " + " ".join(kept) + " " if any(kept) else ""


def scene_choices(query, questions, target=None):
    """Match at least one whole phrase in every meaning group; prefer more specific matches."""
    words = scene_text(query)
    if not words:
        return {}
    locks = locks_in(scene_words(query))
    banned = excluded(locks)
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
            if key in banned:
                continue
            if key not in found or specificity > found[key][0]:
                found[key] = (specificity, order, reason)
    # Give a compound intention priority when short fragments also matched.
    # A pause or a cut need not remove sound, and a focus change is distinct from framing.
    if "incoming_sound" in locks and "audio" not in locks:
        found.pop("l-cut", None)
        found["j-cut"] = ((target in ("edit", "audio"), 4, 4), 0,
                          "Let the next location announce itself over the current picture. Carry the source through the cut.")
    if "focus" in locks:
        # A negated shift should not summon its own alternatives above the real event.
        found.pop("shallow-depth-of-field", None)
    if "audio-ducking" in found and "music-spotting" in found:
        found.pop("silence", None)
    if "j-cut" in found or "l-cut" in found:
        found.pop("silence", None)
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


def search_rows(query, entries, questions, terms, target=None, group=None):
    """One ranking for human-readable and compact machine output."""
    clean = normalized(query)
    choices = scene_choices(query, questions, target)
    banned = excluded(locks_in(scene_words(query)))
    candidates = []
    for key, entry in entries.items():
        if key in banned or group and entry.group != group or target and target not in entry.targets:
            continue
        score = 100 if key in terms.get(clean, []) else rank(clean, entry)
        specificity, order, reason = choices.get(key, ((False, 0, 0), 0, ""))
        if reason:
            score = max(score, 90)
        if score:
            candidates.append((-score, tuple(-s for s in specificity), order, key, reason))
    return [(entries[key], why) for _, _, _, key, why in sorted(candidates)]


def menu(entries, target, query, group=None):
    """Give the reasoning assistant an eligible, compact fallback without loading every example."""
    choices = {}
    if not scene_text(query):
        return choices
    banned = excluded(locks_in(scene_words(query)))
    for key, entry in entries.items():
        if target in entry.targets and key not in banned and (not group or group == entry.group):
            choices.setdefault(entry.book, []).append(key)
    return choices


def suggestion(entry, books, target, reason):
    card = entry.card
    res = {"id": card["id"], "name": card["name"], "book": entry.book,
           "why": reason or card["choose_when"], "switch": card["switch_when"]}
    if target:
        adapted = describe(entry, books, target)
        for k in ("cue", "check"):
            res[k] = adapted[k]
            res[k + "_source"] = target if target in card.get(k + "s", {}) else "general"
    return res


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
    alternate = search.add_mutually_exclusive_group()
    alternate.add_argument("--menu", action="store_true", help="include eligible IDs grouped by book")
    alternate.add_argument("--consider", nargs="+", metavar="ID", help="check 1 to 3 assistant-selected IDs against the original request")
    search.add_argument("--json", action="store_true", help="return compact reasons, checks and applicable locks")
    adapt = subs.add_parser("bind", help="inspect a technique's roles or supply actual scene values")
    adapt.add_argument("id")
    adapt.add_argument("--set", dest="values", action="append", default=[], metavar="ROLE=TEXT")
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
        load_patterns(args.bank, entries, unique_object)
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
    elif args.action == "bind":
        values = {}
        for pair in args.values:
            name, sep, value = pair.partition("=")
            if not sep or name in values:
                raise CatalogError("supply each --set ROLE=TEXT once")
            values[name] = value.strip()
        result = bind(load_patterns(args.bank, entries, unique_object), args.id, values)
        print(json.dumps(result, indent=2, ensure_ascii=False))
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
        if (args.menu or args.consider) and not args.target:
            parser.error("use --target with --menu or --consider")
        if args.consider:
            allowed = {key for keys in menu(entries, args.target, args.query, args.group).values() for key in keys}
            if (len(args.consider) > 3 or len(set(args.consider)) != len(args.consider)
                    or not set(args.consider) <= allowed):
                raise CatalogError("choose one to three different eligible IDs from the menu for the original request")
            rows = [(entries[key], "") for key in args.consider]
        else:
            rows = search_rows(args.query, entries, load_questions(args.bank, entries), terms,
                               args.target, args.group)[:args.limit]
        if args.json or args.menu or args.consider:
            result = {"target": args.target, "locks": sorted(locks_in(scene_words(args.query))),
                      "origin": "assistant" if args.consider else "search",
                      "choices": [suggestion(e, books, args.target, why) for e, why in rows]}
            if args.menu:
                result["eligible"] = menu(entries, args.target, args.query, args.group)
            if not rows:
                result["next"] = ("Separate the file operation." if not scene_text(args.query) else
                                  "Select the effect from the menu or try another short phrase. Keep the locks.")
            print(json.dumps(result, ensure_ascii=False))
            return 0 if rows or result.get("eligible") else 1
        if not rows:
            if not scene_text(args.query):
                print("No scene suggestion. Check the tool or file operation separately.")
            else:
                print("No matches. Describe one visible change, use a technique name or browse topics.")
            return 1
        for e, reason in rows:
            print(f"{e.card['id']} [{e.book}] {e.card['name']} — {reason or e.card['meaning']}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        print(f"Bank error: {error}", file=sys.stderr)
        sys.exit(2)
