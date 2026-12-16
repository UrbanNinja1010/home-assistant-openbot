import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import release


class UpdateTests(unittest.TestCase):
    def test_stage(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = Path(tmp) / 'openbot'
            shutil.copytree('openbot', app)
            old, _ = release.current(app)
            version = f"{release.validate(old)[0] + 1}.0.0"
            release.stage(version, app)
            self.assertEqual(release.current(app), (version, '1'))
            self.assertIn(f'openbot:{version}\n', (app / 'Dockerfile').read_text())
            self.assertIn(f'/v{version}/docker/', (app / 'Dockerfile').read_text())
            self.assertTrue((app / 'CHANGELOG.md').read_text().startswith(f'## {version}-1\n'))
            for v in (old, version, 'latest', '1.2.3-beta', '01.2.3', '2.0.0\ncmd'):
                with self.assertRaises(ValueError):
                    release.stage(v, app)

    def test_plan(self):
        old, _ = release.current()
        release.plan('v' + old)
        with self.assertRaises(ValueError):
            release.plan(old)
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, GITHUB_OUTPUT=tmp + '/out'):
            with patch.object(release, 'review', return_value=['LICENSE']):
                with self.assertRaises(SystemExit):
                    release.plan('v999.0.0')
            with patch.object(release, 'review', return_value=[]):
                release.plan('v999.0.0')
            self.assertIn('version=999.0.0', Path(tmp + '/out').read_text())

    def test_review(self):
        for path in release.REVIEW:
            self.assertEqual(release.review('1.0.0', '1.0.1',
                             lambda tag, p: tag if p == path else 'same'), [path])


if __name__ == '__main__':
    unittest.main()
