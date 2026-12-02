"""Exercise release failures and the relocatable archive without installing it."""
import hashlib
import importlib.util
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
loader = importlib.util.spec_from_file_location('release', ROOT / 'scripts/release.py')
release = importlib.util.module_from_spec(loader)
loader.loader.exec_module(release)


class Release(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / 'source'
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns('.git', '__pycache__', 'node_modules', 'dist', '.cache'))
        release.ROOT = self.root
        release.PLUGIN = self.root / 'plugins/toonkit'

    def tearDown(self):
        release.ROOT = ROOT
        release.PLUGIN = ROOT / 'plugins/toonkit'
        self.temp.cleanup()

    def test_both_versions_and_tag_must_agree(self):
        version = release.check()['version']
        release.check('v' + version)
        with self.assertRaisesRegex(ValueError, 'Tag'):
            release.check('v999.0.0')
        file = release.PLUGIN / '.claude-plugin/plugin.json'
        data = json.loads(file.read_text()); data['version'] = '999.0.0'
        file.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, 'versions differ'):
            release.check()

    def test_catalog_cannot_point_to_another_plugin(self):
        file = self.root / '.claude-plugin/marketplace.json'
        data = json.loads(file.read_text()); data['plugins'][0]['source'] = '../outside'
        file.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, 'shared plugin'):
            release.check()

    def test_invalid_versions_and_cachebusters_fail(self):
        for version in ['01.2.3', '0.2.0-01', '0.2.0-a..b', '0.2.0+codex.local']:
            file = release.PLUGIN / '.codex-plugin/plugin.json'
            data = json.loads(file.read_text()); data['version'] = version
            file.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, 'SemVer'):
                release.check()

    def test_missing_referenced_document_fails(self):
        (release.PLUGIN / 'skills/toonkit-project-manager/references/ai-production.md').unlink()
        with self.assertRaisesRegex(ValueError, 'Broken document link'):
            release.check()

    def test_private_environment_data_is_rejected(self):
        file = release.PLUGIN / 'skills/previz/private.md'
        file.write_text('/' + 'Users' + '/example/previous-scene.json')
        with self.assertRaisesRegex(ValueError, 'Local environment'):
            release.check()

    def test_runtime_cannot_embed_tests_or_external_symlinks(self):
        folder = release.PLUGIN / 'validation'; folder.mkdir()
        (folder / 'test.py').write_text('pass\n')
        with self.assertRaisesRegex(ValueError, 'Unexpected plugin content'):
            release.check()
        shutil.rmtree(folder)
        (release.PLUGIN / 'skills/previz/external.md').symlink_to(self.root / 'LICENSE')
        with self.assertRaisesRegex(ValueError, 'symlinks'):
            release.check()

    def test_archive_is_reproducible_hashed_and_relocatable(self):
        # Use this isolated copy's own builder so source scanning sees the same root.
        def build(out):
            proc = subprocess.run([sys.executable, '-B', str(self.root / 'scripts/release.py'),
                                   'build', '--out', str(out)], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            return json.loads(proc.stdout)
        a = build(Path(self.temp.name) / 'a'); b = build(Path(self.temp.name) / 'b')
        self.assertEqual(a['sha256'], b['sha256'])
        evidence = self.root / 'validation/evidence'; evidence.mkdir()
        (evidence / 'customer-run.json').write_text('{"private":true}')
        c = build(Path(self.temp.name) / 'c')
        self.assertEqual(a['sha256'], c['sha256'])
        dest = Path(self.temp.name) / 'extracted marketplace'
        with zipfile.ZipFile(a['archive']) as z:
            manifest = json.loads(z.read('RELEASE-MANIFEST.json'))
            self.assertEqual(set(z.namelist()), set(manifest['files']) | {'RELEASE-MANIFEST.json'})
            for name, digest in manifest['files'].items():
                self.assertFalse(name.startswith('/') or '..' in Path(name).parts)
                self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(), digest)
            self.assertFalse(any('/evidence/' in n or '__pycache__' in n or '/node_modules/' in n for n in z.namelist()))
            z.extractall(dest)
        self.assertTrue((dest / 'plugins/toonkit/skills/previz/SKILL.md').is_file())
        proc = subprocess.run([sys.executable, '-B', str(dest / 'scripts/release.py'), 'check'],
                              cwd=self.temp.name, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)


