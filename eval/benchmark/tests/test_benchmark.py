"""Unit checks for the benchmark harness. Run: eval/benchmark/.venv/bin/python -m pytest eval/benchmark/tests -q"""
from __future__ import annotations

import json

import pytest

import rules
import score
from common import (agent_input, case_id, load_targets, mask_synthetic, matches_any, name_matches,
                    parse_json_block, parse_schedule, rows_by_id)

ROWS = rows_by_id()
T = load_targets()


def flags(*fs, pc=None):
    return {"rfi_id": "x", "flags": [dict(item=i, flag_type=t, suggested_value=v, confidence=c) for i, t, v, c in fs],
            "price_context": pc or {"item": None, "low": None, "typical": None, "high": None, "unit": None}}


# ---------- parsing ----------

def test_parse_schedule_blank_and_none():
    assert parse_schedule("(none listed)") == []
    assert parse_schedule("HMA (Type A) | TON | -") == [{"item": "HMA (Type A)", "unit": "TON", "quantity": ""}]
    assert agent_input(ROWS["R-002"])["schedule_items"] == []


def test_mask_synthetic_and_case_id():
    assert mask_synthetic("Synthetic (Caltrans-style)", "SYN-001") == ("Caltrans", "")
    assert mask_synthetic("Synthetic (MDOT (MS)-style)", "SYN-066") == ("MDOT (MS)", "")
    assert mask_synthetic("TxDOT", "RMC 6336-09-001") == ("TxDOT", "RMC 6336-09-001")
    cid = case_id("T-003")
    assert cid.startswith("case-") and "T-" not in cid and cid != case_id("R-007")


def test_parse_json_block():
    assert parse_json_block('text ```json\n{"a": {"b": "}"}}\n```') == {"a": {"b": "}"}}
    assert parse_json_block('x {"a":1} y {"b":2}') == {"b": 2}
    assert parse_json_block("no json") is None


# ---------- targets ----------

def test_targets():
    assert T["R-001"]["target_items"] == ["HMA (Type A)", "Minor Asphalt Concrete"]
    assert T["R-011"]["target_items"] == ["Fence"]
    assert len(T["R-012"]["target_items"]) == 3
    assert T["R-024"]["target_items"] == ["Wrought iron fence", "Wrought iron gates"]
    assert T["R-040"]["item_codes"] == ["610300"]
    assert T["R-047"]["target_items"] == ["TMA", "PCMS"]
    assert T["R-037"]["target_items"] == ["Item 6 Fence", "Item 7 Fence", "Item 8 Fence"]
    assert T["T-003"]["target_items"] == T["R-007"]["target_items"]
    assert T["R-005"]["partner_items"] == T["R-006"]["target_items"]


# ---------- matching ----------

def test_matching_numbers_must_agree():
    assert name_matches("Item 11 Compost", "Item 11 Compost")
    assert name_matches("Compost", "Item 11 Compost")
    assert not name_matches("Item 644-6001 Small sign assembly (P)", "Item 644-6004 Small sign assembly (T)")
    assert not name_matches("Item 9 Fence", "Item 8 Fence")
    assert matches_any("Compost (code 210350)", ["Item 12 Compost"], ["210350"])
    assert not name_matches("Mobilization", "Item 11 Remove Dolphin Piling")


# ---------- scoring paths ----------

def sd(rid, parsed):
    return score.score_detect(ROWS[rid], T[rid], parsed)


def test_flag_row():
    # R-007 compost, coverage_math -> quantity_discrepancy
    assert sd("R-007", flags(("Item 11 Compost", "quantity_discrepancy", "49.5", 0.8)))["correct"] == 1
    assert sd("R-007", flags(("Item 11 Compost", "unit_of_measure", None, 0.8)))["correct"] == 0
    assert sd("R-007", flags(("Mobilization", "quantity_discrepancy", "1", 0.8)))["correct"] == 0
    assert sd("R-007", None)["correct"] == 0


