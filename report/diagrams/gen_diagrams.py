"""Generates all report diagrams as PNG files using matplotlib.
Run: python gen_diagrams.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
from matplotlib.lines import Line2D

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

# --- palette -----------------------------------------------------------
BLUE = "#2563eb"
BLUE_LIGHT = "#dbeafe"
SLATE = "#334155"
SLATE_LIGHT = "#f1f5f9"
SLATE_BORDER = "#cbd5e1"
GREEN = "#16a34a"
GREEN_LIGHT = "#dcfce7"
AMBER = "#d97706"
AMBER_LIGHT = "#fef3c7"
WHITE = "#ffffff"
TEXT_DARK = "#1e293b"

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["font.size"] = 10.5


def new_fig(w, h):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    ax.invert_yaxis()
    return fig, ax


def box(ax, x, y, w, h, text, facecolor=WHITE, edgecolor=SLATE, textcolor=TEXT_DARK,
        fontsize=10.5, bold=False, rounding=0.06, lw=1.4, align="center"):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={rounding}",
        linewidth=lw, edgecolor=edgecolor, facecolor=facecolor, zorder=2,
    )
    ax.add_patch(patch)
    ha = {"center": "center", "left": "left", "right": "right"}[align]
    tx = x + w / 2 if align == "center" else (x + 0.15 if align == "left" else x + w - 0.15)
    ax.text(tx, y + h / 2, text, ha=ha, va="center", color=textcolor,
             fontsize=fontsize, fontweight="bold" if bold else "normal",
             zorder=3, wrap=True)
    return (x, y, w, h)


def label(ax, x, y, text, fontsize=9.5, color=SLATE, ha="center", style="normal", bold=False):
    ax.text(x, y, text, ha=ha, va="center", fontsize=fontsize, color=color,
             style=style, fontweight="bold" if bold else "normal", zorder=4)


def arrow(ax, p1, p2, text=None, color=SLATE, lw=1.3, style="-|>", dashed=False,
          text_offset=(0, -0.12), fontsize=8.8, connectionstyle="arc3,rad=0.0"):
    a = FancyArrowPatch(
        p1, p2, arrowstyle=style, mutation_scale=13, linewidth=lw,
        color=color, zorder=1, linestyle=(0, (4, 2)) if dashed else "solid",
        connectionstyle=connectionstyle, shrinkA=2, shrinkB=2,
    )
    ax.add_patch(a)
    if text:
        mx, my = (p1[0] + p2[0]) / 2 + text_offset[0], (p1[1] + p2[1]) / 2 + text_offset[1]
        ax.text(mx, my, text, ha="center", va="center", fontsize=fontsize, color=color, zorder=4,
                 bbox=dict(boxstyle="round,pad=0.15", facecolor=WHITE, edgecolor="none", alpha=0.9))


def save(fig, name):
    path = os.path.join(OUT_DIR, name)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.25, facecolor="white")
    plt.close(fig)
    print("wrote", path)


# =========================================================================
# Figure 1: Context diagram
# =========================================================================
def fig_context():
    fig, ax = new_fig(11, 7.2)

    # central system
    box(ax, 4.0, 2.6, 3.0, 2.0, "ClinIQ\nPlatform", facecolor=BLUE, edgecolor=BLUE,
        textcolor=WHITE, fontsize=13, bold=True, rounding=0.12)

    # actors / external systems around it
    nodes = [
        (0.3, 0.3, 2.4, 1.0, "Patient\n(mobile / web / Android app)", SLATE_LIGHT, SLATE),
        (0.3, 5.9, 2.4, 1.0, "Doctor & Nurse\n(web dashboard)", SLATE_LIGHT, SLATE),
        (8.3, 0.3, 2.4, 1.0, "Administrator\n(staff management)", SLATE_LIGHT, SLATE),
        (8.3, 5.9, 2.4, 1.0, "Douala Pharmacies\n(Douala I–V, incl. Bonaberi)", GREEN_LIGHT, GREEN),
        (0.3, 3.1, 2.6, 1.0, "Google Maps\nJavaScript API", AMBER_LIGHT, AMBER),
        (8.1, 3.1, 2.6, 1.0, "Jitsi Meet\n(public video server)", AMBER_LIGHT, AMBER),
        (4.0, 0.2, 3.0, 1.0, "WhatsApp\n(click-to-chat)", GREEN_LIGHT, GREEN),
        (4.0, 6.0, 3.0, 1.0, "Simulated Mobile Money\n(MTN MoMo / Orange Money)", AMBER_LIGHT, AMBER),
    ]
    for (x, y, w, h, t, fc, ec) in nodes:
        box(ax, x, y, w, h, t, facecolor=fc, edgecolor=ec, fontsize=9.6)

    # arrows
    arrow(ax, (2.7, 0.8), (4.1, 3.1), "self-check,\nappointments")
    arrow(ax, (2.7, 6.4), (4.1, 3.9), "consultations,\nprescriptions")
    arrow(ax, (8.3, 0.8), (7.1, 3.1), "staff accounts")
    arrow(ax, (8.3, 6.4), (7.1, 3.9), "on-duty rotation,\nlocations")
    arrow(ax, (2.9, 3.6), (4.0, 3.5), "pharmacy search")
    arrow(ax, (8.1, 3.6), (7.0, 3.5), "video room")
    arrow(ax, (5.5, 1.2), (5.5, 2.6), "send prescription")
    arrow(ax, (5.5, 6.0), (5.5, 4.6), "consultation fee")

    save(fig, "fig_context.png")


# =========================================================================
# Figure 2: System architecture
# =========================================================================
def fig_architecture():
    fig, ax = new_fig(11, 8.05)

    label(ax, 0.45, 0.35, "CLIENT LAYER", fontsize=10, bold=True, color=SLATE, ha="left")
    box(ax, 0.4, 0.6, 3.1, 1.3, "React 18 + Vite SPA\n(browser, PWA / installable)", facecolor=BLUE_LIGHT, edgecolor=BLUE)
    box(ax, 3.9, 0.6, 3.1, 1.3, "Android App\n(Capacitor WebView wrapper)", facecolor=BLUE_LIGHT, edgecolor=BLUE)
    box(ax, 7.4, 0.6, 3.2, 1.3, "Service Worker\n(offline shell, Web Push)", facecolor=BLUE_LIGHT, edgecolor=BLUE)

    label(ax, 0.45, 2.35, "APPLICATION LAYER", fontsize=10, bold=True, color=SLATE, ha="left")
    box(ax, 1.4, 2.6, 8.2, 1.35,
        "Django REST Framework API  —  JWT auth · role-based access control (Admin / Doctor / Nurse / Patient)\n"
        "apps: accounts · patients · clinical · appointments · pharmacies · payments · notifications",
        facecolor=SLATE_LIGHT, edgecolor=SLATE, fontsize=9.8)

    label(ax, 0.45, 4.35, "INTELLIGENCE LAYER", fontsize=10, bold=True, color=SLATE, ha="left")
    box(ax, 1.4, 4.6, 3.9, 1.3, "FastAPI ML microservice\n(internal, httpx from Django)", facecolor=GREEN_LIGHT, edgecolor=GREEN, fontsize=9.6)
    box(ax, 5.6, 4.6, 4.0, 1.3, "XGBoost classifier (49 classes)\n+ SHAP TreeExplainer", facecolor=GREEN_LIGHT, edgecolor=GREEN, fontsize=9.6)

    label(ax, 0.45, 6.35, "DATA & INFRASTRUCTURE LAYER", fontsize=10, bold=True, color=SLATE, ha="left")
    box(ax, 0.6, 6.6, 2.6, 1.3, "PostgreSQL\n(SQLite for local dev)", facecolor=AMBER_LIGHT, edgecolor=AMBER, fontsize=9.6)
    box(ax, 3.5, 6.6, 2.4, 1.3, "Redis\n(cache / channels)", facecolor=AMBER_LIGHT, edgecolor=AMBER, fontsize=9.6)
    box(ax, 6.2, 6.6, 4.4, 1.3, "Docker Compose\n(reproducible multi-container deployment)", facecolor=AMBER_LIGHT, edgecolor=AMBER, fontsize=9.6)

    for x in (1.95, 5.45, 9.0):
        arrow(ax, (x, 1.9), (x, 2.6))
    arrow(ax, (5.5, 3.95), (3.35, 4.6))
    arrow(ax, (5.5, 3.95), (7.6, 4.6))
    for x in (1.9, 4.7, 8.4):
        arrow(ax, (x, 5.9), (x, 6.6))

    save(fig, "fig_architecture.png")


# =========================================================================
# Figure 3: Use-case diagram
# =========================================================================
def fig_use_case():
    fig, ax = new_fig(11, 8.4)

    # actors
    def actor(x, y, text):
        c = Circle((x, y - 0.55), 0.22, facecolor=SLATE_LIGHT, edgecolor=SLATE, linewidth=1.4, zorder=2)
        ax.add_patch(c)
        ax.plot([x, x], [y - 0.33, y + 0.35], color=SLATE, linewidth=1.4, zorder=2)
        ax.plot([x - 0.32, x + 0.32], [y - 0.05, y - 0.05], color=SLATE, linewidth=1.4, zorder=2)
        ax.plot([x, x - 0.28], [y + 0.35, y + 0.7], color=SLATE, linewidth=1.4, zorder=2)
        ax.plot([x, x + 0.28], [y + 0.35, y + 0.7], color=SLATE, linewidth=1.4, zorder=2)
        ax.text(x, y + 1.0, text, ha="center", va="center", fontsize=9.5, fontweight="bold", color=TEXT_DARK, zorder=3)

    actor(0.8, 1.0, "Patient")
    actor(0.8, 4.2, "Doctor")
    actor(0.8, 6.7, "Nurse")
    actor(10.2, 1.0, "Admin")

    ax.add_patch(FancyBboxPatch((1.9, 0.15), 6.6, 7.9, boxstyle="round,pad=0,rounding_size=0.08",
                                  linewidth=1.3, edgecolor=SLATE_BORDER, facecolor="none", zorder=1))
    label(ax, 5.2, 0.45, "ClinIQ System Boundary", fontsize=10.5, bold=True, color=SLATE)

    def usecase(x, y, text, fc=SLATE_LIGHT):
        box(ax, x, y, 2.5, 0.6, text, facecolor=fc, edgecolor=SLATE, fontsize=8.6, rounding=0.3)

    patient_uc = [
        ("Register / self-check\nsymptoms", 2.1, 1.0),
        ("Book appointment\n(freeform or real slot)", 2.1, 1.75),
        ("Manage family /\ndependent profiles", 2.1, 2.5),
        ("Chat with doctor", 2.1, 3.25),
        ("Join video\nconsultation", 5.3, 1.0),
        ("View / send\nprescription to pharmacy", 5.3, 1.75),
        ("Find nearby\non-duty pharmacy", 5.3, 2.5),
        ("Simulate consultation\npayment", 5.3, 3.25),
    ]
    for t, x, y in patient_uc:
        usecase(x, y, t)
        arrow(ax, (1.02, 1.0), (x, y + 0.3), color=SLATE_BORDER, lw=1.0)

    doctor_uc = [
        ("Review self-check\nresult & SHAP factors", 2.1, 4.3),
        ("Record clinical visit\n& diagnosis", 2.1, 5.05),
        ("Issue digital\nprescription", 5.3, 4.3),
        ("Set weekly\navailability calendar", 5.3, 5.05),
    ]
    for t, x, y in doctor_uc:
        usecase(x, y, t)
        arrow(ax, (1.02, 4.2), (x, y + 0.3), color=SLATE_BORDER, lw=1.0)

    nurse_uc = [("Record vitals &\nlab values", 2.1, 6.4), ("Support patient\nintake", 5.3, 6.4)]
    for t, x, y in nurse_uc:
        usecase(x, y, t)
        arrow(ax, (1.02, 6.7), (x, y + 0.3), color=SLATE_BORDER, lw=1.0)

    admin_uc = [("Create / manage\ndoctor & nurse accounts", 2.1, 7.15), ("View system-wide\naudit log", 5.3, 7.15)]
    for t, x, y in admin_uc:
        usecase(x, y, t)
        arrow(ax, (9.98, 1.0), (x + 2.5, y + 0.3), color=SLATE_BORDER, lw=1.0)

    save(fig, "fig_use_case.png")


# =========================================================================
# Figure 4: Entity-relationship diagram
# =========================================================================
def fig_erd():
    fig, ax = new_fig(12, 6.9)

    def entity(x, y, w, h, title, fields, fc=WHITE):
        box(ax, x, y, w, 0.42, title, facecolor=BLUE, edgecolor=BLUE, textcolor=WHITE, fontsize=9.6, bold=True, rounding=0.05)
        box(ax, x, y + 0.42, w, h - 0.42, "\n".join(fields), facecolor=fc, edgecolor=SLATE_BORDER, fontsize=8.1, rounding=0.0, align="left")
        return (x, y, w, h)

    User = entity(0.3, 0.4, 2.5, 1.55, "User", ["email, role", "full_name"])
    Patient = entity(3.3, 0.3, 2.6, 1.75, "Patient", ["user (FK)", "full_name, dob, gender", "is_primary"])
    Record = entity(6.4, 0.3, 2.7, 1.9, "ClinicalRecord", ["patient (FK), doctor (FK)", "symptoms, vitals", "source, urgency"])
    Diagnosis = entity(9.6, 0.3, 2.1, 1.55, "Diagnosis", ["record (FK)", "disease, prob.", "shap_factors"])

    Appt = entity(0.3, 2.7, 2.7, 1.75, "Appointment", ["patient, doctor (FK)", "status, datetime", "video_room_slug"])
    Avail = entity(0.3, 4.9, 2.7, 1.4, "DoctorAvailability", ["doctor (FK), weekday", "start/end, slot_min"])
    Chat = entity(3.5, 2.7, 2.5, 1.4, "ChatMessage", ["appointment (FK)", "sender, body"])
    Presc = entity(3.5, 4.6, 2.5, 1.6, "Prescription", ["record, doctor,\npatient (FK)", "medications, notes"])
    Pay = entity(6.5, 2.7, 2.5, 1.75, "Payment", ["appointment, patient (FK)", "provider, amount_xaf", "status"])
    Pharm = entity(6.5, 4.9, 2.5, 1.4, "Pharmacy", ["name, neighborhood", "lat, lng, phone"])
    Push = entity(9.5, 2.7, 2.2, 1.4, "PushSubscription", ["user (FK)", "endpoint, keys"])

    rels = [
        (User, Patient, "1..*"), (Patient, Record, "1..*"), (User, Record, "1..* (doctor)"),
        (Record, Diagnosis, "1..*"), (Patient, Appt, "1..*"), (User, Appt, "1..* (doctor)"),
        (User, Avail, "1..*"), (Appt, Chat, "1..*"), (Record, Presc, "0..1"), (Patient, Presc, "1..*"),
        (Appt, Pay, "0..1"), (Patient, Pay, "1..*"), (User, Push, "1..*"),
    ]

    def center(e):
        x, y, w, h = e
        return (x + w / 2, y + h / 2)

    for a, b, card in rels:
        ca, cb = center(a), center(b)
        arrow(ax, ca, cb, text=card, color=SLATE_BORDER, lw=1.1, style="-", fontsize=7.2)

    save(fig, "fig_erd.png")


# =========================================================================
# Figure 5: ML pipeline
# =========================================================================
def fig_ml_pipeline():
    fig, ax = new_fig(11.5, 4.6)

    steps = [
        ("Synthetic +\nDDXPlus dataset", SLATE_LIGHT, SLATE),
        ("Rebalance for\nSub-Saharan disease\nburden (malaria,\ntyphoid, cholera, ...)", AMBER_LIGHT, AMBER),
        ("Train XGBoost\n(multi:softprob,\n49 classes)", BLUE_LIGHT, BLUE),
        ("Fit SHAP\nTreeExplainer", BLUE_LIGHT, BLUE),
        ("FastAPI /predict\nendpoint", GREEN_LIGHT, GREEN),
        ("Django + React\n(probabilities +\ntop SHAP factors)", GREEN_LIGHT, GREEN),
    ]
    n = len(steps)
    w, gap = 1.68, 0.28
    total = n * w + (n - 1) * gap
    x0 = (11.5 - total) / 2
    y = 1.7
    for i, (t, fc, ec) in enumerate(steps):
        x = x0 + i * (w + gap)
        box(ax, x, y, w, 1.5, t, facecolor=fc, edgecolor=ec, fontsize=8.4)
        if i < n - 1:
            arrow(ax, (x + w, y + 0.75), (x + w + gap, y + 0.75))

    label(ax, 11.5 / 2, 0.5, "Offline training (train.py)", fontsize=9.5, color=SLATE, bold=True)
    label(ax, 11.5 / 2, 3.9, "Online inference (per self-check / consultation request)", fontsize=9.5, color=SLATE, bold=True)

    save(fig, "fig_ml_pipeline.png")


# =========================================================================
# Figure 6: Self-check sequence diagram
# =========================================================================
def fig_sequence_selfcheck():
    fig, ax = new_fig(11, 6.6)

    actors = ["Patient\n(React app)", "Django API\n(clinical app)", "FastAPI ML\nservice", "Notifications\n(critical alerts)"]
    xs = [1.2, 4.2, 7.2, 9.9]
    for x, t in zip(xs, actors):
        box(ax, x - 0.9, 0.2, 1.8, 0.75, t, facecolor=SLATE_LIGHT, edgecolor=SLATE, fontsize=8.8, bold=True)
        ax.plot([x, x], [0.95, 6.2], color=SLATE_BORDER, linewidth=1.1, linestyle=(0, (3, 2)), zorder=0)

    def msg(x1, x2, y, text, self_loop=False):
        if self_loop:
            ax.annotate("", xy=(x1 + 0.55, y + 0.35), xytext=(x1, y),
                        arrowprops=dict(arrowstyle="-|>", color=SLATE, lw=1.2,
                                          connectionstyle="arc3,rad=1.4"))
            ax.text(x1 + 0.95, y + 0.17, text, fontsize=8, ha="left", va="center", color=TEXT_DARK)
        else:
            arrow(ax, (x1, y), (x2, y), text, fontsize=8.2, text_offset=(0, -0.16))

    msg(1.2, 4.2, 1.3, "POST /api/clinical/self-check/\n{symptoms, vitals}")
    msg(4.2, 7.2, 2.05, "POST /predict\n(symptom vector)")
    msg(7.2, 4.2, 2.8, "probabilities + SHAP\ntop contributing factors")
    msg(4.2, 4.2, 3.55, "apply triage rules\n(urgency, red flags)", self_loop=True)
    msg(4.2, 9.9, 4.35, "if critical: create alert")
    msg(4.2, 1.2, 5.15, "diagnosis list + urgency banner")

    save(fig, "fig_sequence_selfcheck.png")


# =========================================================================
# Figure 7: Appointment booking sequence
# =========================================================================
def fig_sequence_appointment():
    fig, ax = new_fig(11, 6.6)

    actors = ["Patient\n(React app)", "Django API\n(appointments app)", "Slot engine\n(compute_open_slots)", "Doctor\n(web dashboard)"]
    xs = [1.2, 4.4, 7.6, 10.0]
    widths = [1.8, 2.0, 2.2, 1.8]
    for x, t, bw in zip(xs, actors, widths):
        box(ax, x - bw / 2, 0.2, bw, 0.75, t, facecolor=SLATE_LIGHT, edgecolor=SLATE, fontsize=8.3, bold=True)
        ax.plot([x, x], [0.95, 6.2], color=SLATE_BORDER, linewidth=1.1, linestyle=(0, (3, 2)), zorder=0)

    def msg(x1, x2, y, text):
        arrow(ax, (x1, y), (x2, y), text, fontsize=8.0, text_offset=(0, -0.16))

    msg(1.2, 4.4, 1.3, "GET /doctors/{id}/slots/?date=")
    msg(4.4, 7.6, 2.05, "availability windows\n− booked appointments")
    msg(7.6, 4.4, 2.8, "list of open\ndatetime slots")
    msg(4.4, 1.2, 3.55, "open slots (or [] →\nfreeform fallback)")
    msg(1.2, 4.4, 4.35, "POST /appointments/\n{doctor, datetime}")
    msg(4.4, 4.4, 5.0, "")
    ax.text(4.4, 4.95, "slot matches open list?\n→ status = ACCEPTED\nelse → status = PENDING",
             fontsize=8.0, ha="center", va="center", color=TEXT_DARK,
             bbox=dict(boxstyle="round,pad=0.25", facecolor=AMBER_LIGHT, edgecolor=AMBER))
    msg(4.4, 10.0, 5.75, "push notification (if configured)")

    save(fig, "fig_sequence_appointment.png")


# =========================================================================
# Figure 8: Deployment diagram
# =========================================================================
def fig_deployment():
    fig, ax = new_fig(11, 6.75)

    box(ax, 0.4, 0.75, 10.2, 5.6, "", facecolor="none", edgecolor=SLATE_BORDER, rounding=0.05)
    label(ax, 5.5, 1.1, "Docker Compose Host", fontsize=11, bold=True, color=SLATE)

    containers = [
        (0.9, 1.75, 2.5, 1.5, "nginx / static\n(React build)", BLUE_LIGHT, BLUE),
        (3.7, 1.75, 2.5, 1.5, "django (gunicorn)\nport 8000", SLATE_LIGHT, SLATE),
        (6.5, 1.75, 2.5, 1.5, "fastapi-ml (uvicorn)\nport 8001", GREEN_LIGHT, GREEN),
        (0.9, 3.85, 2.5, 1.3, "postgres", AMBER_LIGHT, AMBER),
        (3.7, 3.85, 2.5, 1.3, "redis", AMBER_LIGHT, AMBER),
        (6.5, 3.85, 3.9, 1.3, "shared volume:\nXGBoost model artifact (.json)", AMBER_LIGHT, AMBER),
    ]
    for x, y, w, h, t, fc, ec in containers:
        box(ax, x, y, w, h, t, facecolor=fc, edgecolor=ec, fontsize=9.2)

    # Labels for the two horizontal connections live in the clear strip
    # above the top row of containers so they never collide with box text.
    label(ax, 3.55, 1.45, "REST /api", fontsize=8.4, color=SLATE)
    label(ax, 6.35, 1.45, "httpx (internal)", fontsize=8.4, color=SLATE)
    arrow(ax, (3.4, 2.5), (3.7, 2.5))
    arrow(ax, (6.2, 2.5), (6.5, 2.5))

    arrow(ax, (2.15, 3.25), (2.15, 3.85))
    arrow(ax, (4.95, 3.25), (4.95, 3.85))

    save(fig, "fig_deployment.png")


if __name__ == "__main__":
    fig_context()
    fig_architecture()
    fig_use_case()
    fig_erd()
    fig_ml_pipeline()
    fig_sequence_selfcheck()
    fig_sequence_appointment()
    fig_deployment()
    print("All diagrams generated.")
