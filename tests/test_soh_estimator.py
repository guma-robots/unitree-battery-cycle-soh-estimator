"""Unit tests for unitree-soh-estimator."""

import json
import math
from pathlib import Path
import tempfile
import unittest

from unitree_soh_estimator.cli import main as cli_main
from unitree_soh_estimator.estimator import evaluate_fleet_csv, evaluate_pack


REPO_ROOT = Path(__file__).resolve().parents[1]


class TestUnitreeSohEstimator(unittest.TestCase):
    def test_healthy_g1_pack_grades_a_and_passes(self) -> None:
        rep = evaluate_pack("g1-edu", cycle_count=40, months_old=5, measured_fcc_mah=8780.0, cell_delta_mv=10.0)
        self.assertEqual(rep.status, "PASS")
        self.assertEqual(rep.inspection_grade, "GRADE_A")
        self.assertEqual(rep.recommended_reserve_usd, 0.0)
        self.assertGreater(rep.soh_pct, 90.0)

    def test_mid_life_go2_pack_grades_b_and_reserves_half(self) -> None:
        rep = evaluate_pack("go2-edu", cycle_count=180, months_old=14, measured_fcc_mah=13050.0, cell_delta_mv=27.0)
        self.assertEqual(rep.status, "WARN")
        self.assertEqual(rep.inspection_grade, "GRADE_B")
        self.assertEqual(rep.recommended_reserve_usd, 325.0)
        self.assertEqual(rep.recommended_reserve_cny, 2100.0)

    def test_high_delta_mv_and_low_fcc_rejected_for_replacement(self) -> None:
        rep = evaluate_pack("b2-industrial", cycle_count=430, months_old=24, measured_fcc_mah=35500.0, cell_delta_mv=58.0)
        self.assertEqual(rep.status, "REJECT")
        self.assertEqual(rep.inspection_grade, "GRADE_C_REPLACE")
        self.assertEqual(rep.recommended_reserve_usd, 2600.0)
        self.assertTrue(any("imbalance" in r.lower() for r in rep.reject_reasons))

    def test_swelling_pack_fails_closed_even_low_cycles(self) -> None:
        rep = evaluate_pack("r1-a7", cycle_count=10, months_old=2, cell_delta_mv=8.0, pack_swelling=True)
        self.assertEqual(rep.status, "REJECT")
        self.assertEqual(rep.inspection_grade, "GRADE_C_REPLACE")

    def test_high_internal_resistance_rejected(self) -> None:
        rep = evaluate_pack("go2-edu", cycle_count=50, months_old=6, measured_ir_mohm=31.0, cell_delta_mv=12.0)
        self.assertEqual(rep.status, "REJECT")
        self.assertTrue(any("resistance" in r.lower() for r in rep.reject_reasons))

    def test_stress_events_reduce_modeled_soh(self) -> None:
        clean = evaluate_pack("r1-a7", cycle_count=60, months_old=6)
        stressed = evaluate_pack("r1-a7", cycle_count=60, months_old=6, high_temp_events=8, deep_discharge_events=6)
        self.assertLess(stressed.soh_pct, clean.soh_pct)

    def test_remaining_cycles_decreases_with_age(self) -> None:
        fresh = evaluate_pack("g1-edu", cycle_count=20, months_old=2)
        aged = evaluate_pack("g1-edu", cycle_count=250, months_old=16)
        self.assertGreater(fresh.remaining_cycles_to_80pct, aged.remaining_cycles_to_80pct)
        self.assertGreater(fresh.estimated_months_remaining, aged.estimated_months_remaining)

    def test_invalid_inputs_fail_closed(self) -> None:
        with self.assertRaises(ValueError):
            evaluate_pack("g1-edu", cycle_count=-1)
        with self.assertRaises(ValueError):
            evaluate_pack("g1-edu", cell_delta_mv=math.nan)
        with self.assertRaises(ValueError):
            evaluate_pack("g1-edu", cycles_per_week=0.0)
        with self.assertRaises(ValueError):
            evaluate_pack("g1-edu", measured_fcc_mah=0.0)

    def test_unknown_profile_raises(self) -> None:
        with self.assertRaises(ValueError):
            evaluate_pack("unknown-pack")

    def test_fleet_csv_batch_grading(self) -> None:
        reports = evaluate_fleet_csv(REPO_ROOT / "examples" / "fleet_packs.csv")
        self.assertEqual(len(reports), 3)
        self.assertEqual([r.inspection_grade for r in reports], ["GRADE_A", "GRADE_B", "GRADE_C_REPLACE"])

    def test_cli_check_json_and_strict_exit_codes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_p = Path(tmp) / "pack.json"
            rc = cli_main(["check", "--profile", "g1-edu", "--cycles", "40", "--months", "5", "--format", "json", "--out", str(out_p)])
            self.assertEqual(rc, 0)
            payload = json.loads(out_p.read_text(encoding="utf-8"))
            self.assertEqual(payload["inspection_grade"], "GRADE_A")

        self.assertEqual(cli_main(["check", "--profile", "go2-edu", "--cycles", "190", "--months", "15", "--delta-mv", "26"]), 0)
        self.assertEqual(cli_main(["check", "--profile", "go2-edu", "--cycles", "190", "--months", "15", "--delta-mv", "26", "--strict"]), 2)
        self.assertEqual(cli_main(["check", "--profile", "b2-industrial", "--delta-mv", "55"]), 1)

    def test_cli_fleet_and_demo(self) -> None:
        fleet_csv = str(REPO_ROOT / "examples" / "fleet_packs.csv")
        self.assertEqual(cli_main(["fleet", "--csv", fleet_csv]), 1)  # third row is GRADE_C_REPLACE
        self.assertEqual(cli_main(["demo", "--profile", "g1-edu"]), 0)


if __name__ == "__main__":
    unittest.main()
