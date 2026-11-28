from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8000"

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()

    page.goto(f"{BASE}/accounts/register/")
    page.fill('input[name="full_name"]', "Chat Tester")
    page.fill('input[name="email"]', "chattester@example.com")
    page.fill('input[name="username"]', "chattester")
    page.fill('input[name="password"]', "TestPass123")
    page.fill('input[name="confirm_password"]', "TestPass123")
    page.click('button[type="submit"]')
    page.wait_for_load_state("networkidle")

    page.fill('input[name="identifier"]', "chattester")
    page.fill('input[name="password"]', "TestPass123")
    page.click('button[type="submit"]')
    page.wait_for_load_state("networkidle")

    page.goto(f"{BASE}/chatbot/")
    page.wait_for_load_state("networkidle")
    page.fill('#chatInput', 'My dog has red itchy patches and is losing hair in a circular pattern. What could this indicate and what should I do?')
    page.click('#chatForm button[type="submit"]')
    page.wait_for_timeout(6000)
    page.screenshot(path="screenshots/chat_response.png", full_page=True)
    print("saved screenshots/chat_response.png")

    browser.close()
