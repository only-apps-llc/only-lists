# Only Lists

Lists plugin for the Only Apps platform.

## Installation

```bash
pip install -e /path/to/only-lists
```

Or add to requirements.txt:
```
only-lists @ git+https://github.com/only-apps-llc/only-lists.git
```

## Features

- Create and manage multiple lists
- Add, edit, and delete list items
- Check off completed items
- Duplicate lists
- Keyboard shortcuts (Enter to add, Escape to cancel)

## Development

```bash
pip install -e ".[dev]"
```

## Plugin Architecture

This plugin implements the `OnlyAppPlugin` interface from the Only Apps core.
It registers itself via setuptools entry points under `only_apps.plugins`.
