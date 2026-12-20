import multiprocessing
import os
from typing import Any, cast
from xml.etree import ElementTree

import docutils.nodes
import sphinx.application
import sphinx.builders.html
import sphinx.util.console


def add_html_link(
    app: sphinx.application.Sphinx,
    pagename: str,
    templatename: str,
    context: dict,
    doctree: docutils.nodes.Node,
):
    """As each page is built, collect page names for the sitemap"""
    if app.config["html_theme_options"].get("site_url", ""):
        cast(Any, app).sitemap_pages.append(pagename)


def create_sitemap(app: sphinx.application.Sphinx, exception):
    """Generates the sitemap.xml from the collected HTML page links"""
    base_url = app.config["html_theme_options"].get("site_url", "")
    pages = cast(Any, app).sitemap_pages
    if not base_url or exception is not None or not pages:
        return

    builder = app.builder
    assert isinstance(builder, sphinx.builders.html.StandaloneHTMLBuilder)
    if not base_url.endswith("/"):
        base_url += "/"

    # Unchanged documents don't emit html-page-context. Only include those
    # already built, since a targeted build may have read more than it wrote.
    names = pages[:]
    pages[:] = []
    names.extend(
        name
        for name in sorted(app.env.all_docs.keys() - set(names))
        if os.path.isfile(builder.get_outfilename(name))
    )
    filename = str(app.outdir) + "/sitemap.xml"
    print(
        "Generating sitemap for {0} pages in {1}".format(
            len(names), sphinx.util.console.colorize("blue", filename)
        )
    )

    root = ElementTree.Element("urlset")
    root.set("xmlns", "http://www.sitemaps.org/schemas/sitemap/0.9")

    for name in names:
        url = ElementTree.SubElement(root, "url")
        link = base_url + builder.get_target_uri(name)
        ElementTree.SubElement(url, "loc").text = link

    ElementTree.ElementTree(root).write(filename)


def setup(app: sphinx.application.Sphinx):
    app.connect("html-page-context", add_html_link)
    app.connect("build-finished", create_sitemap)
    manager = multiprocessing.Manager()
    cast(Any, app).sitemap_pages = manager.list()
    setattr(app, "multiprocess_manager", manager)
    return {
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
