from pathlib import Path

from uvdoc_app import preflight


def test_version_and_clean_tree():
    assert preflight.check_version("0.13.15").status == preflight.PASS
    assert preflight.check_version("v0.13.15").status == preflight.BLOCK
    assert preflight.check_clean_tree(False).status == preflight.PASS
    assert preflight.check_clean_tree(True).status == preflight.BLOCK
    assert preflight.check_clean_tree(None).status == preflight.BLOCK


def test_site_version_matches():
    assert preflight.check_site_version("0.13.15", "0.13.15").status == preflight.PASS
    assert preflight.check_site_version("0.13.15", "0.13.14").status == preflight.BLOCK
    assert preflight.check_site_version("0.13.15", None).status == preflight.BLOCK


def test_tag_absent():
    assert preflight.check_tag_absent("0.13.15", local_exists=False, remote_exists=False).status == preflight.PASS
    assert preflight.check_tag_absent("0.13.15", local_exists=True, remote_exists=False).status == preflight.BLOCK
    assert preflight.check_tag_absent("0.13.15", local_exists=False, remote_exists=True).status == preflight.BLOCK
    assert preflight.check_tag_absent("0.13.15", local_exists=False, remote_exists=None).status == preflight.BLOCK


def test_generated_dir(tmp_path):
    assert preflight.check_generated_dir(tmp_path / "missing").status == preflight.BLOCK
    assert preflight.check_generated_dir(tmp_path).status == preflight.BLOCK
    for rel in preflight.GENERATED_FILES:
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x", encoding="utf-8")
    assert preflight.check_generated_dir(tmp_path).status == preflight.PASS


def test_credentials():
    assert preflight.check_credentials({}).status == preflight.BLOCK
    assert preflight.check_credentials({"BING_NOW_API_KEY": "k"}).status == preflight.WARN
    both = {"BING_NOW_API_KEY": "k", "GOOGLE_SERVICE_ACCOUNT_JSON": "{}"}
    assert preflight.check_credentials(both).status == preflight.PASS


def test_gh_and_blocking():
    assert preflight.check_gh(installed=False, authenticated=False).status == preflight.BLOCK
    assert preflight.check_gh(installed=True, authenticated=False).status == preflight.BLOCK
    assert preflight.check_gh(installed=True, authenticated=True).status == preflight.PASS
    checks = [
        preflight.Check("a", preflight.PASS),
        preflight.Check("b", preflight.BLOCK, "bad"),
        preflight.Check("c", preflight.WARN),
    ]
    assert [item.name for item in preflight.blocking(checks)] == ["b"]
    assert preflight.has_failures(checks)
    assert not preflight.has_failures(checks[:1])
