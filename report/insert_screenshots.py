import copy
import sys
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

SRC = r"C:\Users\X421\Downloads\ClinIQ_Final_Year_Report.docx"
OUT = r"C:\Users\X421\Downloads\CDSS\report\ClinIQ_Final_Year_Report_with_screenshots.docx"
DIAGRAMS = r"C:\Users\X421\Downloads\CDSS\report\diagrams"

doc = Document(SRC)


def find_paragraph_ending_with(doc, needle):
    for p in doc.paragraphs:
        if needle in p.text:
            return p
    raise ValueError(f"Paragraph not found for needle: {needle!r}")


def insert_image_and_caption_after(anchor_paragraph, image_path, width_in, caption_text):
    # Image paragraph
    img_p = anchor_paragraph.insert_paragraph_before()  # placeholder, will move
    img_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = img_p.add_run()
    run.add_picture(image_path, width=Inches(width_in))
    # Caption paragraph, cloned formatting from a known caption elsewhere isn't
    # trivial here, so build directly: bold, centered, Times New Roman 11pt.
    cap_p = anchor_paragraph.insert_paragraph_before()
    cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_run = cap_p.add_run(caption_text)
    cap_run.bold = True
    cap_run.font.name = "Times New Roman"
    cap_run.font.size = Pt(11)

    # Now move both paragraphs (currently just before anchor) to just AFTER anchor,
    # in the correct order: image then caption.
    anchor_el = anchor_paragraph._p
    img_el = img_p._p
    cap_el = cap_p._p
    anchor_el.addnext(cap_el)
    anchor_el.addnext(img_el)
    return img_p, cap_p


# --- 1. Figure 5.1 (Admin) ---------------------------------------------
p1 = find_paragraph_ending_with(
    doc,
    "audit log correctly reflected staff-relevant clinical actions taken elsewhere in the platform.",
)
insert_image_and_caption_after(
    p1, f"{DIAGRAMS}\\screen_admin.png", 5.5, "Figure 5.1: Staff Management Screen (Administrator Role)"
)

# --- 2. Figure 5.2 (Doctor / SHAP) --------------------------------------
p2 = find_paragraph_ending_with(
    doc, "a second attempt to book the identical slot was correctly rejected."
)
insert_image_and_caption_after(
    p2,
    f"{DIAGRAMS}\\screen_doctor_shap.png",
    5.5,
    "Figure 5.2: Diagnosis Results with SHAP Contributing Factors (Doctor Role)",
)

# --- 3. Figure 5.3 (Patient self-check) ---------------------------------
p3 = find_paragraph_ending_with(
    doc,
    "reflect actions taken from the corresponding doctor or administrator account.",
)
insert_image_and_caption_after(
    p3,
    f"{DIAGRAMS}\\screen_patient_selfcheck.png",
    5.5,
    "Figure 5.3: Patient Self-Check Symptom Form, with Family Member Selector",
)

# --- 4. Figure 5.4 (Pharmacy) -------------------------------------------
p4 = find_paragraph_ending_with(
    doc, "was identified during this validation pass and corrected."
)
insert_image_and_caption_after(
    p4, f"{DIAGRAMS}\\screen_pharmacy.png", 5.5, "Figure 5.4: Douala Pharmacy Finder with Live Google Maps View"
)

# --- 5. Figure 5.5 (Appointment / video) --------------------------------
p5 = find_paragraph_ending_with(
    doc, "the video call correctly obtained camera and microphone access from within the WebView."
)
insert_image_and_caption_after(
    p5,
    f"{DIAGRAMS}\\screen_appointment_video.png",
    5.5,
    "Figure 5.5: Accepted Appointment Showing Video Consultation, Completed Payment, and Chat Thread",
)

# --- Update List of Figures: clone the "Figure 4.1" entry 5 times ------
lof_anchor = find_paragraph_ending_with(doc, "Figure 4.1: Docker Compose Deployment Diagram")
new_captions = [
    "Figure 5.1: Staff Management Screen (Administrator Role)",
    "Figure 5.2: Diagnosis Results with SHAP Contributing Factors (Doctor Role)",
    "Figure 5.3: Patient Self-Check Symptom Form, with Family Member Selector",
    "Figure 5.4: Douala Pharmacy Finder with Live Google Maps View",
    "Figure 5.5: Accepted Appointment Showing Video Consultation, Completed Payment, and Chat Thread",
]
prev_el = lof_anchor._p
for cap in new_captions:
    new_el = copy.deepcopy(lof_anchor._p)
    prev_el.addnext(new_el)
    prev_el = new_el
    # find the run(s) in new_el and replace text with the new caption,
    # collapsing to a single run to avoid leftover fragments.
    from docx.text.paragraph import Paragraph

    new_par = Paragraph(new_el, lof_anchor._parent)
    runs = new_par.runs
    if runs:
        runs[0].text = cap
        for r in runs[1:]:
            r.text = ""
    else:
        new_par.add_run(cap)

doc.save(OUT)
print("Saved", OUT)
