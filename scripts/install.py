#!/usr/bin/env python3
"""Install the packaged skill without overwriting an existing installation."""
import argparse
import os
from pathlib import Path
import shutil
import tempfile

SOURCE = Path(__file__).resolve().parents[1] / 'skills' / 'apple-menubar-design'


class InstallError(Exception):
    """An installation problem the user can act on."""


def install(parent):
    """Copy the skill into the parent skills directory and return its new path."""
    target = parent / SOURCE.name
    refusal = f'Refusing to overwrite existing installation: {target}'
    if not (SOURCE / 'SKILL.md').is_file():
        raise InstallError(f'Skill files not found at {SOURCE}. Run the installer from a complete checkout.')
    if target.exists() or target.is_symlink():
        raise InstallError(refusal)
    parent.mkdir(parents=True, exist_ok=True)
    # Prepare a complete copy before reserving the destination.
    with tempfile.TemporaryDirectory(prefix='.skill-install-', dir=parent) as temporary:
        staged = Path(temporary) / SOURCE.name
        shutil.copytree(SOURCE, staged)
        # mkdir reserves the name and also catches a competing installation.
        try:
            target.mkdir()
        except FileExistsError:
            raise InstallError(refusal) from None
        try:
            for child in staged.iterdir():
                shutil.move(str(child), str(target / child.name))
        except BaseException:
            # Includes Ctrl-C: never leave a partial skill behind.
            shutil.rmtree(target)
            raise
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest', type=Path, help='Parent skills directory; defaults to CODEX_HOME/skills or ~/.codex/skills')
    args = parser.parse_args()
    parent = args.dest or Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex') / 'skills'
    parent = parent.expanduser().resolve()
    try:
        target = install(parent)
    except InstallError as error:
        parser.exit(1, f'{error}\n')
    except OSError as error:
        parser.exit(1, f'Could not install into {parent}: {error}\n')
    print(f'Installed {SOURCE.name} at {target}')
    print('Available on your next Codex turn.')


if __name__ == '__main__':
    main()
