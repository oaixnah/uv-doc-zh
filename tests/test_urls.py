from lib.urls import docs_path_to_urls

SITE = "https://uv.oaix.tech"


def test_directory_urls():
    assert docs_path_to_urls("index.md", SITE) == ["https://uv.oaix.tech/"]
    assert docs_path_to_urls("guides/scripts.md", SITE) == [
        "https://uv.oaix.tech/guides/scripts/"
    ]
    assert docs_path_to_urls("reference/cli/index.md", SITE) == [
        "https://uv.oaix.tech/reference/cli/"
    ]
    assert docs_path_to_urls("reference/cli/add.md", SITE) == [
        "https://uv.oaix.tech/reference/cli/add/"
    ]


def test_blog_date_url():
    urls = docs_path_to_urls(
        "blog/posts/20250617_01.md",
        SITE,
        front_matter={
            "date": "2025-06-17",
            "slug": "quickly-set-uv-package-index-is-china-mirror",
        },
    )
    assert urls == [
        "https://uv.oaix.tech/blog/2025/06/17/quickly-set-uv-package-index-is-china-mirror/"
    ]
