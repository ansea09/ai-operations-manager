#!/usr/bin/env python3
"""Compare completed client and independent MCP observations without assigning a cause."""
import argparse
from datetime import datetime, timedelta
import json
from pathlib import Path
import re


def load_run(path, point):
    if path.stat().st_size > 100 * 1024 * 1024:
        raise ValueError('Probe log exceeds 100 MiB.')
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    metadata = [r for r in rows if r.get('operation') == 'run_metadata']
    if len(metadata) != 1 or metadata[0].get('observation_point') != point:
        raise ValueError('Expected one run explicitly labelled ' + point)
    required = {'probe_sha256', 'mode', 'timeout', 'connect_timeout', 'sample_timeout', 'retry_delay'}
    if (not required <= metadata[0].keys() or
            re.fullmatch(r'[a-f0-9]{64}', metadata[0].get('probe_sha256', '')) is None):
        raise ValueError('Missing measurement protocol identity or limits.')
    result = {}
    endpoints = {r['endpoint'] for r in rows if 'endpoint' in r}
    if not endpoints:
        raise ValueError('No endpoint observations.')
    for endpoint in endpoints:
        subset = [r for r in rows if r.get('endpoint') == endpoint]
        samples = [r for r in subset if r.get('operation') == 'sample_summary']
        summaries = [r for r in subset if r.get('operation') == 'endpoint_summary']
        if (len(summaries) != 1 or not samples or
                len({r['sample'] for r in samples}) != len(samples) or
                any(r.get('observation_point') != point for r in subset)):
            raise ValueError('Incomplete or duplicate endpoint observations.')
        summary = summaries[0]
        if any(r.get('outcome') not in ('ok', 'failed') or
               type(r.get('first_attempt_ok')) is not bool or
               type(r.get('recovered_after_retry')) is not bool or
               (r['first_attempt_ok'] and (r['outcome'] != 'ok' or r['recovered_after_retry'])) or
               (r['recovered_after_retry'] and r['outcome'] != 'ok') for r in samples):
            raise ValueError('Inconsistent sample outcomes.')
        successes = sum(r['outcome'] == 'ok' for r in samples)
        first = sum(r['first_attempt_ok'] is True for r in samples)
        recovered = sum(r['recovered_after_retry'] is True for r in samples)
        expected = {'samples': len(samples), 'final_successes': successes,
                    'first_attempt_successes': first, 'recovered_after_retry': recovered,
                    'failed_samples': len(samples) - successes}
        if any(summary.get(k) != v for k, v in expected.items()):
            raise ValueError('Endpoint totals do not match its samples.')
        finish = datetime.fromisoformat(summary['time_utc'])
        if finish.tzinfo is None or summary['elapsed_ms'] < 0:
            raise ValueError('Invalid observation window.')
        start = finish - timedelta(milliseconds=summary['elapsed_ms'])
        result[endpoint] = {**expected, 'start_utc': start.isoformat(), 'end_utc': finish.isoformat(),
            'path_state': 'healthy' if first == len(samples) else 'degraded' if successes else 'unavailable'}
    return {'metadata': metadata[0], 'endpoints': result}


def compare(client, independent):
    result = []
    for endpoint in sorted(client['endpoints'].keys() | independent['endpoints'].keys()):
        c, i = client['endpoints'].get(endpoint), independent['endpoints'].get(endpoint)
        overlap = None
        if c and i:
            start = max(datetime.fromisoformat(c['start_utc']), datetime.fromisoformat(i['start_utc']))
            end = min(datetime.fromisoformat(c['end_utc']), datetime.fromisoformat(i['end_utc']))
            overlap = max(0, (end - start).total_seconds())
        if not c or not i:
            interpretation = 'missing_observation'
        elif not overlap:
            interpretation = 'not_concurrent'
        elif c['path_state'] == i['path_state'] == 'healthy':
            interpretation = 'no_failure_observed_on_either_path'
        elif i['path_state'] == 'healthy':
            interpretation = 'client_path_degraded_service_responded_independently'
        elif c['path_state'] == 'healthy':
            interpretation = 'independent_path_degraded_service_responded_to_client'
        else:
            interpretation = 'both_paths_affected_cause_undetermined'
        result.append({'endpoint': endpoint, 'client_path': c, 'independent_path': i,
                       'window_overlap_seconds': overlap, 'interpretation': interpretation,
                       'causal_attribution': 'not_established'})
    same = all(client['metadata'].get(k) == independent['metadata'].get(k) for k in
               ('probe_sha256', 'mode', 'timeout', 'connect_timeout', 'sample_timeout', 'retry_delay'))
    return {'measurement_protocol_match': same, 'observations': result,
            'scope': 'Sampled windows only; independent success does not establish client usability. '
                     'Window overlap is not one-to-one pairing of requests.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client', type=Path, required=True)
    parser.add_argument('--independent', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(compare(load_run(args.client, 'client'),
                             load_run(args.independent, 'independent')), indent=2))


if __name__ == '__main__':
    main()
