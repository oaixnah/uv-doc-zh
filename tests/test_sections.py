from lib.sections import (
    extract_anchor,
    parse_cli_dl,
    parse_document,
    semantic_hash,
    slugify,
    split_blocks,
)


def test_heading_inside_fence_is_ignored():
    text = "# Title\n\n```bash\n# not a heading\n```\n\n## Section\n\nBody.\n"
    doc = parse_document(text)
    assert [section.key for section in doc.sections] == ["title", "section"]


def test_anchor_forms():
    assert extract_anchor("安装 Python {#installing-python}") == "installing-python"
    assert extract_anchor("`add-bounds` {: #add-bounds }") == "add-bounds"
    assert extract_anchor("普通标题") is None


def test_slugify_strips_markup():
    assert slugify("[`add-bounds`](#add-bounds) {: #add-bounds }") == "add-bounds"
    assert slugify("uv generate-shell-completion") == "uv-generate-shell-completion"


def test_semantic_hash_ignores_refolding():
    left = "Read the concept documents to learn more about uv's features:\n"
    right = "Read the concept documents to learn more about\nuv's features:\n"
    assert semantic_hash(left) == semantic_hash(right)


def test_split_blocks_keeps_fence_and_cli_dl_together():
    body = """
```bash
echo hi
```

<dl class="cli-reference"><dt id="a"><a href="#a"><code>--a</code></a></dt><dd><p>Text</p></dd></dl>

Paragraph.
"""
    blocks = split_blocks(body)
    kinds = [block.kind for block in blocks]
    assert "code" in kinds
    assert "cli-dl" in kinds
    assert kinds.count("paragraph") == 1


def test_parse_cli_dl_entries():
    raw = (
        '<dl class="cli-reference">'
        '<dt id="uv-add--bounds"><a href="#uv-add--bounds"><code>--bounds</code></a> '
        "<i>bounds</i></dt><dd><p>The kind of version specifier.</p></dd>"
        '<dt id="uv-add--dev"><a href="#uv-add--dev"><code>--dev</code></a></dt>'
        "<dd><p>Add as development dependency.</p></dd>"
        "</dl>"
    )
    entries = parse_cli_dl(raw)
    assert [entry.entry_id for entry in entries] == ["uv-add--bounds", "uv-add--dev"]
    assert entries[0].code_texts == ["--bounds"]
    assert entries[0].href == "#uv-add--bounds"
