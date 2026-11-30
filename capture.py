
from playwright.sync_api import sync_playwright
from pathlib import Path
import re

folder = Path("screenshots")
folder.mkdir(exist_ok=True)

with sync_playwright() as p:

    browser = p.chromium.launch(
        headless=True,
        args=["--no-sandbox"]
    )

    page = browser.new_page(
        viewport={"width": 1920, "height": 1080},
        device_scale_factor=1
    )

    page.set_default_timeout(300000)

    page.goto(
        "http://127.0.0.1:8502",
        wait_until="domcontentloaded"
    )

    navigation = page.locator(
        '[data-testid="stSidebar"] '
        '[data-testid="stRadio"] label'
    )

    navigation.first.wait_for(
        state="visible",
        timeout=300000
    )

    def wait_ready():
        page.wait_for_function("""
            () => {
                const radios = document.querySelectorAll(
                    '[data-testid="stSidebar"] input[type="radio"]'
                );
                return radios.length > 0 &&
                    Array.from(radios).every(r => !r.disabled);
            }
        """, timeout=300000)

        page.wait_for_timeout(3000)

    names = [
        "Overview",
        "Airlines & airports",
        "Delay causes",
        "Prediction studio",
        "SQL lab",
        "Data explorer"
    ]

    for i, name in enumerate(names):

        try:
            print("Loading:", name, flush=True)

            wait_ready()

            navigation.filter(
                has_text=name
            ).first.click(timeout=300000)

            page.wait_for_timeout(3000)
            wait_ready()

            if name == "Prediction studio":

                page.get_by_role(
                    "button",
                    name="Train / load model"
                ).click()

                page.get_by_text(
                    "Estimated probability of arrival delay",
                    exact=False
                ).first.wait_for(
                    state="visible",
                    timeout=300000
                )

            if name == "SQL lab":

                page.get_by_role(
                    "button",
                    name="Execute query"
                ).click()

                page.get_by_role(
                    "button",
                    name="Download result"
                ).wait_for(
                    state="visible",
                    timeout=300000
                )

            wait_ready()

            errors = page.locator(
                '[data-testid="stException"]'
            )

            if errors.count():
                raise RuntimeError(
                    errors.first.inner_text()
                )

            safe = re.sub(
                r"[^a-zA-Z0-9]+", "_", name
            )

            page.screenshot(
                path=str(folder / f"{i+1:02d}_{safe}.png"),
                full_page=True,
                timeout=120000
            )

            print("Captured:", name, flush=True)

        except Exception as e:
            print("Failed:", name, str(e), flush=True)

    browser.close()

print("Screenshot capture finished!")
