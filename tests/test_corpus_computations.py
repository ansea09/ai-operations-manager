"""Exact-arithmetic verification of corpus formulas, cases, and embedded code blocks (WP-7)."""
from contextlib import redirect_stdout
from fractions import Fraction
import io
import math
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
CORPUS_EN = ROOT / 'corpus' / 'en'
PYTHON_BLOCK_RE = re.compile(r'```python\n(.*?)```', re.DOTALL)


def _read_corpus(rel_path: str) -> str:
    return (CORPUS_EN / rel_path).read_text(encoding='utf-8')


def _extract_python_blocks(text: str) -> list[str]:
    return PYTHON_BLOCK_RE.findall(text)


def _run_python_block(code: str) -> str:
    buf = io.StringIO()
    namespace: dict[str, object] = {}
    with redirect_stdout(buf):
        exec(compile(code, '<corpus-block>', 'exec'), namespace, namespace)
    return buf.getvalue().strip()


def _exact_median(values: list[int | Fraction]) -> Fraction:
    ordered = sorted(Fraction(v) for v in values)
    n = len(ordered)
    if n % 2:
        return ordered[n // 2]
    return (ordered[n // 2 - 1] + ordered[n // 2]) / 2


def _hm(hours: int, minutes: int) -> int:
    return hours * 60 + minutes


class EmbeddedCorpusPythonBlocksTests(unittest.TestCase):
    def test_om_c02_embedded_python_block_matches_documented_rows(self):
        text = _read_corpus('cases/OM.C02-reconstructing-a-flow-from-events.md')
        blocks = _extract_python_blocks(text)
        self.assertEqual(1, len(blocks))
        output_lines = _run_python_block(blocks[0]).splitlines()
        self.assertEqual(
            [
                '5 1 7 7/5 1 2/5',
                '10 0 12 6/5 4 3/10',
            ],
            output_lines,
        )
        self.assertIn('`5, 1, 7, 7/5, 1, 2/5`', text)
        self.assertIn('`10, 0, 12, 6/5, 4, 3/10`', text)

    def test_om_c04_embedded_python_block_matches_documented_output(self):
        text = _read_corpus('cases/OM.C04-reconciling-flow-and-dora-signals.md')
        blocks = _extract_python_blocks(text)
        self.assertEqual(1, len(blocks))
        output = _run_python_block(blocks[0])
        self.assertEqual('55/2 115/2 85 110 3/5 2/5 45', output)
        self.assertIn('`55/2 115/2 85 110 3/5 2/5 45`', text)

    def test_non_code_chapters_remain_free_of_embedded_python_blocks(self):
        """Enforce M-5: no Python code blocks inserted into models, patterns, C01/C03, or G10."""
        checked_paths = (
            sorted((CORPUS_EN / 'models').glob('OM.M*.md'))
            + [
                CORPUS_EN / 'patterns/OM.P04-qualify-the-evidence.md',
                CORPUS_EN / 'patterns/OM.P06-discriminate-the-operating-constraint.md',
                CORPUS_EN / 'cases/OM.C01-release-recovery-with-shared-qa.md',
                CORPUS_EN / 'cases/OM.C03-portfolio-starts-and-operating-load.md',
                CORPUS_EN / 'overview/manufacturing-operations.md',
            ]
        )
        self.assertEqual(18, len(checked_paths))
        for path in checked_paths:
            with self.subTest(path=path.name):
                self.assertEqual([], _extract_python_blocks(path.read_text(encoding='utf-8')))


class CaseComputationsTests(unittest.TestCase):
    def test_om_c01_release_recovery_schedule_and_shortfall(self):
        text = _read_corpus('cases/OM.C01-release-recovery-with-shared-qa.md')
        self.assertIn('90 + 60 + 30 = 180', text)
        self.assertIn('210 minutes against 180 available', text)

        window_start, window_end = _hm(9, 0), _hm(12, 0)
        q_capacity = Fraction(window_end - window_start)
        v_dur, b_dur, a_dur, o_dur = Fraction(90), Fraction(60), Fraction(30), Fraction(60)
        owner_window = (_hm(11, 30), _hm(12, 0))

        # Necessary load bound for Q: V + O + A = 180 min (B uses separate build service).
        q_demand = v_dur + o_dur + a_dur
        self.assertEqual(Fraction(180), q_demand)
        self.assertEqual(Fraction(0), q_capacity - q_demand)

        # Feasible witness: V [09:00, 10:30), O [10:30, 11:30), B [10:30, 11:30), A [11:30, 12:00).
        v_slot = (_hm(9, 0), _hm(10, 30))
        o_slot = (_hm(10, 30), _hm(11, 30))
        b_slot = (_hm(10, 30), _hm(11, 30))
        a_slot = (_hm(11, 30), _hm(12, 0))

        self.assertEqual(v_dur, v_slot[1] - v_slot[0])
        self.assertEqual(o_dur, o_slot[1] - o_slot[0])
        self.assertEqual(b_dur, b_slot[1] - b_slot[0])
        self.assertEqual(a_dur, a_slot[1] - a_slot[0])
        self.assertLessEqual(v_slot[1], b_slot[0])
        self.assertLessEqual(b_slot[1], a_slot[0])
        self.assertLessEqual(v_slot[1], o_slot[0])
        self.assertLessEqual(o_slot[1], a_slot[0])
        self.assertGreaterEqual(a_slot[0], owner_window[0])
        self.assertLessEqual(a_slot[1], owner_window[1])

        # Failed ordering: O first [09:00, 10:00) -> V [10:00, 11:30) -> B [11:30, 12:30).
        b_finish_if_o_first = _hm(9, 0) + int(o_dur + v_dur + b_dur)
        self.assertEqual(_hm(12, 30), b_finish_if_o_first)
        self.assertGreater(b_finish_if_o_first, owner_window[1])

        # Changed condition at 08:50: +30 min protected incident check.
        incident_dur = Fraction(30)
        changed_demand = q_demand + incident_dur
        self.assertEqual(Fraction(210), changed_demand)
        self.assertEqual(Fraction(30), changed_demand - q_capacity)

    def test_om_c02_flow_variants_and_bounds(self):
        text = _read_corpus('cases/OM.C02-reconstructing-a-flow-from-events.md')
        self.assertIn('`5 + 1 + 1 = 7`', text)
        self.assertIn('`7/3`', text)
        self.assertIn('`10 + 1 + 1 = 12`', text)
        self.assertIn('mean residence of those three departures is `8/3`', text)

        # Hour-5 interval decomposition: [0,2)*1 + [2,3)*2 + [3,4)*1 + [4,5)*2 = 7.
        intervals_h5 = [(0, 2, 1), (2, 3, 2), (3, 4, 1), (4, 5, 2)]
        area_h5 = sum(Fraction(end - start) * wip for start, end, wip in intervals_h5)
        self.assertEqual(Fraction(7), area_h5)
        mean_wip_h5 = area_h5 / 5
        self.assertEqual(Fraction(7, 5), mean_wip_h5)
        accepted_tp_h5 = Fraction(2, 5)
        completed_mean_h5 = Fraction(1 + 1, 2)
        self.assertEqual(Fraction(2, 5), accepted_tp_h5 * completed_mean_h5)
        self.assertNotEqual(mean_wip_h5, accepted_tp_h5 * completed_mean_h5)
        self.assertEqual(Fraction(7, 3), area_h5 / 3)

        # Hour-10 empty-to-empty baseline.
        area_h10 = Fraction(10 + 1 + 1)
        self.assertEqual(Fraction(12), area_h10)
        mean_wip_h10 = area_h10 / 10
        tp_h10 = Fraction(3, 10)
        mean_res_h10 = area_h10 / 3
        self.assertEqual(Fraction(6, 5), mean_wip_h10)
        self.assertEqual(Fraction(4), mean_res_h10)
        self.assertEqual(mean_wip_h10, tp_h10 * mean_res_h10)

        # Changed condition 1: A cancelled at hour 6 (B=1, C=1 accepted).
        area_cancel = Fraction(6 + 1 + 1)
        mean_wip_cancel = area_cancel / 10
        all_dep_rate = Fraction(3, 10)
        all_dep_mean = area_cancel / 3
        self.assertEqual(Fraction(4, 5), mean_wip_cancel)
        self.assertEqual(Fraction(8, 3), all_dep_mean)
        self.assertEqual(mean_wip_cancel, all_dep_rate * all_dep_mean)
        accepted_only_product = Fraction(2, 10) * Fraction(1)
        self.assertEqual(Fraction(1, 5), accepted_only_product)
        self.assertNotEqual(mean_wip_cancel, accepted_only_product)

        # Changed evidence: A still open at hour 10.
        open_area_h10 = Fraction(10 + 1 + 1)
        self.assertEqual(Fraction(6, 5), open_area_h10 / 10)
        self.assertEqual(Fraction(1), Fraction(1 + 1, 2))

    def test_om_c03_portfolio_capacity_handoff_and_cash_timing(self):
        text = _read_corpus('cases/OM.C03-portfolio-starts-and-operating-load.md')
        self.assertIn('40 usable − 16 existing run − 6 new run − 4 protected = 14 build hours', text)
        self.assertIn('40 − 16 existing run − 6 new run − 4 reserve − 4 training = 10 build hours', text)
        self.assertIn('40 − 16 − 4 − 2 = 18', text)
        self.assertIn('250 + 500 = 750. Paying 600 leaves 150 available.', text)
        self.assertIn('The April 10 shortfall is 350.', text)

        usable = Fraction(40)
        existing_run = Fraction(16)
        protected = Fraction(4)
        new_run = Fraction(6)
        q_eng = Fraction(17)
        q_accept = Fraction(1)
        q_total = q_eng + q_accept

        # Baseline before new run.
        prev_build = usable - existing_run - protected
        self.assertEqual(Fraction(20), prev_build)
        self.assertEqual(Fraction(2), prev_build - q_total)

        # With new run obligation.
        after_launch_build = usable - existing_run - new_run - protected
        self.assertEqual(Fraction(14), after_launch_build)
        self.assertEqual(Fraction(4), q_total - after_launch_build)

        # Alternative A transition week (+4h training).
        training = Fraction(4)
        transition_build = after_launch_build - training
        self.assertEqual(Fraction(10), transition_build)
        self.assertEqual(Fraction(8), q_total - transition_build)

        # Alternative A qualified later week (R takes 6h run, 2h joint E-R review).
        joint_review = Fraction(2)
        later_build = usable - existing_run - protected - joint_review
        self.assertEqual(Fraction(18), later_build)
        daily_eng = [Fraction(4), Fraction(3), Fraction(3), Fraction(4), Fraction(3)]
        self.assertEqual(q_eng, sum(daily_eng))
        self.assertEqual(q_total, sum(daily_eng) + q_accept)
        self.assertEqual(Fraction(8), new_run + joint_review)  # R total hours

        # Changed acceptance window: O only Friday 12:00-13:00 -> Mon-Thu engineering = 14 < 17.
        mon_to_thu_eng = sum(daily_eng[:4])
        self.assertEqual(Fraction(14), mon_to_thu_eng)
        self.assertEqual(Fraction(3), q_eng - mon_to_thu_eng)

        # Customer cohorts & cash timing (protected 300 excluded).
        available_cash = Fraction(250)
        activation_due = Fraction(600)
        customer_advance = Fraction(500)
        self.assertEqual(Fraction(750), available_cash + customer_advance)
        self.assertEqual(Fraction(150), available_cash + customer_advance - activation_due)
        self.assertEqual(Fraction(-350), available_cash - activation_due)

    def test_om_c04_dora_and_remediation_metrics(self):
        text = _read_corpus('cases/OM.C04-reconciling-flow-and-dora-signals.md')
        self.assertIn('`3/15 = 20%`', text)

        # Parse the 6 shipped PR rows directly from the OM.C04 ledger table.
        row_re = re.compile(
            r'^\|\s*`W\d+\s*/\s*PR\d+`\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*1 day\s*\|\s*`(D\d+)`\s*\(Day (\d+)\)\s*\|$',
            re.MULTILINE,
        )
        rows = row_re.findall(text)
        self.assertEqual(6, len(rows))

        commit_to_merge = [int(cm) for cm, _, _, _, _ in rows]
        merge_to_live = [int(ml) for _, ml, _, _, _ in rows]
        documented_clt = [int(clt) for _, _, clt, _, _ in rows]
        full_clt = [a + b for a, b in zip(commit_to_merge, merge_to_live, strict=True)]
        self.assertEqual(documented_clt, full_clt)

        planned_deploys = sorted({dep for _, _, _, dep, _ in rows})
        active_days = len({day for _, _, _, _, day in rows})
        self.assertEqual(['D1', 'D2', 'D3'], planned_deploys)
        self.assertEqual(3, active_days)
        original, repair = text.split("**Original five-day window", 1)[1].split("**If the two repair deployments", 1)
        self.assertIn(f"`{min(merge_to_live)}` to `{max(merge_to_live)}` minutes", original)
        self.assertIn("recovery time unknown", original)
        self.assertIn("D5", repair)
        self.assertIn("DRR = 2/5", repair)

        window_days = 5
        self.assertIn('five-day, `120`-hour', text)
        self.assertEqual(120, window_days * 24)

        spread = Fraction(max(full_clt), min(full_clt))
        self.assertEqual(Fraction(13, 5), spread)
        self.assertIn(f'`{float(spread):.1f}×`', text)

        p50_cm = _exact_median(commit_to_merge)
        p50_ml = _exact_median(merge_to_live)
        sum_stage_p50 = p50_cm + p50_ml
        true_p50_clt = _exact_median(full_clt)
        self.assertEqual(Fraction(55, 2), p50_cm)
        self.assertEqual(Fraction(115, 2), p50_ml)
        self.assertEqual(Fraction(85), sum_stage_p50)
        self.assertEqual(Fraction(110), true_p50_clt)
        self.assertIn('`P50(First Commit → Merge) = (25 + 30) / 2 = 27.5` minutes', text)
        self.assertIn('`P50(Merge → Live) = (20 + 95) / 2 = 57.5` minutes', text)
        self.assertIn('`27.5 + 57.5 = 85` minutes', text)
        self.assertIn('`(100 + 120) / 2 = 110` minutes', text)

        df_calendar = Fraction(len(planned_deploys), window_days)
        changes_per_day = Fraction(len(rows), window_days)
        df_active_only = Fraction(len(planned_deploys), active_days)
        self.assertEqual(Fraction(3, 5), df_calendar)
        self.assertEqual(Fraction(6, 5), changes_per_day)
        self.assertEqual(Fraction(1), df_active_only)
        self.assertIn(f'`{len(planned_deploys)} / {window_days} = {float(df_calendar):.1f}` deployments/day', text)
        self.assertIn(f'`{float(changes_per_day):.1f}` changes/day', text)

        # Remediation extension: classify D1..D5 from the OM.C04 text and cross-check every reported ratio.
        scanner_limit_kib = Fraction(8)
        d3_payload_kib = Fraction(11)
        d4_payload_kib = Fraction(84, 10)
        self.assertIn('`11 KiB`', text)
        self.assertIn('`8.4 KiB`', text)
        self.assertIn('`8.0 KiB`', text)

        deployments = {
            'D1': {'planned': True, 'failed': False, 'rework': False},
            'D2': {'planned': True, 'failed': False, 'rework': False},
            'D3': {'planned': True, 'failed': d3_payload_kib > scanner_limit_kib, 'rework': False},
            'D4': {'planned': False, 'failed': d4_payload_kib > scanner_limit_kib, 'rework': True},
            'D5': {'planned': False, 'failed': False, 'rework': True},
        }
        total_deploys = len(deployments)
        planned_count = sum(1 for d in deployments.values() if d['planned'])
        failed_count = sum(1 for d in deployments.values() if d['failed'])
        planned_failed_count = sum(1 for d in deployments.values() if d['planned'] and d['failed'])
        rework_count = sum(1 for d in deployments.values() if d['rework'])

        total_df = Fraction(total_deploys, window_days)
        planned_df = Fraction(planned_count, window_days)
        cfr_all_failed = Fraction(failed_count, total_deploys)
        cfr_single_incident = Fraction(planned_failed_count, total_deploys)
        cfr_planned_only = Fraction(planned_failed_count, planned_count)
        drr = Fraction(rework_count, total_deploys)

        self.assertEqual(Fraction(1), total_df)
        self.assertEqual(Fraction(3, 5), planned_df)
        self.assertEqual(Fraction(2, 5), cfr_all_failed)
        self.assertEqual(Fraction(1, 5), cfr_single_incident)
        self.assertEqual(Fraction(1, 3), cfr_planned_only)
        self.assertEqual(Fraction(2, 5), drr)

        self.assertIn(f'`{total_deploys} / {window_days} = {float(total_df):.1f}` total production deployments/day', text)
        self.assertIn(f'`{planned_count} / {window_days} = {float(planned_df):.1f}` planned release deployments/day', text)
        self.assertIn(f'`CFR = {failed_count}/{total_deploys} = {int(cfr_all_failed * 100)}%`', text)
        self.assertIn(f'`{planned_failed_count}/{planned_count}` of planned releases', text)
        self.assertIn(f'`{planned_failed_count}/{total_deploys} = {int(cfr_single_incident * 100)}%`', text)
        self.assertIn(f'`DRR = {rework_count}/{total_deploys} = {int(drr * 100)}%`', text)

        fdrt_minutes = _hm(16, 45) - _hm(16, 0)
        self.assertEqual(45, fdrt_minutes)
        self.assertIn(f'`{fdrt_minutes}` minutes (`16:00 → 16:45 UTC`', text)


class PatternComputationsTests(unittest.TestCase):
    def test_om_p02_finite_population_bounds_and_interval_bounds(self):
        text = _read_corpus('patterns/OM.P04-qualify-the-evidence.md')
        self.assertIn('`20` suspicious items in a `40`-item batch', text)
        self.assertIn('between `4` and `24` (`10%` to `60%`)', text)
        self.assertIn('at least `65%`', text)
        self.assertIn('`15%` threshold', text)

        batch_size = 40
        inspected = 20
        observed_failures = 4
        uninspected = batch_size - inspected

        min_failures = observed_failures
        max_failures = observed_failures + uninspected
        self.assertEqual((4, 24), (min_failures, max_failures))

        min_rate = Fraction(min_failures, batch_size)
        max_rate = Fraction(max_failures, batch_size)
        self.assertEqual(Fraction(1, 10), min_rate)
        self.assertEqual(Fraction(3, 5), max_rate)
        self.assertLess(max_rate, Fraction(65, 100))  # refutes >= 65%
        self.assertTrue(min_rate < Fraction(15, 100) < max_rate)  # leaves 15% open

        # Constructed interval bound: start=2, underway at 6, completed by 9 -> (4, 7].
        lower_strict = Fraction(6 - 2)
        upper_inclusive = Fraction(9 - 2)
        self.assertEqual((Fraction(4), Fraction(7)), (lower_strict, upper_inclusive))
        self.assertLessEqual(upper_inclusive, Fraction(7))
        self.assertTrue(lower_strict < Fraction(5) <= upper_inclusive)

    def test_om_p03_queue_persistence_pipeline_3_5_2_and_shifting_constraints(self):
        text = _read_corpus('patterns/OM.P06-discriminate-the-operating-constraint.md')
        self.assertIn('ending backlog = max(0, starting backlog + arrivals + rework - usable completions)', text)
        self.assertIn('`3`, `5` and `2` hours', text)
        self.assertIn('`2 / 5 / 2`', text)
        self.assertIn('`3 / 4 / 4`', text)
        self.assertIn('`5 × 2 = 10` hours', text)

        def step_backlog(start: int, arrivals: int, rework: int, completions: int) -> int:
            return max(0, start + arrivals + rework - completions)

        # Persistence: starting=12, arrivals=10, rework=0, completions=10 -> stays 12.
        b = 12
        for _ in range(5):
            b = step_backlog(b, arrivals=10, rework=0, completions=10)
            self.assertEqual(12, b)

        # Amplification: rework=2/day -> grows by +2/day.
        b = 12
        history = []
        for _ in range(4):
            b = step_backlog(b, arrivals=10, rework=2, completions=10)
            history.append(b)
        self.assertEqual([14, 16, 18, 20], history)

        # Serial pipeline completion time for k-th item under single-piece flow:
        # C(k) = sum(stages) + (k - 1) * max(stages).
        def finish_time(stages: tuple[int, ...], k: int) -> Fraction:
            return Fraction(sum(stages) + (k - 1) * max(stages))

        base = (3, 5, 2)
        self.assertEqual(Fraction(10), finish_time(base, 1))
        self.assertEqual(Fraction(1, 5), Fraction(1, max(base)))
        self.assertEqual(Fraction(30), finish_time(base, 5))

        # Upstream setup cut: (2, 5, 2) meets 9h first-item deadline, pace unchanged.
        upstream_cut = (2, 5, 2)
        self.assertEqual(Fraction(9), finish_time(upstream_cut, 1))
        self.assertEqual(Fraction(1, 5), Fraction(1, max(upstream_cut)))

        # Cutting four 15-min handoff waits = 1 hour saved on first item.
        handoff_saving = 4 * Fraction(15, 60)
        self.assertEqual(Fraction(1), handoff_saving)
        self.assertEqual(Fraction(9), finish_time(base, 1) - handoff_saving)

        # Reassignment (3, 4, 4): 1st item at 11, 5th item at 27 vs 30.
        rebalanced = (3, 4, 4)
        self.assertEqual(Fraction(11), finish_time(rebalanced, 1))
        self.assertEqual(Fraction(27), finish_time(rebalanced, 5))
        self.assertLess(finish_time(rebalanced, 5), finish_time(base, 5))

        # Shifting / overlapping constraints in a 10h window: A on [0,6), B on [4,10).
        window = Fraction(10)
        share_a = Fraction(6 - 0, window)
        share_b = Fraction(10 - 4, window)
        overlap = Fraction(6 - 4, window)
        self.assertEqual(Fraction(3, 5), share_a)
        self.assertEqual(Fraction(3, 5), share_b)
        self.assertEqual(Fraction(1, 5), overlap)
        self.assertEqual(Fraction(6, 5), share_a + share_b)
        self.assertEqual(Fraction(1), share_a + share_b - overlap)

        # Sufficient bound short path: 5 checks * 2h = 10h vs 8h usable -> 2h deficit.
        self.assertEqual(Fraction(10), Fraction(5) * Fraction(2))
        self.assertEqual(Fraction(2), Fraction(10) - Fraction(8))


class ModelComputationsTests(unittest.TestCase):
    def test_all_thirteen_models_are_present_in_corpus(self):
        model_files = sorted((CORPUS_EN / 'models').glob('OM.M*.md'))
        ids = [p.name.split('-', 1)[0] for p in model_files]
        expected = [f'OM.M{i:02d}' for i in range(1, 14)]
        self.assertEqual(expected, ids)

    def test_om_m02_vut_approximation_and_littles_law(self):
        text = _read_corpus('models/OM.M02-readiness-variability-and-queueing.md')
        self.assertIn('[(cₐ² + cₑ²)/2] × [u/(1 − u)] × tₑ', text)
        self.assertIn('L = λW', text)

        def vut_wait(c_a: Fraction, c_e: Fraction, u: Fraction, t_e: Fraction) -> Fraction:
            return ((c_a * c_a + c_e * c_e) / 2) * (u / (1 - u)) * t_e

        # Exact sanity checks: zero variability -> zero queue wait; higher utilization -> nonlinear growth.
        self.assertEqual(Fraction(0), vut_wait(Fraction(0), Fraction(0), Fraction(4, 5), Fraction(30)))
        w_50 = vut_wait(Fraction(1), Fraction(1), Fraction(1, 2), Fraction(30))
        w_80 = vut_wait(Fraction(1), Fraction(1), Fraction(4, 5), Fraction(30))
        w_90 = vut_wait(Fraction(1), Fraction(1), Fraction(9, 10), Fraction(30))
        self.assertEqual(Fraction(30), w_50)
        self.assertEqual(Fraction(120), w_80)
        self.assertEqual(Fraction(270), w_90)
        self.assertLess(w_50, w_80)
        self.assertLess(w_80, w_90)

        # Little's Law: L = lambda * W.
        lam = Fraction(2, 5)
        w = Fraction(15, 2)
        self.assertEqual(Fraction(3), lam * w)

    def test_om_m03_shared_capacity_future_demand_bound(self):
        text = _read_corpus('models/OM.M03-shared-capacity-active-work-and-waiting.md')
        self.assertIn('`2 + 3 + 2 = 7` Q-hours against six', text)

        usable = Fraction(6)
        ready_review = Fraction(2)
        committed_future = Fraction(3)
        proposed_review = Fraction(2)

        ready_only_remaining = usable - ready_review
        self.assertEqual(Fraction(4), ready_only_remaining)
        total_demand = ready_review + committed_future + proposed_review
        self.assertEqual(Fraction(7), total_demand)
        self.assertEqual(Fraction(1), total_demand - usable)
        # With independent qualified reviewer for the proposed 2h review:
        self.assertLessEqual(ready_review + committed_future, usable)

    def test_om_m04_missing_dependency_invalidates_naive_confidence(self):
        text = _read_corpus('models/OM.M04-missing-scope-and-false-forecast-confidence.md')
        self.assertIn('90% chance', text)
        build_prob = Fraction(9, 10)
        # Missing independent check (probability p_check < 1) strictly lowers joint completion probability.
        p_check = Fraction(1, 2)
        self.assertLess(build_prob * p_check, build_prob)

    def test_om_m06_expedite_displacement_arithmetic(self):
        text = _read_corpus('models/OM.M06-expedites-displacement-and-commitment-churn.md')
        self.assertIn('finish at 13:30 on this plan, 90 minutes beyond its promise', text)

        promise_due = _hm(12, 0)
        next_slot_start = _hm(13, 0)
        duration = 30
        displaced_finish = next_slot_start + duration
        self.assertEqual(_hm(13, 30), displaced_finish)
        self.assertEqual(90, displaced_finish - promise_due)

        # With free reserve position at 11:00, both U and A finish at 11:30 (0 displacement).
        reserve_finish = _hm(11, 0) + duration
        self.assertEqual(_hm(11, 30), reserve_finish)
        self.assertLessEqual(reserve_finish, promise_due)

    def test_om_m08_local_automation_displaced_burden_table(self):
        text = _read_corpus('models/OM.M08-local-automation-and-displaced-burden.md')
        self.assertIn('Drafting took 240 fewer minutes. The other activities took 260 more.', text)
        self.assertIn('recurring work at this volume would be 460 minutes', text)

        estimates = Fraction(20)
        existing = {'draft': Fraction(400), 'check': Fraction(100), 'exceptions': Fraction(20)}
        assisted = {'draft': Fraction(160), 'check': Fraction(280), 'exceptions': Fraction(100)}

        total_existing = sum(existing.values())
        total_assisted = sum(assisted.values())
        self.assertEqual(Fraction(520), total_existing)
        self.assertEqual(Fraction(540), total_assisted)
        self.assertEqual(Fraction(26), total_existing / estimates)
        self.assertEqual(Fraction(27), total_assisted / estimates)

        draft_delta = assisted['draft'] - existing['draft']
        other_delta = (assisted['check'] - existing['check']) + (assisted['exceptions'] - existing['exceptions'])
        self.assertEqual(Fraction(-240), draft_delta)
        self.assertEqual(Fraction(260), other_delta)
        self.assertEqual(Fraction(20), draft_delta + other_delta)

        # Excluding 80 minutes of one-time setup:
        recurring_assisted = total_assisted - Fraction(80)
        self.assertEqual(Fraction(460), recurring_assisted)
        self.assertEqual(Fraction(23), recurring_assisted / estimates)

    def test_om_m12_tampering_doubles_variance_under_additive_model(self):
        text = _read_corpus('models/OM.M12-tampering-amplifies-process-variation.md')
        self.assertIn('x[t+1] = x[t] − (y[t] − μ)', text)
        self.assertIn('variance `2σ²`', text)

        # Verify exact discrete distribution over i.i.d. eps in {-a, +a} (zero mean, var = a^2).
        a = Fraction(3, 2)
        sigma_sq = a * a
        support = (-a, a)

        # Baseline (x[t] = 0): error = eps[t], E[error^2] = sigma^2.
        var_baseline = sum(e * e for e in support) / len(support)
        self.assertEqual(sigma_sq, var_baseline)

        # Tampering rule: x[t+1] = x[t] - (y[t] - mu) = -eps[t], so next error = eps[t+1] - eps[t].
        # Verify step-by-step substitution from arbitrary x[0] = 0:
        mu = Fraction(10)
        x = Fraction(0)
        eps_seq = [a, -a, a, a, -a]
        for prev_e, next_e in zip(eps_seq, eps_seq[1:], strict=False):
            y = mu + x + prev_e
            x = x - (y - mu)
            self.assertEqual(-prev_e, x)
            self.assertEqual(next_e - prev_e, (mu + x + next_e) - mu)

        # Joint distribution over independent (eps_t, eps_{t+1}):
        pairs = [(e1, e2) for e1 in support for e2 in support]
        var_tampered = sum((e2 - e1) * (e2 - e1) for e1, e2 in pairs) / len(pairs)
        self.assertEqual(2 * sigma_sq, var_tampered)


class ManufacturingProfileComputationsTests(unittest.TestCase):
    def test_om_g10_depot_delivery_schedule_and_margins(self):
        text = _read_corpus('overview/manufacturing-operations.md')
        self.assertIn('The latest start for the second run is **14:50**', text)
        self.assertIn('misses dispatch by seven minutes', text)
        self.assertIn('packing finishes at 15:30 and only five minutes remain', text)

        chamber_run = 36
        pack_per_unit = 3
        dispatch_cutoff = _hm(15, 35)
        departure = _hm(15, 40)
        transit = 15
        receiving = 10

        self.assertEqual(_hm(16, 5), departure + transit + receiving)

        # Batch 1 (6 units) and Batch 2 (3 units).
        run1_start = _hm(13, 45)
        run1_end = run1_start + chamber_run
        pack1_end = run1_end + 6 * pack_per_unit
        self.assertEqual(_hm(14, 21), run1_end)
        self.assertEqual(_hm(14, 39), pack1_end)

        run2_start = _hm(14, 38)
        run2_end = run2_start + chamber_run
        pack2_end = run2_end + 3 * pack_per_unit
        self.assertEqual(_hm(15, 14), run2_end)
        self.assertEqual(_hm(15, 23), pack2_end)
        self.assertEqual(12, dispatch_cutoff - pack2_end)

        # Latest start for second run.
        latest_run2_start = dispatch_cutoff - 3 * pack_per_unit - chamber_run
        self.assertEqual(_hm(14, 50), latest_run2_start)

        # Operator unavailable until 14:57 -> finishes 15:42 (7 min late).
        delayed_op_finish = _hm(14, 57) + chamber_run + 3 * pack_per_unit
        self.assertEqual(_hm(15, 42), delayed_op_finish)
        self.assertEqual(7, delayed_op_finish - dispatch_cutoff)

        # Second run starts 7 min late (14:45) -> finishes 15:30 (5 min margin).
        late_7_finish = (run2_start + 7) + chamber_run + 3 * pack_per_unit
        self.assertEqual(_hm(15, 30), late_7_finish)
        self.assertEqual(5, dispatch_cutoff - late_7_finish)

    def test_om_g10_clutch_lot_matching_kit_count(self):
        text = _read_corpus('overview/manufacturing-operations.md')
        self.assertIn('Dividing the twelve free discs by three suggests four clutches', text)
        self.assertIn('The lot rule permits only three sets from A and none from B', text)

        discs_per_clutch = 3
        free_heat_a = 13 - 3
        free_heat_b = 2
        self.assertEqual(12, free_heat_a + free_heat_b)
        self.assertEqual(4, (free_heat_a + free_heat_b) // discs_per_clutch)
        lot_constrained = (free_heat_a // discs_per_clutch) + (free_heat_b // discs_per_clutch)
        self.assertEqual(3, lot_constrained)

    def test_om_g10_test_bench_rework_load(self):
        text = _read_corpus('overview/manufacturing-operations.md')
        self.assertIn('testing needs 672 bench minutes', text)
        self.assertIn('80 × 7 ÷ (1 − 0.20) = 700 minutes', text)

        fresh = Fraction(80)
        minutes_per_visit = Fraction(7)
        one_repeat = Fraction(16)
        self.assertEqual(Fraction(672), (fresh + one_repeat) * minutes_per_visit)

        p_reject = Fraction(1, 5)
        expected_geometric = fresh * minutes_per_visit / (1 - p_reject)
        self.assertEqual(Fraction(700), expected_geometric)

    def test_om_g10_coating_line_batching_transfer_and_eoq_epq(self):
        text = _read_corpus('overview/manufacturing-operations.md')
        self.assertIn('240 + 216 = 456', text)
        self.assertIn('240 + 72 = 312', text)
        self.assertIn('240 + 36 = 276', text)
        self.assertIn('33 minutes from the start of setup', text)
        self.assertIn('Waiting for the whole 48 takes 138 minutes', text)

        total_pieces = 48 + 48
        coat_min = Fraction(5, 2)
        setup_min = Fraction(18)
        usable_min = Fraction(312)
        process_total = total_pieces * coat_min
        self.assertEqual(Fraction(240), process_total)

        cases = [
            (8, 12, Fraction(216), Fraction(456)),
            (24, 4, Fraction(72), Fraction(312)),
            (48, 2, Fraction(36), Fraction(276)),
        ]
        for pieces_per_run, expected_runs, expected_setup, expected_total in cases:
            runs = total_pieces // pieces_per_run
            setup_total = runs * setup_min
            total = process_total + setup_total
            self.assertEqual(expected_runs, runs)
            self.assertEqual(expected_setup, setup_total)
            self.assertEqual(expected_total, total)

        self.assertGreater(Fraction(456), usable_min)
        self.assertEqual(Fraction(0), usable_min - Fraction(312))
        self.assertEqual(Fraction(36), usable_min - Fraction(276))

        # Transfer batch of 6 vs full batch of 48.
        self.assertEqual(Fraction(33), setup_min + 6 * coat_min)
        self.assertEqual(Fraction(138), setup_min + 48 * coat_min)

        # EOQ and EPQ formula consistency on exact rational squares:
        # D = 1000, S = 50, H = 4 -> Q_EOQ = sqrt(2*1000*50/4) = sqrt(25000) ... use exact square:
        # D = 800, S = 25, H = 4 -> 2*D*S/H = 10000 -> Q_EOQ = 100.
        d_annual, s_order, h_hold = Fraction(800), Fraction(25), Fraction(4)
        q_eoq_sq = 2 * d_annual * s_order / h_hold
        self.assertEqual(Fraction(10000), q_eoq_sq)
        self.assertEqual(100, math.isqrt(int(q_eoq_sq)))

        # EPQ with d/p = 3/4 -> (1 - d/p) = 1/4 -> Q_EPQ = Q_EOQ / sqrt(1/4) = 200.
        d_rate, p_rate = Fraction(3), Fraction(4)
        q_epq_sq = 2 * d_annual * s_order / (h_hold * (1 - d_rate / p_rate))
        self.assertEqual(Fraction(40000), q_epq_sq)
        self.assertEqual(200, math.isqrt(int(q_epq_sq)))

    def test_om_g10_service_review_cohort_vs_completed_only(self):
        text = _read_corpus('overview/manufacturing-operations.md')
        self.assertIn('service against the original terms is 14/18, or 77.8%', text)
        self.assertIn('Reporting 14/16 from completed deliveries would hide both open failures', text)

        due = 18
        on_time = 14
        late = 2
        overdue = 2
        self.assertEqual(due, on_time + late + overdue)

        true_service = Fraction(on_time, due)
        completed_only = Fraction(on_time, on_time + late)
        self.assertEqual(Fraction(7, 9), true_service)
        self.assertAlmostEqual(77.8, float(true_service * 100), places=1)
        self.assertEqual(Fraction(7, 8), completed_only)
        self.assertGreater(completed_only, true_service)


if __name__ == '__main__':
    unittest.main()
