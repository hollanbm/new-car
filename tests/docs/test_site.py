from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import unquote, urljoin, urlsplit

import pytest
from bs4 import BeautifulSoup
from playwright.sync_api import expect, sync_playwright


@pytest.fixture
def site(tmp_path):
    (tmp_path / "new-car").symlink_to(Path("site").resolve(), target_is_directory=True)
    handler = partial(SimpleHTTPRequestHandler, directory=tmp_path)
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/new-car/"
        finally:
            server.shutdown()
            thread.join()


def test_internal_links():
    root = Path("site")
    for page in root.rglob("index.html"):
        soup = BeautifulSoup(page.read_text(), "html.parser")
        for a in soup.select("a[href]"):
            url = urlsplit(
                urljoin(
                    "/new-car/" + str(page.parent.relative_to(root)) + "/", a["href"]
                )
            )
            if url.scheme or url.netloc:
                continue
            assert url.path.startswith("/new-car/"), (page, a)
            target = root / unquote(url.path.removeprefix("/new-car/"))
            if target.is_dir():
                target /= "index.html"
            assert target.is_file(), (page, a)
            if url.fragment:
                assert f'id="{unquote(url.fragment)}"' in target.read_text(), (page, a)


def test_browser(site):
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(color_scheme="light")
        page.set_default_timeout(5000)
        page.goto(site)
        page.locator('label[title="Switch to dark mode"]').click()
        expect(page.locator("body")).to_have_attribute("data-md-color-scheme", "slate")
        page.get_by_role("button", name="Search").click()
        report = next(
            p for p in Path("docs/investigations").glob("*.md") if p.stem != "index"
        )
        page.get_by_role("combobox", name="Search").fill(report.stem)
        expect(page.get_by_role("option").first).to_be_visible()
        page.set_viewport_size({"width": 390, "height": 844})
        page.goto(site)
        page.locator("article .cards a", has_text="Palisade").click()
        expect(page.locator("article h1")).to_contain_text("Palisade")
        expect(page.locator("article h2", has_text="Archive")).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator('article td a[href*="investigations/"]').first.click()
        expect(page.locator("article h1")).to_contain_text("Palisade")
        page.locator('article a[href*="models/Palisade"]').first.click()
        expect(page).to_have_url(site + "models/Palisade/")
        browser.close()
