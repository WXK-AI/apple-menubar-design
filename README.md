<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/macos27-dark.png">
  <img src="docs/images/macos27-light.png" alt="macOS 27-inspired design mockup: Quiet Sync companion window and menu bar extra with refined Liquid Glass" width="100%">
</picture>

<p align="center"><sub>macOS 27 design study · AI-generated mockup · Fictional data</sub></p>

<p align="center">
  <a href="https://github.com/WXK-AI/apple-menubar-design/actions/workflows/validate.yml"><img src="https://github.com/WXK-AI/apple-menubar-design/actions/workflows/validate.yml/badge.svg" alt="Validate skill"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-24292f" alt="MIT license"></a>
  <a href="skills/apple-menubar-design/SKILL.md"><img src="https://img.shields.io/badge/Codex-skill-2563eb" alt="Codex skill"></a>
  <a href="https://developer.apple.com/design/human-interface-guidelines/"><img src="https://img.shields.io/badge/grounded_in-Apple_HIG-555" alt="Grounded in Apple Human Interface Guidelines"></a>
</p>

# Apple Menu Bar Design

**A focused Codex skill for designing, implementing, and reviewing native macOS interfaces, with a macOS 27 visual baseline.**

The skill turns a product brief into sound menu bar behavior, useful companion windows, clear Settings, and accessible interactions. It combines Apple's Human Interface Guidelines with practical SwiftUI and AppKit considerations, and keeps design recommendations separate from API requirements.

