const { h1, h2, h3, body, bullet, pageBreak } = require("./styles");

function conclusion() {
  return [
    h1("General Conclusion"),

    h2("Summary of the Problem Addressed"),
    body(
      "This project set out to address a concrete, everyday gap in healthcare access in Douala, Cameroon: the absence of any structured, trustworthy way for a resident to assess the likely severity of acute symptoms — most commonly associated with malaria, typhoid fever, and cholera — outside of standard clinic hours, and the fragmentation between informal, pharmacy-mediated self-treatment and eventual formal clinical consultation when one occurs. Existing digital symptom-checker tools were found to be poorly adapted to the disease burden of the region and disconnected from any surrounding telehealth workflow, while existing telehealth platforms assumed a consultation had already been decided upon."
    ),

    h2("Summary of Contributions"),
    h3("Technical Contributions"),
    bullet("A machine-learning differential-diagnosis model retrained on a symptom and disease vocabulary deliberately rebalanced toward conditions prevalent in Sub-Saharan Africa, paired with SHAP-based explainability so that every prediction is accompanied by its concrete contributing factors rather than an unqualified probability."),
    bullet("A role-based, ownership-aware backend architecture supporting four distinct user roles and, within the patient role, one guardian account managing several dependent family members without weakening access control between unrelated patients."),
    bullet("A backward-compatible doctor time-slot calendar layered additively onto an existing freeform appointment request/accept flow, verified not to change behaviour for doctors who do not configure it."),
    bullet("A single React codebase delivered three ways — browser, installable Progressive Web App, and native Android application — including the specific native permission-bridging and service-worker exclusion work required for camera/microphone access and cache freshness inside an Android WebView."),
    bullet("A FHIR R4 interoperability adapter demonstrating a clean mapping from ClinIQ's internal data model to a recognised health-data interoperability standard."),

    h3("Practical Contributions"),
    bullet("A real, geolocated directory of Douala pharmacies spanning all five subdivisions of the city, with an on-duty rotation model and zero-cost WhatsApp-based prescription sharing."),
    bullet("A demonstration that a clinically-aware, explainable, regionally-adapted decision-support platform can be built end-to-end using entirely free and open tooling — without a proprietary AI API, a paid mapping tier, an SMS gateway account, or a live payment merchant account — a replicability property directly relevant to other resource-constrained health-technology initiatives in the region."),
    bullet("A working, testable reference architecture for extending a browser-based clinical platform to a native Android application without duplicating the frontend codebase."),

    h2("Limitations of the Work"),
    body(
      "As detailed in Sections 0.6 and 5.9, the model is trained on synthetic and rebalanced public data rather than real hospital data; the Mobile Money flow is explicitly simulated pending a merchant account; SMS notifications were excluded for cost reasons; the pharmacy on-duty rotation is a deterministic simulation rather than a live official feed; and, while the platform has been deployed to a live hosting environment for demonstration purposes, it has not been exposed to real user traffic at production scale or evaluated by practising clinicians."
    ),

    h2("Difficulties Encountered"),
    body(
      "The most significant technical difficulty was ensuring that each of the platform's later feature additions — particularly family/dependent profiles, which required relaxing a core one-to-one data relationship — remained strictly backward-compatible with existing behaviour, verified through both automated tests and manual regression checks after every change. The most significant environmental difficulty arose late in the project, during native Android validation, where device- and network-specific issues (WebView permission handling, service worker persistence, and local-network firewall/isolation behaviour) required debugging outside the application code itself before the mobile build could be properly validated on a physical device."
    ),

    h2("Recommendations for Future Work"),
    bullet("Pursue a data-sharing agreement with a Cameroonian health facility to retrain the diagnostic model on real, de-identified local patient data, subject to appropriate ethical clearance."),
    bullet("Integrate the real MTN Mobile Money and Orange Money merchant APIs once a registered business account is available, replacing the current simulated confirmation step."),
    bullet("Establish a data-sharing arrangement with the Ordre National des Pharmaciens du Cameroun, or an equivalent local authority, to replace the simulated pharmacy on-duty rotation with a live, authoritative feed."),
    bullet("Add automated end-to-end and frontend UI tests to complement the existing backend test suite, particularly as the platform's feature surface continues to grow."),
    bullet("Conduct a structured usability evaluation with real patients and clinicians in Douala prior to any production deployment."),

    h2("Future Research Directions"),
    body(
      "Beyond the platform itself, this project points toward several open research questions worth pursuing: how explainable machine-learning triage tools of this kind affect actual care-seeking behaviour and time-to-consultation in comparable urban Sub-Saharan African settings; how best to validate a rebalanced disease-vocabulary model against real regional epidemiological data at scale; and how family-oriented self-triage tools, of the kind implemented here for dependent children, could be extended to other household health-management use cases beyond acute infectious disease."
    ),

    h2("Final Remarks"),
    body(
      "ClinIQ began from a single, deliberately concrete scenario: a parent facing a feverish child at ten o'clock at night, with no doctor to call and no reliable way to judge how urgently to act. Every design decision in this report traces back to that scenario and the wider pattern it represents. The resulting platform does not replace a doctor, and was never intended to; it exists to close the gap between the moment symptoms appear and the moment a clinician can be reached, using explainable artificial intelligence, real regional data, and free, accessible technology channels. It is offered here as evidence that clinically responsible, regionally-adapted digital health tools are within reach of a single final-year engineering project, and as a foundation for the future work outlined above."
    ),

    pageBreak(),
  ];
}

module.exports = { conclusion };
