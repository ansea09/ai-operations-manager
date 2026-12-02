"""Exercise the release gate using a disposable Git history of public sources."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts import citation_archive as citations


@unittest.skipUnless(shutil.which('git'), 'Citation authoring requires Git.')
class CitationReleaseTests(unittest.TestCase):
    def test_rollover_requires_a_verified_predecessor_and_preserves_published_receipts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in citations.SOURCE_PATHS:
                target = root / name
                source = citations.ROOT / name
                if source.is_dir():
                    shutil.copytree(source, target)
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source, target)

            def git(*arguments):
                return subprocess.check_output(['git', '-C', str(root), '-c', 'user.name=Test',
                                                '-c', 'user.email=test@example.invalid',
                                                '-c', 'commit.gpgsign=false', *arguments], text=True).strip()

            git('init', '-q')
            git('add', '.')
            git('commit', '-qm', 'First edition')
            commit = git('rev-parse', 'HEAD')
            archive = root / 'selections/citation-archive.json'
            with patch.object(citations, 'ROOT', root), patch.object(citations, 'ARCHIVE', archive):
                previous, _, _ = citations.source_receipt(commit)
                selection = root / citations.SELECTION
                changed = json.loads(selection.read_bytes())
                changed['source_revisions'][0]['revision'] += '-next'
                selection.write_text(json.dumps(changed))
                with self.assertRaisesRegex(ValueError, 'Record predecessor'):
                    citations.verify(citations.empty_registry(), previous=commit)
                with self.assertRaisesRegex(ValueError, 'identifies'):
                    citations.run([('0' * 64, commit)], previous=commit)
                self.assertFalse(archive.exists())
                citations.run([(previous, commit)], previous=commit)
                registry = citations.run(None, previous=commit)
                self.assertEqual(commit, registry['editions'][previous]['commit'])
                git('add', '.')
                git('commit', '-qm', 'Next edition')
                new_base = git('rev-parse', 'HEAD')
                with self.assertRaisesRegex(ValueError, 'Preserve the existing source receipt'):
                    citations.verify(citations.empty_registry(), previous=new_base)
                removed_unit = changed['units'][0]
                removed_id = removed_unit['metadata']['id']
                removed_key = registry['editions'][previous]['units'][removed_id]
                digests = root / 'withdrawn.json'
                digests.write_text(json.dumps([removed_unit['expected_body_sha256']]))
                with patch.object(citations, 'WITHDRAWN_SOURCES', digests):
                    with self.assertRaisesRegex(ValueError, 'current edition includes a withdrawn source'):
                        citations.verify(registry)
                    body = root / removed_unit['path']
                    revised = body.read_bytes() + b'\nUpdated source.\n'
                    body.write_bytes(revised)
                    removed_unit['expected_body_sha256'] = hashlib.sha256(revised).hexdigest()
                    selection.write_text(json.dumps(changed))
                    with self.assertRaisesRegex(ValueError, 'differs from its pinned sources'):
                        citations.verify(registry)
                    current_base, _, _ = citations.source_receipt(new_base)
                    filtered = citations.run([(previous, commit), (current_base, new_base)], previous=new_base)
                    self.assertNotIn(removed_key, filtered['sources'])
                    for receipt in filtered['editions'].values():
                        self.assertNotIn(removed_id, receipt['units'])
                        self.assertIn(changed['units'][1]['metadata']['id'], receipt['units'])
                    self.assertEqual(filtered, citations.run(None, previous=new_base))
                source = next(iter(registry['sources'].values()))
                source['sha256'] = '0' * 64
                with self.assertRaisesRegex(ValueError, 'differs from its pinned sources'):
                    citations.verify(registry)
