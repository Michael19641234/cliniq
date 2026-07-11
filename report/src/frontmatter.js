const {
  Paragraph,
  TextRun,
  AlignmentType,
  TableOfContents,
  UnderlineType,
  TabStopType,
} = require("docx");
const { FONT, BODY_SIZE, sq, body, h2, pageBreak, imageParagraph, caption } = require("./styles");

function centered(text, opts = {}) {
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: opts.after ?? 120 },
    children: [
      new TextRun({
        text: sq(text),
        font: FONT,
        size: opts.size || BODY_SIZE,
        bold: opts.bold,
        underline: opts.underline ? { type: UnderlineType.SINGLE } : undefined,
      }),
    ],
  });
}

function blank(n = 1) {
  return Array.from({ length: n }, () => new Paragraph({ children: [new TextRun({ text: "" })] }));
}

function titlePage() {
  return [
    centered("REPUBLIC OF CAMEROON", { size: 20 }),
    centered("Peace – Work – Fatherland", { size: 20, italics: true }),
    ...blank(1),
    centered("INSTITUT UNIVERSITAIRE DE LA CÔTE (IUC)", { size: 26, bold: true }),
    centered("DOUALA, CAMEROON", { size: 22 }),
    ...blank(1),
    centered("SCHOOL OF ENGINEERING AND APPLIED SCIENCES", { size: 24, bold: true }),
    centered("DEPARTMENT OF COMPUTER ENGINEERING", { size: 24, bold: true }),
    ...blank(3),
    centered("[ INSTITUTION LOGO ]", { size: 20, italics: true }),
    ...blank(3),
    centered("CLINIQ: AN AI-POWERED CLINICAL DECISION SUPPORT AND", { size: 30, bold: true, after: 40 }),
    centered("TELEHEALTH PLATFORM FOR DOUALA, CAMEROON", { size: 30, bold: true, after: 40 }),
    ...blank(2),
    centered(
      "A Final Year Project Report Submitted in Partial Fulfilment of the Requirements for the",
      { size: 21, italics: true, after: 40 }
    ),
    centered("Award of the Bachelor of Engineering Degree in Computer Science", { size: 21, italics: true }),
    ...blank(3),
    centered("Presented by:", { size: 22 }),
    centered("NDJOUDE MADA'AH FREDDY MAEL", { size: 24, bold: true }),
    centered("Matricule: IUC22E0075450", { size: 22 }),
    ...blank(3),
    centered("Academic Supervisor:", { size: 22 }),
    centered("_______________________________", { size: 22 }),
    ...blank(3),
    centered("Academic Year: 2025 – 2026", { size: 22, bold: true }),
    pageBreak(),
  ];
}

function declaration() {
  return [
    h2("Declaration"),
    body(
      "I, NDJOUDE MADA'AH FREDDY MAEL, Matricule IUC22E0075450, hereby declare that this final year project report, titled “ClinIQ: An AI-Powered Clinical Decision Support and Telehealth Platform for Douala, Cameroon,” is the result of my own original work carried out in fulfilment of the requirements for the award of the Bachelor of Engineering Degree in Computer Science at the Institut Universitaire de la Côte (IUC), Douala."
    ),
    body(
      "I further declare that this work has not been submitted, in whole or in part, to any other institution for the award of any other degree or professional qualification, and that all sources of information used in this report have been duly acknowledged by means of complete references."
    ),
    ...blank(2),
    body("Signed: _______________________________", { align: AlignmentType.LEFT }),
    body("Date: _______________________________", { align: AlignmentType.LEFT }),
    pageBreak(),
  ];
}

function dedication() {
  return [
    h2("Dedication"),
    body(
      "To my parents, whose sacrifices, prayers, and unwavering belief in my potential have carried me through every stage of this academic journey; to my family, for their patience and constant encouragement; and to everyone who has ever waited too long in a queue for care that should have reached them sooner — this work is dedicated to you.",
      { align: AlignmentType.CENTER, italics: true }
    ),
    pageBreak(),
  ];
}

function acknowledgments() {
  return [
    h2("Acknowledgments"),
    body(
      "I would first like to express my deepest gratitude to God for the strength, health, and clarity of mind granted to me throughout the design, development, and documentation of this project."
    ),
    body(
      "I am sincerely grateful to my academic supervisor, ______________________, for the guidance, patience, and constructive criticism that shaped this project from an idea into a working system."
    ),
    body(
      "My appreciation also goes to the entire teaching staff of the Department of Computer Engineering at the Institut Universitaire de la Côte for the technical foundation they built in me over the course of my studies, and to the administration of IUC for providing an environment conducive to research and innovation."
    ),
    body(
      "I would also like to thank my family and friends for their moral support, encouragement, and understanding during the long hours spent building, testing, and refining ClinIQ. Finally, I thank every classmate and peer who offered feedback, tested the application, and helped me see the project from a user's perspective."
    ),
    pageBreak(),
  ];
}

