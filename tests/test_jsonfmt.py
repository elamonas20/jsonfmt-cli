import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import jsonfmt


class FormatJsonTextTests(unittest.TestCase):
    def test_sorts_keys_when_requested(self):
        source = json.dumps({'b': 2, 'a': 1})
        result = jsonfmt.format_json_text(source, sort_keys=True)
        self.assertEqual(json.loads(result), {'a': 1, 'b': 2})
        self.assertLess(result.index('a'), result.index('b'))
        self.assertEqual(result[-1], chr(10))

    def test_keeps_input_order_without_sort(self):
        source = json.dumps({'b': 2, 'a': 1})
        result = jsonfmt.format_json_text(source)
        self.assertLess(result.index('b'), result.index('a'))

    def test_keeps_unicode_readable(self):
        source = json.dumps({'name': 'café'})
        result = jsonfmt.format_json_text(source)
        self.assertIn('café', result)

    def test_reports_invalid_json(self):
        with self.assertRaises(jsonfmt.JsonfmtError) as caught:
            jsonfmt.format_json_text('{bad json}')
        self.assertIn('invalid JSON', str(caught.exception))


class InPlaceTests(unittest.TestCase):
    def test_writes_formatted_file_and_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'config.json'
            original = json.dumps({'b': 2, 'a': 1})
            path.write_text(original, encoding='utf-8')
            formatted = jsonfmt.format_json_text(original, sort_keys=True)
            changed = jsonfmt.write_in_place(path, original, formatted)
            self.assertTrue(changed)
            self.assertEqual(json.loads(path.read_text(encoding='utf-8')), {'a': 1, 'b': 2})
            backup = Path(str(path) + '.bak')
            self.assertEqual(backup.read_text(encoding='utf-8'), original)

    def test_skips_backup_when_file_is_already_formatted(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'config.json'
            original = jsonfmt.format_json_text(json.dumps({'a': 1}))
            path.write_text(original, encoding='utf-8')
            changed = jsonfmt.write_in_place(path, original, original)
            self.assertFalse(changed)
            self.assertFalse(Path(str(path) + '.bak').exists())


class CheckModeTests(unittest.TestCase):
    def test_returns_one_for_unformatted_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'config.json'
            original = json.dumps({'b': 2, 'a': 1})
            path.write_text(original, encoding='utf-8')
            error = io.StringIO()
            with redirect_stderr(error):
                code = jsonfmt.main([str(path), '--sort', '--check'])
            self.assertEqual(code, 1)
            self.assertIn('needs formatting', error.getvalue())
            self.assertEqual(path.read_text(encoding='utf-8'), original)

    def test_returns_zero_for_formatted_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'config.json'
            formatted = jsonfmt.format_json_text(json.dumps({'a': 1}))
            path.write_text(formatted, encoding='utf-8')
            code = jsonfmt.main([str(path), '--check'])
            self.assertEqual(code, 0)


class MainOutputTests(unittest.TestCase):
    def test_prints_formatted_json_to_stdout(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'config.json'
            path.write_text(json.dumps({'b': 2, 'a': 1}), encoding='utf-8')
            output = io.StringIO()
            with redirect_stdout(output):
                code = jsonfmt.main([str(path), '--sort'])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(output.getvalue()), {'a': 1, 'b': 2})

    def test_returns_two_for_invalid_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'broken.json'
            path.write_text('{bad json}', encoding='utf-8')
            error = io.StringIO()
            with redirect_stderr(error):
                code = jsonfmt.main([str(path)])
            self.assertEqual(code, 2)
            self.assertIn('invalid JSON', error.getvalue())
