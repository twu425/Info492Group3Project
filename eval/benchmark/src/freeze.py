"""Write results/frozen_config.txt (Step 6) and verify it before test-set runs.

    python eval/benchmark/src/freeze.py            # write the freeze (refuses to overwrite)
    python eval/benchmark/src/freeze.py --check    # exit 1 if anything changed since the freeze
"""
from __future__ import annotations

import hashlib
import inspect
import json
import subprocess
import sys

import common
from common import CONFIG, HERE, MATCH_THRESHOLD, PROMPTS_DIR, REPO, RESULTS, RUNNER

FROZEN = RESULTS / "frozen_config.txt"


def sha(b: bytes | str) -> str:
    return hashlib.sha256(b.encode() if isinstance(b, str) else b).hexdigest()


def describe_runner() -> dict:
    out = subprocess.run(["npx", "tsx", RUNNER, "--describe"], cwd=REPO,
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def components() -> tuple[dict[str, str], dict]:
    d = describe_runner()
    files = {
        "prompt_detect": PROMPTS_DIR / "detect.md",
        "prompt_answer": PROMPTS_DIR / "answer.md",
        "prompt_judge": PROMPTS_DIR / "judge.md",
        "prompt_system_llm_only_template": PROMPTS_DIR / "system_llm_only.md",
        "runner_ts": HERE / "runner.ts",
        "rules_py": HERE / "rules.py",
        "target_items_csv": CONFIG / "target_items.csv",
        "pin_table_json": CONFIG / "pin_table.json",
        "abbreviations_json": CONFIG / "abbreviations.json",
        "pricing_json": CONFIG / "pricing.json",
        "model_json": CONFIG / "model.json",
    }
    h = {k: sha(p.read_bytes()) for k, p in files.items()}
    h["system_prompt_full"] = sha(d["systemPromptFull"])
    h["system_prompt_llm_only"] = sha(d["systemPromptLlmOnly"])
    h["enabled_tools_and_descriptions"] = sha(json.dumps([d["enabledTools"], d["toolDescriptions"]], sort_keys=True))
    h["model_temperature_stepcap_db"] = sha(json.dumps([d["model"], d["temperature"], d["stepCap"], d["dbPath"]]))
    h["matching_rule"] = sha(json.dumps(MATCH_THRESHOLD) + inspect.getsource(common.name_matches)
                             + inspect.getsource(common.item_ids) + repr([p.pattern for p in common._ID_PATTERNS]))
    h["input_masking_and_case_id"] = sha(inspect.getsource(common.mask_synthetic) + inspect.getsource(common.case_id)
                                         + inspect.getsource(common.render_packet))
    values = {
        "model": d["model"], "judge_model": d["judgeModel"], "temperature": d["temperature"], "step_cap": d["stepCap"], "db_path": d["dbPath"],
        "enabled_tools": d["enabledTools"],
        "disabled_tools": ["checkEstimate", "addLineItem", "updateLineItem", "removeLineItem",
                           "updateProjectScope", "showSegment"],
        "match_threshold": MATCH_THRESHOLD,
    }
    return h, values


def write() -> None:
    if FROZEN.exists():
        sys.exit(f"{FROZEN} already exists; the config is frozen. Delete it only if no real run has happened.")
    import datetime
    h, v = components()
    lines = [f"# BidGrid RFI benchmark frozen config, written {datetime.datetime.now().isoformat(timespec='seconds')}",
             "# Do not change any of these after the first real run (Step 6).", "", "[values]"]
    lines += [f"{k} = {json.dumps(val)}" for k, val in v.items()]
    lines += ["", "[sha256]"] + [f"{k} = {val}" for k, val in sorted(h.items())]
    RESULTS.mkdir(exist_ok=True)
    FROZEN.write_text("\n".join(lines) + "\n")
    print(f"wrote {FROZEN}")


def check() -> list[str]:
    """Names of components whose hash differs from the freeze (or ['missing'])."""
    if not FROZEN.exists():
        return ["missing"]
    frozen = {}
    section = None
    for line in FROZEN.read_text().splitlines():
        if line.startswith("["):
            section = line.strip("[]")
        elif section == "sha256" and " = " in line:
            k, v = line.split(" = ", 1)
            frozen[k] = v
    now, _ = components()
    return sorted(k for k in set(frozen) | set(now) if frozen.get(k) != now.get(k))


if __name__ == "__main__":
    if "--check" in sys.argv:
        bad = check()
        print("frozen config OK" if not bad else f"CHANGED since freeze: {bad}")
        sys.exit(1 if bad else 0)
    write()
