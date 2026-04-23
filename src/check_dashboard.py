from __future__ import annotations

from contextlib import suppress
from pathlib import Path

try:
    from .project_support import DASHBOARD_PATH
except ImportError:
    from project_support import DASHBOARD_PATH


def _failure(code: str, detail: str):
    message = f"{code}: {detail}"
    print(message)
    return {"ok": False, "errors": [message], "title": None, "h1": None}


def check_dashboard(dashboard_path=DASHBOARD_PATH):
    dashboard_path = Path(dashboard_path)
    if not dashboard_path.exists():
        return _failure("dashboard_missing", f"{dashboard_path} does not exist")

    file_url = dashboard_path.resolve().as_uri()
    try:
        from playwright.sync_api import Error as PlaywrightError, sync_playwright
    except ImportError:
        return _failure("playwright_missing", "Playwright is not installed")

    try:
        with sync_playwright() as p:
            browser = None
            errors = []
            title = None
            h1_text = None

            try:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.on("console", lambda msg: errors.append(f"Console {msg.type}: {msg.text}"))
                page.on("pageerror", lambda err: errors.append(f"Page Error: {getattr(err, 'message', err)}"))

                print(f"Opening: {file_url}")
                try:
                    page.goto(file_url, wait_until="domcontentloaded", timeout=30000)
                    page.wait_for_selector("h1", timeout=10000)
                    title = page.title()
                    h1_text = page.inner_text("h1")
                    print(f"Dashboard Title: {title}")
                    print(f"H1 Text: {h1_text}")
                except Exception as exc:
                    errors.append(f"Page validation failed: {exc}")

                if errors:
                    print("\nErrors Found:")
                    for err in errors:
                        print(err)
                else:
                    print("\nNo console errors or page errors found.")

                return {"ok": not errors, "errors": errors, "title": title, "h1": h1_text}
            finally:
                if browser is not None:
                    with suppress(Exception):
                        browser.close()
    except (OSError, PermissionError, PlaywrightError) as exc:
        return _failure("playwright_launch_failed", str(exc))
    except Exception as exc:
        return _failure("dashboard_check_failed", str(exc))


if __name__ == "__main__":
    result = check_dashboard()
    raise SystemExit(0 if result["ok"] else 1)
