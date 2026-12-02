import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('compare_probe_paths',
    Path(__file__).resolve().parents[1] / 'scripts/compare_probe_paths.py')
compare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compare)
URL = 'https://example.test/mcp'


class PathComparisonTests(unittest.TestCase):
    def run_data(self, state='healthy', end='2026-12-02T10:00:00+00:00'):
        return {'metadata': {'probe_sha256': 'a' * 64, 'mode': 'diagnostic',
                            'timeout': 7, 'connect_timeout': 7, 'sample_timeout': 30, 'retry_delay': 1},
                'endpoints': {URL: {'start_utc': end.replace('10:00:00', '09:59:00'),
                                   'end_utc': end, 'path_state': state}}}

    def test_independent_success_does_not_erase_client_failure_or_name_a_cause(self):
        result = compare.compare(self.run_data('unavailable'), self.run_data())['observations'][0]
        self.assertEqual('unavailable', result['client_path']['path_state'])
        self.assertEqual('client_path_degraded_service_responded_independently', result['interpretation'])
        self.assertEqual('not_established', result['causal_attribution'])

    def test_nonoverlapping_windows_are_not_called_a_simultaneous_control(self):
        result = compare.compare(self.run_data(), self.run_data(end='2026-12-03T10:00:00+00:00'))
        self.assertEqual('not_concurrent', result['observations'][0]['interpretation'])

    def test_different_protocols_and_missing_endpoints_remain_visible(self):
        independent = self.run_data()
        independent['metadata']['mode'] = 'operational'
        independent['endpoints'] = {}
        result = compare.compare(self.run_data(), independent)
        self.assertFalse(result['measurement_protocol_match'])
        self.assertEqual('missing_observation', result['observations'][0]['interpretation'])

    def test_partial_or_inconsistent_logs_are_rejected(self):
        rows = [dict(self.run_data()['metadata'], operation='run_metadata', observation_point='client'),
            {'operation': 'sample_summary', 'endpoint': URL, 'observation_point': 'client',
             'sample': 1, 'outcome': 'ok', 'first_attempt_ok': False, 'recovered_after_retry': True},
            {'operation': 'endpoint_summary', 'endpoint': URL, 'observation_point': 'client',
             'samples': 1, 'final_successes': 1, 'first_attempt_successes': 0,
             'recovered_after_retry': 1, 'failed_samples': 0,
             'time_utc': '2026-12-02T10:00:00+00:00', 'elapsed_ms': 3000}]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'probe.jsonl'
            def save(items):
                path.write_text(''.join(json.dumps(row) + '\n' for row in items))
            save(rows)
            self.assertEqual('degraded', compare.load_run(path, 'client')['endpoints'][URL]['path_state'])
            save(rows[:-1])
            with self.assertRaises(ValueError):
                compare.load_run(path, 'client')
            missing = copy.deepcopy(rows)
            del missing[0]['probe_sha256']
            save(missing)
            with self.assertRaises(ValueError):
                compare.load_run(path, 'client')
            invalid = copy.deepcopy(rows)
            invalid[1]['first_attempt_ok'] = True
            save(invalid)
            with self.assertRaises(ValueError):
                compare.load_run(path, 'client')
            broken = copy.deepcopy(rows)
            broken[-1]['samples'] = 2
            save(broken)
            with self.assertRaises(ValueError):
                compare.load_run(path, 'client')


if __name__ == '__main__':
    unittest.main()
