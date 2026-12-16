"""Plan and stage version changes. Only stable, strictly newer tags qualify."""
import argparse
import os
import re
import subprocess
from pathlib import Path

APP = Path('openbot')
VERSION = r'(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)'
UPSTREAM = 'openbot-hub/openbot'
REVIEW = ('docker/compose.yaml', 'docker/seccomp.json', 'docker/Dockerfile',
          'scripts/hosting/openbot-container', 'scripts/hosting/openbot', 'LICENSE')


def current(app=APP):
    match = re.search(rf'^version: "({VERSION})-([1-9][0-9]*)"$',
                      (app / 'config.yaml').read_text(), re.M)
    if not match:
        raise ValueError('Expected X.Y.Z-N in config.yaml')
    return match.groups()


def validate(version):
    if not re.fullmatch(VERSION, version):
        raise ValueError('Expected a stable X.Y.Z release')
    return tuple(map(int, version.split('.')))


def stage(version, app=APP):
    old, rev = current(app)
    if validate(version) <= validate(old):
        raise ValueError('Refusing to reuse or downgrade an upstream version')
    docker = app / 'Dockerfile'
    content = docker.read_text()
    for prefix in (f'ghcr.io/{UPSTREAM}:', f'githubusercontent.com/{UPSTREAM}/v'):
        if content.count(prefix + old) != 1:
            raise ValueError('Inconsistent upstream pin')
        content = content.replace(prefix + old, prefix + version)
    config, changes = app / 'config.yaml', app / 'CHANGELOG.md'
    notes = (f'## {version}-1\n\nUpdate to [OpenBot {version}]'
             f'(https://github.com/{UPSTREAM}/releases/tag/v{version}). '
             'Back up the complete app before upgrading.\n\n')
    docker.write_text(content)
    config.write_text(config.read_text().replace(f'version: "{old}-{rev}"', f'version: "{version}-1"'))
    changes.write_text(notes + changes.read_text())


def fetch(tag, path):
    return subprocess.check_output(['curl', '-fsSL', '--retry', '2', '--max-time', '45',
                                    f'https://raw.githubusercontent.com/{UPSTREAM}/{tag}/{path}'])


def review(old, version, read=fetch):
    return [p for p in REVIEW if read('v' + old, p) != read('v' + version, p)]


def plan(tag):
    if not tag.startswith('v'):
        raise ValueError('Expected vX.Y.Z')
    version = tag[1:]
    old, _ = current()
    candidate, installed = validate(version), validate(old)
    if candidate < installed:
        raise ValueError('Latest upstream release is older than our pin. Investigate before proceeding.')
    if candidate == installed:
        print(f'Already tracking {tag}.')
        return
    with open(os.environ['GITHUB_OUTPUT'], 'a') as out:
        print(f'version={version}', file=out)
    changed = review(old, version)
    if changed:
        raise SystemExit('Manual review required for ' + ', '.join(changed))
    print(f'Candidate {tag} passed upstream file comparison.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['plan', 'stage'])
    parser.add_argument('version')
    args = parser.parse_args()
    (plan if args.action == 'plan' else stage)(args.version)
