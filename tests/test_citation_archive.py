"""Exercise the release gate using a disposable Git history of public sources."""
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
                source = next(iter(registry['sources'].values()))
                source['sha256'] = '0' * 64
                with self.assertRaisesRegex(ValueError, 'differs from its pinned sources'):
                    citations.verify(registry)
