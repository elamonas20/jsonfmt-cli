'''Format JSON files with stable indentation, optional key sorting, and backups.'''

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence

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


def build_parser() -> argparse.ArgumentParser:
    '''Create the command line parser.'''
    parser = argparse.ArgumentParser(
        prog='jsonfmt',
        description='Pretty-print JSON files with optional key sorting.',
    )
    parser.add_argument(
        'files',
        nargs='+',
        type=Path,
        help='JSON file(s) to format',
    )
    parser.add_argument(
        '--sort',
        action='store_true',
        help='sort object keys alphabetically',
    )
    parser.add_argument(
        '--in-place',
        action='store_true',
        help='rewrite files and keep a backup beside each changed file',
    )
    parser.add_argument(
        '--indent',
        type=int,
        default=DEFAULT_INDENT,
        metavar='N',
        help=f'indentation width in spaces (default: {DEFAULT_INDENT})',
    )
    parser.add_argument(
        '--backup-suffix',
        default=DEFAULT_BACKUP_SUFFIX,
        metavar='SUFFIX',
        help=f'backup suffix used with --in-place (default: {DEFAULT_BACKUP_SUFFIX})',
    )
    parser.add_argument(
        '--check',
        action='store_true',
        help='exit 1 when a file is not already formatted',
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    '''Run the formatter and return a process exit code.'''
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.indent < 0:
        parser.error('--indent must be zero or greater')
    if args.check and args.in_place:
        parser.error('--check cannot be combined with --in-place')
    if args.backup_suffix == '':
        parser.error('--backup-suffix must not be empty')

    for path in args.files:
        try:
            original = read_json_file(path)
            formatted = format_json_text(
                original,
                sort_keys=args.sort,
                indent=args.indent,
            )
            if args.check:
                if original != formatted:
                    print(f'{path}: needs formatting', file=sys.stderr)
                    return 1
                continue
            if args.in_place:
                write_in_place(
                    path,
                    original,
                    formatted,
                    backup_suffix=args.backup_suffix,
                )
            else:
                sys.stdout.write(formatted)
        except OSError as exc:
            print(f'jsonfmt: {path}: {exc.strerror or exc}', file=sys.stderr)
            return 2
        except JsonfmtError as exc:
            print(f'jsonfmt: {path}: {exc}', file=sys.stderr)
            return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
