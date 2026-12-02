#!/usr/bin/env python3
"""Check the shared plugin release or build a reproducible, local-only archive."""
import argparse
import hashlib
import json
import re
import struct
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / 'plugins/toonkit'
OPENAI_LOGO = ROOT / 'scripts/openai/logo.png'
# Values of the approved OpenAI directory listing (portal app id, contact and policy URLs).
OPENAI_LISTING = {
    'name': 'app-6aba1cb656b08191adb24595a546539a',
    'email': 'cs@toonkit.io',
    'supportURL': 'https://toonkit.io/ko',
    'privacyPolicyURL': 'https://toonkit.io/ko/privacy-policy',
    'termsOfServiceURL': 'https://toonkit.io/ko/terms-and-conditions',
}
SEMVER = r'(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?'


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def plugin_files():
    files = []
    for path in sorted(PLUGIN.rglob('*')):
        require(not path.is_symlink(), 'Plugin symlinks are not portable: ' + str(path))
        if not path.is_file():
            continue
        rel = path.relative_to(PLUGIN)
        if '__pycache__' in rel.parts or path.suffix == '.pyc' or path.name == '.DS_Store':
            continue
        require(rel.parts[0] in {'.codex-plugin', '.claude-plugin', 'skills'},
                'Unexpected plugin content: ' + str(rel))
        require(path.suffix in {'.md', '.py', '.js', '.mjs', '.json', '.yaml'},
                'Review new packaged file type: ' + str(rel))
        files.append(path)
    return files


def check(tag=None):
    codex = read_json(PLUGIN / '.codex-plugin/plugin.json')
    claude = read_json(PLUGIN / '.claude-plugin/plugin.json')
    version = codex.get('version', '')
    require(re.fullmatch(SEMVER, version), 'A release SemVer is required (no local cachebuster)')
    if '-' in version:
        require(all(part and not (part.isdigit() and len(part) > 1 and part[0] == '0')
                    for part in version.split('-', 1)[1].split('.')), 'Invalid SemVer prerelease')
    require(claude.get('version') == version, 'Codex/Claude versions differ')
    require(tag is None or tag == 'v' + version, 'Tag must match both manifest versions')
    for field in ('name', 'description', 'author', 'homepage', 'repository', 'license', 'mcpServers'):
        require(codex.get(field) == claude.get(field), 'Shared manifest field differs: ' + field)
    require(codex['name'] == 'toonkit' and codex.get('skills') == './skills/', 'Plugin identity/skill path changed')
    require(codex['mcpServers'] == {'toonkit': {'type': 'http', 'url': 'https://toonkit.io/mcp'}},
            'Production MCP endpoint/auth configuration changed; review explicitly')
    cmarket = read_json(ROOT / '.agents/plugins/marketplace.json')
    amarket = read_json(ROOT / '.claude-plugin/marketplace.json')
    for market in (cmarket, amarket):
        require(market.get('name') == 'toonkit', 'Marketplace identity changed')
        require(len(market.get('plugins', [])) == 1, 'Review changed marketplace entries')
        entry = market['plugins'][0]
        require(entry.get('name') == 'toonkit', 'Marketplace/plugin identity mismatch')
        require('version' not in entry, 'Version belongs in both plugin manifests, not duplicated in catalogs')
    require(cmarket['plugins'][0]['source'] == {'source': 'local', 'path': './plugins/toonkit'},
            'Codex marketplace no longer resolves the shared plugin')
    require(amarket['plugins'][0]['source'] == './plugins/toonkit',
            'Claude marketplace no longer resolves the shared plugin')
    require(re.search(r'^## ' + re.escape(version) + r'(?:\s|$)',
                      (ROOT / 'CHANGELOG.md').read_text(encoding='utf-8'), re.M), 'Missing version changelog')
    require({p.name for p in (PLUGIN / 'skills').iterdir() if p.is_dir()} ==
            {'previz', 'toonkit-motion-mv', 'toonkit-project-manager'}, 'Shared skill set changed')
    files = plugin_files()
    for path in files:
        text = path.read_text(encoding='utf-8')
        require(not re.search(r'/Users/|/home/|Documents/Codex|https://toonkit\.io/en/animations/[0-9A-Z]{26}', text),
                'Local environment/project reference in ' + str(path.relative_to(ROOT)))
    documents = [ROOT / 'README.md', ROOT / 'README.ko.md', ROOT / 'CONTRIBUTING.md',
                 ROOT / 'validation/README.md'] + [p for p in files if p.suffix == '.md']
    for path in documents:
        text = re.sub(r'```.*?```|`[^`]*`', '', path.read_text(encoding='utf-8'), flags=re.S)
        for target in re.findall(r'\]\(([^)]+)\)', text):
            if '://' in target or target.startswith(('#', 'mailto:')):
                continue
            require((path.parent / target.split('#')[0]).is_file(),
                    'Broken document link: ' + str(path.relative_to(ROOT)) + ' -> ' + target)
    return {'version': version, 'pluginFiles': len(files), 'sharedSkills': 3,
            'marketplaces': ['codex', 'claude'], 'tag': tag}