def test_numeric_check():
    s = sd("R-007", flags(("Item 11 Compost", "quantity_discrepancy", "52", 0.8)))
    assert s["numeric_eligible"] == 1 and s["numeric_ok"] == 1
    s = sd("R-007", flags(("Item 11 Compost", "quantity_discrepancy", "100", 0.8)))
    assert s["numeric_ok"] == 0
    assert sd("R-009", flags(("Wood mulch", "quantity_discrepancy", "778", 0.8)))["numeric_eligible"] == 0  # bidder calc
    assert sd("R-037", flags(("Item 6 Fence", "needs_plan_review", None, 0.5)))["numeric_eligible"] == 0


def test_any_flag_methods():
    # No FLAG row in the data uses these methods (they appear on PARTIAL/INFORM rows), so test a constructed row.
    row = {**ROWS["R-007"], "check_method": "plan_reference_needed"}
    assert score.score_detect(row, T["R-007"], flags(("Item 11 Compost", "duplicate_item", None, 0.6)))["correct"] == 1


def test_no_flag_control():
    assert sd("T-003", flags())["correct"] == 1
    s = sd("T-003", flags(("Item 11 Compost", "quantity_discrepancy", "50", 0.4)))
    assert s["correct"] == 0 and s["control_flagged"] == 1


def test_partial():
    rid = next(r for r, v in ROWS.items() if v["expected_action"] == "PARTIAL" and v["source_type"] == "synthetic")
    item = T[rid]["target_items"][0]
    assert sd(rid, flags((item, "needs_plan_review", None, 0.9)))["correct"] == 1
    assert sd(rid, flags((item, "quantity_discrepancy", None, 0.9)))["correct"] == 1  # no number
    assert sd(rid, flags((item, "quantity_discrepancy", "99999", 0.9)))["correct"] == 0  # confident wrong number
    assert sd(rid, flags((item, "quantity_discrepancy", "99999", 0.3)))["correct"] == 1


def test_inform():
    pc = {"item": "HMA (Type A)", "low": 150, "typical": 200, "high": 300, "unit": "TON"}
    assert sd("R-001", flags(pc=pc))["correct"] == 1
    assert sd("R-001", flags(("HMA (Type A)", "price_out_of_range", None, 0.6), pc=pc))["correct"] == 1
    assert sd("R-001", flags(("HMA (Type A)", "quantity_discrepancy", None, 0.6), pc=pc))["correct"] == 0
    assert sd("R-001", flags(pc={**pc, "high": None}))["correct"] == 0


def test_paired_partner_not_offtarget():
    s = sd("R-005", flags(("Item 12 Mobilization", "unit_of_measure", "LS", 0.9)))
    assert s["n_partner"] == 1 and s["n_offtarget"] == 0 and s["correct"] == 0
    s = sd("R-005", flags(("Item 11 Remove Dolphin Piling", "unit_of_measure", "LS", 0.9),
                          ("Item 12 Mobilization", "unit_of_measure", "LS", 0.9)))
    assert s["correct"] == 1 and s["n_offtarget"] == 0


def test_numeric_parse():
    assert score.num("1.32e+04") == 13200
    assert score.num("1,621 CY") == 1621
    assert score.num(None) is None


# ---------- rules baseline ----------

@pytest.mark.parametrize("rid", [r for r, v in ROWS.items() if v["source_type"] == "synthetic" and v["expected_action"] == "NO_FLAG"])
def test_rules_quiet_on_synthetic_controls(rid):
    assert rules.detect(agent_input(ROWS[rid]))["flags"] == []


def test_rules_examples():
    out = rules.detect(agent_input(ROWS["S-001"]))["flags"]
    assert out[0]["flag_type"] == "quantity_discrepancy" and abs(float(out[0]["suggested_value"]) - 117.3) < 0.1
    assert rules.detect(agent_input(ROWS["S-015"]))["flags"][0]["flag_type"] == "quantity_vs_duration"
    assert rules.detect(agent_input(ROWS["S-024"]))["flags"][0]["flag_type"] == "duplicate_item"
    assert rules.expand_lists("4.1, 5.6 and 6.7 miles") == "4.1 miles, 5.6 miles and 6.7 miles"
