const { h1, h2, h3, body, bullet, caption, imageParagraph, simpleTable, code, pageBreak } = require("./styles");

function chapter4() {
  return [
    h1("Chapter Four: Implementation"),

    h2("4.1 Introduction"),
    body(
      "This chapter documents how the design decisions of Chapter Three were implemented. It covers the development environment, the backend, the machine-learning microservice, and the frontend, before working through the implementation of each major feature in turn, the FHIR interoperability adapter, the platform's security implementation, and its containerised deployment architecture."
    ),

    h2("4.2 Development Environment and Tools"),
    body("Table 4.1 summarises the technology choices made at each architectural layer, alongside the specific purpose each serves."),
    simpleTable(
      ["Layer", "Technology", "Purpose"],
      [
        ["Backend", "Django 4.2, DRF, simplejwt, django-cors-headers", "REST API, JWT auth, role-based access control"],
        ["Backend data", "PostgreSQL (SQLite fallback), Redis, pywebpush", "Persistence, caching, Web Push delivery"],
        ["ML microservice", "FastAPI, Uvicorn, XGBoost, SHAP, pydantic", "Diagnosis inference and explainability"],
        ["Frontend", "React 18, Vite, TailwindCSS, React Router v6, Axios", "Single-page application and API client"],
        ["Maps & comms", "@react-google-maps/api, vite-plugin-pwa", "Pharmacy map, installable PWA shell"],
        ["Mobile packaging", "Capacitor, Android SDK, Gradle", "Native Android application build"],
        ["Interoperability", "fhir.resources (Python)", "FHIR R4 resource generation"],
        ["Testing & tooling", "Django test framework, Docker Compose, Git", "Automated tests, deployment, version control"],
      ],
      [1900, 3600, 3200]
    ),
    caption("Table 4.1: Technology Stack by Architectural Layer"),

    h2("4.3 Backend Implementation"),
    body(
      "The Django backend is organised as a set of focused apps rather than a single monolithic app, each owning one bounded area of the domain: accounts (users, authentication, role-based registration and staff creation), patients (patient and dependent profile records), clinical (self-checks, clinical records, diagnoses, prescriptions), appointments (booking, doctor availability, chat), pharmacies (the Douala pharmacy directory and on-duty logic), payments (the simulated Mobile Money flow), and notifications (critical alerts and Web Push subscriptions). Authentication is handled by djangorestframework-simplejwt: a client authenticates once against a login endpoint to receive a short-lived access token and a longer-lived refresh token, and the frontend's API client transparently exchanges an expired access token for a new one using the refresh token, retrying the original request rather than forcing the user to log in again."
    ),
    body(
      "Role-based access control is enforced through a combination of DRF permission classes and explicit, per-view ownership checks. A representative example is the clinical self-check endpoint, which must allow a patient to submit a self-check for themselves or for a dependent they manage, while rejecting a submission for any patient they do not manage — a check performed by comparing the submitted patient identifier's owning user against the authenticated request user, rather than trusting the client to submit only patients it is entitled to act for."
    ),

    h2("4.4 Machine-Learning Microservice Implementation"),
    body(
      "The FastAPI microservice exposes a small, focused surface: a /predict endpoint that accepts a structured symptom, vital-sign, and demographic payload and returns a ranked list of disease probabilities together with SHAP-derived contributing factors for the top candidates. Internally, the service loads a pre-trained XGBoost Booster (trained via a separate offline train.py pipeline) and a matching SHAP TreeExplainer at start-up, so that inference requests only need to run the already-fitted model rather than repeating any training work. The training pipeline itself combines a synthetic dataset generated to cover the full symptom-and-vitals feature space with the publicly available DDXPlus dataset, and applies a deliberate rebalancing step, implemented as part of this project, that increases the representation of malaria, typhoid fever, cholera, and other regionally prevalent conditions relative to their representation in the original, Western-centric source data."
    ),
    body("A simplified illustration of the explainability step is shown below:"),
    ...code([
      "explainer = shap.TreeExplainer(model)",
      "shap_values = explainer.shap_values(feature_vector)",
      "top_factors = sorted(",
      "    zip(feature_names, shap_values[predicted_class]),",
      "    key=lambda pair: abs(pair[1]), reverse=True,",
      ")[:5]",
    ]),
    body(
      "The Django clinical app calls this microservice over internal HTTP (via the httpx library) rather than importing the model directly, keeping the machine-learning component independently deployable and testable in isolation from the rest of the platform."
    ),

    h2("4.5 Frontend Implementation"),
    body(
      "The frontend is a single React 18 application built with Vite and styled with TailwindCSS, using React Router v6 for role-based routing: a patient, doctor, nurse, or administrator is routed to an entirely different navigation structure and set of pages after authentication, determined by the role encoded in their JWT and returned user profile. A shared Axios-based API client centralises token storage, attaches the current access token to every request, and transparently performs the refresh-token exchange described above on a 401 response. The same codebase is built three ways: directly as a browser-served single-page application, as an installable Progressive Web App via vite-plugin-pwa, and as a native Android application via Capacitor, discussed further in Section 4.6.10."
    ),

    h2("4.6 Key Feature Implementation"),

    h3("4.6.1 Patient Self-Triage Flow"),
    body(
      "A patient registers with basic demographic information, which creates both a User account and a primary Patient record (is_primary=True). From the self-check page, the patient (or a guardian, on behalf of a managed dependent) selects reported symptoms and optionally enters vital signs, and submits the check. Django validates that the submitted patient is owned by the requesting user, forwards the structured payload to the FastAPI microservice, applies urgency and red-flag rules on top of the returned diagnosis probabilities (for example, evaluating reported vitals against critical lab-value thresholds), and returns a combined result: a ranked diagnosis list, each entry's SHAP-derived contributing factors, and an urgency banner ranging from routine to seek-care-urgently. Where the result is judged clinically critical, a notification is raised through the notifications app independently of the response returned to the patient."
    ),

    h3("4.6.2 Appointments and Doctor Time-Slot Calendar"),
    body(
      "Appointments were implemented in two layers to preserve backward compatibility. The original behaviour — a patient submits a freeform requested date and time, which the doctor then accepts or declines — remains fully intact for any doctor who has not configured a calendar. A doctor may additionally define recurring weekly DoctorAvailability windows (day of week, start and end time, and slot length). A pure function, compute_open_slots, subtracts already-booked appointments and past times from these windows to produce a list of genuinely open slots for a requested date; when a doctor has configured no availability at all, this function simply returns an empty list, and the frontend falls back to the original freeform date-time input, so the addition of the calendar feature changes nothing for doctors who do not opt into it. When a patient books against a real, currently open slot, Django sets the appointment's status directly to ACCEPTED, since the slot's availability was already verified at the moment it was offered; a double-booking attempt against the same slot is rejected."
    ),

    h3("4.6.3 Doctor-Patient Chat"),
    body(
      "Each accepted or pending appointment carries an associated thread of ChatMessage records, allowing a patient and their doctor to exchange short messages tied to that specific consultation. The frontend polls for new messages at a short interval while a chat thread is open, and each new message triggers a Web Push notification to the other party where that party has an active push subscription, discussed in Section 4.6.9."
    ),

    h3("4.6.4 Douala Pharmacy Finder"),
    body(
      "The pharmacy directory is seeded with real pharmacy names, neighbourhoods, addresses, coordinates, and phone numbers spanning all five subdivisions of Douala — Douala I, II, III, IV (including Bonaberi), and V — rather than placeholder data, reflecting this project's emphasis on grounding the platform in the actual city it targets. Nearby pharmacies are located on an interactive Google Maps view (rendered with inline SVG data-URI marker icons rather than the legacy Google-hosted marker assets, for rendering reliability), sorted by Haversine distance from the patient's device location or selected neighbourhood. A deterministic, date-and-neighbourhood-based rotation function determines which pharmacies are shown as “on duty,” explicitly labelled in the interface as a simulated rotation rather than a live feed from the Ordre National des Pharmaciens, given the absence of a public real-time API for this data. Where a patient has an active prescription, a “Send via WhatsApp” action is offered next to any pharmacy with a listed phone number, constructing a wa.me click-to-chat link that pre-fills the medication summary as message text — a zero-cost integration requiring no API key or business account."
    ),

    h3("4.6.5 Family/Dependent Profiles"),
    body(
      "Supporting a single guardian account managing several dependents required relaxing the Patient model's relationship to its owning User from a strict one-to-one field to a foreign key, with an is_primary flag distinguishing the account holder's own record from dependents added afterward. Every endpoint that had previously assumed a single patient_profile per user — self-check submission, appointment booking, and clinical record history — was updated to instead validate that the specific patient identifier submitted in the request belongs to the authenticated user, returning a validation error rather than silently substituting the requester's own record when a mismatch occurs. A “Who is this for?” selector, populated from the user's managed patients and defaulting to the primary record, was added to both the self-check and appointment-booking pages."
    ),

    h3("4.6.6 Digital Prescriptions"),
    body(
      "Once a doctor has recorded a clinical visit, they may issue a Prescription linked to that visit, listing one or more medications (each with dosage, frequency, and duration) and optional notes. Patients see their prescriptions in reverse-chronological order and can forward a prescription's summary directly into the pharmacy finder, connecting two previously separate features of the platform into a single practical workflow: consult, prescribe, and then locate a pharmacy able to fulfil that prescription."
    ),

    h3("4.6.7 Video Consultation"),
    body(
      "Every appointment is assigned a random, unguessable video room identifier at creation time (generated with Python's secrets.token_urlsafe), avoiding sequentially enumerable room names. Once an appointment is accepted, both the patient and doctor can join an embedded video call rendered through the Jitsi Meet External API, loaded directly from Jitsi's public server — a deliberately zero-infrastructure choice, requiring no self-hosted media server, account, or API key. On the Android build specifically, camera and microphone access required two further steps beyond the web build: declaring the CAMERA and RECORD_AUDIO permissions in the application manifest, and overriding the native WebView's permission-request callback to bridge Android's runtime permission dialog into the getUserMedia() call the embedded video call makes from within the WebView, since Android does not do this automatically for WebView-hosted content."
    ),

    h3("4.6.8 Simulated Mobile Money Payment"),
    body(
      "A dedicated payments app models a Payment record against an appointment, capturing a provider choice (MTN Mobile Money or Orange Money), a phone number, and an amount in CFA francs (XAF). Because no live merchant account was available for this project, the payment is deliberately and visibly simulated: submitting a payment immediately marks it as completed server-side, and the interface displays a prominent notice that no real charge occurs. The implementation isolates this simulated confirmation behind a single, clearly marked point in the view logic, so that integrating a real MTN Mobile Money or Orange Money merchant API in the future is a contained change rather than a structural rewrite."
    ),

    h3("4.6.9 Progressive Web App and Push Notifications"),
    body(
      "The frontend is configured through vite-plugin-pwa to generate a Workbox-based service worker that precaches the application shell (markup, scripts, styles, and icon), so that the self-check page and the rest of the installed application load even without network connectivity; API requests are explicitly excluded from this cache and always go to the network, since submitting a self-check or booking an appointment inherently requires connectivity. Push notifications use a self-generated VAPID key pair rather than a third-party push provider account: the backend exposes its public key, the frontend requests notification permission and subscribes the browser's push manager, and the resulting subscription is stored server-side; Django then sends a push notification alongside — not instead of — the existing chat-polling mechanism whenever an appointment's status changes or a new chat message arrives, so push failures never leave a user without updates."
    ),

    h3("4.6.10 Android Native Wrapper"),
    body(
      "Beyond the installable web PWA, ClinIQ was packaged as a native Android application using Capacitor, wrapping the same React build inside a WebView-based native shell rather than requiring a separate mobile codebase. Two configuration details were necessary specifically for the native build: an Android network security configuration explicitly permitting cleartext (non-HTTPS) traffic to the development backend's address, since the production design assumes HTTPS but local development and demonstration rely on plain HTTP; and, as already noted, a WebView permission bridge for camera and microphone access. The Progressive Web App's own service worker was deliberately excluded from the Capacitor build specifically, since a native app wrapper already behaves as an “installed” application and a service worker layered underneath it risks caching a stale JavaScript bundle across app reinstalls, an issue encountered and resolved during this project's own device testing on a physical Android handset."
    ),

    h2("4.7 FHIR R4 Interoperability Adapter"),
    body(
      "To ground the platform in a recognised health-data interoperability standard rather than an entirely bespoke internal format, an adapter module generates valid FHIR R4 resource representations — Patient, Observation, and Condition — from ClinIQ's internal data model, using the fhir.resources Python library. This adapter is not currently wired to any external hospital information system, but demonstrates that the internal data model was designed with a clean mapping to FHIR in mind, positioning the platform for genuine interoperability work as a natural next step rather than a retrofit."
    ),

    h2("4.8 Security Implementation"),
    bullet("JSON Web Token authentication with short-lived access tokens and longer-lived, rotating refresh tokens."),
    bullet("Role-based permission classes on every API view, combined with explicit ownership checks wherever a request references a specific patient, appointment, or clinical record."),
    bullet("Passwords are never stored or transmitted in plain text; Django's password hashing is used throughout, including for administrator-created staff accounts."),
    bullet("An audit log records staff-relevant clinical actions, reviewable by administrators."),
    bullet("The Android build's network security configuration scopes its cleartext exception narrowly to the specific development backend address rather than permitting cleartext traffic globally."),

    h2("4.9 Deployment Architecture"),
    body(
      "ClinIQ is defined as a set of Docker Compose services, shown in Figure 4.1: a static frontend build served by nginx, the Django application server (gunicorn), the FastAPI machine-learning microservice (uvicorn), PostgreSQL, and Redis, with the trained XGBoost model artifact made available to the machine-learning service through a shared volume. This containerised definition allows the entire platform to be brought up with a single command on any Docker-capable host, and mirrors the same service boundaries used during local, non-containerised development, where PostgreSQL falls back to a local SQLite database file when a Docker environment is unavailable."
    ),
    imageParagraph("fig_deployment.png", 500, 316),
    caption("Figure 4.1: Docker Compose Deployment Diagram"),
    body(
      "Beyond local and containerised development, ClinIQ has been deployed to a live hosting environment for demonstration purposes, using this same service definition rather than a bespoke deployment configuration, so that the deployed instance faithfully reflects the architecture described throughout this chapter. The platform is reachable at [LIVE DEPLOYMENT URL] for evaluation."
    ),

    h2("4.10 Chapter Summary"),
    body(
      "This chapter documented the implementation of ClinIQ across its backend, machine-learning microservice, and frontend, and walked through how each of its ten key features — self-triage, appointments and the doctor calendar, chat, the pharmacy finder, family profiles, prescriptions, video consultation, simulated Mobile Money, the Progressive Web App with push notifications, and the Android native wrapper — was built, with particular attention to the design decisions that kept each addition backward-compatible with the platform's existing behaviour. It also described the FHIR interoperability adapter, the platform's security implementation, and its containerised deployment architecture. Chapter Five now presents the results of validating this implementation, through both automated testing and manual, end-to-end verification."
    ),

    pageBreak(),
  ];
}

module.exports = { chapter4 };