def openai_manifest(codex):
    """The submission manifest: the repository Codex manifest with the approved listing values."""
    manifest = dict(codex)
    manifest['name'] = OPENAI_LISTING['name']
    manifest['author'] = {**codex['author'], 'email': OPENAI_LISTING['email']}
    manifest['mcpServers'] = './.mcp.json'
    interface = dict(codex['interface'])
    for field in ('supportURL', 'privacyPolicyURL', 'termsOfServiceURL'):
        interface[field] = OPENAI_LISTING[field]
    interface['composerIcon'] = interface['logo'] = './assets/logo.png'
    manifest['interface'] = interface
    return manifest


def check_openai(manifest, entries):
    """Public-directory limits from developers.openai.com/plugins/deploy/submission(-errors)."""
    interface = manifest['interface']
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}', manifest['name']), 'OpenAI name must be 64 ASCII chars')
    require(0 < len(manifest['description']) <= 1024, 'OpenAI description must be 1-1024 chars')
    require(0 < len(manifest['author']['name']) <= 120, 'OpenAI author.name must be 1-120 chars')
    for field, limit in (('displayName', 30), ('shortDescription', 30), ('longDescription', 4000),
                         ('developerName', 80)):
        value = interface.get(field, '')
        require(0 < len(value) <= limit and (field == 'longDescription' or '\n' not in value),
                'OpenAI interface.' + field + ' must be 1-' + str(limit) + ' chars')
    require(len(interface['capabilities']) <= 20 and all(0 < len(c) <= 120 for c in interface['capabilities']),
            'OpenAI capabilities exceed limits')
    require(len(interface['defaultPrompt']) <= 3 and all(0 < len(p) <= 128 for p in interface['defaultPrompt']),
            'OpenAI defaultPrompt exceeds limits')
    for field in ('websiteURL', 'supportURL', 'privacyPolicyURL', 'termsOfServiceURL'):
        require(interface.get(field, '').startswith('https://') and len(interface[field]) <= 1024,
                'OpenAI interface.' + field + ' must be an HTTPS URL of at most 1024 chars')
    for field in ('logo', 'composerIcon'):
        path = interface[field]
        require(path.startswith('./') and path[2:] in entries, 'OpenAI interface.' + field + ' must be a packaged ./ path')
        data = entries[path[2:]]
        require(data[:8] == b'\x89PNG\r\n\x1a\n' and len(data) <= 5 * 1024 * 1024, 'OpenAI icon must be a PNG of at most 5 MiB')
        width, height = struct.unpack('>II', data[16:24])
        require(width == height and 48 <= width <= 4096, 'OpenAI icon must be square, 48-4096 px')
    for name in entries:
        require(not re.search(r'(^|/)(hooks/|hooks\.json$|\.app\.json$)', name), 'OpenAI ZIP cannot contain hooks or apps: ' + name)
    skills = {name.split('/')[1] for name in entries if name.startswith('skills/')}
    for skill in skills:
        text = entries.get('skills/' + skill + '/SKILL.md', b'').decode('utf-8')
        found = re.search(r'^description: (.+)$', text.split('---')[1] if text.startswith('---') else '', re.M)
        require(found and len(found.group(1)) <= 1024, 'OpenAI skill needs a description of at most 1024 chars: ' + skill)
        require(len(manifest['name'] + ':' + skill) <= 64, 'OpenAI plugin:skill name exceeds 64 chars: ' + skill)


