const { h1, h2, h3, body, bullet, caption, imageParagraph, pageBreak } = require("./styles");

function chapter0() {
  return [
    h1("General Introduction", { pageBreakBefore: false }),

    h2("0.1 Background and Context of the Study"),
    body(
      "Timely access to medical guidance is one of the most persistent challenges facing urban and peri-urban populations across Sub-Saharan Africa. Unlike the chronic, slow-moving conditions that dominate clinical decision support literature in high-income countries, the diseases that most frequently bring patients into contact with the health system in a city such as Douala, Cameroon, are acute and fast-moving: malaria, typhoid fever, cholera, respiratory infections, and diarrhoeal illness. Each of these can escalate from mild discomfort to a medical emergency within a matter of hours, yet the health-seeking pathway available to most residents outside of standard clinic hours remains largely unchanged from decades past — wait until morning, visit a pharmacy and describe symptoms informally, or, in more severe cases, travel to the nearest emergency department without any prior triage."
    ),
    body(
      "This project starts from a simple, concrete scenario: a parent whose child develops a fever at ten o'clock at night. There is no clinic open, no doctor to call, and no reliable way to judge whether this is an ordinary childhood fever that can wait until morning or an early sign of malaria that needs urgent attention. The parent is left to guess, often relying on incomplete information, rumour, or a pharmacist without full access to the child's history. ClinIQ was conceived directly around this scenario — not as a replacement for a doctor, but as a bridge between the moment symptoms appear and the moment a clinician can be reached."
    ),

    h3("0.1.1 Disease Burden and Digital Health Needs in Sub-Saharan Africa"),
    body(
      "Malaria alone accounted for an estimated 94% of global malaria cases and 95% of malaria deaths occurring in the WHO African Region in recent years, with children under five bearing a disproportionate share of that mortality (World Health Organization [WHO], 2023). Typhoid fever remains endemic across much of West and Central Africa, driven by inconsistent access to safe water and sanitation, and periodic cholera outbreaks continue to affect coastal and riverine communities, including areas within the Littoral Region of Cameroon where Douala is located. Unlike the respiratory and cardiovascular conditions that dominate clinical decision support research originating from Europe and North America, these infectious, rapidly progressing diseases demand a different kind of digital health tool — one built for urgency, for symptom ambiguity in the early stages of illness, and for a population that primarily accesses the internet through a smartphone rather than a desktop computer."
    ),
    body(
      "The World Health Organization's Global Strategy on Digital Health 2020–2025 explicitly frames digital health not as a stand-alone innovation but as a means of strengthening health systems when it is designed around real users, integrated into how care is actually sought, and governed responsibly (WHO, 2021). This distinction is central to the motivation behind ClinIQ: the goal was never to build “another app,” but to design a platform that reflects how people in Douala actually behave when they fall ill — checking symptoms informally, seeking a nearby pharmacy, and only escalating to a formal consultation once the situation is judged serious enough."
    ),

    h3("0.1.2 Healthcare Access Patterns in Douala"),
    body(
      "Douala, Cameroon's largest city and principal economic hub, is administratively divided into five subdivisions — Douala I, II, III, IV (which includes the densely populated Bonaberi area across the Wouri river), and V. Access to pharmacies and clinics varies considerably across these subdivisions, and Cameroon's pharmacy sector operates a rotating “on-duty” (pharmacie de garde) system so that at least one pharmacy remains open overnight in each zone. In practice, however, knowledge of which pharmacy is on duty on a given night is not readily available to most residents; it typically requires either prior local knowledge or a phone call to a pharmacy that may itself be closed."
    ),
    body(
      "This project's scope was therefore deliberately widened, during requirements gathering, from a single hospital's respiratory unit (the kind of narrow, hospital-embedded scope common in comparable student projects) to the more general pattern of self-directed, pharmacy-mediated care-seeking that characterises how most Douala residents actually interact with the health system before ever reaching a doctor."
    ),

    imageParagraph("fig_context.png", 520, 348),
    caption("Figure 0.1: Context Diagram of the ClinIQ Platform"),

    h3("0.1.3 Motivation for an AI-Enabled Clinical Decision Support Platform"),
    body(
      "The motivation for ClinIQ rests on three observations gathered informally through conversations with pharmacists, patients, and medical students in Douala during the early phase of this project. First, patients rarely present with a single, unambiguous symptom; they present with combinations — fever and headache, or fever and abdominal pain — that could plausibly indicate several different conditions, and distinguishing between them without laboratory testing is genuinely difficult even for trained clinicians. Second, the cost and time of a full consultation are frequently weighed against the perceived severity of the symptoms, meaning that many patients delay seeking care until a condition has already progressed. Third, when patients do go online to search their symptoms, they are met either with generic, Western-centric symptom checkers that barely mention malaria or typhoid, or with unqualified information from forums and social media."
    ),
    body(
      "ClinIQ addresses this gap by combining a machine-learning classifier trained on a symptom vocabulary rebalanced toward the disease burden of the region with an explainability layer (SHAP) that shows precisely which reported symptoms and vital signs drove a given prediction — so that the result is never presented as an unqualified verdict, but always as a transparent, provisional signal intended to guide the decision of whether, and how urgently, to seek in-person care."
    ),

    h2("0.2 Problem Statement"),
    body(
      "Residents of Douala who experience the onset of acute symptoms outside of normal clinic hours currently have no structured, trustworthy way to assess the likely severity of their condition or to identify where to seek help. Existing digital symptom checkers are not adapted to the diseases most prevalent in the region, hospital information systems assume the patient has already reached a facility, and pharmacy on-duty information is not consistently accessible to the public. At the same time, clinicians who do see these patients lack a unified digital tool that connects the patient's self-reported history to a structured clinical record, decision support, appointment scheduling, and prescription issuance."
    ),
    body(
      "The engineering problem addressed by this project is therefore the design and implementation of an integrated, role-aware, explainable clinical decision support and telehealth platform that (a) gives patients an accessible, AI-assisted, non-diagnostic self-triage capability at any hour; (b) connects that self-check seamlessly into a full clinical workflow once a patient chooses to see a doctor; and (c) is adapted, from the ground up, to the disease burden, infrastructure constraints, and care-seeking behaviour specific to Douala and comparable Sub-Saharan African urban contexts."
    ),

    h2("0.3 Aim and Objectives of the Project"),
    body(
      "The general aim of the project is to design and implement ClinIQ, an AI-powered clinical decision support and telehealth platform adapted to the disease burden and healthcare access realities of Douala, Cameroon, spanning patient self-triage, clinician decision support, and the surrounding administrative and communication workflows needed to make the platform usable in practice."
    ),

    h3("0.3.1 Main Objective"),
    body(
      "The main objective of this project is to develop a functional, end-to-end AI-enabled clinical decision support system that allows patients to self-triage symptoms with explainable machine-learning assistance, connects them to doctors and nurses through a role-based platform, and supports the surrounding workflows — appointments, prescriptions, pharmacy access, and payment — needed for the system to function as a realistic telehealth product rather than a proof-of-concept diagnostic model alone."
    ),

    h3("0.3.2 Specific Objectives"),
    bullet("To analyse the existing, largely informal process by which residents of Douala seek care for acute symptoms, and to identify the specific weaknesses this project should address."),
    bullet("To design and train a machine-learning model for differential diagnosis whose disease and symptom vocabulary reflects the burden of illness in Sub-Saharan Africa rather than a Western clinical dataset."),
    bullet("To integrate model explainability (SHAP) so that every prediction is accompanied by the specific contributing factors, avoiding an unqualified “black-box” diagnosis."),
    bullet("To design a role-based system architecture (Administrator, Doctor, Nurse, Patient) that preserves clinical accountability, data confidentiality, and appropriate access boundaries between roles and between patients and the family members they manage."),
    bullet("To implement a patient-facing self-triage flow that produces an urgency classification and, where clinically appropriate, escalates automatically to a critical alert."),
    bullet("To implement a full clinician workflow: patient records, clinical consultation documentation, diagnosis review, and digital prescription issuance."),
    bullet("To integrate the platform with real, geolocated pharmacy data covering all five subdivisions of Douala, including an on-duty rotation model and low-friction prescription sharing via WhatsApp."),
    bullet("To implement appointment scheduling that supports both a doctor-configured availability calendar with automatic confirmation and a fallback freeform request-and-accept flow."),
    bullet("To extend the platform beyond the web browser through a Progressive Web App and a native Android application, and to validate the system through automated and manual testing."),

    h2("0.4 Significance of the Project"),
    body(
      "This project is significant at three levels. At the technical level, it demonstrates that a clinically-aware, explainable decision-support system can be built end-to-end using entirely open and freely available tools, without dependence on proprietary AI APIs, paid mapping services beyond a generous free tier, or a live payment merchant account — a replicability concern that matters directly for resource-constrained health-technology initiatives in the region. At the practical level, it offers a concrete, working demonstration of how a single guardian's phone can extend basic triage capability to an entire household, which matters given that children bear a disproportionate share of the malaria burden in the region. At the academic level, it contributes a worked example of adapting a clinical decision support system — a category of software historically developed for well-resourced, chronic-disease-focused health systems — to the acute, infectious-disease-dominated, mobile-first context of a Sub-Saharan African city."
    ),

    h2("0.5 Scope of the Project"),
    body(
      "The scope of this project covers the full software stack required to operate ClinIQ as a functioning platform: a Django REST Framework backend with role-based access control; a FastAPI machine-learning microservice hosting an XGBoost classifier and a SHAP explainability layer; a React-based frontend delivered as a responsive web application, an installable Progressive Web App, and a native Android application; and the supporting features that make the platform usable in a real Douala context — pharmacy data covering Douala I–V, appointment scheduling, doctor-patient chat, digital prescriptions, video consultation, and a simulated Mobile Money payment flow. The platform has additionally been deployed to a live hosting environment for demonstration purposes, using the same containerised configuration described in Chapter Four. The scope explicitly excludes building or integrating hardware devices (such as wearable vital-sign monitors), and excludes SMS-based notifications, which would require a paid third-party gateway account not available for this project."
    ),

    h2("0.6 Limitations of the Project"),
    bullet("The machine-learning model is trained on a combination of a synthetic dataset and the publicly available DDXPlus dataset rebalanced toward regionally relevant diseases; it is not trained on real, de-identified patient data from a Cameroonian hospital, which would require ethical clearance and institutional partnership beyond the scope of a final year project."),
    bullet("The Mobile Money payment flow is explicitly and visibly simulated. Integrating the real MTN Mobile Money or Orange Money merchant APIs requires a registered business merchant account, which was not available at the time of this project."),
    bullet("SMS notifications were considered but excluded, since a production SMS gateway (e.g., Twilio, or a local aggregator) requires a funded account; the system instead relies on in-app notifications, Web Push, and WhatsApp click-to-chat, all of which are free."),
    bullet("The pharmacy on-duty rotation is a deterministic, date-based simulation rather than a live feed from the Ordre National des Pharmaciens du Cameroun, since no public real-time API for this data currently exists."),
    bullet("While the platform has been deployed to a live hosting environment for demonstration purposes, it has not been exposed to real user traffic at production scale, nor has it undergone a full production-hardening pass (dedicated monitoring, autoscaling, and a paid-tier managed database), which remains appropriate future work beyond the scope of this project."),

    h2("0.7 Methodological Overview"),
    body(
      "The project followed an iterative, feature-driven development methodology rather than a single up-front waterfall design. An initial version of the platform was built covering the core clinical decision support loop (patient self-check, ML-assisted diagnosis, clinician review). Each subsequent phase then added a coherent slice of functionality — first adapting the machine-learning model to the regional disease burden, then adding patient self-registration and the self-triage flow, then staff management and appointments, then the Douala pharmacy directory, and finally a set of six features (digital prescriptions, family profiles, a doctor calendar, a Progressive Web App, video consultation, and simulated Mobile Money) added in direct response to a self-critique of the platform's completeness as a telehealth product. Each phase was accompanied by automated backend tests and a manual, browser-based verification pass before being considered complete, and the final Android packaging phase was validated on a physical device (a Huawei P40) rather than an emulator alone."
    ),

    h2("0.8 Organization of the Report"),
    body(
      "This report is organized into five chapters, in addition to this general introduction and a general conclusion. Chapter One presents the project environment: the healthcare access context of Douala, the existing, largely informal care-seeking process, and the weaknesses that motivate ClinIQ. Chapter Two reviews the literature and related concepts underpinning the project, from the epidemiology of the diseases in scope to clinical decision support systems, explainable machine learning, and comparable existing solutions. Chapter Three presents the system analysis and design, including the requirements, architecture, data model, and the key workflows expressed as sequence diagrams. Chapter Four documents the implementation of each layer of the system and each major feature. Chapter Five presents the results of functional validation, machine-learning model evaluation, and automated testing, together with a discussion of the platform's achievements, challenges, and limitations. The report closes with a general conclusion summarising the project's contributions and outlining directions for future work."
    ),

    pageBreak(),
  ];
}

module.exports = { chapter0 };
