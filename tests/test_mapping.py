from pathlib import Path

from lib.mapping import (
    align_plan,
    build_link_context,
    cli_fragment_to_page,
    load_config,
    plans_for_source,
    rewrite_links,
)
from lib.sections import parse_document

ROOT = Path(__file__).resolve().parents[1]


def _config():
    return load_config(ROOT / "sync-map.yml")


def test_cli_split_plans():
    doc = parse_document((ROOT / "source/reference/cli.md").read_text(encoding="utf-8"))
    plans = plans_for_source("reference/cli.md", doc, _config())
    assert len(plans) == 25
    assert plans[0].target_rel == "reference/cli/index.md"
    assert any(plan.target_rel == "reference/cli/add.md" for plan in plans)


def test_settings_split_plans():
    doc = parse_document((ROOT / "source/reference/settings.md").read_text(encoding="utf-8"))
    plans = plans_for_source("reference/settings.md", doc, _config())
    assert {plan.target_rel for plan in plans} == {
        "reference/settings/project-metadata.md",
        "reference/settings/configuration.md",
    }
    assert all(len(plan.sections) > 1 for plan in plans)


def test_cli_fragment_mapping():
    commands = ["uv", "uv-auth", "uv-tool", "uv-generate-shell-completion"]
    assert cli_fragment_to_page("uv", commands) == "index.md"
    assert cli_fragment_to_page("uv-auth", commands) == "auth.md"
    assert cli_fragment_to_page("uv-tool-run", commands) == "tool.md#uv-tool-run"
    assert cli_fragment_to_page("uv-limited", commands) == "index.md"


def test_link_rewriting_and_inline_code():
    cli_doc = parse_document((ROOT / "source/reference/cli.md").read_text(encoding="utf-8"))
    settings_doc = parse_document((ROOT / "source/reference/settings.md").read_text(encoding="utf-8"))
    context = build_link_context(cli_doc, settings_doc, _config())
    text = "See [uv add](../reference/cli.md#uv-add) and `reference/cli.md`."
    assert rewrite_links(text, "guides/scripts.md", context) == (
        "See [uv add](../reference/cli/add.md) and `reference/cli.md`."
    )
    short = "[cli](./cli.md) [settings](./settings.md#add-bounds)"
    rewritten = rewrite_links(short, "reference/index.md", context)
    assert "cli/index.md" in rewritten
    assert "settings/configuration.md#add-bounds" in rewritten
    index = '<a href="#uv-auth">uv auth</a>'
    assert 'href="auth.md"' in rewrite_links(index, "reference/cli/index.md", context)


def test_align_plan_uses_target_levels():
    doc = parse_document((ROOT / "source/reference/cli.md").read_text(encoding="utf-8"))
    plan = next(
        plan
        for plan in plans_for_source("reference/cli.md", doc, _config())
        if plan.target_rel == "reference/cli/tool.md"
    )
    target = parse_document((ROOT / "docs/reference/cli/tool.md").read_text(encoding="utf-8"))
    pairs = align_plan(plan, target)
    assert pairs[0].target is not None
    assert pairs[0].target.level == 1
    sub = next(pair for pair in pairs if pair.source.key == "uv-tool-run")
    assert sub.target is not None
    assert sub.target.level == 3
