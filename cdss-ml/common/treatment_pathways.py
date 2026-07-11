"""
Placeholder treatment-pathway text per disease label, keyed to match
common.vocab.DISEASES exactly. This is illustrative demo content for the
CDSS UI, not validated clinical guidance -- a real deployment would source
this from a maintained clinical knowledge base (e.g. WHO guidelines for the
endemic/infectious entries).
"""

TREATMENT_PATHWAYS = {
    # -- Endemic / infectious --
    "Malaria": "Confirm with rapid diagnostic test/microscopy; artemisinin-based combination therapy (ACT) for uncomplicated cases. Severe malaria (confusion, repeated vomiting, extreme weakness) requires urgent IV artesunate and hospitalization -- can be fatal within hours if untreated.",
    "Cholera": "Immediate oral rehydration salts (ORS); IV fluids for severe dehydration. Antibiotics (e.g. doxycycline) shorten illness in severe cases. Severe watery diarrhea with dehydration signs is a medical emergency -- can be fatal within hours without rapid rehydration.",
    "Typhoid fever": "Empiric antibiotics per local resistance patterns (e.g. ceftriaxone or fluoroquinolone); supportive care and hydration. Watch for bowel perforation (severe abdominal pain, rigid abdomen) -- surgical emergency if it occurs.",
    "Dengue fever": "Supportive care (fluids, acetaminophen -- avoid NSAIDs/aspirin due to bleeding risk); monitor platelet count. Warning signs (persistent vomiting, bleeding, abdominal pain, lethargy) indicate severe dengue -- seek emergency care immediately.",
    "Yellow fever": "Supportive care only (no specific antiviral); monitor for liver/kidney involvement and bleeding. Jaundice with bleeding or reduced urination signals severe disease -- seek emergency care immediately. Prevention via vaccination is key in endemic areas.",
    "Measles": "Supportive care (fluids, antipyretics); vitamin A per WHO guidance; isolate to prevent spread. Watch for complications (pneumonia, encephalitis) especially in malnourished children.",
    "Bacterial meningitis": "Medical emergency -- immediate IV antibiotics (e.g. ceftriaxone) without delay; hospitalization required. Fever with neck stiffness, severe headache, and confusion needs emergency care right away -- can be fatal or cause permanent damage within hours.",
    "Tuberculosis": "Multi-drug antitubercular therapy per local protocol (typically 6+ months); public health notification and contact tracing; screen for HIV co-infection.",
    "Schistosomiasis": "Praziquantel is first-line treatment; investigate for chronic organ involvement (liver, bladder) if long-standing infection suspected.",
    "Hepatitis A": "Supportive care -- most cases self-resolve; avoid alcohol/hepatotoxic drugs; ensure safe water/sanitation to prevent spread. Vaccination is effective prevention.",
    "Hepatitis B": "Refer for specialist evaluation of chronic infection; antivirals if indicated; screen close contacts and vaccinate them; avoid hepatotoxic substances.",
    "Lymphatic filariasis": "Antiparasitic treatment (e.g. diethylcarbamazine, where appropriate); manage lymphedema with hygiene and compression; refer for surgical evaluation if hydrocele present.",
    "Shigellosis": "Oral rehydration; antibiotics for moderate-to-severe cases per local resistance patterns. Bloody diarrhea with high fever warrants prompt evaluation.",
    "HIV-related opportunistic illness": "Refer urgently for HIV testing/staging and antiretroviral therapy initiation or review; treat the specific opportunistic infection identified; involve HIV care specialists.",
    "Severe acute malnutrition": "Urgent nutritional rehabilitation (therapeutic feeding per WHO protocol); treat underlying/concurrent infections; hospitalize if medical complications present -- can be fatal without prompt management.",
    "Sickle cell crisis": "Analgesia, hydration, and oxygen as needed; investigate for triggering infection; seek emergency care for severe pain, chest symptoms, or fever -- can escalate quickly.",
    "Rabies": "Medical emergency after any suspected exposure (animal bite/scratch) -- immediate wound care and post-exposure prophylaxis (vaccine +/- immunoglobulin) before symptoms start. Once symptoms appear, disease is almost universally fatal -- prevention/prompt prophylaxis is critical.",
    "Leptospirosis": "Antibiotics (e.g. doxycycline or penicillin) especially if started early; supportive care for organ involvement; seek care promptly after exposure to contaminated water with fever.",
    "Brucellosis": "Combination antibiotic therapy (e.g. doxycycline plus an aminoglycoside or rifampicin) for an extended course; investigate exposure source (unpasteurized dairy, livestock contact).",
    "Onchocerciasis": "Ivermectin treatment (repeated dosing per protocol); refer for eye examination if visual symptoms present to prevent progression to blindness.",
    "Whooping cough": "Antibiotics (e.g. azithromycin) especially if started early; supportive care; isolate from infants and unvaccinated contacts who are at highest risk.",
    "Chickenpox": "Supportive care (antihistamines for itch, antipyretics); antivirals if high-risk or severe; isolate until lesions crust over.",
    "Herpes zoster": "Antiviral therapy (e.g. valacyclovir) within 72h of rash onset; analgesia for pain control.",
    # -- Common primary-care presentations --
    "Influenza": "Supportive care (rest, fluids, antipyretics); consider oseltamivir if within 48h of symptom onset and high-risk.",
    "Common cold": "Supportive care: rest, fluids, OTC analgesics/decongestants as needed. No antibiotics indicated.",
    "Pneumonia": "Assess severity; empiric antibiotics per local guidelines; consider chest imaging and admission if severe (high fever, low oxygen, confusion).",
    "Bronchitis": "Supportive care; bronchodilators if wheezing; antibiotics generally not indicated unless bacterial superinfection suspected.",
    "Asthma": "Short-acting bronchodilator for acute symptoms; step up controller therapy (inhaled corticosteroid) if poorly controlled.",
    "Urinary tract infection": "Empiric oral antibiotics per local resistance patterns; urine culture if recurrent or complicated.",
    "Gastroenteritis": "Oral rehydration, antiemetics as needed; antibiotics only if bacterial etiology confirmed/suspected with red flags.",
    "Migraine": "Abortive therapy (triptan or NSAID) at onset; preventive therapy if frequent/disabling attacks.",
    "Tension headache": "OTC analgesics, stress management, regular sleep/hydration; consider prophylaxis if frequent.",
    "Acute sinusitis": "Symptomatic care (saline irrigation, analgesics); antibiotics if symptoms >10 days or severe/worsening.",
    "Pharyngitis": "Symptomatic care; rapid strep test to guide antibiotic use (penicillin/amoxicillin if positive).",
    "Otitis media": "Analgesics; antibiotics (amoxicillin) if severe, bilateral in young children, or no improvement in 48-72h.",
    "Conjunctivitis": "Supportive care; topical antibiotics if bacterial etiology suspected; advise hygiene to prevent spread.",
    "Allergic rhinitis": "Intranasal corticosteroid and/or oral antihistamine; identify and reduce allergen exposure.",
    "Anemia": "Identify underlying cause (nutritional, malaria, chronic disease, blood loss); supplement or transfuse based on severity and etiology.",
    "Appendicitis": "Surgical emergency -- surgical consult for likely appendectomy; IV antibiotics; urgent imaging/evaluation to confirm diagnosis. Worsening abdominal pain needs prompt evaluation.",
    "Cellulitis": "Oral or IV antibiotics depending on severity; elevate affected limb; mark borders to monitor progression.",
    # -- NCDs --
    "Hypertension": "Lifestyle modification; initiate/adjust antihypertensive (ACEi/ARB, CCB, or thiazide) per guideline targets.",
    "Type 2 diabetes mellitus": "Lifestyle modification; metformin first-line; add second agent if blood glucose above target.",
    "Type 1 diabetes mellitus": "Insulin therapy with glucose monitoring; refer for specialist regimen optimization.",
    "Hypothyroidism": "Levothyroxine replacement, titrated to response; recheck labs after dose changes.",
    "Hyperthyroidism": "Beta-blocker for symptom control; antithyroid medication or referral for definitive therapy.",
    "COPD exacerbation": "Short-acting bronchodilators, consider oral corticosteroids/antibiotics, assess need for oxygen/admission.",
    "Depression": "Psychotherapy (e.g. CBT) and/or antidepressant medication; safety assessment for suicidality.",
    "Generalized anxiety disorder": "Psychotherapy (CBT) and/or SSRI/SNRI; lifestyle measures (sleep, exercise, reduce caffeine).",
    "Osteoarthritis": "Weight management, physical therapy, analgesics (acetaminophen/NSAIDs); consider intra-articular injection.",
}

DEFAULT_TREATMENT_PATHWAY = "Refer to clinical guidelines for this condition; correlate with full clinical picture before treatment."
