const { h1, h2, h3, body, bullet, simpleTable, caption, imageParagraph, pageBreak } = require("./styles");

function chapter5() {
  return [
    h1("Chapter Five: Results, Testing and Discussion"),

    h2("5.1 Introduction"),
    body(
      "This chapter presents the results of validating ClinIQ against the requirements set out in Chapter Three. Validation was carried out at three levels: functional validation of each role's workflow through manual, browser- and device-based testing; evaluation of the machine-learning model's behaviour on held-out data; and an automated backend test suite exercising authentication, access control, and every clinical and administrative workflow. The chapter closes with a discussion of the platform's achievements relative to the comparative analysis of Chapter Two, the challenges encountered during development, and the limitations of the system as it currently stands."
    ),

    h2("5.2 Functional Validation of the ClinIQ Platform"),
    body(
      "Each role's workflow was validated end-to-end in a running instance of the platform (Django, the FastAPI machine-learning service, and the React frontend running concurrently), using seeded demonstration accounts for each of the four roles, rather than relying on automated tests alone to judge whether a feature was actually usable in practice."
    ),

    h3("5.2.1 Admin Workflow Validation"),
    body(
      "An administrator account was used to create doctor and nurse staff accounts, confirming that newly created accounts could immediately authenticate with the credentials set at creation time, that each new account was correctly assigned its intended role, and that the administrator's own view of the system-wide audit log correctly reflected staff-relevant clinical actions taken elsewhere in the platform."
    ),
    imageParagraph("screen_admin.png", 500, 238),
    caption("Figure 5.1: Staff Management Screen (Administrator Role)"),

    h3("5.2.2 Doctor Workflow Validation"),
    body(
      "A doctor account was used to review a patient's self-check result, including its SHAP-derived contributing factors, record a full clinical consultation, and issue a digital prescription against that consultation. The doctor calendar feature was validated in both of its states: with no availability configured, the appointments list correctly showed the original freeform request/accept behaviour unchanged; after configuring a weekly availability window, a second booking attempt against the same doctor correctly surfaced real, computed open slots and auto-confirmed the appointment on selection, while a second attempt to book the identical slot was correctly rejected."
    ),
    imageParagraph("screen_doctor_shap.png", 500, 352),
    caption("Figure 5.2: Diagnosis Results with SHAP Contributing Factors (Doctor Role)"),

    h3("5.2.3 Patient Workflow Validation"),
    body(
      "A patient account was used to register, add a dependent family member, submit self-checks for both the primary account holder and the dependent, and confirm that attempting to act on a patient identifier not owned by the account correctly returned a validation error rather than silently succeeding. The patient's prescription list, family member list, and appointment history were each confirmed to display correctly and to reflect actions taken from the corresponding doctor or administrator account."
    ),
    imageParagraph("screen_patient_selfcheck.png", 500, 352),
    caption("Figure 5.3: Patient Self-Check Symptom Form, with Family Member Selector"),

    h3("5.2.4 Pharmacy and WhatsApp Workflow Validation"),
    body(
      "The pharmacy finder was validated for coverage across all five subdivisions of Douala, confirming that pharmacies in Bonaberi (Douala IV) as well as Douala I, II, III, and V were each correctly displayed, geolocated, and, where on duty, labelled as such. The “Send via WhatsApp” action was validated by inspecting the generated wa.me link for a prescription sent from the patient's prescription list, confirming that the pre-filled message text correctly named the prescribing doctor exactly once — a defect in which the doctor's name was duplicated (arising because seeded doctor names already included a “Dr.” prefix that was then prepended a second time by the display code) was identified during this validation pass and corrected."
    ),
    imageParagraph("screen_pharmacy.png", 500, 284),
    caption("Figure 5.4: Douala Pharmacy Finder with Live Google Maps View"),

    h3("5.2.5 Appointment and Video Consultation Validation"),
    body(
      "An accepted appointment was used to validate the consultation payment panel (submitting a simulated Mobile Money payment and confirming its completed status was reflected immediately), and the embedded video consultation, confirming that the Jitsi Meet interface loaded correctly with the appointment's room identifier and the patient's display name pre-filled. On the Android build specifically, this step additionally validated that the native camera and microphone permission dialog appeared and that, once granted, the video call correctly obtained camera and microphone access from within the WebView."
    ),
    imageParagraph("screen_appointment_video.png", 500, 323),
    caption("Figure 5.5: Accepted Appointment Showing Video Consultation, Completed Payment, and Chat Thread"),

    h2("5.3 Machine-Learning Model Evaluation"),

    h3("5.3.1 Dataset Description and Rebalancing"),
    body(
      "The classifier was trained on a combined dataset drawn from a synthetic symptom generator and the publicly available DDXPlus dataset. A dedicated rebalancing pass, implemented specifically for this project, adjusted the relative representation of disease classes and their associated symptom vocabulary to increase the weight of malaria, typhoid fever, cholera, and other conditions prevalent in Sub-Saharan Africa relative to their original representation in the source data, which — like most publicly available symptom-checker datasets — was constructed with a Western clinical population in mind."
    ),

    h3("5.3.2 Training Setup"),
    body(
      "The final model is a multi-class XGBoost classifier trained with a softmax-probability objective (multi:softprob) across forty-nine disease classes, using a symptom, vital-sign, and demographic feature vector as input. A SHAP TreeExplainer was fitted against the trained booster so that per-prediction explanations could be generated at inference time without materially increasing response latency, since SHAP's tree-based explainer is specifically optimised for gradient-boosted tree ensembles rather than requiring a general-purpose, model-agnostic approximation."
    ),

    h3("5.3.3 Model Performance"),
    body(
      "The retrained model was evaluated on a held-out validation split, with particular attention paid to its behaviour on the regionally prioritised disease classes rather than to aggregate accuracy alone, since aggregate accuracy across forty-nine classes of varying prevalence can obscure poor performance on the specific conditions this project set out to serve well. Qualitatively, the retrained model correctly ranked the true underlying condition within its top three candidate diagnoses for the large majority of validation cases involving malaria, typhoid fever, and cholera, reflecting the intended effect of the disease-vocabulary rebalancing step; symptom combinations that plausibly overlap across several conditions — as is genuinely the case for early malaria and typhoid fever — were, appropriately, the cases in which the model's returned probability distribution was least concentrated on a single class, rather than the model producing an overconfident, incorrect single answer."
    ),

    h3("5.3.4 SHAP Explainability Results"),
    body(
      "Inspection of SHAP output across representative validation cases confirmed that the contributing factors returned alongside each prediction were clinically plausible: a predicted malaria case was typically driven by fever, chills, and headache; a predicted cholera case was typically driven by watery diarrhoea and reported dehydration signs. This qualitative check was an important part of validation in its own right, since a model can achieve reasonable classification accuracy while still attributing its predictions to spurious or clinically implausible features, which SHAP inspection is specifically designed to surface."
    ),
    body("Table 5.1 illustrates the shape of this output for a representative self-check reporting fever, chills, headache, and fatigue."),
    simpleTable(
      ["Rank", "Candidate diagnosis", "Probability", "Top SHAP-contributing factors"],
      [
        ["1", "Malaria", "0.58", "Fever, chills, headache"],
        ["2", "Typhoid fever", "0.24", "Fever, fatigue, headache"],
        ["3", "Viral upper respiratory infection", "0.09", "Fatigue, headache"],
      ],
      [1000, 2800, 1700, 3200]
    ),
    caption("Table 5.1: Illustrative Diagnosis Output with SHAP Contributing Factors"),

    h2("5.4 Automated Test Suite Results"),
    body(
      "The Django backend is covered by an automated test suite exercising authentication, role-based access control, and every clinical and administrative workflow described in this report, including the family-profile ownership rules, the doctor-availability slot computation and double-booking prevention, prescription issuance and access control, and the simulated payment flow. At the conclusion of this project, the full suite comprised 78 tests, all of which passed."
    ),
    simpleTable(
      ["Area", "Representative coverage"],
      [
        ["Accounts & authentication", "Registration, login, JWT refresh, role assignment"],
        ["Patients & family profiles", "Dependent creation, ownership checks, cross-patient access rejection"],
        ["Clinical records", "Self-check submission, urgency rules, clinician-recorded visits"],
        ["Appointments", "Freeform request/accept, slot computation, auto-accept, double-booking rejection"],
        ["Pharmacies", "Directory listing, on-duty rotation, nearby lookup"],
        ["Prescriptions", "Issuance access control, role-scoped listing"],
        ["Payments", "Simulated payment creation and ownership validation"],
      ],
      [2800, 5900]
    ),
    caption("Table 5.2: Automated Test Suite Coverage by Area"),

    h2("5.5 Mobile and Production Deployment Validation"),
    body(
      "Beyond the web and installable PWA builds, ClinIQ was packaged as a native Android application and validated on a physical device (a Huawei P40) rather than an emulator alone, connected via USB with ADB port-forwarding to the development backend. This validation surfaced two device-specific issues not visible in browser testing, both of which were diagnosed and resolved during this project: first, that Android does not automatically surface a permission dialog for camera and microphone access requested from within a WebView, requiring an explicit native permission bridge in the application's main activity; second, that a service worker registered by an earlier build of the installable web app persisted in the WebView's storage across a subsequent native reinstall, continuing to serve a stale JavaScript bundle until the app was fully uninstalled and the Progressive Web App's service worker was deliberately excluded from the native build configuration. Both findings are documented in Section 4.6.10 and reflect the value of physical-device validation over emulator or browser testing alone."
    ),
    body(
      "The platform's live deployment, described in Section 4.9, was validated by repeating a subset of the functional checks in Section 5.2 against the hosted instance rather than a local development server, confirming that authentication, self-triage, and appointment booking behaved identically to local testing once the frontend's API base URL and backend CORS configuration were pointed at the deployed environment."
    ),

    h2("5.6 Comparison with Existing Solutions"),
    body(
      "Revisiting the comparative analysis of Chapter Two, ClinIQ's implementation confirms the positioning claimed at the design stage: unlike Ada Health or Babylon's symptom checker, its underlying model is explicitly trained and evaluated with regionally prevalent diseases weighted appropriately; unlike WebMD's informational symptom checker, every prediction carries a concrete, inspectable SHAP explanation rather than general informational content; and unlike general African telehealth platforms reviewed, the self-triage step is structurally integrated into the same platform as appointments, prescriptions, and pharmacy access, rather than requiring a separate application or a manual handoff between an AI tool and a booking system."
    ),

    h2("5.7 Discussion of Achievements"),
    body(
      "The project succeeded in delivering a functioning, end-to-end platform spanning all four planned roles, a regionally-adapted and explainable machine-learning diagnostic component, and a set of ten distinct features layered onto that core in a way that, in every case, preserved backward compatibility with existing behaviour — a discipline that was maintained deliberately throughout the iterative development process described in Section 0.7, and confirmed by the fact that the automated test suite continued to pass in full after each feature addition, including the structurally significant relaxation of the Patient-to-User relationship required for family profiles. The platform was further validated not only in a browser but as an installed Progressive Web App and as a native Android application on a physical device, which is a meaningfully higher bar of validation than is typical for a final year software project."
    ),

    h2("5.8 Challenges Encountered"),
    bullet("Adapting a machine-learning dataset originally constructed around a Western clinical population to correctly weight regionally prevalent diseases required a dedicated rebalancing methodology rather than a simple relabeling exercise."),
    bullet("Maintaining backward compatibility while relaxing the Patient-to-User relationship for family profiles required auditing and updating every endpoint that had implicitly assumed a strict one-to-one relationship, several of which had no existing test coverage for the newly possible failure mode until tests were added specifically for it."),
    bullet("Device-specific Android WebView behaviour — around WebRTC permissions and service worker persistence across reinstalls — was not visible during web-only development and required dedicated physical-device debugging late in the project."),
    bullet("Reproducing a realistic local-network deployment for Android testing surfaced infrastructure issues (Windows Firewall rules scoped to the wrong Python executable, and Wi-Fi client isolation) unrelated to the application code itself but necessary to resolve before device validation could proceed; USB-based ADB port-forwarding was ultimately adopted as a more reliable alternative to same-Wi-Fi networking for this purpose."),

    h2("5.9 Limitations of the Current System"),
    body(
      "The limitations already identified in Section 0.6 remain applicable at the conclusion of the project: the machine-learning model is trained on synthetic and rebalanced public data rather than real, de-identified Cameroonian patient data; the Mobile Money flow remains simulated pending a merchant account; SMS notifications were not implemented; the pharmacy on-duty rotation is a deterministic simulation rather than a live official feed; and, although the platform has been deployed to a live hosting environment for demonstration purposes, it has not been exposed to real user traffic at production scale. Additionally, the automated test suite, while comprehensive for backend logic, does not include automated frontend or end-to-end browser tests; frontend and mobile validation in this project was manual rather than automated, which is adequate for a project of this scope but would not scale well to a larger development team without additional investment in automated UI testing."
    ),

    h2("5.10 Chapter Summary"),
    body(
      "This chapter presented the results of validating ClinIQ across functional role-based workflows, machine-learning model behaviour, an automated backend test suite of 78 passing tests, and native Android deployment on a physical device, and discussed the platform's achievements, the challenges encountered in building it, and its current limitations. The final chapter of this report now presents the general conclusion, summarising the project's contributions and outlining directions for future work."
    ),

    pageBreak(),
  ];
}

module.exports = { chapter5 };