[Install](#install) · [Usage](#usage) · [Preview](#interface-preview) · [Read the skill](skills/apple-menubar-design/SKILL.md) · [Sources](skills/apple-menubar-design/references/sources.md)

## What it helps you decide

| Question | Guidance |
| --- | --- |
| Should this be a menu, popover, or window? | Choose the surface by the task, its complexity, and how long it needs to stay visible. |
| What makes the interface feel at home on the Mac? | Native controls, keyboard conventions, semantic styles, and deliberate window behavior. |
| How should a menu bar utility behave? | Status-item sizing, visibility, dismissal, activation, Settings, and background lifecycle. |
| How do I make dense information understandable? | Clear units, supported filters, honest missing-data states, and inspectable details. |
| How do I know the result works? | Focused build checks, rendered inspection, and tests of the affected interactions. |

The skill targets **macOS**. It does not turn websites into imitation Mac apps, prescribe a single visual style, or treat a screenshot as proof of accessibility.

## Requirements

- Codex, to use the skill.
- Git and Python 3 for the manual installer. The installer uses only the Python standard library.
- Python 3.10 or later with PyYAML (pinned in `requirements-dev.txt`), only to run the validation checks. The Python that comes with Apple's command line tools can be older; it is enough for the installer. CI uses Python 3.12.

## Install

The installable unit is the `skills/apple-menubar-design` directory. The README, images, and development tooling in this repository are not part of the installed skill.

### With Codex

Paste this into Codex:

```text
Use skill-installer to install the skill from
https://github.com/WXK-AI/apple-menubar-design/tree/main/skills/apple-menubar-design
```

### Manually

From the directory where you want to keep the repository:

```sh
git clone https://github.com/WXK-AI/apple-menubar-design.git
cd apple-menubar-design
python3 scripts/install.py
```

By default the installer copies the skill into `$CODEX_HOME/skills` when `CODEX_HOME` is set, and into `~/.codex/skills` otherwise. This is the same place Codex's own `skill-installer` uses. Codex's documentation now names `~/.agents/skills` as the user skills directory, and Codex reads both. To install there, or into any other parent skills directory, pass `--dest`:

```sh
python3 scripts/install.py --dest ~/.agents/skills
```

Use one location only, so that Codex doesn't list the skill twice.

The installer stages a complete copy first and refuses to overwrite an existing `apple-menubar-design` directory. To update, review the new version, then move or remove the old skill directory and run the installer again.

The skill is available on your next Codex turn. Invoke it explicitly with `$apple-menubar-design`, or let Codex select it for a relevant request.

## Usage

**Design a focused utility**

```text
Use $apple-menubar-design to design a macOS menu bar utility for a focus timer.
Target macOS 14+. Prioritize starting, pausing, and checking time remaining.
Choose appropriate surfaces and describe the important interaction states.
```

**Improve an existing implementation**

```text
Use $apple-menubar-design to improve this SwiftUI menu bar app.
Preserve its features and deployment target. Inspect the current code,
implement the relevant improvements, and verify the affected interactions.
```

**Review before shipping**

```text
Use $apple-menubar-design to review these macOS screenshots and UI source.
Prioritize findings by user impact. Separate visible problems from behavior
that needs runtime testing, and cite relevant Apple guidance.
```

## Interface preview

The current visual direction follows Apple's **macOS 27** references: refined Liquid Glass, clearer optical edges, unified toolbars, and sidebars that reach the window edges. Glass defines the navigation and controls; the content stays calm and readable.

| Light appearance | Dark appearance |
| --- | --- |
| <img src="docs/images/macos27-light.png" alt="macOS 27 light appearance design study with a blue and platinum desktop, translucent navigation, opaque content, and an anchored menu bar extra" width="100%"> | <img src="docs/images/macos27-dark.png" alt="macOS 27 dark appearance design study with smoky glass navigation, charcoal content, high-contrast text, and a compact menu bar extra" width="100%"> |

These are **AI-generated design mockups**, not screenshots captured on macOS 27 or of a working app. They show a fictional utility, Quiet Sync, and do not establish exact system geometry or runtime behavior. For a few simple commands, a native menu remains the starting choice; a richer extra needs a task-based justification.

See the [visual direction and generation notes](docs/VISUALS.md) for the Apple references, appearance decisions, and production method. A native implementation should use the target SDK and be checked on macOS 27, including its contrast and transparency settings.

## Inside the skill

`SKILL.md` is a short entry point. Detailed references are loaded only when the task needs them.

```text
skills/apple-menubar-design/
├── SKILL.md                 # Entry point: surface choice, design and build, evidence
├── LICENSE                  # MIT license, shipped with the installed skill
├── agents/openai.yaml       # Display name and short description for Codex
└── references/
    ├── menubar.md           # Surfaces, APIs, and lifecycle
    ├── interface.md         # Windows, appearance, accessibility, macOS 27 baseline
    ├── langfuse-lessons.md  # Technical evidence only
    ├── verification.md      # Checks matched to the changed behavior
    └── sources.md           # Apple documentation and freshness
```

### Design principles

- **Task before surface.** Start with a menu for simple commands; use richer surfaces when the work warrants them.
- **Behavior before decoration.** Focus, dismissal, keyboard access, and resizing belong in the design.
- **Native before custom.** Preserve platform affordances while leaving room for a product's identity.
- **Meaning before density.** Essential labels, units, states, and actions must remain understandable.
- **Evidence before claims.** Verify API availability, and distinguish recommendations, technical observations, and design judgment.

The Langfuse reference contributes technical lessons about state, status-label sizing, data capabilities, and multiple windows. **Its visual design is not a template or recommendation.**

## Repository layout

```text
.
├── skills/apple-menubar-design/   # The installable skill (see above)
├── scripts/
│   ├── install.py                 # Copies the skill into a Codex skills directory
│   └── validate.py                # Packaging checks, run locally and in CI
├── tests/                         # Tests for both scripts
├── docs/
│   ├── VISUALS.md                 # Visual direction and image provenance
│   └── images/                    # Light and dark macOS 27 design studies
├── .github/                       # CI workflow, Dependabot, issue and PR templates
├── requirements-dev.txt           # PyYAML for validate.py
├── CONTRIBUTING.md
└── LICENSE
```

## Validation

CI runs `scripts/validate.py` and the script tests on macOS, Linux, and Windows, on every push to `main` and on every pull request. Run the same checks locally:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python scripts/validate.py
.venv/bin/python -m unittest discover -s tests
```

The validation script checks that:

- `SKILL.md` has YAML frontmatter, its `name` matches the skill folder, and it has a description.
- The short description in `agents/openai.yaml` is 25 to 64 characters long.
- The README, `CONTRIBUTING.md`, and the Markdown in `docs/` and the skill contain no personal filesystem paths and no broken local links or image references.
- The skill's own links stay inside the skill folder, so they still work once it is installed.
- Both preview images are complete, valid PNG files.
- The installer produces an exact copy of the skill and refuses to overwrite an existing installation.

These are packaging checks, not proof that a generated interface meets every usability or accessibility requirement. The skill directs the agent to inspect and test the actual work.

## Contributing

Apple sources were checked on **September 15, 2026**. OS-specific behavior and APIs should be rechecked when used. Corrections backed by a current Apple source or a reproducible macOS example are welcome: open a **Guidance correction** issue or a pull request, and read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## Attribution and license

Original skill text, documentation, and example code are available under the [MIT license](LICENSE). Apple documentation is linked and summarized, not redistributed as a manual. Apple names, marks, system assets, and documentation remain subject to their respective rights and terms.

This is an independent project. It is not affiliated with or endorsed by Apple or OpenAI.
