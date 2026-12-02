#!/usr/bin/env python3
"""Read AOM through a fresh Codex app-server, without a model turn or saved chat."""
import argparse
from contextlib import suppress
import hashlib
import json
from pathlib import Path
import signal
import subprocess
import time


class Client:
    def __init__(self, process):
        self.process, self.sequence = process, 0

    def send(self, value):
        self.process.stdin.write(json.dumps({'jsonrpc': '2.0', **value}) + '\n')
        self.process.stdin.flush()

    def call(self, method, params):
        self.sequence += 1
        self.send({'id': self.sequence, 'method': method, 'params': params})
        for line in self.process.stdout:
            value = json.loads(line)
            if 'id' in value and 'method' in value:
                raise ValueError('Unexpected client interaction requested.')
            if value.get('id') == self.sequence:
                if 'error' in value:
                    raise ValueError('Codex app-server rejected ' + method)
                return value['result']
        raise ValueError('Codex app-server stopped before its response.')


def check(client, server, expected):
    client.call('initialize', {'clientInfo': {'name': 'aom-connection-check', 'version': '1'},
                               'capabilities': {'experimentalApi': True}})
    client.send({'method': 'initialized'})
    thread = client.call('thread/start', {'ephemeral': True, 'cwd': str(Path.cwd())})['thread']
    if thread.get('ephemeral') is not True:
        raise ValueError('A transient check context was not confirmed.')
    catalog = client.call('mcpServerStatus/list', {'threadId': thread['id'], 'serverName': server,
                                                  'detail': 'toolsAndAuthOnly'})
    entries = [e for e in catalog['data'] if e['name'] == server]
    required = {'get_corpus_status', 'search', 'read_section'}
    if (len(entries) != 1 or catalog.get('nextCursor') or entries[0].get('toolsError') or
            not required <= set(entries[0]['tools'])):
        raise ValueError('AOM catalog is unavailable or incomplete.')

    def call(name, arguments):
        value = client.call('mcpServer/tool/call', {'threadId': thread['id'], 'server': server,
                                                  'tool': name, 'arguments': arguments})
        body = value.get('structuredContent')
        if body is None:
            for item in value.get('content', []):
                if item.get('type') == 'text':
                    try:
                        candidate = json.loads(item['text'])
                    except ValueError:
                        continue
                    if isinstance(candidate, dict) and candidate.get('tool') == name:
                        body = candidate
                        break
        if value.get('isError') or not body or body.get('status') != 'ok' or body.get('tool') != name:
            raise ValueError('AOM returned an unsuccessful ' + name)
        return body

    status = call('get_corpus_status', {})
    snapshot = status['snapshot']
    if expected and snapshot != expected:
        raise ValueError('Connected AOM edition differs from the requested edition.')
    search = call('search', {'query': 'Using AI Operations Manager', 'limit': 1,
                            'expected_snapshot': snapshot})
    if search['snapshot'] != snapshot or search['data']['results'][0]['id'] != 'OM.G05':
        raise ValueError('Guide search did not return the expected edition and unit.')
    guide = call('read_section', {'publication': 'AOM.Library', 'section': 'OM.G05',
                                  'expected_snapshot': snapshot})
    data = guide['data']
    digest = hashlib.sha256(data['text'].encode()).hexdigest()
    if (guide['snapshot'] != snapshot or data['id'] != 'OM.G05' or data['complete'] is not True
            or data['offset'] != 0 or data['next_offset'] is not None or
            data['total_characters'] != len(data['text']) or data['content_sha256'] != digest):
        raise ValueError('Full guide reading failed its identity or completeness check.')
    return {'result': 'pass', 'server': server, 'tools': len(entries[0]['tools']),
            'snapshot': snapshot, 'server_version': status['data']['server_version'],
            'guide_sha256': digest, 'guide_characters': len(data['text']), 'model_turns': 0}


def timeout(_signum, _frame):
    raise TimeoutError('Codex connection check exceeded 60 seconds.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--server', default='ai-operations-manager')
    parser.add_argument('--expected-snapshot')
    parser.add_argument('--enable-disabled', action='store_true',
                        help='Enable only this server for this test process; do not rewrite config.')
    args = parser.parse_args()
    if not args.server.replace('-', '').replace('_', '').isalnum():
        parser.error('Use a simple configured server name.')
    command = ['codex', 'app-server', '--stdio']
    if args.enable_disabled:
        command += ['-c', f'mcp_servers.{args.server}.enabled=true']
    signal.signal(signal.SIGALRM, timeout)
    began = time.monotonic()
    with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, text=True, start_new_session=True) as process:
        try:
            signal.alarm(60)
            result = check(Client(process), args.server, args.expected_snapshot)
        finally:
            signal.alarm(0)
            with suppress(BrokenPipeError):
                process.stdin.close()
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                with suppress(ProcessLookupError):
                    import os
                    os.killpg(process.pid, signal.SIGTERM)
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    with suppress(ProcessLookupError):
                        os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
    result['elapsed_seconds'] = round(time.monotonic() - began, 3)
    result['codex_version'] = subprocess.check_output(['codex', '--version'], text=True).strip()
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
