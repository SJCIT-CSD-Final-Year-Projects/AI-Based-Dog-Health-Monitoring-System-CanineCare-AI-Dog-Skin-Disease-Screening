# -*- coding: utf-8 -*-
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SHOTS = "doc_shots"
TEAL = RGBColor(0x0F, 0x76, 0x6E)
DARK = RGBColor(0x1F, 0x29, 0x37)

doc = Document()

# ---- base style ----
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)
style.font.color.rgb = DARK


def set_cell_shading(cell, hex_color):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    cell._tc.get_or_add_tcPr().append(shd)


def h1(text):
    p = doc.add_heading(text, level=1)
    for run in p.runs:
        run.font.color.rgb = TEAL
    return p


def h2(text):
    p = doc.add_heading(text, level=2)
    for run in p.runs:
        run.font.color.rgb = TEAL
    return p


def body(text, bold=False, size=11):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    return p


def bullets(items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(item)


def numbered(items):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.add_run(item)


def add_image(path, width=6.3, caption=None):
    if os.path.exists(path):
        doc.add_picture(path, width=Inches(width))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        if caption:
            cap = doc.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = cap.add_run(caption)
            r.italic = True
            r.font.size = Pt(9.5)
    else:
        body(f"[Missing image: {path}]")


def make_table(headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Light Grid Accent 1"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = table.rows[0].cells
    for i, htext in enumerate(headers):
        hdr[i].text = str(htext)
        for p in hdr[i].paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_shading(hdr[i], "0F766E")
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
    return table


# =========================================================
# Title page
# =========================================================
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run("CanineCare AI")
r.font.size = Pt(30)
r.bold = True
r.font.color.rgb = TEAL

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run("AI-Powered Dog Skin Disease Detection - Project Documentation")
r.font.size = Pt(14)
r.italic = True

doc.add_paragraph()
info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
info.add_run("A transfer-learning computer-vision model integrated into a full Django web\n"
             "application for real-time dog skin disease screening.").italic = True

doc.add_page_break()

# =========================================================
# 1. Algorithms Used
# =========================================================
h1("1. Algorithms Used")

h2("1.1 Image Classification (Transfer Learning)")
body("Four convolutional neural network architectures were trained and compared for "
     "multi-class dog skin disease classification (6 classes):")
bullets([
    "MobileNetV2 - baseline, frozen ImageNet backbone + new linear classifier head",
    "ResNet50 - baseline, frozen ImageNet backbone + new linear classifier head",
    "EfficientNetB0 - baseline, frozen ImageNet backbone + new linear classifier head",
    "CanineDermaNet (Proposed Model) - MobileNetV2 backbone with the last 2 inverted-"
    "residual blocks fine-tuned, plus a custom Global Average Pooling -> Dropout -> "
    "Dense(128) -> BatchNorm -> ReLU -> Dropout -> Dense(6) classification head",
])

h2("1.2 Training Techniques (CanineDermaNet)")
bullets([
    "Transfer learning with partial fine-tuning (last 2 backbone blocks unfrozen)",
    "Differential learning rates: 1e-4 for backbone, 1e-3 for the new head (AdamW optimizer)",
    "Cosine annealing learning-rate schedule",
    "Class-weighted, label-smoothed cross-entropy loss (to counter ~3.4:1 class imbalance)",
    "Data augmentation: random horizontal flip, random rotation, colour jitter",
    "Early stopping (patience = 8 epochs) with best-validation-accuracy checkpointing",
])

h2("1.3 Supporting Algorithms")
bullets([
    "Softmax activation for class-probability outputs (confidence score, Top-3 predictions)",
    "Reverse geocoding (Geoapify) - resolves GPS coordinates to a readable address",
    "Large Language Model inference (Google Gemini) - domain-restricted chatbot responses",
])

# =========================================================
# 2. Final Concluded Model
# =========================================================
h1("2. Final Concluded Model (After Comparing All 4)")
body("All 4 models were trained on the identical dataset split, image size (224x224), and "
     "evaluation procedure. Actual measured test-set results:")

make_table(
    ["Model", "Accuracy", "Precision", "Recall", "F1-score", "Params"],
    [
        ["MobileNetV2 (baseline)", "80.37%", "77.13%", "76.66%", "76.49%", "2.23M"],
        ["ResNet50 (baseline)", "87.76%", "85.54%", "84.70%", "84.91%", "23.52M"],
        ["EfficientNetB0 (baseline)", "85.45%", "82.52%", "80.61%", "81.01%", "4.02M"],
        ["CanineDermaNet (Proposed)", "93.76%", "92.04%", "93.93%", "92.82%", "2.39M"],
    ],
)
doc.add_paragraph()
body("Conclusion: CanineDermaNet, the proposed model, was selected as the final model.",
     bold=True)
bullets([
    "Highest accuracy, precision, recall and F1-score of all 4 candidates",
    "Only ~2.39M parameters - about 10x smaller than ResNet50, the closest competitor",
    "Lowest measured inference latency (11.06 ms/image on GPU, batch=1)",
    "Best accuracy-to-size trade-off, making it suitable for a responsive web application",
])
h2("2.1 Model Name: CanineDermaNet")
body("The proposed model is named CanineDermaNet (CD-Net) - the canine dermatology network.")
body(
    "CanineDermaNet is a lightweight, domain-adapted convolutional network built for dog skin "
    "disease screening. It keeps a MobileNetV2 ImageNet backbone but unfreezes the last two "
    "inverted-residual blocks, so it relearns fine-grained skin texture, lesion colour and "
    "coat-pattern cues instead of generic object features. A custom head - global average "
    "pooling, dropout, a 128-unit dense layer, batch normalisation, ReLU, dropout, a six-way "
    "output - regularises training on a small dataset. Differential learning rates, cosine "
    "annealing and a class-weighted, label-smoothed loss counter the 3.4:1 class imbalance. It "
    "reaches 93.76% test accuracy with 2.39M parameters and 11.06 ms inference, small enough to "
    "run inside the Django process."
)
doc.add_paragraph()
add_image(f"{SHOTS}/../../results/plots/confusion_matrix.png", width=4.8,
          caption="Figure: Confusion matrix of CanineDermaNet on the held-out test set.")
add_image(f"{SHOTS}/../../results/plots/proposed_model_curves.png", width=6.0,
          caption="Figure: CanineDermaNet training/validation accuracy and loss curves.")

# =========================================================
# 4. Frontend, UI and Web Application Technologies
# =========================================================
h1("3. Frontend, UI and Web Application Technologies Used")
make_table(
    ["Layer", "Technology"],
    [
        ["Backend framework", "Django 6 (Python)"],
        ["Database", "SQLite3"],
        ["Markup / styling", "HTML5, CSS3 (custom design system)"],
        ["CSS framework", "Bootstrap 5"],
        ["Icons", "Bootstrap Icons"],
        ["Client-side logic", "Vanilla JavaScript (fetch/AJAX, no SPA framework)"],
        ["3D graphics", "Three.js (WebGL)"],
        ["Charts", "Chart.js"],
        ["ML runtime", "PyTorch + Torchvision"],
        ["Fonts", "Google Fonts (Plus Jakarta Sans)"],
    ],
)

# =========================================================
# 5. APIs Used
# =========================================================
h1("4. APIs Used")
make_table(
    ["API", "Purpose"],
    [
        ["Google Gemini API", "Domain-restricted AI chatbot for pet health questions"],
        ["Geoapify Reverse Geocoding API", "Converts GPS coordinates to a readable address"],
        ["Browser Geolocation API", "Reads the user's current device location (client-side)"],
        ["Google Maps (URL scheme)", "Opens a maps search centred on nearby pet clinics"],
        ["Internal REST/JSON endpoints", "Django views used as JSON APIs for prediction, "
         "location resolution and chat (AJAX, CSRF-protected)"],
    ],
)
body("All external API keys are read from a local .env file at runtime and are never "
     "hard-coded in source code.")

# =========================================================
# 6. Frontend-Backend-UI-ML Connection
# =========================================================
h1("5. How the Frontend, Backend, UI and ML Model Connect")
numbered([
    "The browser (HTML/CSS/JS templates rendered by Django) sends a request - either a "
    "normal page load or an AJAX/fetch call (image upload, chat message, location).",
    "Django's URL router dispatches the request to the matching app's view "
    "(accounts / dashboard / prediction / chatbot / clinics / consultations).",
    "The view executes the needed logic: authentication check, database read/write "
    "(SQLite3), or a call into a service module.",
    "For disease detection: prediction/model_service.py loads the trained PyTorch "
    "CanineDermaNet once (cached in memory) and runs inference on the uploaded/sample "
    "image, returning class probabilities.",
    "For the chatbot: chatbot/gemini_service.py sends the user's message plus a "
    "domain-restricting system prompt to the Gemini API and returns the reply.",
    "For clinics: clinics/geoapify_service.py resolves the browser's GPS coordinates to "
    "an address via Geoapify, and a Google Maps link is built and returned.",
    "For consultations: the prediction view stores the screening result in the user's "
    "session, so the booking form served by the consultations app opens pre-filled with the "
    "predicted class, confidence, severity and symptom list; the submitted booking is saved "
    "to SQLite3 and immediately raises a highlighted notification in the admin portal.",
    "The view renders a Django template (HTML) or returns JSON, which the browser "
    "displays - updating the DOM directly for AJAX flows (no full page reload).",
])
add_image(f"{SHOTS}/architecture_diagram.png", width=6.3,
          caption="Figure: End-to-end architecture connecting client, Django backend, ML model and external APIs.")

# =========================================================
# 7. Architecture Diagram (already shown above, add section pointer)
# =========================================================
h1("6. Architecture Diagram")
body("See Figure above (Section 5) for the full system architecture diagram, showing the "
     "client browser, Django web server, the six Django apps, the PyTorch model service, "
     "SQLite3, and the external Gemini / Geoapify APIs.")

# =========================================================
# 8. Gantt Chart
# =========================================================
h1("7. Project Timeline (Gantt Chart)")
add_image(f"{SHOTS}/gantt_chart.png", width=6.5)

# =========================================================
# 9. Complete Pipeline
# =========================================================
h1("8. Complete Pipeline of the Project")
h2("Stage 1 - Data & Model")
numbered([
    "Dataset analysis: folder structure, class counts, image sizes, corrupted-image check "
    "(6 classes, 4,315 images, 640x640, 0 corrupted)",
    "Data preparation: resize to 224x224, ImageNet normalization, train-time augmentation "
    "(flip, rotation, colour jitter)",
    "Train 3 baseline models (MobileNetV2, ResNet50, EfficientNetB0) - frozen backbone + "
    "linear head",
    "Design and train CanineDermaNet (the proposed model) - partial fine-tuning + custom "
    "head + class-"
    "weighted loss + cosine schedule",
    "Evaluate all 4 models on the same held-out test set; compare accuracy, precision, "
    "recall, F1, parameters, latency",
    "Save the best (CanineDermaNet) model weights, class names, and all metrics/plots for "
    "reuse",
])
h2("Stage 2 - Web Application")
numbered([
    "Django project scaffolding: 6 apps (accounts, dashboard, prediction, chatbot, clinics, consultations)",
    "Authentication: registration, login/logout, hashed passwords (Django auth + SQLite3)",
    "Dashboard: real dataset/model statistics, quick actions, 3D animated header",
    "Detect Disease page: upload or pick a sample image -> PyTorch inference -> confidence, "
    "Top-3 predictions, severity, and a full care/prevention/treatment report",
    "Pet Clinics page: browser geolocation -> Geoapify reverse geocoding -> Google Maps "
    "link to nearby clinics, with a 3D globe/pin animation",
    "AI Assistant page: domain-restricted chatbot backed by the Gemini API",
    "UI/UX pass: responsive layout, Bootstrap 5, Three.js 3D animations, consistent design "
    "system",
])
h2("Stage 3 - Doctor Consultation Module and Admin Portal")
numbered([
    "Add a sixth Django app (consultations) with two models: Doctor (profile, "
    "specialization, experience, place, fee, availability) and Consultation (booking + the "
    "carried-over AI screening result)",
    "Extend the sign-in page into two modes - Pet Owner and Admin - with a staff-only check "
    "on the admin mode",
    "Build the staff admin portal at /manage/ for doctor management and consultation review",
    "Build the user-facing doctor directory at /consult/, filterable by experience and place",
    "Wire the screening result into the booking form, so predicted labels and disease "
    "information are pre-filled by default",
    "Add the highlighted consultation notification to the admin portal (banner, navbar bell "
    "badge, and highlighted rows)",
])

# =========================================================
# 9b. Admin Portal and Consultation Module (update)
# =========================================================
h1("9. Update: Doctor Consultation Module and Admin Portal")
body("This module was added after the first release. It connects the AI screening result to "
     "a real veterinary consultation, and gives clinic staff a portal to manage the doctors "
     "and the bookings those screenings generate.")

h2("9.1 Two-Mode Login")
body("The sign-in page now offers two modes, switched by the Pet Owner / Admin tabs on the "
     "sign-in card:")
bullets([
    "Pet Owner - the normal account login, landing on the user dashboard",
    "Admin - the same credentials, but the account must additionally have staff rights; a "
    "valid non-staff account is refused with a clear message and is not signed in",
    "A successful admin sign-in lands on the admin portal (/manage/) instead of the "
    "dashboard, and any ?next= target is honoured (same-site targets only)",
    "Opening any /manage/ page while signed out redirects to the login page with the Admin "
    "tab already selected",
])

h2("9.2 Admin Portal (/manage/, staff only)")
bullets([
    "Overview - doctor and consultation counts, status breakdown, and most-booked doctors",
    "Doctors - add, edit, hide/show and delete doctor profiles; a doctor with existing "
    "consultations is protected from deletion and can only be deactivated",
    "Consultations - every booking, filterable by status, keyword and unread-only, with a "
    "detail page to set the status and write a reply the pet owner sees",
    "Highlighted notification - a highlighted banner, a navbar bell badge and pulsing row "
    "markers appear whenever a consultation is waiting for review; opening a request clears "
    "its own notification, and a user cancelling a booking raises it again",
])

h2("9.3 Doctor Directory and Booking (User Side)")
bullets([
    "Doctors are listed with photo/initials, specialization, qualification, years of "
    "experience, clinic and place, availability window, languages and consultation fee",
    "Users filter the directory by years of experience (5+/10+/15+) and by place (city), "
    "plus consultation mode, keyword search, and sorting by experience, fee or name",
    "The booking form defaults to the AI screening result: the predicted class, its display "
    "name, confidence, severity, description and symptom list are carried from the "
    "prediction into the form, and the user may override the condition before submitting",
    "My Bookings tracks each request (pending / confirmed / completed / cancelled), shows "
    "the clinic's reply, and allows cancellation",
])

h2("9.4 Data Model")
make_table(
    ["Model", "Key fields"],
    [
        ["Doctor", "full name, specialization, qualification, experience_years, clinic, "
                   "city, address, consultation mode, fee, languages, availability window, "
                   "phone, email, photo, bio, is_active"],
        ["Consultation", "user, doctor, owner and pet details, predicted_disease, "
                         "predicted_display_name, predicted_confidence, predicted_severity, "
                         "disease_summary, symptoms_noted, preferred date/time, mode, "
                         "status, admin_response, is_seen_by_admin"],
    ],
)
body("The predicted_* fields are what make the booking clinically useful: the doctor and the "
     "admin see exactly what CanineDermaNet reported, alongside the owner's own notes.")

# =========================================================
# 10. Screenshots
# =========================================================
h1("10. Screenshots")

shots = [
    ("01_landing.png", "Landing page (logged out) - product intro with 3D paw animation"),
    ("02_register.png", "Registration page"),
    ("03_login.png", "Login page - Pet Owner mode"),
    ("03b_login_admin.png", "Login page - Admin mode (staff sign-in to the admin portal)"),
    ("04_dashboard.png", "Dashboard - live stats, quick actions, 3D animated header"),
    ("05_dataset.png", "Dataset overview page - real class distribution and samples"),
    ("06_detect_empty.png", "Detect Disease page - upload/sample interface with 3D scanner"),
    ("07_detect_result.png", "Detect Disease - AI screening result and health report"),
    ("08_clinics.png", "Pet Clinics page - location detection with 3D globe animation"),
    ("09_chatbot.png", "AI Assistant chatbot page"),
    ("10_doctor_list.png", "Consult a Vet - doctor directory with the latest screening "
                           "carried over"),
    ("11_doctor_list_filtered.png", "Doctor directory filtered by experience (15+ years) and "
                                    "sorted by fee"),
    ("12_booking_prefilled.png", "Booking form pre-filled from the AI screening result"),
    ("13_my_bookings.png", "My Bookings - consultation status tracking for the pet owner"),
    ("14_admin_dashboard.png", "Admin portal overview with the highlighted consultation "
                               "notification"),
    ("15_admin_consultations.png", "Admin portal - all consultation requests, unread ones "
                                   "highlighted"),
    ("16_admin_consultation_detail.png", "Admin portal - consultation detail with the "
                                         "carried-over screening result"),
    ("17_admin_doctors.png", "Admin portal - doctor profile management"),
    ("18_admin_doctor_form.png", "Admin portal - add / edit a doctor profile"),
]
for fname, caption in shots:
    add_image(f"{SHOTS}/{fname}", width=6.3, caption=caption)
    doc.add_paragraph()

# =========================================================
# 11. Framework
# =========================================================
h1("11. Framework Used - How It Works and Why")

h2("Backend Framework: Django (Python)")
body("How it works:")
bullets([
    "Follows the MVT pattern (Model - View - Template): Models define the database "
    "schema, Views contain the request-handling logic, Templates render the HTML",
    "A central URL router (urls.py) maps incoming URLs to view functions",
    "Built-in ORM talks to SQLite3 without writing raw SQL",
    "Built-in authentication system handles registration, login, password hashing and "
    "sessions out of the box",
])
body("Why Django (and not Flask/FastAPI/Node):")
bullets([
    "Batteries-included: authentication, ORM, admin panel, and CSRF protection are all "
    "built in, reducing boilerplate for a multi-page app with user accounts",
    "Clean separation into apps (accounts, dashboard, prediction, chatbot, clinics) keeps "
    "each feature isolated and easy to maintain - well suited to this project's six "
    "distinct features",
    "Native Python integration - the PyTorch model loads and runs inside the same process "
    "as the web server, with no extra service or language bridge required",
    "Mature, well-documented, and a standard choice for Python-based ML-backed web apps",
])

h2("ML Framework: PyTorch")
body("How it works: PyTorch represents a neural network as a graph of tensor operations, "
     "computes gradients automatically (autograd) during training, and runs the same model "
     "for both training and inference. Pretrained ImageNet weights (via torchvision) provide "
     "the starting point for transfer learning.")
body("Why PyTorch (and not TensorFlow/Keras): PyTorch's imperative, Python-native style made "
     "it straightforward to customize CanineDermaNet's architecture and training loop "
     "(differential learning rates, custom scheduler, class-weighted loss), and its tight "
     "integration with Django's Python runtime avoids any cross-framework serving overhead.")

h2("Frontend: Bootstrap 5 + Vanilla JavaScript")
body("Why: Bootstrap 5 gives a consistent, responsive grid and component library without a "
     "heavy build step; plain JavaScript with fetch/AJAX was enough for this app's dynamic "
     "needs (live predictions, chat, location lookup) without the added complexity of a full "
     "SPA framework (React/Vue) for a primarily server-rendered, multi-page Django app.")

doc.save("CanineCareAI_Project_Documentation.docx")
print("Saved CanineCareAI_Project_Documentation.docx")
