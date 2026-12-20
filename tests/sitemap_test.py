"""Tests related to theme's postprocess_html extension (which creates a sitemap)."""

from pathlib import Path

import sphinx
from sphinx.testing.util import SphinxTestApp

if sphinx.version_info < (7, 2):
    from sphinx.testing.path import path as SphinxPath  # type: ignore[import-not-found]
else:
    from pathlib import Path as SphinxPath  # type: ignore[assignment]

index_rst = """
The Test
========
"""


def test_create_sitemap(tmp_path: Path, immaterial_make_app):
    url = "https://example.com/test"
    app: SphinxTestApp = immaterial_make_app(
        extra_conf=f'html_theme_options = {{"site_url": "{url}"}}',
        files={"index.rst": index_rst},
    )
    app.build()
    assert not app._warning.getvalue()  # type: ignore[attr-defined]
    sitemap = tmp_path / "_build" / "html" / "sitemap.xml"
    assert sitemap.exists()
    sitemap_data = sitemap.read_text(encoding="utf-8")
    for doc in ["index", "genindex"]:
        assert f"{url}/{doc}.html" in sitemap_data


def test_incremental_sitemap(tmp_path: Path, make_app):
    (tmp_path / "conf.py").write_text(
        'extensions = ["sphinx_immaterial.postprocess_html"]\nhtml_theme = "basic"\n',
        encoding="utf-8",
    )
    (tmp_path / "index.rst").write_text(
        index_rst + "\n.. toctree::\n\n   first\n   second\n", encoding="utf-8"
    )
    for name in ("first", "second"):
        (tmp_path / f"{name}.rst").write_text(f"{name}\n======\n", encoding="utf-8")

    app: SphinxTestApp = make_app(srcdir=SphinxPath(str(tmp_path)))
    app.config.html_theme_options["site_url"] = "https://example.com/test/"
    app.build()
    sitemap = tmp_path / "_build" / "html" / "sitemap.xml"
    initial = sitemap.read_text(encoding="utf-8")
    assert "https://example.com/test/second.html" in initial

    first = sitemap.parent / "first.html"
    first.unlink()
    app.build()
    assert first.exists()
    rebuilt = sitemap.read_text(encoding="utf-8")
    for doc in ("first", "second", "index", "genindex", "search"):
        assert rebuilt.count(f"https://example.com/test/{doc}.html") == 1
