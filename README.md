# OpenCart Playwright Automation Suite (Python + Pytest, Page Object Model)

End-to-end automation for an open-source e-commerce platform (OpenCart):
registration, login/logout, product search, cart management and multi-step checkout.
Data-driven tests, parallel execution, and a GitHub Actions pipeline that runs on every pull request.

Target app: OpenCart 3.x demo at https://naveenautomationlabs.com/opencart (change in config/config.json
or with the BASE_URL environment variable; any OpenCart 3.x store with the default theme works).

## Setup (once)
    python -m venv venv
    venv\Scripts\activate            (Mac/Linux: source venv/bin/activate)
    pip install -r requirements.txt
    playwright install chromium

## Step 1: verify the selectors against the live site (run this FIRST)
    python -m tools.check_locators
Every line should say OK. A MISSING line means the site changed: fix that one selector in pages/.

## Run the tests
    pytest -m smoke --headed --slowmo 400          # watch the key tests run
    pytest                                          # everything, headless
    pytest -n auto                                  # in parallel (one worker per CPU core)
    pytest -m "smoke or regression" -n 2            # what the pull-request pipeline runs
    pytest -m e2e                                   # long checkout journeys
    pytest tests/test_cart.py -k quantity -v        # one test by name
    pytest --html=report.html --self-contained-html # HTML report

On failure you automatically get a screenshot and a trace in test-results/.
Open a trace:  playwright show-trace test-results/<test-folder>/trace.zip

## Project structure
    config/config.json        base URL, password, timeouts, block_images switch
    data/*.json               test data (search terms, invalid logins, validation cases, address)
    pages/                    Page Objects: locators + actions, one class per page
      base_page.py            shared: open by route, header search, header cart, error messages
      register_page.py  login_page.py  account_page.py  search_results_page.py
      product_page.py  cart_page.py  checkout_page.py  order_success_page.py
    tests/
      conftest.py             fixtures: registered_user (session), logged_in_page, tuned `page`
      test_registration.py  test_login.py  test_search.py  test_cart.py  test_checkout.py
    utils/                    config loader, JSON loader, unique-user factory
    tools/check_locators.py   health check for selectors
    .github/workflows/playwright.yml   CI on every pull request
    pytest.ini                markers, screenshot/trace settings, live logging

## How it works (short version)
1. Tests never contain selectors. They call page-object methods (RegisterPage.register(...)).
2. conftest.py registers ONE real user per worker, saves the logged-in browser state, and reuses
   it for every logged-in test: no repeated UI logins (a big speed-up).
3. Images and fonts are blocked so pages load faster.
4. Test data lives in JSON and is fed to tests with @pytest.mark.parametrize (data-driven).
5. Each test uses a fresh browser context, so tests are independent and can run in parallel.
6. The GitHub Actions workflow installs the browser, runs smoke + regression in parallel on every
   pull request, and uploads the HTML report, screenshots and traces as artifacts.

## If something fails on your first run
- Selector problems: run `python -m tools.check_locators`, then use `playwright codegen <url>` to find the new one.
- The checkout is the most fragile part (AJAX accordion). Run it alone, headed:
      pytest tests/test_checkout.py --headed --slowmo 800 -k guest
- Demo sites are shared and sometimes slow or down. Retry later, or run your own OpenCart locally
  and point BASE_URL at it.


# Title
## Title
![CI](https://github.com/KaustubhiAgrawal/opencart-playwright-automation/actions/workflows/playwright.yml/badge.svg)