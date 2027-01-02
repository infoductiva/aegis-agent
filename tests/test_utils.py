import json

from aegis.utils import load_jsonl


def test_load_jsonl_basic(tmp_path):
    p = tmp_path / "test.jsonl"
    p.write_text('{"id": "1", "text": "hello"}\n{"id": "2", "text": "world"}\n')
    rows = load_jsonl(p)
    assert len(rows) == 2
    assert rows[0]["id"] == "1"
    assert rows[1]["text"] == "world"


def test_load_jsonl_empty_lines(tmp_path):
    p = tmp_path / "test.jsonl"
    p.write_text('\n{"id": "1"}\n\n{"id": "2"}\n\n')
    rows = load_jsonl(p)
    assert len(rows) == 2


def test_load_jsonl_utf8(tmp_path):
    p = tmp_path / "test.jsonl"
    p.write_text('{"text": "ñ á é í ó ú 中文"}\n', encoding="utf-8")
    rows = load_jsonl(p)
    assert rows[0]["text"] == "ñ á é í ó ú 中文"


def test_load_jsonl_empty_file(tmp_path):
    p = tmp_path / "empty.jsonl"
    p.write_text("")
    rows = load_jsonl(p)
    assert rows == []