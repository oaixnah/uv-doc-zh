from pathlib import Path

import yaml

import translate
from lib.llm import MockTranslator
from lib.mapping import LinkContext, load_config
from lib.sections import parse_document
from lib.state import load_json
from lib.report import build_report

ROOT = Path(__file__).resolve().parents[1]


def make_section(body: str, heading: str = "Section") -> object:
    doc = parse_document(f"# {heading}\n\n{body}")
    return doc.sections[0]


def test_translate_blocks_preserves_unchanged_blocks():
    old_source = make_section("Hello world.\n\nSecond paragraph.\n")
    new_source = make_section("Hello world!\n\nSecond paragraph.\n")
    target = make_section("你好世界。\n\n第二段。\n")
    result = translate.translate_blocks(
        MockTranslator(),
        source_path="source/a.md",
        target_rel="a.md",
        old_source=old_source,
        new_source=new_source,
        target_section=target,
        glossary={},
        link_context=LinkContext(),
    )
    assert result is not None
    body, count = result
    assert count == 1
    assert "【译】Hello world!" in body
    assert "第二段。" in body


def test_translate_cli_dl_reuses_unchanged_entries():
    old_raw = (
        '<dl class="cli-reference">'
        '<dt id="cmd--a"><a href="#cmd--a"><code>--a</code></a></dt><dd><p>Old A</p></dd>'
        '<dt id="cmd--b"><a href="#cmd--b"><code>--b</code></a></dt><dd><p>Old B</p></dd>'
        "</dl>"
    )
    new_raw = (
        '<dl class="cli-reference">'
        '<dt id="cmd--a"><a href="#cmd--a"><code>--a</code></a></dt><dd><p>New A</p></dd>'
        '<dt id="cmd--b"><a href="#cmd--b"><code>--b</code></a></dt><dd><p>Old B</p></dd>'
        '<dt id="cmd--c"><a href="#cmd--c"><code>--c</code></a></dt><dd><p>New C</p></dd>'
        "</dl>"
    )
    target_raw = (
        '<dl class="cli-reference">'
        '<dt id="cmd--a"><a href="#cmd--a"><code>--a</code></a></dt><dd><p>旧 A</p></dd>'
        '<dt id="cmd--b"><a href="#cmd--b"><code>--b</code></a></dt><dd><p>旧 B</p></dd>'
        "</dl>"
    )
    result = translate.translate_cli_dl(
        MockTranslator(),
        source_path="source/reference/cli.md",
        target_rel="reference/cli/cmd.md",
        old_raw=old_raw,
        new_raw=new_raw,
        target_raw=target_raw,
        glossary={},
    )
    assert result is not None
    body, count = result
    assert count == 2
    assert 'id="cmd--a"' in body and 'id="cmd--b"' in body and 'id="cmd--c"' in body
    assert "旧 B" in body
    assert "【译】" in body


def test_translate_blocks_falls_back_when_block_counts_differ():
    old_source = make_section("One.\n\nTwo.\n")
    new_source = make_section("One!\n")
    target = make_section("一。\n\n二。\n\n额外。\n")
    result = translate.translate_blocks(
        MockTranslator(),
        source_path="source/a.md",
        target_rel="a.md",
        old_source=old_source,
        new_source=new_source,
        target_section=target,
        glossary={},
        link_context=LinkContext(),
    )
    assert result is None


def test_seed_state(tmp_path):
    source = tmp_path / "source"
    docs = tmp_path / "docs"
    source.mkdir()
    docs.mkdir()
    (source / "a.md").write_text("# A\n\nHello world.\n", encoding="utf-8")
    (docs / "a.md").write_text(
        "---\nsubtitle: A\ndescription: 这是一个足够长的中文描述，用于测试种子状态。\n---\n\n"
        "# 甲 {#a}\n\n你好世界。\n",
        encoding="utf-8",
    )
    state_path = tmp_path / ".translate/state.json"
    config = load_config(ROOT / "sync-map.yml")
    pages = translate.seed_state(
        config, source, docs, state_path, "0.1.0"
    )
    assert pages == 1
    state = load_json(state_path, {})
    entry = state["pages"]["a.md"]
    assert entry["sections"][0]["key"] == "a"
    assert entry["sections"][0]["source_semantic_hash"]


def test_build_page_tasks_detects_changed_section(tmp_path, monkeypatch):
    source = tmp_path / "source"
    docs = tmp_path / "docs"
    source.mkdir()
    docs.mkdir()
    old_text = "# A\n\nHello world.\n"
    new_text = "# A\n\nHello world and more.\n"
    (source / "a.md").write_text(old_text, encoding="utf-8")
    (docs / "a.md").write_text(
        "---\nsubtitle: A\ndescription: 这是一个足够长的中文描述，用于测试任务检测。\n---\n\n"
        "# 甲 {#a}\n\n你好世界。\n",
        encoding="utf-8",
    )
    config = load_config(ROOT / "sync-map.yml")
    state_path = tmp_path / ".translate/state.json"
    translate.seed_state(config, source, docs, state_path, "0.1.0")
    state = load_json(state_path, {})
    (source / "a.md").write_text(new_text, encoding="utf-8")
    monkeypatch.setattr(translate, "git_show", lambda ref, path: old_text)
    tasks = translate.build_page_tasks(config, source, docs, state, "HEAD")
    assert len(tasks) == 1
    assert len(tasks[0].sections) == 1
    assert tasks[0].sections[0].source.key == "a"


def test_build_report_marks_modified_section():
    config = load_config(ROOT / "sync-map.yml")
    old = {"a.md": "# A\n\nHello.\n"}
    new = {"a.md": "# A\n\nHello world.\n"}
    report = build_report(old, new, config, ref="1.0.0", commit="abc")
    assert report["summary"]["changed"] == 1
    assert report["files"]["a.md"]["status"] == "modified"
    assert report["files"]["a.md"]["sections"][0]["status"] == "modified"
