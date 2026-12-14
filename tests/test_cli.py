"""Offline checks after running skills/city-arc-film/scripts/setup.py."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / 'skills' / 'city-arc-film'
CLI = SKILL / 'scripts' / 'arc.py'
EXAMPLE = REPO / 'examples' / 'huludao'
MUSIC = SKILL / 'assets' / 'huludao-20s.wav'


def run(*args, ok=True):
    result = subprocess.run([sys.executable, str(CLI), *map(str, args)], capture_output=True)
    msg = (result.stdout + result.stderr).decode('utf-8', 'replace')
    if (result.returncode == 0) != ok:
        raise AssertionError(msg)
    return msg


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


class Workflow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='同弧 film ')
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.plan = self.work / 'film.json'

    def test_example(self):
        self.assertIn('Ready', run('doctor'))
        self.assertIn('600', run('check', EXAMPLE/'film.json'))
        with wave.open(str(MUSIC), 'rb') as wav:
            self.assertEqual(wav.getnframes(), 20 * wav.getframerate())
        run('new', self.plan)
        data = read(self.plan)
        self.assertEqual((self.work/data['audio']).read_bytes(), MUSIC.read_bytes())
        self.assertEqual([s['frames'] for s in data['shots']],
                         [s['frames'] for s in read(EXAMPLE/'film.json')['shots']])
        run('new', self.plan, ok=False)
        run('check', self.plan, ok=False)
        run('new', self.work/'long.json', '--seconds', 21, ok=False)

    def test_custom_music(self):
        digest = hashlib.sha256(MUSIC.read_bytes()).digest()
        run('new', self.plan, '--silent')
        self.assertFalse(read(self.plan)['audio'])
        custom = self.work/'retimed.json'
        run('retime', self.plan, '--audio', MUSIC, '--out', custom)
        data = read(custom)
        self.assertTrue((self.work/data['audio']).is_file())
        self.assertEqual(sum(s['frames'] for s in data['shots']), 600)
        self.assertEqual(hashlib.sha256(MUSIC.read_bytes()).digest(), digest)
        self.assertFalse(read(self.plan)['audio'])
        run('retime', custom, '--default-bgm', '--out', self.work/'back.json')
        self.assertEqual(read(self.work/'back.json')['audio'], MUSIC.name)

    def test_review_and_export(self):
        data = read(EXAMPLE/'film.json')
        data['shots'] = data['shots'][:1] + data['shots'][-1:]
        (self.work/'images').mkdir()
        for s in data['shots']:
            s['frames'] = 15
            shutil.copyfile(EXAMPLE/s['image'], self.work/s['image'])
        self.plan.write_text(json.dumps(data), encoding='utf-8')
        run('review', self.plan, '--out', self.work/'review')
        html = (self.work/'review'/'审图.html').read_text(encoding='utf-8')
        self.assertIn('塔山', html)
        self.assertNotIn('__PICTURES__', html)
        out = self.work/'export'
        run('render', self.plan, '--engine', 'portable', '--out', out, '--clean')
        for name in ['正片.mp4', '无字版.mp4', '带字总览.jpg']:
            self.assertGreater((out/name).stat().st_size, 3000)
        self.assertIn('00:00:01,000', (out/'双语字幕.srt').read_text(encoding='utf-8-sig'))
        run('render', self.plan, '--out', out, ok=False)
        data['shots'][0]['image'] = '../outside.jpg'
        self.plan.write_text(json.dumps(data), encoding='utf-8')
        run('check', self.plan, ok=False)


if __name__ == '__main__':
    unittest.main()
