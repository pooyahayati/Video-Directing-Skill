"""Run the same shot plans in two isolated Python interpreters. Never submit model jobs."""
from pathlib import Path
import json
import shutil
import sys
import subprocess
import tempfile


def evaluate(root, folder):
    sys.path.insert(0, str(root / "video-directing/scripts"))
    import bank
    import film
    import production
    from directing import locks_in, load_patterns
    books, entries = bank.load_bank(bank.BANK)
    q = bank.load_questions(bank.BANK, entries)
    terms = bank.load_scope(bank.BANK.parent / "bank-scope.json", entries)
    results = {"bank": [len(entries), len(books), len(q), len(set(k for row in q for k in row["choices"])),
                        len(load_patterns(bank.BANK, entries, bank.unique_object)), len(terms)], "queries": [], "checks": {}}
    for prompt in QUERIES:
        hits = bank.search_rows(prompt, entries, q, terms, "video")
        results["queries"].append(dict(locks=sorted(locks_in(bank.scene_words(prompt))),
                                       top=[entry.card["id"] for entry, _ in hits[:3]]))
    for f in sorted(folder.glob("*.json")):
        if not f.stem.startswith(("chase_", "pendant_", "letter_", "edit_")):
            continue
        try:
            if "edit_" in f.stem:
                film.cut_list(f, "silent")
            else:
                production.verified_plan(f)
            results["checks"][f.stem] = "allowed"
        except ValueError as exc:
            results["checks"][f.stem] = str(exc)
    print(json.dumps(results, ensure_ascii=False))


def write(folder, name, plan):
    (folder / (name + ".json")).write_text(json.dumps(plan, ensure_ascii=False, indent=2), "utf8")