def write_zip(archive, entries):
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in sorted(entries.items()):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return hashlib.sha256(archive.read_bytes()).hexdigest()


def build_openai(out):
    """Plugin contents at the ZIP root, in the format of the approved directory submission."""
    result = check()
    out = out.resolve()
    require(PLUGIN not in out.parents and out != PLUGIN, 'Build outside the installed plugin')
    out.mkdir(parents=True, exist_ok=True)
    codex = read_json(PLUGIN / '.codex-plugin/plugin.json')
    manifest = openai_manifest(codex)
    entries = {str(p.relative_to(PLUGIN)): p.read_bytes() for p in plugin_files()
               if p.relative_to(PLUGIN).parts[0] == 'skills'}
    entries['assets/logo.png'] = OPENAI_LOGO.read_bytes()
    entries['.mcp.json'] = (json.dumps({'mcpServers': {'toonkit': {'url': codex['mcpServers']['toonkit']['url']}}}, indent=2) + '\n').encode()
    entries['.codex-plugin/plugin.json'] = (json.dumps(manifest, indent=2, ensure_ascii=False) + '\n').encode()
    check_openai(manifest, entries)
    archive = out / ('toonkit-' + result['version'] + '-openai.zip')
    digest = write_zip(archive, entries)
    (out / 'SHA256SUMS-openai').write_text(digest + '  ' + archive.name + '\n', encoding='utf-8')
    return {**result, 'target': 'openai', 'archive': str(archive), 'sha256': digest,
            'bytes': archive.stat().st_size, 'archiveEntries': len(entries)}


def build(out):
    result = check()
    out = out.resolve()
    require(PLUGIN not in out.parents and out != PLUGIN, 'Build outside the installed plugin')
    out.mkdir(parents=True, exist_ok=True)
    entries = {str(p.relative_to(ROOT)): p.read_bytes() for p in plugin_files()}
    for relative in ['.agents/plugins/marketplace.json', '.claude-plugin/marketplace.json',
                     'LICENSE', 'README.md', 'README.ko.md', 'CHANGELOG.md', 'CONTRIBUTING.md']:
        entries[relative] = (ROOT / relative).read_bytes()
    # Include only development sources, never arbitrary test logs or compiled runs.
    patterns = ['scripts/*.py', 'validation/README.md', 'validation/run.py',
                'validation/tests/*.py', 'validation/tests/*.mjs',
                '.github/workflows/*.yml']
    for pattern in patterns:
        for path in sorted(ROOT.glob(pattern)):
            require(not path.is_symlink(), 'Source archive cannot include symlinks')
            require(path == Path(__file__).resolve() or not re.search(r'/Users/|/home/|Documents/Codex|https://toonkit\.io/en/animations/[0-9A-Z]{26}', path.read_text(encoding='utf-8')), 'Local data in development source')
            entries[str(path.relative_to(ROOT))] = path.read_bytes()
    manifest = {'name': 'toonkit', 'version': result['version'], 'files': {
        name: hashlib.sha256(data).hexdigest() for name, data in sorted(entries.items())}}
    entries['RELEASE-MANIFEST.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    archive = out / ('toonkit-' + result['version'] + '.zip')
    digest = write_zip(archive, entries)
    (out / 'SHA256SUMS').write_text(digest + '  ' + archive.name + '\n', encoding='utf-8')
    return {**result, 'archive': str(archive), 'sha256': digest,
            'bytes': archive.stat().st_size, 'archiveEntries': len(entries)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    verify = sub.add_parser('check')
    verify.add_argument('--tag')
    package = sub.add_parser('build')
    package.add_argument('--out', type=Path, required=True)
    package.add_argument('--target', choices=['marketplace', 'openai'], default='marketplace',
                         help='openai: plugin-root ZIP for the OpenAI public directory submission')
    args = parser.parse_args()
    if args.command == 'check':
        result = check(args.tag)
    else:
        result = build_openai(args.out) if args.target == 'openai' else build(args.out)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as error:
        print('Release check: ' + str(error), file=sys.stderr)
        sys.exit(1)
