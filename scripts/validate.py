#!/usr/bin/env python3
"""Validate the public skill package and installer with no network access."""
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
from urllib.parse import unquote
import zlib

import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills/apple-menubar-design'
IMAGES = ['macos27-light.png', 'macos27-dark.png']
LINK_PATTERNS = [r'\]\(([^)]+)\)', r'\b(?:href|src|srcset)="([^"]+)"']


def check(condition, message):
    if not condition:
        raise ValueError(message)


def load_mapping(text, name):
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as error:
        raise ValueError(f'Invalid YAML in {name}: {error}') from error
    check(isinstance(data, dict), f'Expected YAML keys and values in {name}')
    return data


def check_metadata(skill):
    parts = (skill / 'SKILL.md').read_text(encoding='utf-8').split('---', 2)
    check(len(parts) == 3 and not parts[0].strip(), 'Missing YAML frontmatter')
    meta = load_mapping(parts[1], 'SKILL.md')
    check(meta.get('name') == skill.name, 'Skill name does not match folder')
    description = meta.get('description')
    check(isinstance(description, str) and description.strip(), 'Missing description')
    interface = load_mapping((skill / 'agents/openai.yaml').read_text(encoding='utf-8'), 'openai.yaml').get('interface')
    check(isinstance(interface, dict), 'Missing interface in openai.yaml')
    short = interface.get('short_description')
    check(isinstance(short, str) and 25 <= len(short) <= 64, 'Short description must be 25 to 64 characters')


def check_markdown(path, boundary):
    """Check one file; its local links must resolve to files inside boundary."""
    content = path.read_text(encoding='utf-8')
    check('/Users/' not in content and '/Volumes/' not in content, f'Personal path: {path}')
    for link in (match for pattern in LINK_PATTERNS for match in re.findall(pattern, content)):
        if link.startswith(('http://', 'https://', '#', 'mailto:')):
            continue
        target = (path.parent / unquote(link.split('#')[0])).resolve()
        check(target.is_file(), f'Broken link in {path}: {link}')
        check(boundary.resolve() in target.parents, f'Link leaves {boundary.name} in {path}: {link}')


def check_png(path):
    data = path.read_bytes()
    check(data[:8] == b'\x89PNG\r\n\x1a\n', f'Invalid PNG: {path.name}')
    offset = 8
    kind = None
    while kind != b'IEND':
        check(offset + 12 <= len(data), f'Incomplete PNG: {path.name}')
        length = struct.unpack('>I', data[offset:offset + 4])[0]
        end = offset + 12 + length
        check(end <= len(data), f'Incomplete PNG: {path.name}')
        kind = data[offset + 4:offset + 8]
        crc = struct.unpack('>I', data[end - 4:end])[0]
        check(zlib.crc32(data[offset + 4:end - 4]) == crc, f'PNG CRC: {path.name}')
        offset = end


def check_installer():
    with tempfile.TemporaryDirectory() as temporary:
        command = [sys.executable, str(ROOT / 'scripts/install.py'), '--dest', temporary]
        first = subprocess.run(command, capture_output=True, text=True)
        check(first.returncode == 0, f'Installer failed: {first.stderr.strip()}')
        installed = Path(temporary) / SKILL.name
        expected = {path.relative_to(SKILL) for path in SKILL.rglob('*') if path.is_file()}
        copied = {path.relative_to(installed) for path in installed.rglob('*') if path.is_file()}
        check(expected == copied, 'Installed file list differs')
        for name in expected:
            check((installed / name).read_bytes() == (SKILL / name).read_bytes(), f'Install copy differs: {name}')
        sentinel = installed / 'local-note.txt'
        sentinel.write_text('preserve existing work', encoding='utf-8')
        second = subprocess.run(command, capture_output=True)
        check(second.returncode != 0 and sentinel.read_text(encoding='utf-8') == 'preserve existing work',
              'Installer overwrote existing data')


def main():
    check_metadata(SKILL)
    for path in [ROOT / 'README.md', ROOT / 'CONTRIBUTING.md', *sorted((ROOT / 'docs').rglob('*.md'))]:
        check_markdown(path, ROOT)
    # The skill ships without the rest of the repository, so its links must stay inside it.
    for path in sorted(SKILL.rglob('*.md')):
        check_markdown(path, SKILL)
    for name in IMAGES:
        check_png(ROOT / 'docs/images' / name)
    check_installer()
    print('PASS: metadata, local links, public paths, image integrity, installation, and overwrite protection')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(f'FAIL: {error}')
