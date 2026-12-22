"""Tests for the installer and the package validator."""
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / 'scripts/install.py'


def load(name):
    spec = importlib.util.spec_from_file_location(f'skill_{name}', ROOT / 'scripts' / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


install = load('install')
validate = load('validate')


class TemporaryDirectoryTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()


class InstallerTest(TemporaryDirectoryTest):
    def run_installer(self, *arguments, **environment):
        return subprocess.run([sys.executable, str(INSTALLER), *arguments], capture_output=True, text=True,
                              env={**os.environ, **environment})

    def assert_only_skill_in(self, parent):
        self.assertEqual([path.name for path in parent.iterdir()], [install.SOURCE.name])

    def test_dest_creates_missing_parents(self):
        parent = self.root / 'new' / 'skills'
        result = self.run_installer('--dest', str(parent))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((parent / install.SOURCE.name / 'SKILL.md').is_file())
        self.assert_only_skill_in(parent)

    def test_codex_home_sets_the_default_destination(self):
        result = self.run_installer(CODEX_HOME=str(self.root))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_only_skill_in(self.root / 'skills')

    def test_existing_installation_is_kept(self):
        existing = self.root / install.SOURCE.name
        existing.mkdir()
        (existing / 'note.txt').write_text('mine', encoding='utf-8')
        result = self.run_installer('--dest', str(self.root))
        self.assertEqual(result.returncode, 1)
        self.assertIn('Refusing to overwrite', result.stderr)
        self.assertEqual([path.name for path in existing.iterdir()], ['note.txt'])

    def test_installation_that_appears_while_copying_is_kept(self):
        copytree = shutil.copytree
        competing = self.root / install.SOURCE.name

        def copy_then_lose_the_race(*arguments, **options):
            copytree(*arguments, **options)
            competing.mkdir(exist_ok=True)
            (competing / 'note.txt').write_text('theirs', encoding='utf-8')

        with mock.patch.object(install.shutil, 'copytree', copy_then_lose_the_race):
            with self.assertRaisesRegex(install.InstallError, 'Refusing to overwrite'):
                install.install(self.root)
        self.assertEqual([path.name for path in competing.iterdir()], ['note.txt'])
        self.assert_only_skill_in(self.root)

    def test_simultaneous_installs_have_one_winner_and_no_traceback(self):
        command = [sys.executable, str(INSTALLER), '--dest', str(self.root)]
        running = [subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                   for _ in range(6)]
        errors = [process.communicate()[1] for process in running]
        self.assertEqual(sorted(process.returncode for process in running), [0, 1, 1, 1, 1, 1], errors)
        self.assertNotIn('Traceback', ''.join(errors))
        self.assert_only_skill_in(self.root)

    def test_interrupted_install_leaves_nothing_behind(self):
        with mock.patch.object(install.shutil, 'move', side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                install.install(self.root)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_unusable_destination_is_explained(self):
        blocker = self.root / 'file'
        blocker.write_text('', encoding='utf-8')
        result = self.run_installer('--dest', str(blocker))
        self.assertEqual(result.returncode, 1)
        self.assertIn('Could not install into', result.stderr)
        self.assertNotIn('Traceback', result.stderr)


class MetadataTest(TemporaryDirectoryTest):
    def setUp(self):
        super().setUp()
        self.skill = self.root / validate.SKILL.name
        shutil.copytree(validate.SKILL, self.skill)

    def test_shipped_metadata_passes(self):
        validate.check_metadata(self.skill)

    def test_metadata_problems_are_explained(self):
        cases = [
            ('SKILL.md', 'no frontmatter', 'Missing YAML frontmatter'),
            ('SKILL.md', '---\ndescription: text\n---\n', 'name does not match'),
            ('SKILL.md', f'---\nname: {validate.SKILL.name}\n---\n', 'Missing description'),
            ('SKILL.md', '---\nname: [\n---\n', 'Invalid YAML'),
            ('SKILL.md', '---\n- item\n---\n', 'Expected YAML keys'),
            ('agents/openai.yaml', 'other: value\n', 'Missing interface'),
            ('agents/openai.yaml', 'interface:\n  display_name: Name\n', 'Short description'),
            ('agents/openai.yaml', 'interface:\n  short_description: Too short\n', 'Short description'),
        ]
        for name, content, message in cases:
            with self.subTest(message=message, content=content):
                path = self.skill / name
                original = path.read_bytes()
                path.write_text(content, encoding='utf-8')
                with self.assertRaisesRegex(ValueError, message):
                    validate.check_metadata(self.skill)
                path.write_bytes(original)


class MarkdownTest(TemporaryDirectoryTest):
    def check(self, content):
        path = self.root / 'docs' / 'page.md'
        path.parent.mkdir(exist_ok=True)
        (path.parent / 'a file.md').write_text('', encoding='utf-8')
        path.write_text(content, encoding='utf-8')
        validate.check_markdown(path, path.parent)

    def test_valid_links_and_non_ascii_text_pass(self):
        self.check('“Curly” [a](a%20file.md#part) [b](https://example.com) [c](#here) <a href="page.md">d</a>')

    def test_broken_links_are_found(self):
        for content in ['[a](missing.md)', '<a href="missing.md">a</a>', '<img src="missing.png">',
                        '<source srcset="missing.png">']:
            with self.subTest(content=content), self.assertRaisesRegex(ValueError, 'Broken link'):
                self.check(content)

    def test_links_outside_the_package_are_found(self):
        (self.root / 'README.md').write_text('', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'Link leaves'):
            self.check('[a](../README.md)')

    def test_personal_paths_are_found(self):
        with self.assertRaisesRegex(ValueError, 'Personal path'):
            self.check('/' + 'Users/someone/project')


class PngTest(TemporaryDirectoryTest):
    def setUp(self):
        super().setUp()
        self.original = (ROOT / 'docs/images' / validate.IMAGES[0]).read_bytes()

    def check(self, data):
        path = self.root / 'image.png'
        path.write_bytes(data)
        validate.check_png(path)

    def test_complete_image_passes(self):
        self.check(self.original)

    def test_truncated_images_are_explained(self):
        for length in [8, 10, 20, len(self.original) // 2, len(self.original) - 12, len(self.original) - 1]:
            with self.subTest(length=length), self.assertRaisesRegex(ValueError, 'Incomplete PNG'):
                self.check(self.original[:length])

    def test_corrupt_images_are_explained(self):
        with self.assertRaisesRegex(ValueError, 'Invalid PNG'):
            self.check(b'not an image')
        damaged = bytearray(self.original)
        damaged[20] ^= 1
        with self.assertRaisesRegex(ValueError, 'PNG CRC'):
            self.check(bytes(damaged))


class ValidatorTest(unittest.TestCase):
    def test_repository_passes_without_utf8_as_the_default(self):
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/validate.py')], capture_output=True, text=True,
                                env={**os.environ, 'LC_ALL': 'C', 'PYTHONUTF8': '0', 'PYTHONCOERCECLOCALE': '0'})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('PASS', result.stdout)


if __name__ == '__main__':
    unittest.main()
