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
        results = page.get_by_role("listbox")
        expect(results.get_by_role("option").first).to_be_visible()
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


@pytest.mark.parametrize("path", ["", "models/Palisade/"])
def test_rankings(site, path):
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(color_scheme="dark")
        page.set_default_timeout(3000)
        page.goto(site + path)
        form = page.locator(".inventory-filters")
        rows = page.locator("article tbody tr")
        headers = page.locator("article th")
        original = rows.all_inner_texts()
        assert original and "Archived" not in "".join(original)
        expect(page.locator("th[aria-sort]")).to_have_text("Score")
        form.get_by_label("Availability").select_option("both")
        assert rows.count() > len(original)
        all_rows = rows.count()
        expect(form.locator("output")).to_have_text(f"{all_rows} listings")

        for column in headers.all():
            button = column.get_by_role("button")
            button.click()
            direction = column.get_attribute("aria-sort")
            button.click()
            assert {direction, column.get_attribute("aria-sort")} == {
                "ascending",
                "descending",
            }

        def numbers(header):
            index = headers.all_text_contents().index(header)
            return [
                int("".join(filter(str.isdigit, text)))
                for text in rows.locator(f"td:nth-child({index + 1})").all_inner_texts()
                if text != "—"
            ]

        mileage = page.get_by_role("button", name="Mileage")
        mileage.click()
        assert numbers("Mileage") == sorted(numbers("Mileage"))
        mileage.click()
        assert numbers("Mileage") == sorted(numbers("Mileage"), reverse=True)

        form.locator("summary").click()
        form.get_by_label("Model").select_option("Palisade")
        form.get_by_label("Verdict").select_option("Pass")
        form.get_by_label("Outstanding checks").select_option("verified")
        form.get_by_label("2024").check()
        form.get_by_label("2021").check()
        form.get_by_label("Min asking").fill("29000")
        form.get_by_label("Max asking").fill("38000")
        form.get_by_label("Min score").fill("40")
        form.get_by_label("Max mileage").fill("60000")
        form.get_by_role("button", name="$250").click()
        monthly = "Monthly Payment" if path else "Monthly"
        assert numbers(monthly) and max(numbers(monthly)) <= 250
        form.get_by_role("button", name="$500").click()
        assert max(numbers(monthly)) <= 500
        assert max(numbers("Mileage")) <= 60000
        assert min(numbers("Score")) >= 40
        assert all(
            "Pass" in row and "Archived" in row for row in rows.all_inner_texts()
        )
        filtered = rows.all_inner_texts()
        assert len(filtered) < all_rows
        assert page.url.count("year=") == 2
        page.reload()
        expect(form.locator("details")).to_have_attribute("open", "")
        assert rows.all_inner_texts() == filtered
        expect(page.locator("th[aria-sort]")).to_have_text("Mileage")

        search = form.get_by_label("Search listings")
        vin = rows.first.locator('a[href*="investigations/"]').get_attribute("href")
        search.fill(vin.rstrip("/").split("/")[-1].lower())
        expect(rows).to_have_count(1)
        expect(form.locator("output")).to_have_text("1 listing")
        search.fill("no-such-dealer")
        search.press("Enter")
        expect(rows).to_have_count(0)
        expect(form.locator("output")).to_contain_text("No matching")
        form.get_by_role("button", name="Reset filters").click()
        expect(page).to_have_url(site + path)
        assert rows.all_inner_texts() == original
        page.set_viewport_size({"width": 390, "height": 844})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.get_by_role("link", name="View archived listings").click()
        expect(rows).to_have_count(all_rows - len(original))
        assert all("Archived" in row for row in rows.all_inner_texts())
        browser.close()


def test_archive_and_empty_rankings(site):
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()

        archive = """
            <h2 id="archive">Archive</h2>
            <table><thead><tr><th>Make</th><th>Model</th><th>Trim</th><th>VIN</th>
            <th>Price</th><th>Offer</th><th>Findings</th><th>Seller</th>
            <th>Monthly</th><th>Score</th></tr></thead><tbody>
            <tr><td>Test</td><td>Example</td><td>A</td><td>—</td><td>—</td><td>—</td>
            <td><a href="#notes">— · Pass · Check VIN</a></td>
            <td>—</td><td>—</td><td>50*</td></tr></tbody></table>
        """

        # Keep edge cases independent of changes in the live inventory.
        def fixture_page(content):
            return f"""
                <article><h2 id="rankings">Rankings</h2>
                <p>No active listings.</p>{content}</article>
                <script src="inventory.js"></script>
            """

        def serve(route):
            content = "" if route.request.url.endswith("empty") else archive
            route.fulfill(body=fixture_page(content), content_type="text/html")

        page.route("**/empty", serve)
        page.goto(site + "empty")
        expect(page.get_by_text("No active listings.")).to_be_visible()
        page.route("**/archive?*", serve)
        page.goto(site + "archive?status=invalid&sort=invalid")
        expect(page.locator("output")).to_contain_text("No active listings")
        page.get_by_label("Availability").select_option("archived")
        expect(page.locator("article tbody tr").first).to_be_visible()
        page.locator(".inventory-filters summary").click()
        page.get_by_label("Outstanding checks").select_option("pending")
        rows = page.locator("article tbody tr")
        expect(rows.first).to_be_visible()
        assert all("*" in text for text in rows.all_inner_texts())

        for label in ["Min asking", "Max asking", "Max mileage", "Max monthly"]:
            field = page.get_by_label(label)
            field.fill("100")
            expect(rows).to_have_count(0)
            field.clear()
            expect(rows).to_have_count(1)

        static = browser.new_page(java_script_enabled=False)
        static.goto(site)
        expect(static.locator("article table")).to_have_count(2)
        archived = static.locator("article table").last.locator("tbody tr")
        expect(archived.first).to_be_visible()
        browser.close()
