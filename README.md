# jsonfmt-cli

Small command line helper for making JSON files easier to read. It parses one or more files, prints formatted output by default, and can rewrite files in place while keeping a backup.

## Quick start

Run without installing:

```sh
python jsonfmt.py config.json --sort
```

Rewrite the file and keep `config.json.bak`:

```sh
python jsonfmt.py config.json --sort --in-place
```

After installing the console script:

```sh
pip install -e .
jsonfmt config.json --sort --in-place
```

## Options

| Flag | Default | What it does |
| --- | --- | --- |
| `--sort` | off | Sort object keys alphabetically at every level. |
| `--in-place` | off | Rewrite each changed file instead of printing to stdout. |
| `--indent N` | `2` | Set the number of spaces used for indentation. `0` uses newlines with no indentation. |
| `--backup-suffix SUFFIX` | `.bak` | Change the suffix for the backup file created by `--in-place`. |
| `--check` | off | Do not write anything; exit `1` if any file would change. |

## Sample input

```json
{"project": "env-audits", "enabled": true, "limits": {"warn": 10, "fail": 25}}
```

Command:

```sh
python jsonfmt.py audit.json --sort
```

Output:

```json
{
  "enabled": true,
  "limits": {
    "fail": 25,
    "warn": 10
  },
  "project": "env-audits"
}
```

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Every file parsed and no check failures occurred. |
| `1` | `--check` found a file that needs formatting. |
| `2` | A file could not be read or contained invalid JSON. |

## Tests

```sh
python -m unittest discover -s tests
```

The tests cover key sorting, invalid input, stdout mode, in-place writes, backups, and check mode.
