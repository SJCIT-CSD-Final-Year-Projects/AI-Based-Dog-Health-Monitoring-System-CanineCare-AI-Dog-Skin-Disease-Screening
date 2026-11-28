import sys
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8000"
OUT_DIR = "screenshots"


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for viewport_name, size in [("desktop", {"width": 1440, "height": 900}), ("mobile", {"width": 390, "height": 844})]:
            ctx = browser.new_context(viewport=size)
            page = ctx.new_page()

            # register
            page.goto(f"{BASE}/accounts/register/")
            page.fill('input[name="full_name"]', "Shot User")
            page.fill('input[name="email"]', f"shot_{viewport_name}@example.com")
            page.fill('input[name="username"]', f"shotuser_{viewport_name}")
            page.fill('input[name="password"]', "TestPass123")
            page.fill('input[name="confirm_password"]', "TestPass123")
            page.click('button[type="submit"]')
            page.wait_for_load_state("networkidle")

            # login
            page.fill('input[name="identifier"]', f"shotuser_{viewport_name}")
            page.fill('input[name="password"]', "TestPass123")
            page.click('button[type="submit"]')
            page.wait_for_load_state("networkidle")

            pages = ["", "dataset/", "training/", "predict/", "clinics/", "chatbot/"]
            for p_path in pages:
                page.goto(f"{BASE}/{p_path}")
                page.wait_for_load_state("networkidle")
                name = p_path.strip("/") or "home"
                page.screenshot(path=f"{OUT_DIR}/{viewport_name}_{name}.png", full_page=True)
                print(f"saved {OUT_DIR}/{viewport_name}_{name}.png")

            # predict with a real sample image to check the result layout
            page.goto(f"{BASE}/predict/")
            page.wait_for_load_state("networkidle")
            page.click('button[data-bs-target="#samplePane"]')
            page.click('.sample-trigger >> nth=0')
            page.click('#analyzeBtn')
            page.wait_for_load_state("networkidle")
            page.screenshot(path=f"{OUT_DIR}/{viewport_name}_predict_result.png", full_page=True)
            print(f"saved {OUT_DIR}/{viewport_name}_predict_result.png")

            # login page itself (unauthenticated)
            ctx2 = browser.new_context(viewport=size)
            page2 = ctx2.new_page()
            page2.goto(f"{BASE}/accounts/login/")
            page2.wait_for_load_state("networkidle")
            page2.screenshot(path=f"{OUT_DIR}/{viewport_name}_login.png", full_page=True)
            print(f"saved {OUT_DIR}/{viewport_name}_login.png")

            # intro/landing page (unauthenticated)
            page2.goto(f"{BASE}/")
            page2.wait_for_timeout(600)
            page2.screenshot(path=f"{OUT_DIR}/{viewport_name}_intro.png", full_page=True)
            print(f"saved {OUT_DIR}/{viewport_name}_intro.png")
            ctx2.close()

            ctx.close()
        browser.close()


if __name__ == "__main__":
    run()