function abstractSection() {
  return [
    h2("Abstract"),
    body(
      "Access to timely medical guidance remains a significant challenge for many residents of Douala, Cameroon, particularly outside standard clinic hours, when common but potentially serious conditions such as malaria, typhoid fever, and cholera first present themselves. This project presents ClinIQ, an AI-powered Clinical Decision Support System (CDSS) and telehealth platform designed specifically around the disease burden and care-seeking realities of Sub-Saharan Africa. Unlike conventional hospital-management systems, ClinIQ is built around a dual purpose: giving patients an approximate, explainable self-triage result at any hour of the day, and giving clinicians a full decision-support toolkit once the patient reaches a consultation."
    ),
    body(
      "The system is implemented as a three-tier architecture. A Django REST Framework backend enforces role-based access control across four user roles — Administrator, Doctor, Nurse, and Patient — and coordinates clinical records, appointments, prescriptions, and pharmacy data. A FastAPI microservice hosts a gradient-boosted (XGBoost) multi-class classifier trained on a symptom-and-vitals dataset rebalanced toward diseases prevalent in Sub-Saharan Africa, paired with SHAP (SHapley Additive exPlanations) to surface the specific factors driving each prediction — a deliberate design choice so that neither the patient nor the clinician receives an unexplained “black-box” verdict. A React single-page application, additionally packaged as an installable Progressive Web App and as a native Android application via Capacitor, serves both patient self-triage and clinician workflows."
    ),
    body(
      "Beyond the core diagnostic loop, ClinIQ integrates features chosen deliberately for the Douala context: a real-data pharmacy finder covering all five subdivisions of Douala (Douala I–V, including Bonaberi) with an on-duty rotation model and WhatsApp-based prescription sharing; family/dependent profiles so a single guardian account can triage children, who bear a disproportionate share of the malaria burden; a doctor-configurable time-slot calendar with automatic booking confirmation; embedded video consultation; and a clearly-labelled simulated Mobile Money payment flow anticipating MTN Mobile Money and Orange Money integration. The system was validated through an automated test suite of 78 backend tests covering authentication, access control, and every clinical and administrative workflow, complemented by manual end-to-end verification across web, installed PWA, and native Android builds, and has been deployed to a live hosting environment for demonstration purposes."
    ),
    body(
      "The resulting platform demonstrates that a clinically-aware, explainable, and regionally-adapted decision-support system can be built end-to-end using open, freely available tools — without requiring proprietary AI APIs, paid mapping services beyond a free-tier quota, or a live payment merchant account — making the approach realistically replicable by other resource-constrained health-technology initiatives in the region."
    ),
    body("Keywords: Clinical Decision Support System, Explainable AI, XGBoost, SHAP, Telehealth, Progressive Web App, Sub-Saharan Africa, Douala, Cameroon.", { italics: true }),
    pageBreak(),
  ];
}

function resume() {
  return [
    h2("Résumé"),
    body(
      "L'accès à des conseils médicaux fiables et rapides demeure un défi majeur pour de nombreux habitants de Douala, au Cameroun, en particulier en dehors des heures d'ouverture classiques des centres de santé. Ce projet présente ClinIQ, un système d'aide à la décision clinique (CDSS) assisté par intelligence artificielle, conçu autour de la charge de morbidité et des réalités de recours aux soins propres à l'Afrique subsaharienne."
    ),
    body(
      "Le système repose sur une architecture à trois niveaux : une API Django REST Framework gérant l'authentification par rôle (administrateur, médecin, infirmier, patient), un microservice FastAPI hébergeant un modèle de classification XGBoost entraîné sur des données de symptômes réajustées pour refléter les maladies prévalentes en Afrique subsaharienne, associé à l'explicabilité SHAP, ainsi qu'une application React déclinée en application web installable (PWA) et en application Android native."
    ),
    body(
      "ClinIQ intègre également un annuaire de pharmacies couvrant les cinq arrondissements de Douala, des profils familiaux pour la prise en charge des enfants, un calendrier de rendez-vous configurable, la consultation vidéo, ainsi qu'un flux de paiement Mobile Money simulé. Le système a été validé par une suite de 78 tests automatisés ainsi que par des vérifications manuelles sur le web, la version PWA et l'application Android."
    ),
    body("Mots-clés : Système d'aide à la décision clinique, IA explicable, XGBoost, SHAP, télémédecine, application web progressive, Afrique subsaharienne, Douala, Cameroun.", { italics: true }),
    pageBreak(),
  ];
}

