import re

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage
from pages.search_results_page import SearchResultsPage
from utils.data_loader import load_json

SEARCH_CASES = load_json("search_data.json")


@pytest.mark.smoke
@pytest.mark.parametrize("case", SEARCH_CASES, ids=[c["term"] for c in SEARCH_CASES])
def test_search_finds_expected_product(page, case):
    HomePage(page).open().search(case["term"])
    results = SearchResultsPage(page)

    expect(page).to_have_url(re.compile("route=product/search"))
    names = results.product_names()
    assert names, f"No products returned for {case['term']!r}"
    assert any(case["expected"].lower() in n.lower() for n in names), f"{case['expected']!r} not in {names}"


@pytest.mark.regression
def test_search_with_unknown_term_shows_no_results_message(page):
    HomePage(page).open().search("zzzqqqxxx")
    results = SearchResultsPage(page)

    expect(results.no_results_message).to_be_visible()
    assert results.product_names() == []


@pytest.mark.regression
def test_open_product_details_from_results(page):
    SearchResultsPage(page).open(search="iPhone")
    results = SearchResultsPage(page)
    results.open_product("iPhone")

    expect(page.locator("#content h1")).to_have_text("iPhone")
