const { h1, h2, h3, body, bullet, simpleTable, caption, pageBreak } = require("./styles");

function chapter2() {
  return [
    h1("Chapter Two: Literature Review and Related Concepts"),

    h2("2.1 Introduction"),
    body(
      "This chapter situates ClinIQ within the wider body of knowledge relevant to its design: the epidemiology of the diseases it targets, the established concept of a Clinical Decision Support System (CDSS), the machine-learning and explainability techniques used to build one responsibly, the broader field of mobile and telehealth systems for underserved populations, and the standards that govern health-data interoperability. The chapter closes with a review of existing symptom-checker and telehealth solutions, a comparative analysis of their limitations relative to the Douala context, and a statement of the specific research and engineering gap this project fills."
    ),

    h2("2.2 Overview of Diseases in the Project Scope"),
    body(
      "ClinIQ's symptom vocabulary and disease classes were deliberately rebalanced, during the machine-learning phase of this project, away from the chronic-disease-dominated vocabularies typical of Western clinical datasets and toward the acute, infectious conditions that dominate presentations in Douala. The four conditions below are illustrative of that shift."
    ),

    h3("2.2.1 Malaria"),
    body(
      "Malaria remains the leading cause of morbidity and mortality among the diseases considered in this project's scope. The WHO African Region carried an estimated 94% of global malaria cases and 95% of malaria deaths in recent reporting years, with children under five accounting for a disproportionate share of that mortality (WHO, 2023). Its early presentation — fever, chills, headache, and fatigue — overlaps substantially with several other conditions in the project's scope, making it a central test of any symptom-based differential diagnosis model built for this region."
    ),

    h3("2.2.2 Typhoid Fever"),
    body(
      "Typhoid fever, caused by Salmonella enterica serovar Typhi, remains endemic across much of West and Central Africa, closely linked to inconsistent access to safe water and sanitation infrastructure (WHO, 2018). Its symptom profile — sustained fever, abdominal pain, and headache — again overlaps with malaria in its early stages, reinforcing the need for a model that can weigh subtle differences in reported symptom combinations rather than relying on any single pathognomonic sign."
    ),

    h3("2.2.3 Cholera"),
    body(
      "Cholera outbreaks continue to affect coastal and riverine communities in Cameroon, including areas of the Littoral Region surrounding Douala, particularly during the rainy season when water sources are more easily contaminated (WHO, 2022). Unlike malaria and typhoid, cholera's presentation — sudden watery diarrhoea and rapid dehydration — is comparatively distinctive, but its capacity to progress to severe dehydration within hours makes it a critical case for the platform's urgency-classification logic rather than its differential-diagnosis logic alone."
    ),

    h3("2.2.4 Other Common Acute Conditions"),
    body(
      "Beyond these three, ClinIQ's training data and symptom vocabulary also cover common respiratory infections and general diarrhoeal illness, both of which are frequent causes of pharmacy and clinic visits in the region and which, like the three conditions above, can present with symptom combinations that are genuinely ambiguous without further assessment."
    ),
    body("Table 2.1 summarises the representative symptoms and regional relevance of the four condition groups discussed above."),
    simpleTable(
      ["Condition", "Representative symptoms", "Regional relevance"],
      [
        ["Malaria", "Fever, chills, headache, fatigue", "Leading cause of morbidity/mortality in the WHO African Region"],
        ["Typhoid fever", "Sustained fever, abdominal pain, headache", "Endemic across West and Central Africa"],
        ["Cholera", "Watery diarrhoea, rapid dehydration", "Periodic outbreaks in coastal/riverine Littoral communities"],
        ["Respiratory infections / diarrhoeal illness", "Cough, breathlessness, loose stools", "Frequent cause of pharmacy and clinic visits"],
      ],
      [2600, 3300, 2800]
    ),
    caption("Table 2.1: Key Diseases in the Project Scope and Representative Symptoms"),

    h2("2.3 Clinical Decision Support Systems in Healthcare"),
    body(
      "A Clinical Decision Support System is broadly defined as any system designed to enhance clinical decision-making by combining a patient's specific health information with a clinical knowledge base to generate case-specific advice (Sutton et al., 2020). CDSS research has historically concentrated on hospital-embedded systems supporting chronic disease management, drug-interaction checking, and diagnostic support for specialists in well-resourced settings. ClinIQ belongs to a comparatively less-studied category: a CDSS whose primary user, for its first and most time-critical function, is the patient rather than the clinician, and whose purpose is triage and escalation guidance rather than a definitive diagnosis."
    ),

    h2("2.4 Machine Learning for Differential Diagnosis"),
    body(
      "Gradient-boosted decision tree ensembles, and specifically the XGBoost algorithm (Chen & Guestrin, 2016), have become a widely adopted approach for structured, tabular classification problems of the kind posed by symptom-and-vitals-based differential diagnosis, owing to their strong performance on heterogeneous, moderately-sized datasets and their comparative interpretability relative to deep neural architectures. ClinIQ trains a multi-class XGBoost classifier (using a softmax-probability objective) over a symptom, vital-sign, and demographic feature vector, producing a ranked list of candidate conditions with associated probabilities rather than a single deterministic label — a design choice that reflects the genuine diagnostic uncertainty present at the point of self-reported, pre-consultation symptom entry."
    ),

    h2("2.5 Explainable Artificial Intelligence in Healthcare"),
    body(
      "A recurring concern in the deployment of machine learning within healthcare is the “black-box” problem: a model may achieve strong aggregate accuracy while offering no insight into why a specific prediction was made for a specific patient, which is clinically unacceptable when the prediction may influence a real health decision (Tonekaboni et al., 2019). SHAP (SHapley Additive exPlanations), introduced by Lundberg and Lee (2017), addresses this by attributing each model output to the individual input features that contributed to it, grounded in cooperative game theory's Shapley value. ClinIQ pairs its XGBoost classifier with a SHAP TreeExplainer so that every diagnosis returned to a patient or clinician is accompanied by the specific reported symptoms and vital signs that drove that particular prediction, rather than an unqualified probability figure alone."
    ),

    h2("2.6 Telehealth and Mobile Health for Underserved Populations"),
    body(
      "The WHO's Global Strategy on Digital Health 2020–2025 frames digital health interventions as valuable specifically when they strengthen, rather than bypass, existing health systems, and when they are designed around the infrastructure and behaviour realities of their intended users (WHO, 2021). For Sub-Saharan African urban contexts specifically, mobile-first design is not optional: smartphone-based internet access substantially outpaces desktop access, and tools such as WhatsApp are near-universally adopted communication channels. This body of work directly informed several of ClinIQ's design decisions, including delivering the platform as an installable Progressive Web App and native Android application rather than a desktop-first web portal, and using WhatsApp click-to-chat links, rather than a proprietary messaging integration, to share prescriptions with pharmacies."
    ),

    h2("2.7 FHIR and Health Data Interoperability Standards"),
    body(
      "Fast Healthcare Interoperability Resources (FHIR), maintained by HL7 International, defines a standardised, resource-based representation for clinical data intended to allow different health information systems to exchange data consistently (HL7 International, 2019). Although ClinIQ does not currently integrate with an external hospital information system, it was designed with future interoperability in mind: clinical records, diagnoses, and patient demographic data are structured internally in a way that maps cleanly onto FHIR's Patient, Observation, and Condition resources, and an adapter module capable of generating valid FHIR R4 resource representations from ClinIQ's internal data model was implemented as part of the system, discussed further in Chapter Four."
    ),

    h2("2.8 Review of Existing Solutions and Their Limitations"),
    body(
      "Several categories of existing solution overlap partially with ClinIQ's scope. Consumer symptom-checker applications such as Ada Health and Babylon Health's symptom checker offer AI-assisted, patient-facing triage, but their underlying disease models are built primarily around the chronic and communicable disease patterns of the high-income markets in which they were first developed, and neither presents its reasoning in a clinically transparent, per-prediction explainable form comparable to SHAP. General health-information platforms such as WebMD's symptom checker provide informational content but little in the way of a structured, probabilistic, or explainable assessment. Within Africa specifically, a growing number of telehealth platforms connect patients to doctors via chat or video consultation, but typically without an AI-assisted self-triage step preceding the consultation, and without the region-specific disease weighting this project applies."
    ),

    h2("2.9 Comparative Analysis of Existing Systems"),
    simpleTable(
      ["System / Category", "AI-assisted self-triage", "Regionally-adapted disease model", "Explainable predictions", "Integrated telehealth workflow"],
      [
        ["Ada Health / Babylon symptom checker", "Yes", "No", "No", "Partial"],
        ["WebMD Symptom Checker", "Limited", "No", "No", "No"],
        ["General African telehealth apps", "No", "N/A", "N/A", "Yes"],
        ["Hospital information systems", "No", "N/A", "N/A", "Yes (clinician-side only)"],
        ["ClinIQ (this project)", "Yes", "Yes", "Yes (SHAP)", "Yes"],
      ],
      [2400, 1400, 1600, 1300, 2000]
    ),
    caption("Table 2.2: Comparative Analysis of Existing Symptom-Checker and Telehealth Solutions"),

    h2("2.10 Research and Engineering Gap"),
    body(
      "The comparative analysis above identifies a specific, unfilled gap: no reviewed solution combines an AI-assisted, explainable, regionally-adapted self-triage step with a fully integrated telehealth workflow — appointments, clinical documentation, prescriptions, pharmacy access, and payment — within a single platform designed around the disease burden and infrastructure realities of a Sub-Saharan African city. Existing symptom checkers stop at the diagnostic suggestion; existing telehealth platforms start from the assumption that a consultation has already been decided upon. ClinIQ is positioned precisely at the connective step between these two categories of solution."
    ),

    h2("2.11 How ClinIQ Addresses the Gap"),
    body(
      "ClinIQ addresses this gap directly through the design choices elaborated across the remaining chapters of this report: a machine-learning model retrained on a symptom and disease vocabulary rebalanced toward malaria, typhoid fever, cholera, and related regionally prevalent conditions; SHAP-based explainability attached to every prediction; and a seamless architectural connection between the patient-facing self-triage flow and the full clinician-facing workflow, so that a self-check is not a dead end but the first recorded step in a continuous clinical record. The surrounding features — the Douala pharmacy directory, family/dependent profiles, the doctor calendar, video consultation, and the simulated Mobile Money flow — extend this connective design into the practical, everyday mechanics of how care is actually accessed in the city."
    ),

    h2("2.12 Chapter Summary"),
    body(
      "This chapter reviewed the epidemiological background of the diseases within ClinIQ's scope, the concept of a Clinical Decision Support System, the machine-learning and explainability techniques underpinning the platform's diagnostic component, the broader literature on mobile and telehealth systems for underserved populations, and the FHIR interoperability standard. It then reviewed existing symptom-checker and telehealth solutions, compared them against ClinIQ along four dimensions, and identified the specific research and engineering gap — the absence of an explainable, regionally-adapted self-triage step integrated into a full telehealth workflow — that this project addresses. Chapter Three now turns to the concrete system analysis and design decisions through which ClinIQ was built."
    ),

    pageBreak(),
  ];
}

module.exports = { chapter2 };
