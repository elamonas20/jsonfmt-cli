'''Format JSON text with stable indentation and optional key sorting.'''

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DEFAULT_INDENT = 2
DEFAULT_BACKUP_SUFFIX = '.bak'


class JsonfmtError(Exception):
    '''Raised when a file cannot be parsed as JSON.'''


def format_json_text(
    text: str,
    *,
    sort_keys: bool = False,
    indent: int = DEFAULT_INDENT,
) -> str:
    '''Return formatted JSON text with a trailing newline.'''
    try:
        data: Any = json.loads(text)
    except json.JSONDecodeError as exc:
        raise JsonfmtError(
            f'invalid JSON at line {exc.lineno} column {exc.colno}: {exc.msg}'
        ) from exc
    rendered = json.dumps(
        data,
        sort_keys=sort_keys,
        indent=indent,
        ensure_ascii=False,
    )
    return rendered + '\n'


def backup_path(path: Path, suffix: str = DEFAULT_BACKUP_SUFFIX) -> Path:
    '''Return the sibling path used for the pre-write backup.'''
    return path.with_name(path.name + suffix)


def read_json_file(path: Path) -> str:
    '''Read a UTF-8 JSON file from disk.'''
    return path.read_text(encoding='utf-8')


def write_in_place(
    path: Path,
    original: str,
    formatted: str,
    *,
    backup_suffix: str = DEFAULT_BACKUP_SUFFIX,
) -> bool:
    '''Write formatted JSON and create a backup when content changes.'''
    if original == formatted:
        return False
    backup = backup_path(path, backup_suffix)
    backup.write_text(original, encoding='utf-8')
    path.write_text(formatted, encoding='utf-8')
    return True