function abbreviations() {
  const items = [
    ["AI", "Artificial Intelligence"],
    ["API", "Application Programming Interface"],
    ["CDSS", "Clinical Decision Support System"],
    ["CRUD", "Create, Read, Update, Delete"],
    ["DRF", "Django REST Framework"],
    ["ERD", "Entity-Relationship Diagram"],
    ["FHIR", "Fast Healthcare Interoperability Resources"],
    ["HTTP(S)", "HyperText Transfer Protocol (Secure)"],
    ["JSON", "JavaScript Object Notation"],
    ["JWT", "JSON Web Token"],
    ["ML", "Machine Learning"],
    ["MTN MoMo", "MTN Mobile Money"],
    ["ORM", "Object-Relational Mapping"],
    ["PWA", "Progressive Web App"],
    ["RBAC", "Role-Based Access Control"],
    ["REST", "Representational State Transfer"],
    ["SHAP", "SHapley Additive exPlanations"],
    ["SPA", "Single-Page Application"],
    ["SQL", "Structured Query Language"],
    ["UI/UX", "User Interface / User Experience"],
    ["VAPID", "Voluntary Application Server Identification"],
    ["WHO", "World Health Organization"],
    ["XAF", "Central African CFA Franc"],
    ["XGBoost", "Extreme Gradient Boosting"],
  ];
  const rows = items.map(
    ([abbr, full]) =>
      new Paragraph({
        spacing: { after: 100 },
        children: [
          new TextRun({ text: `${abbr}\t`, font: FONT, size: BODY_SIZE, bold: true }),
          new TextRun({ text: full, font: FONT, size: BODY_SIZE }),
        ],
        tabStops: [{ type: TabStopType.LEFT, position: 1600 }],
      })
  );
  return [h2("List of Abbreviations"), ...rows, pageBreak()];
}

function listOfFigures() {
  const figs = [
    "Figure 0.1: Context Diagram of the ClinIQ Platform",
    "Figure 3.1: Layered System Architecture of ClinIQ",
    "Figure 3.2: Use-Case Diagram — Core ClinIQ Actors and Interactions",
    "Figure 3.3: Simplified Entity-Relationship Diagram of the ClinIQ Data Model",
    "Figure 3.4: Machine-Learning Training and Inference Pipeline",
    "Figure 3.5: Sequence Diagram — Patient Self-Check / Triage Flow",
    "Figure 3.6: Sequence Diagram — Appointment Booking with Doctor Calendar",
    "Figure 4.1: Docker Compose Deployment Diagram",
    "Figure 5.1: Staff Management Screen (Administrator Role)",
    "Figure 5.2: Diagnosis Results with SHAP Contributing Factors (Doctor Role)",
    "Figure 5.3: Patient Self-Check Symptom Form, with Family Member Selector",
    "Figure 5.4: Douala Pharmacy Finder with Live Google Maps View",
    "Figure 5.5: Accepted Appointment Showing Video Consultation, Completed Payment, and Chat Thread",
  ];
  return [
    h2("List of Figures"),
    ...figs.map((f) => body(f, { align: AlignmentType.LEFT, spacing: { after: 140 } })),
    pageBreak(),
  ];
}

function listOfTables() {
  const tables = [
    "Table 2.1: Key Diseases in the Project Scope and Representative Symptoms",
    "Table 2.2: Comparative Analysis of Existing Symptom-Checker and Telehealth Solutions",
    "Table 3.1: Role-Based Permissions Summary",
    "Table 4.1: Technology Stack by Architectural Layer",
    "Table 5.1: Illustrative Diagnosis Output with SHAP Contributing Factors",
    "Table 5.2: Automated Test Suite Coverage by Area",
    "Table A.1: Selected API Endpoints",
    "Table A.2: Demonstration Account Credentials",
  ];
  return [
    h2("List of Tables"),
    ...tables.map((t) => body(t, { align: AlignmentType.LEFT, spacing: { after: 140 } })),
    pageBreak(),
  ];
}

function tableOfContentsSection() {
  return [
    h2("Table of Contents"),
    body(
      "(This field updates automatically in Microsoft Word: right-click anywhere inside it and choose “Update Field,” or select it and press F9.)",
      { italics: true, spacing: { after: 200 } }
    ),
    new TableOfContents("Table of Contents", {
      hyperlink: true,
      headingStyleRange: "1-3",
    }),
    pageBreak(),
  ];
}

module.exports = {
  titlePage,
  declaration,
  dedication,
  acknowledgments,
  abstractSection,
  resume,
  abbreviations,
  listOfFigures,
  listOfTables,
  tableOfContentsSection,
};