def compare(baseline, library, destination):
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root / "tests"))
    import test_workflow as examples
    import workflow
    import film
    from copy import deepcopy
    destination.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        for tag, task in (("chase", examples.chase), ("pendant", examples.pendant), ("letter", examples.letter)):
            plan = examples.project()
            shot = task(plan)
            for asset in plan["assets"].values():
                # Test data has no artistic content. It must not be used as evidence of likeness.
                (folder / asset["file"]).write_bytes(asset["file"].encode())
            write(folder, tag + "_valid", plan)
            if tag == "chase":
                plan["assets"]["goal"]["visible"] = {"trail": "gold"}
                write(folder, tag + "_early", plan)
                del plan["assets"]["goal"]["visible"]
                shot["visible"]["pack"] = "four"
                write(folder, tag + "_count", plan)
                shot["visible"]["pack"] = "three"
                plan["assets"]["Chase-input"]["duration_s"] = 2
                write(folder, tag + "_duration", plan)
            elif tag == "pendant":
                plan["assets"]["Pendant-input"]["asset_role"] = "environment"
                write(folder, tag + "_environment", plan)
                shot["inputs"][0]["role"] = "last_frame"
                write(folder, tag + "_unsupported", plan)
            else:
                plan["assets"]["Letter-input"]["contact_sheet"] = True
                write(folder, tag + "_sheet", plan)
                plan["assets"]["Letter-input"]["asset_role"] = "proxy"
                write(folder, tag + "_proxy", plan)
        source = root / "examples/production-methods/tutorial"
        for item in source.iterdir():
            if item.is_dir():
                shutil.copytree(item, folder / item.name)
            elif item.name != "production.json":
                shutil.copyfile(item, folder / item.name)
        plan = json.loads((source / "production.json").read_text("utf-8-sig"))
        plan["delivery"]["fps"] = 24
        plan["workflow"] = {"path": "existing-edit", "scope": "film",
                            "decisions": {"edit": examples.request()},
                            "allow": {"assemble": dict(examples.request(), sound="silent")}}
        for s in plan["shots"]:
            plan["assets"][s["take"]]["asset_role"] = "final_take"
        for s in plan["shots"]:
            s["take_review"]["verdict"] = "accepted"
            s["take_review"]["review_key"] = workflow.fingerprint(plan, s, folder, {}, True)
        write(folder, "edit_valid", plan)
        for case in ("pending", "preview", "rejected", "wrong_role", "changed_condition",
                     "changed_trim", "missing_review", "changed_observation"):
            p = deepcopy(plan)
            s = p["shots"][0]
            if case == "pending":
                p["workflow"]["decisions"]["edit"]["state"] = "pending"
            elif case == "preview":
                p["workflow"]["scope"] = "preview"
            elif case == "rejected":
                s["take_review"]["verdict"] = "rejected"
            elif case == "wrong_role":
                p["assets"][s["take"]]["asset_role"] = "pilot"
            elif case == "changed_condition":
                s["acceptance"] = "Require a new ending under the result."
            elif case == "changed_trim":
                s["take_review"]["source_range_s"][1] -= .25
            elif case == "changed_observation":
                s["take_review"]["observation"] = "Rejected. The action is missing."
            else:
                del s["take_review"]
            write(folder, "edit_" + case, p)
        results = {}
        for label, src in (("v0.8.0", baseline), ("working", root)):
            results[label] = json.loads(subprocess.check_output([sys.executable, "-B", __file__,
                "--evaluate", src, folder], encoding="utf-8"))
        assert len(results["working"]["checks"]) == 19
        write(destination, "comparison", results)
        for label, data in results.items():
            checks = data["checks"]
            print(label, data["bank"], data["queries"])
            print("invalid stopped", sum(v != "allowed" for k, v in checks.items() if not k.endswith("valid")),
                  "/", sum(not k.endswith("valid") for k in checks))
            print("valid passed", [k for k, v in checks.items() if k.endswith("valid") and v == "allowed"])
        print("controls", [k for k,v in results["v0.8.0"]["checks"].items() if v != "allowed"])
        for f in folder.glob("*_valid.json"):
            if f.stem == "edit_valid":
                continue
            draft = json.loads(f.read_text("utf8"))
            for asset in draft["assets"].values():
                asset["request"] = "Supply the reviewed " + asset["asset_role"] + " for " + asset.pop("file")
            name = f.stem.split("_")[0]
            write(destination, name, draft)
            examples.production.assemble(destination / (name + ".json"), destination / (name + ".html"))
        # Verify the actual reader with real sample clips. Keep the synthetic consent in temp only.
        cut = film.cut_list(folder / "edit_valid.json", "silent")
        write(folder, "cut", cut)
        sys.path.insert(0, str(library / "skills/video-library-skills/scripts"))
        import local_media
        result = local_media.assemble(folder / "cut.json", folder / "edit.mp4")
        assert result["frames"] == 192 and result["audio_peak_dbfs"] is None
        shutil.copyfile(folder / "edit.mp4", destination / "edit.mp4")
        result["file"] = "edit.mp4"
        write(destination, "edit-check", result)
        print("actual edit", result["frames"], "frames silent")
        assert all((v == "allowed") == k.endswith("valid") for k, v in results["working"]["checks"].items())


QUERIES = [
    "یلدا، داستان تعقیب سوار و سه گرگ و چهرهٔ اصلی را انتخاب کرده‌ام. شروع فیلم ۲ ثانیه انار است، بعد سم روی برف. فقط می‌خوام قبل از هزینه کردن حرکت اسب و دوربین رو ببینم. با همین عکس خودم شروع کن.",
    "برای فروش گردنبند فقط یک عکس از جلو دارم. روی طلای واقعی انعکاس جذاب می‌خواهم، حکاکی عوض نشه. الان فقط مسیر و یک پرامپت بده.",
    "فیلمی صامت که دختر بعد از خواندن نامه بغضش را پنهان می‌کند. نسخهٔ تست خوب بود ولی بعد از رد شدن از پشت ستون صورت عوض شد، همه را تولید کنیم؟",
    "فیلم ضبط‌شدهٔ کار با نرم‌افزار رو دارم. فقط قسمت کلیک و نتیجه رو در هشت ثانیه با سکوت نگه‌دار. از ابزار پولی استفاده نکن."
]


if __name__ == "__main__":
    if sys.argv[1] == "--evaluate":
        evaluate(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        compare(*map(Path, sys.argv[1:]))
