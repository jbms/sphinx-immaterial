"""Tests that unsupported language tags fall back to an available translation."""

import pytest
from sphinx.testing.util import SphinxTestApp

index_rst = """
The Test
========
"""


@pytest.mark.parametrize(
    "language,expected_html_lang",
    [
        ("en_US", "en"),
        ("zh_CN", "zh"),
        ("zh_TW", "zh-TW"),
        ("xx", "en"),
    ],
)
def test_language_fallback(language: str, expected_html_lang: str, immaterial_make_app):
    app: SphinxTestApp = immaterial_make_app(
        extra_conf=f"\nlanguage = {language!r}\n",
        files={"index.rst": index_rst},
        buildername="html",
    )
    app.build()
    html = (app.outdir / "index.html").read_text(encoding="utf-8")
    assert f'<html lang="{expected_html_lang}"' in html