class OpenAISubmission(unittest.TestCase):
    """The submission ZIP keeps the approved 0.3.0 listing format; only version and skills change."""
    APP = 'app-6aba1cb656b08191adb24595a546539a'
    LOGO_SHA256 = '55eea5bb7753bc474a6d505f8c5e56b7077647c3002d741e1b6c0af386334ec1'

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / 'source'
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns('.git', '__pycache__', 'node_modules', 'dist', '.cache'))

    def tearDown(self):
        self.temp.cleanup()

    def build(self, out, ok=True):
        proc = subprocess.run([sys.executable, '-B', str(self.root / 'scripts/release.py'), 'build',
                               '--target', 'openai', '--out', str(out)], capture_output=True, text=True)
        self.assertEqual(proc.returncode == 0, ok, proc.stderr)
        return json.loads(proc.stdout) if ok else proc.stderr

    def test_plugin_root_zip_matches_the_approved_listing(self):
        a = self.build(Path(self.temp.name) / 'a')
        b = self.build(Path(self.temp.name) / 'b')
        self.assertEqual(a['sha256'], b['sha256'])
        self.assertTrue(a['archive'].endswith('-openai.zip'))
        codex = json.loads((self.root / 'plugins/toonkit/.codex-plugin/plugin.json').read_text())
        skills = sorted(str(p.relative_to(self.root / 'plugins/toonkit')) for p in
                        (self.root / 'plugins/toonkit/skills').rglob('*') if p.is_file())
        with zipfile.ZipFile(a['archive']) as z:
            self.assertEqual(z.namelist(), sorted(['.codex-plugin/plugin.json', '.mcp.json', 'assets/logo.png'] + skills))
            manifest = json.loads(z.read('.codex-plugin/plugin.json'))
            mcp = json.loads(z.read('.mcp.json'))
            logo = z.read('assets/logo.png')
        self.assertEqual(manifest, {
            'name': self.APP, 'version': codex['version'],
            'description': 'Plan and produce AI animation with Toonkit: generate images and videos, lay out '
                           'shots on canvases, and block 3D previz scenes through MCP.',
            'author': {'name': 'Innerverz', 'email': 'cs@toonkit.io'},
            'homepage': 'https://toonkit.io', 'skills': './skills/', 'mcpServers': './.mcp.json',
            'interface': {
                'displayName': 'Toonkit', 'shortDescription': 'MCP toolkit for AI animation',
                'longDescription': 'Toonkit is an AI animation production tool. Connect your Toonkit account to '
                                   'generate images and videos, organize shots on canvases, and block 3D previz '
                                   'scenes with characters and cameras, then export cuts as reference videos.',
                'developerName': 'Innerverz', 'category': 'Creativity', 'capabilities': ['Write'],
                'websiteURL': 'https://toonkit.io',
                'defaultPrompt': ['Create an image with Toonkit.', 'Help me work with a Toonkit canvas.'],
                'supportURL': 'https://toonkit.io/ko',
                'privacyPolicyURL': 'https://toonkit.io/ko/privacy-policy',
                'termsOfServiceURL': 'https://toonkit.io/ko/terms-and-conditions',
                'composerIcon': './assets/logo.png', 'logo': './assets/logo.png'},
            'license': 'MIT', 'repository': 'https://github.com/Innerverz-AI/toonkit-plugins'})
        self.assertEqual(mcp, {'mcpServers': {'toonkit': {'url': 'https://toonkit.io/mcp'}}})
        self.assertEqual(hashlib.sha256(logo).hexdigest(), self.LOGO_SHA256)
        self.assertEqual(struct.unpack('>II', logo[16:24]), (512, 512))
        interface = manifest['interface']
        self.assertLessEqual(len(interface['displayName']), 30)
        self.assertLessEqual(len(interface['shortDescription']), 30)
        self.assertLessEqual(len(interface['longDescription']), 4000)
        self.assertLessEqual(len(interface['developerName']), 80)
        self.assertLessEqual(len(manifest['description']), 1024)
        for skill in {name.split('/')[1] for name in skills}:
            self.assertLessEqual(len(self.APP + ':' + skill), 64)

    def test_listing_limits_are_enforced(self):
        file = self.root / 'plugins/toonkit/.codex-plugin/plugin.json'
        data = json.loads(file.read_text()); data['interface']['shortDescription'] = 'x' * 31
        file.write_text(json.dumps(data))
        self.assertIn('shortDescription', self.build(Path(self.temp.name) / 'a', ok=False))

    def test_hooks_are_not_submitted(self):
        (self.root / 'plugins/toonkit/skills/previz/hooks.json').write_text('{}')
        self.assertIn('hooks', self.build(Path(self.temp.name) / 'a', ok=False))


if __name__ == '__main__':
    unittest.main()
