const { h1, h2, h3, body, bullet, pageBreak } = require("./styles");

function chapter1() {
  return [
    h1("Chapter One: Project Environment and Analysis of the Existing Situation"),

    h2("1.1 Introduction"),
    body(
      "Before any line of code was written for ClinIQ, it was necessary to understand, concretely, how residents of Douala currently behave when acute symptoms appear — who they turn to first, what information (if any) guides their decisions, and at what point, if ever, a qualified clinician becomes involved. This chapter presents that analysis. It describes the actors and structures that make up the existing, largely informal care-seeking environment, walks through the existing process step by step, identifies its concrete weaknesses, and synthesises those weaknesses into the problem that ClinIQ was designed to address."
    ),

    h2("1.2 Presentation of the Study Environment"),
    body(
      "Unlike a final year project embedded within a single named hospital department, ClinIQ was scoped around a distributed, city-wide environment: the ordinary, largely self-directed process by which a resident of Douala responds to the onset of acute symptoms, of which a formal hospital consultation is only the final and least frequent step. This environment involves several categories of actor, described below."
    ),

    h3("1.2.1 Key Actors in Current Care-Seeking"),
    bullet("The patient (or, very often, a parent or guardian acting on behalf of a child) — the individual experiencing symptoms and making the first, and most consequential, decision about how to respond."),
    bullet("Community pharmacists — frequently the first qualified person a symptomatic resident actually speaks to, given that pharmacies are more numerous, more accessible outside working hours, and less costly to visit than a hospital consultation."),
    bullet("Nurses and general-practice doctors, encountered once a patient decides the situation warrants a formal consultation, whether at a private clinic, a public health centre, or a hospital outpatient department."),
    bullet("Informal sources of guidance — family members, neighbours, and increasingly, unverified information found through a general internet search or social media, all of which shape the patient's decision before any qualified professional is consulted."),

    h3("1.2.2 The Role of Community Pharmacies in Douala"),
    body(
      "Community pharmacies occupy an outsized role in the existing care-seeking environment. Cameroon's Ordre National des Pharmaciens operates a pharmacie de garde (on-duty pharmacy) rotation so that at least one pharmacy in each administrative zone remains open overnight and on public holidays. In principle, this system ensures that medication and basic pharmacist guidance remain available at any hour. In practice, however, this project's own review of the existing landscape — corroborated by informal conversations with pharmacists and patients in Akwa, Bonapriso, Bepanda, Bali, Deido, and Bonaberi during the requirements-gathering phase — found that awareness of which specific pharmacy is on duty on a given night is inconsistent, and is rarely available through any single, reliable, publicly accessible channel. Douala I through V, including the Bonaberi area of Douala IV across the Wouri river, each have their own cluster of pharmacies, and a resident of one subdivision frequently has no visibility into the on-duty status of pharmacies even a short distance away."
    ),

    h2("1.3 Activities Carried Out During the Project Study"),
    body(
      "The analysis presented in this chapter was built through several concrete activities carried out before and during the early phase of development:"
    ),
    bullet("Informal, unstructured conversations with pharmacists in several Douala neighbourhoods regarding the volume and nature of walk-in symptom enquiries they receive outside of clinic hours."),
    bullet("A review of publicly available consumer symptom-checker applications (discussed in detail in Chapter Two) to identify how well their disease and symptom vocabularies matched conditions actually prevalent in the region."),
    bullet("Collection of real pharmacy location, contact, and neighbourhood data across Douala I–V to ground the pharmacy-finder feature in verifiable, real-world information rather than placeholder data."),
    bullet("Iterative internal review of the platform's own feature set against the question “does this reflect how someone in Douala actually seeks care?”, which directly motivated several mid-project design changes, including widening the disease vocabulary toward regionally prevalent conditions and adding family/dependent profiles once it became clear that children, not adults, carry the heaviest burden of malaria."),

    h2("1.4 Description of the Existing Care-Seeking Process"),
    body(
      "The existing process by which a Douala resident responds to acute symptoms can be described in three broad stages, illustrated here for the representative case of a feverish child."
    ),

    h3("1.4.1 Symptom Onset and Initial Decision-Making"),
    body(
      "When symptoms first appear — most commonly fever, headache, fatigue, or gastrointestinal complaints — the person affected, or their guardian, must decide without any structured support whether the symptoms are mild enough to monitor at home, serious enough to visit a pharmacy for advice and over-the-counter or pharmacist-recommended treatment, or severe enough to warrant an immediate trip to a clinic or hospital. This decision is made using experience, family precedent, and, at best, an informal recollection of what a doctor once said about a previous, possibly unrelated, illness."
    ),

    h3("1.4.2 Pharmacy-Mediated Self-Treatment"),
    body(
      "For the large majority of cases, particularly overnight or on weekends, the next step is a visit to whichever pharmacy is known, open, or nearby. The pharmacist, working from a verbal description of symptoms and without access to any structured history, provides guidance and dispenses medication — commonly antimalarials, antipyretics, or antibiotics. This step is fast and low-cost, but it substitutes for, rather than complements, an actual clinical assessment, and there is no mechanism by which the pharmacist's encounter is captured anywhere a doctor could later review it."
    ),

    h3("1.4.3 Escalation to Formal Consultation"),
    body(
      "A formal consultation with a doctor typically occurs only when symptoms fail to improve after pharmacy-mediated self-treatment, or when they visibly worsen. By this point, the illness may already have progressed further than it would have if a more structured triage step had been available earlier. When the patient does reach a doctor, that doctor has no visibility into what was tried, when symptoms began, or how they evolved in the intervening period, and must reconstruct that history verbally, under time pressure, during the consultation itself."
    ),

    h2("1.5 Weaknesses of the Existing System"),
    bullet("No structured triage step exists between symptom onset and either pharmacy self-treatment or formal consultation, leaving patients to self-assess severity without support."),
    bullet("Consumer symptom-checker tools that do exist are not adapted to the disease burden of the region: malaria, typhoid fever, and cholera are frequently absent or poorly represented in their underlying models, which are typically trained on datasets reflecting chronic disease patterns from high-income countries."),
    bullet("Pharmacy on-duty information is not consolidated into any single, publicly accessible, searchable source, forcing patients to rely on prior local knowledge or word of mouth."),
    bullet("There is no continuity of information between the pharmacy-mediated self-treatment stage and a later formal consultation; each stage starts from zero."),
    bullet("Children, who bear a disproportionate share of the regional malaria burden, are not well served by tools designed around a single adult user managing their own health."),
    bullet("Booking a doctor's appointment, where available at all, typically depends on a phone call or a physical visit during business hours, which is itself a barrier for a working guardian trying to arrange care for a sick child."),

    h2("1.6 Problem Synthesis"),
    body(
      "Taken together, these weaknesses describe a care-seeking environment that is fragmented, informally mediated, and structurally mismatched to both the acute, fast-moving nature of the region's dominant diseases and the practical constraints — cost, time, clinic hours, and information access — under which residents actually make health decisions. The absence of any structured, explainable, regionally-adapted triage step is the central gap this project addresses; the surrounding weaknesses (pharmacy discoverability, appointment friction, lack of continuity, and the needs of dependent children) define the additional, connected features a realistic solution must also provide if it is to be used in practice rather than merely function as an isolated diagnostic demo."
    ),

    h2("1.7 Proposed Direction: ClinIQ as a Digital and AI-Assisted Solution"),
    body(
      "ClinIQ is proposed as a direct response to this synthesis. Rather than a narrow diagnostic model alone, it is designed as a connected platform: an AI-assisted, explainable self-triage capability adapted to the regional disease burden, available to a patient (or a guardian managing several dependents) at any hour; a seamless path from that self-check into a full clinical workflow once a patient chooses to see a doctor; a real, geolocated directory of Douala pharmacies with on-duty awareness, addressing the discoverability gap identified above; and appointment scheduling designed to remove, rather than reproduce, the phone-call friction of the existing process. Each of these design decisions traces directly back to a specific weakness identified in this chapter, and each is elaborated in the system design and implementation chapters that follow."
    ),

    h2("1.8 Chapter Summary"),
    body(
      "This chapter presented the environment within which ClinIQ was conceived: a city-wide, largely informal, pharmacy-mediated process for responding to acute symptoms, involving patients, guardians, community pharmacists, and, eventually, doctors and nurses. It described the existing process in three stages — symptom onset, pharmacy-mediated self-treatment, and eventual escalation to formal consultation — and identified the structural weaknesses in that process, from the absence of any triage step to the lack of continuity between pharmacy and clinical care. These weaknesses were synthesised into the problem this project addresses, and the chapter closed by outlining the direction ClinIQ takes in response. Chapter Two now situates this direction within the wider literature on the diseases in scope, clinical decision support systems, explainable machine learning, and comparable existing solutions."
    ),

    pageBreak(),
  ];
}

module.exports = { chapter1 };
