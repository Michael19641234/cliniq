const { h1, h2, h3, body, bullet, caption, imageParagraph, simpleTable, pageBreak } = require("./styles");

function chapter3() {
  return [
    h1("Chapter Three: System Analysis and Design"),

    h2("3.1 Introduction"),
    body(
      "This chapter translates the problem synthesis of Chapter One and the conceptual grounding of Chapter Two into concrete system requirements and design decisions. It presents the functional and non-functional requirements gathered for ClinIQ, the layered system architecture, the actors and use cases the platform serves, the entity-relationship design of its data model, the design of its role-based access control, the machine-learning pipeline underpinning its diagnostic feature, and the sequence of interactions behind its two most central workflows: patient self-triage and appointment booking."
    ),

    h2("3.2 Requirements Analysis"),
    h3("3.2.1 Functional Requirements"),
    bullet("The system shall allow a patient to register an account and submit a self-reported symptom and vitals check without staff intervention."),
    bullet("The system shall return a ranked list of candidate diagnoses with associated probabilities and an explanation of the contributing factors for each self-check and clinician-recorded consultation."),
    bullet("The system shall classify each self-check into an urgency level and, where clinically appropriate, automatically raise a critical alert."),
    bullet("The system shall allow an administrator to create and manage doctor and nurse staff accounts."),
    bullet("The system shall allow a doctor to record a clinical visit, review diagnosis suggestions, and issue a digital prescription linked to that visit."),
    bullet("The system shall allow a patient to manage dependent family members and to submit self-checks or book appointments on their behalf."),
    bullet("The system shall allow a patient to book an appointment with a doctor, either against a doctor-configured availability calendar (with automatic confirmation for a genuinely open slot) or, absent a configured calendar, through a freeform request that the doctor accepts or declines."),
    bullet("The system shall allow a doctor and patient to exchange messages tied to a specific appointment, and to join an embedded video consultation once that appointment is accepted."),
    bullet("The system shall allow a patient to locate nearby pharmacies across Douala I–V, see which pharmacy is currently on duty, and share a prescription with a pharmacy via WhatsApp."),
    bullet("The system shall allow a patient to record a simulated Mobile Money payment against a consultation, clearly labelled as a non-live demonstration flow."),
    bullet("The system shall be installable as a Progressive Web App and shall be packaged as a native Android application."),

    h3("3.2.2 Non-Functional Requirements"),
    bullet("Security: all API access shall require JWT authentication, and every endpoint shall enforce role-based authorization so that a user can only access data appropriate to their role and, for patients, to the family members they manage."),
    bullet("Explainability: no diagnostic prediction shall be presented without its top contributing factors, avoiding an unexplained “black-box” result."),
    bullet("Availability of core functionality without paid third-party services: the platform shall not depend on any service requiring a paid account for its core self-triage and telehealth loop to function (video consultation, WhatsApp sharing, and push notifications are all built on free channels)."),
    bullet("Responsiveness: the frontend shall be usable on a standard smartphone screen, given that mobile access is the primary channel for the target user base."),
    bullet("Backward-compatibility of iterative feature additions: features added in later development phases (family profiles, the doctor calendar) shall not break the existing behaviour of doctors or patients who do not opt into them."),
    bullet("Testability: the backend shall be covered by an automated test suite exercising authentication, access control, and each clinical and administrative workflow."),

    h2("3.3 System Architecture"),
    body(
      "ClinIQ is structured as a four-layer architecture, shown in Figure 3.1. A client layer serves the same underlying React single-page application through three delivery mechanisms — a standard browser session, an installable Progressive Web App, and a native Android application packaged with Capacitor — all communicating with a single application layer. The application layer is a Django REST Framework API responsible for authentication, role-based access control, and coordination of every domain app (accounts, patients, clinical records, appointments, pharmacies, payments, and notifications). An intelligence layer, kept intentionally separate from the main application, hosts the FastAPI machine-learning microservice and the underlying XGBoost classifier with its SHAP explainability layer; the Django application layer calls into it internally via HTTP (httpx), so the machine-learning component can be retrained, redeployed, or scaled independently of the rest of the system. Finally, a data and infrastructure layer provides PostgreSQL for persistent storage (with a SQLite fallback used during local development), Redis for caching, and Docker Compose for reproducible, multi-container deployment of the whole stack."
    ),
    imageParagraph("fig_architecture.png", 500, 371),
    caption("Figure 3.1: Layered System Architecture of ClinIQ"),

    h2("3.4 Use-Case Analysis"),
    body(
      "Figure 3.2 summarises the primary use cases supported by ClinIQ, grouped by actor. Patients self-check symptoms, manage family/dependent profiles, book appointments, chat with and video-call their doctor, view and share prescriptions, find nearby on-duty pharmacies, and simulate consultation payment. Doctors review self-check results together with their SHAP explanations, record clinical visits, issue prescriptions, and configure their own weekly availability calendar. Nurses support patient intake and record vitals and laboratory values. Administrators create and manage doctor and nurse accounts and review the system-wide audit log."
    ),
    imageParagraph("fig_use_case.png", 500, 386),
    caption("Figure 3.2: Use-Case Diagram — Core ClinIQ Actors and Interactions"),

    h2("3.5 Data Model and Entity-Relationship Design"),
    body(
      "Figure 3.3 presents a simplified entity-relationship view of ClinIQ's core data model. A single User account (with an associated role) may be linked to one or more Patient records through a foreign key rather than a strict one-to-one relationship — a deliberate design decision, discussed further in Chapter Four, that allows one guardian's login to manage several dependent Patient records, distinguished by an is_primary flag. Each Patient may accumulate multiple ClinicalRecord entries (self-checks or clinician-recorded visits), each of which may produce one or more Diagnosis entries carrying the model's predicted disease, probability, and SHAP explanation factors. Appointment, ChatMessage, Prescription, Payment, DoctorAvailability, Pharmacy, and PushSubscription round out the model, supporting scheduling, communication, prescribing, simulated payment, doctor calendar configuration, pharmacy discovery, and Web Push notification delivery respectively."
    ),
    imageParagraph("fig_erd.png", 520, 308),
    caption("Figure 3.3: Simplified Entity-Relationship Diagram of the ClinIQ Data Model"),

    h2("3.6 Role-Based Access Control Design"),
    body(
      "ClinIQ defines four roles — Administrator, Doctor, Nurse, and Patient — enforced at the API layer through a combination of Django REST Framework permission classes and explicit ownership checks in each view. Administrators alone can create staff accounts and view the full audit log. Doctors can access clinical records, appointments, and prescriptions only for patients they are treating. Patients can access and act only on Patient records they own or manage as a guardian, verified by checking that the submitted patient identifier belongs to the requesting user before any create or read operation is permitted, rather than trusting a client-supplied identifier at face value. This ownership-based design was strengthened directly as a consequence of introducing family/dependent profiles: once a single login could manage several Patient records, every endpoint that had previously assumed a strict one-to-one User-to-Patient relationship required an explicit, tested ownership check rather than an implicit assumption."
    ),
    simpleTable(
      ["Role", "Can access", "Cannot access"],
      [
        ["Administrator", "Staff account creation, system-wide audit log", "Other users' clinical records or prescriptions"],
        ["Doctor", "Records, appointments, prescriptions for their own patients", "Records belonging to another doctor's patients"],
        ["Nurse", "Vitals/lab entry, patient intake support", "Staff account management, prescription issuance"],
        ["Patient", "Own record and managed dependents' records", "Any patient record they do not own or manage"],
      ],
      [1800, 3600, 3300]
    ),
    caption("Table 3.1: Role-Based Permissions Summary"),

    h2("3.7 Machine-Learning Pipeline Design"),
    body(
      "Figure 3.4 shows the two halves of ClinIQ's machine-learning pipeline. Offline, a training script combines a synthetic symptom dataset with the publicly available DDXPlus dataset, rebalances the disease and symptom vocabulary toward conditions prevalent in Sub-Saharan Africa, trains a multi-class XGBoost classifier (a softmax-probability objective over forty-nine disease classes), and fits a SHAP TreeExplainer against the trained model. Online, each self-check or clinician-recorded consultation is converted into a symptom-and-vitals feature vector, sent to the FastAPI microservice's /predict endpoint, and returned to the Django application layer as a ranked list of disease probabilities together with each prediction's top contributing SHAP factors, which the React frontend then renders alongside the diagnosis list rather than as a separate, disconnected explanation."
    ),
    imageParagraph("fig_ml_pipeline.png", 500, 215),
    caption("Figure 3.4: Machine-Learning Training and Inference Pipeline"),

    h2("3.8 API Design Overview"),
    body(
      "The Django REST Framework API is organised into seven domain apps, each exposing a coherent set of REST endpoints: accounts (registration, authentication, staff management), patients (patient and dependent profile management), clinical (self-checks, clinical records, diagnoses, prescriptions), appointments (booking, availability calendars, chat), pharmacies (directory and on-duty lookup), payments (simulated Mobile Money), and notifications (critical alerts and Web Push subscriptions). Authentication uses JSON Web Tokens issued at login and refreshed transparently by the frontend's API client, and every endpoint's queryset is scoped by the requesting user's role and, where relevant, their ownership of the underlying patient record."
    ),

    h2("3.9 Key Workflow Sequence Diagrams"),
    h3("3.9.1 Patient Self-Check / Triage Flow"),
    body(
      "Figure 3.5 traces a patient self-check from submission to result. The React app posts the reported symptoms and any available vitals to the Django clinical app, which forwards a symptom vector to the FastAPI machine-learning service and receives back a ranked set of diagnosis probabilities together with each prediction's SHAP-derived contributing factors. Django then applies its own triage rules — evaluating urgency based on both the model's output and any critical vital-sign thresholds — and, where a result is judged critical, raises an alert through the notifications app, before returning the combined diagnosis list and urgency banner to the patient."
    ),
    imageParagraph("fig_sequence_selfcheck.png", 500, 309),
    caption("Figure 3.5: Sequence Diagram — Patient Self-Check / Triage Flow"),

    h3("3.9.2 Appointment Booking with Doctor Calendar"),
    body(
      "Figure 3.6 traces the appointment booking flow, which was designed to be strictly additive to the platform's original freeform request-and-accept behaviour. When a patient requests available slots for a given doctor and date, Django computes open slots by subtracting already-booked appointments from that doctor's configured weekly availability windows. If the doctor has configured no availability at all, the computed slot list is empty and the frontend falls back to its original freeform datetime picker, exactly as it behaved before the calendar feature existed. If the patient instead selects a real, currently open slot, the booking is automatically confirmed (status ACCEPTED) rather than left pending, since the slot's availability was already verified server-side at the moment it was offered."
    ),
    imageParagraph("fig_sequence_appointment.png", 500, 309),
    caption("Figure 3.6: Sequence Diagram — Appointment Booking with Doctor Calendar"),

    h2("3.10 User Interface Design Principles"),
    bullet("Mobile-first layout: every screen is designed to be fully usable on a standard smartphone viewport before being adapted to larger screens."),
    bullet("Progressive disclosure of clinical detail: a patient sees a plain-language diagnosis list and urgency banner first, with SHAP contributing factors and further detail available without overwhelming the initial result."),
    bullet("Consistent role-based navigation: each of the four roles sees only the navigation items relevant to actions they are permitted to take, reducing the chance of a user attempting an action the API layer would in any case reject."),
    bullet("Clear labelling of simulated or demonstration behaviour: the Mobile Money payment panel, for instance, is visibly marked as a demo flow so that no user mistakes it for a live financial transaction."),

    h2("3.11 Chapter Summary"),
    body(
      "This chapter presented the functional and non-functional requirements driving ClinIQ's design, its four-layer system architecture, its use-case coverage across four actor roles, its entity-relationship data model, its role-based access control design, its machine-learning pipeline, an overview of its API organisation, and the detailed sequence of its two most central workflows. Chapter Four now documents how each of these design elements was implemented."
    ),

    pageBreak(),
  ];
}

module.exports = { chapter3 };
