from datetime import date, timedelta

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8000"
OUT = "doc_shots"

# Staff account used for the admin-portal screenshots (created with
# `manage.py createsuperuser` or by setting is_staff on an existing user).
ADMIN_USER = "clinicadmin"
ADMIN_PASS = "TestPass123"

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()

    # Intro / landing page (logged out)
    page.goto(f"{BASE}/")
    page.wait_for_timeout(700)
    page.screenshot(path=f"{OUT}/01_landing.png", full_page=True)

    # Register
    page.goto(f"{BASE}/accounts/register/")
    page.wait_for_timeout(300)
    page.screenshot(path=f"{OUT}/02_register.png", full_page=True)
    page.fill('input[name="full_name"]', "Doc Reviewer")
    page.fill('input[name="email"]', "docreviewer@example.com")
    page.fill('input[name="username"]', "docreviewer")
    page.fill('input[name="password"]', "TestPass123")
    page.fill('input[name="confirm_password"]', "TestPass123")
    page.click('button[type="submit"]')
    page.wait_for_load_state("networkidle")

    # Login
    page.goto(f"{BASE}/accounts/login/")
    page.wait_for_timeout(300)
    page.screenshot(path=f"{OUT}/03_login.png", full_page=True)

    # Login - admin mode (Admin tab selected)
    page.click('.ccai-role-tab[data-role="admin"]')
    page.wait_for_timeout(400)
    page.screenshot(path=f"{OUT}/03b_login_admin.png", full_page=True)
    page.click('.ccai-role-tab[data-role="user"]')
    page.wait_for_timeout(300)

    page.fill('input[name="identifier"]', "docreviewer")
    page.fill('input[name="password"]', "TestPass123")
    page.click('button[type="submit"]')
    page.wait_for_load_state("networkidle")

    # Dashboard
    page.wait_for_timeout(700)
    page.screenshot(path=f"{OUT}/04_dashboard.png", full_page=True)

    # Dataset
    page.goto(f"{BASE}/dataset/")
    page.wait_for_timeout(500)
    page.screenshot(path=f"{OUT}/05_dataset.png", full_page=True)

    # Detect Disease - empty
    page.goto(f"{BASE}/predict/")
    page.wait_for_timeout(700)
    page.screenshot(path=f"{OUT}/06_detect_empty.png", full_page=True)

    # Detect Disease - result
    page.click('button[data-bs-target="#samplePane"]')
    page.click('.sample-trigger >> nth=8')
    page.click('#analyzeBtn')
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(500)
    page.screenshot(path=f"{OUT}/07_detect_result.png", full_page=True)

    # Clinics
    page.goto(f"{BASE}/clinics/")
    page.wait_for_timeout(700)
    page.screenshot(path=f"{OUT}/08_clinics.png", full_page=True)

    # Chatbot
    page.goto(f"{BASE}/chatbot/")
    page.wait_for_timeout(500)
    page.screenshot(path=f"{OUT}/09_chatbot.png", full_page=True)

    # ---- Consultation feature (pet-owner side) ----
    # Re-run a screening first so the booking form is pre-filled from the prediction.
    page.goto(f"{BASE}/predict/")
    page.click('button[data-bs-target="#samplePane"]')
    page.wait_for_timeout(300)
    page.click('.sample-trigger >> nth=8')
    page.click('#analyzeBtn')
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(500)

    page.goto(f"{BASE}/consult/")
    page.wait_for_timeout(600)
    page.screenshot(path=f"{OUT}/10_doctor_list.png", full_page=True)

    page.goto(f"{BASE}/consult/?experience=15&sort=fee")
    page.wait_for_timeout(500)
    page.screenshot(path=f"{OUT}/11_doctor_list_filtered.png", full_page=True)

    doctor_id = page.get_attribute('a[href*="/consult/doctor/"]', "href").split("/")[3]
    page.goto(f"{BASE}/consult/doctor/{doctor_id}/book/")
    page.wait_for_timeout(600)
    page.screenshot(path=f"{OUT}/12_booking_prefilled.png", full_page=True)

    page.fill('input[name="pet_name"]', "Bruno")
    page.fill('input[name="pet_breed"]', "Labrador Retriever")
    page.fill('input[name="pet_age"]', "3 years")
    page.fill('input[name="contact_phone"]', "+91 98765 43210")
    page.fill('input[name="preferred_date"]', (date.today() + timedelta(days=2)).isoformat())
    page.fill('input[name="preferred_time"]', "11:30")
    page.fill('textarea[name="notes"]', "Patches started about two weeks ago.")
    page.click('button[type="submit"]')
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(500)
    page.screenshot(path=f"{OUT}/13_my_bookings.png", full_page=True)

    # ---- Admin portal (staff side) ----
    actx = browser.new_context(viewport={"width": 1440, "height": 900})
    apage = actx.new_page()
    apage.goto(f"{BASE}/accounts/login/?role=admin")
    apage.wait_for_timeout(400)
    apage.fill('input[name="identifier"]', ADMIN_USER)
    apage.fill('input[name="password"]', ADMIN_PASS)
    apage.click('button[type="submit"]')
    apage.wait_for_load_state("networkidle")
    apage.wait_for_timeout(700)
    apage.screenshot(path=f"{OUT}/14_admin_dashboard.png", full_page=True)

    apage.goto(f"{BASE}/manage/consultations/")
    apage.wait_for_timeout(500)
    apage.screenshot(path=f"{OUT}/15_admin_consultations.png", full_page=True)

    apage.click('table a.btn >> nth=0')  # the first row's "Open" button
    apage.wait_for_load_state("networkidle")
    apage.wait_for_timeout(500)
    apage.screenshot(path=f"{OUT}/16_admin_consultation_detail.png", full_page=True)

    apage.goto(f"{BASE}/manage/doctors/")
    apage.wait_for_timeout(500)
    apage.screenshot(path=f"{OUT}/17_admin_doctors.png", full_page=True)

    apage.goto(f"{BASE}/manage/doctors/add/")
    apage.wait_for_timeout(500)
    apage.screenshot(path=f"{OUT}/18_admin_doctor_form.png", full_page=True)

    browser.close()
print("done")
