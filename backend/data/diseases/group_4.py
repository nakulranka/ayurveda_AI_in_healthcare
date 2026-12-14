"""
Group 4 Diseases (DIS-101 to DIS-115):
Common Indian Infectious Viral Exanthems, ENT/Ophthalmic, Gynecological,
Seasonal Heat, Parasitic, and Dermatological Conditions missing from DIS-001..100.
All 15 entries comply with the mandatory 26-field clinical & Ayurvedic schema.
"""

GROUP_4_DISEASES = [
    {
        "disease_id": "DIS-101",
        "disease_name": "Chickenpox (Varicella)",
        "alternative_names": ["Varicella", "Laghu Masurika", "Choti Mata", "Varicella-Zoster Primary Infection"],
        "disease_category": "Infectious / Viral",
        "description": "Highly contagious acute viral infection caused by primary Varicella-Zoster Virus (VZV) infection, very common across India in children and non-immune adults, presenting with mild prodromal fever followed by successive crops of intensely itchy fluid-filled blisters that crust into scabs.",
        "common_symptoms": [
            "itchy fluid-filled blisters (vesicles) on a red base",
            "skin rash appearing in successive crops (macules, papules, vesicles, and crusts simultaneously)",
            "mild to moderate fever",
            "body ache and malaise",
            "loss of appetite",
            "generalized itching (pruritus)"
        ],
        "less_common_symptoms": [
            "headache",
            "painful blisters inside mouth or throat",
            "fatigue"
        ],
        "characteristic_symptoms": [
            "pleomorphic vesicular rash appearing in successive crops ('dewdrop on a rose petal' clear fluid blisters alongside crusted scabs simultaneously) starting on trunk/face"
        ],
        "distinguishing_symptoms": "Successive crops showing lesions at different stages (red spots, clear fluid blisters, and scabs at the same time) starting centrally on trunk and face; distinguished from Scabies (burrows in finger webs without fever), Dengue (flat petechial rash, no vesicles), and Herpes Zoster (unilateral band-like dermatome).",
        "possible_causes": ["Primary infection with Varicella-Zoster Virus (VZV) via respiratory droplets or direct vesicle fluid contact"],
        "risk_factors": ["Unvaccinated children and adults", "Close household or school contact", "Immunocompromised status", "Pregnancy (high complication risk)"],
        "typical_symptom_combinations": [
            ["itchy fluid-filled blisters (vesicles) on a red base", "mild to moderate fever", "generalized itching (pruritus)"],
            ["skin rash appearing in successive crops (macules, papules, vesicles, and crusts simultaneously)", "body ache and malaise"]
        ],
        "differential_diagnoses": ["Herpes Zoster (unilateral dermatomal distribution)", "Hand-Foot-and-Mouth Disease", "Scabies Infestation", "Impetigo", "Urticaria"],
        "recommended_diagnostic_tests": [
            "Clinical dermatological diagnosis (classic pleomorphic vesicular crops)",
            "Varicella-Zoster Virus PCR from vesicle swab (if atypical or immunocompromised)",
            "Complete Blood Count & chest X-ray (if respiratory symptoms develop)"
        ],
        "emergency_warning_signs": [
            "Shortness of breath, persistent cough, or chest pain (varicella pneumonia)",
            "Severe headache, stiff neck, confusion, or unsteady walking (cerebellar ataxia / encephalitis)",
            "Warm, spreading pus-filled redness around blisters (secondary bacterial cellulitis)",
            "High risk in pregnant women, newborns, and immunocompromised patients — consult a physician promptly"
        ],
        "ayurvedic_classification": "Laghu Masurika (Pitta-Kapha Pradhana Twak-Rakta Vikara)",
        "plant_name": "Neem (Nimba) / Guduchi",
        "botanical_name": "Azadirachta indica A. Juss. / Tinospora cordifolia",
        "plant_part_used": "Fresh leaves (Neem) / stem (Guduchi)",
        "traditional_preparation_method": "Neem leaf decoction (Nimba Kwatha) cooled for gentle topical sponging to soothe itching and reduce secondary skin infection; Guduchi decoction or lukewarm oatmeal/neem bath for supportive comfort",
        "documented_traditional_dosage": "External lukewarm wash with boiled & cooled Neem leaves; avoid scratching or applying unverified irritant pastes onto broken vesicles",
        "contraindications": ["Do NOT give aspirin to children/adolescents with chickenpox (Reye syndrome risk)", "Avoid breaking or scratching blisters"],
        "drug_interactions_and_safety": "Isolate patient until all lesions have crusted over. Seek immediate medical evaluation for adults, pregnant individuals, infants, or anyone with breathing or neurological symptoms; antiviral therapy (acyclovir) is physician-prescribed within 24 hours in high-risk cases.",
        "primary_source_references": [
            {"title": "Madhava Nidana, Masurika Nidana (Classical Exanthematous Fevers)", "organization": "Classical Compendium"},
            {"title": "WHO Varicella and Herpes Zoster Position Paper", "organization": "World Health Organization"},
            {"title": "CCRAS Clinical Guidelines on Twak Vikara & Neem (Azadirachta indica)", "organization": "Ministry of AYUSH / CCRAS"}
        ],
        "evidence_quality_and_limitations": "Traditional supportive skin-soothing role of Neem wash is documented; systemic antiviral management and isolation follow standard clinical protocols.",
        "ayurvedic_remedies": [
            {
                "remedy_name": "Nimba Patra Snana (Cooled Neem Leaf Wash) & Guduchi",
                "plant_name": "Neem (Azadirachta indica) and Guduchi",
                "botanical_name": "Azadirachta indica A. Juss.",
                "plant_part_used": "Mature leaves",
                "traditional_preparation_method": "Boil handful of clean Neem leaves in water, cool completely to room temperature, and gently dab/rinse skin without rubbing blisters",
                "documented_traditional_dosage": "Topical cool wash once or twice daily for pruritus relief",
                "contraindications": ["Do not scrub open blisters", "Avoid aspirin in viral febrile children"],
                "drug_interactions_and_safety": "Supports skin hygiene and itch relief; seek doctor care promptly for pregnant patients or severe fever",
                "primary_source_references": [{"title": "CCRAS Monograph on Azadirachta indica", "organization": "CCRAS"}],
                "evidence_quality_and_limitations": "Supportive topical antipruritic & antimicrobial skin hygiene only."
            }
        ]
    },
    {
        "disease_id": "DIS-102",
        "disease_name": "Measles (Rubeola)",
        "alternative_names": ["Rubeola", "Khasra", "Romantika"],
        "disease_category": "Infectious / Viral",
        "description": "Highly contagious acute viral illness caused by the measles virus (Morbillivirus), characterized by a high febrile prodrome with cough, runny nose, and red watery eyes followed by tiny white Koplik spots inside the cheeks and a spreading blotchy red maculopapular rash.",
        "common_symptoms": [
            "high fever",
            "dry cough",
            "runny nose (coryza)",
            "red watery eyes (conjunctivitis)",
            "maculopapular blotchy red rash spreading from hairline downward",
            "sensitivity to light (photophobia)"
        ],
        "less_common_symptoms": [
            "diarrhea",
            "loss of appetite",
            "fatigue"
        ],
        "characteristic_symptoms": [
            "Koplik spots (tiny bluish-white grains on bright red buccal mucosa inside cheeks) preceding a blotchy red rash spreading downward from face to trunk"
        ],
        "distinguishing_symptoms": "Classic triad of Cough, Coryza, and Conjunctivitis ('3 Cs') plus Koplik spots inside the mouth before the face-downward blotchy rash; distinguished from Chickenpox (no vesicles/blisters) and Dengue (no coryza/Koplik spots).",
        "possible_causes": ["Morbillivirus infection spread via airborne respiratory droplets"],
        "risk_factors": ["Incomplete immunization", "Malnutrition and Vitamin A deficiency", "Crowded living conditions"],
        "typical_symptom_combinations": [
            ["high fever", "dry cough", "red watery eyes (conjunctivitis)", "runny nose (coryza)"],
            ["Koplik spots (tiny bluish-white grains on bright red buccal mucosa inside cheeks) preceding a blotchy red rash spreading downward from face to trunk", "high fever"]
        ],
        "differential_diagnoses": ["Rubella", "Dengue Fever", "Scarlet Fever", "Drug Hypersensitivity Rash", "Chickenpox"],
        "recommended_diagnostic_tests": [
            "Measles-specific IgM antibody serology (ELISA)",
            "Throat/nasopharyngeal swab RT-PCR for measles RNA",
            "Chest X-ray if persistent cough or dyspnea occurs"
        ],
        "emergency_warning_signs": [
            "Rapid or labored breathing (measles pneumonia — major cause of morbidity)",
            "Severe drowsiness, seizures, or altered consciousness (measles encephalitis)",
            "Severe persistent diarrhea and dehydration"
        ],
        "ayurvedic_classification": "Romantika (Pitta-Kapha Pradhana Sannipataja Jwara)",
        "plant_name": "Guduchi / Yashtimadhu",
        "botanical_name": "Tinospora cordifolia / Glycyrrhiza glabra",
        "plant_part_used": "Stem / Root",
        "traditional_preparation_method": "Supportive hydration with cooled boiled water, rice gruel (Manda), and physician-guided mild Guduchi decoction",
        "documented_traditional_dosage": "Medical supervision mandatory; WHO recommends physician-dosed Vitamin A supplementation alongside supportive hydration",
        "contraindications": ["Do not use hot/pungent herbs during acute Pitta rash"],
        "drug_interactions_and_safety": "Requires prompt physician evaluation and isolation; high-dose Vitamin A under medical supervision significantly reduces complications in children.",
        "primary_source_references": [
            {"title": "Madhava Nidana, Masurika & Romantika Nidana", "organization": "Classical Compendium"},
            {"title": "WHO Measles Clinical Management & Vitamin A Guidelines", "organization": "World Health Organization"}
        ],
        "evidence_quality_and_limitations": "Medical isolation, hydration, and Vitamin A supplementation are evidence-based standard care; Ayurvedic measures are strictly gentle supportive nourishment.",
        "ayurvedic_remedies": [
            {
                "remedy_name": "Shadanga Paniya / Cooling Hydration & Guduchi",
                "plant_name": "Musta, Parpata, Ushira, Chandana, Udichya, Shunthi",
                "botanical_name": "Classical Shadanga Paniya formulation",
                "plant_part_used": "Rhizome and whole herb",
                "traditional_preparation_method": "Light herbal infusion cooled to lukewarm for hydration in febrile Pitta states",
                "documented_traditional_dosage": "Small sips as advised by a physician",
                "contraindications": ["Severe dehydration or pneumonia requires immediate hospital care"],
                "drug_interactions_and_safety": "Must not replace physician evaluation or Vitamin A protocol",
                "primary_source_references": [{"title": "Charaka Samhita, Jwara Chikitsa", "organization": "Classical Compendium"}],
                "evidence_quality_and_limitations": "Traditional fever hydration support only."
            }
        ]
    },
    {
        "disease_id": "DIS-103",
        "disease_name": "Mumps (Infectious Parotitis)",
        "alternative_names": ["Epidemic Parotitis", "Pashanagardabha", "Karnamula Shotha", "Kanphed"],
        "disease_category": "Infectious / Viral",
        "description": "Acute contagious viral infection caused by the Mumps paramyxovirus, classically causing painful swelling of one or both parotid salivary glands along the jawline below the ears.",
        "common_symptoms": [
            "painful swelling of cheeks and jawline below the ears (parotid swelling)",
            "pain when chewing or swallowing sour foods",
            "mild to moderate fever",
            "headache",
            "body ache and fatigue"
        ],
        "less_common_symptoms": [
            "dry mouth",
            "earache",
            "testicular pain and swelling (orchitis in post-pubertal males)"
        ],
        "characteristic_symptoms": [
            "tender unilateral or bilateral parotid gland swelling obliterating the angle of the mandible with ear lobe pushed outward"
        ],
        "distinguishing_symptoms": "Swelling centered over the parotid gland obscuring the jaw angle and elevating the earlobe; distinguished from tonsillitis (throat exudates without cheek swelling) and dental abscess (localized gum/tooth tenderness).",
        "possible_causes": ["Mumps virus transmission via saliva and respiratory droplets"],
        "risk_factors": ["Unvaccinated children and young adults", "Close school or hostel contact"],
        "typical_symptom_combinations": [
            ["painful swelling of cheeks and jawline below the ears (parotid swelling)", "pain when chewing or swallowing sour foods", "mild to moderate fever"]
        ],
        "differential_diagnoses": ["Bacterial Suppurative Parotitis", "Salivary Duct Stone (Sialolithiasis)", "Dental Abscess", "Cervical Lymphadenitis"],
        "recommended_diagnostic_tests": [
            "Clinical parotid examination",
            "Mumps IgM serology or buccal swab RT-PCR",
            "Serum amylase (often elevated due to parotid inflammation)"
        ],
        "emergency_warning_signs": [
            "Severe headache, stiff neck, vomiting, or drowsiness (mumps meningitis)",
            "Acute testicular pain and swelling (orchitis) or severe upper abdominal pain (pancreatitis)",
            "Sudden unilateral hearing loss"
        ],
        "ayurvedic_classification": "Pashanagardabha / Karnamula Shotha (Vata-Kapha Pradhana Shotha)",
        "plant_name": "Punarnava / Dashamoola",
        "botanical_name": "Boerhavia diffusa L.",
        "plant_part_used": "Root",
        "traditional_preparation_method": "Warm soothing external fomentation and gentle Punarnava-Devadaru paste around the swollen parotid margin (physician-guided)",
        "documented_traditional_dosage": "Soft non-acidic diet, adequate rest, and warm saline gargles",
        "contraindications": ["Avoid sour/acidic foods which stimulate painful salivary flow"],
        "drug_interactions_and_safety": "Self-limiting in most uncomplicated cases with rest and hydration; urgent medical review required for testicular pain, stiff neck, or severe abdominal pain.",
        "primary_source_references": [
            {"title": "Sushruta Samhita, Nidana Sthana (Karnamula Shotha)", "organization": "Classical Compendium"},
            {"title": "WHO Mumps Surveillance & Clinical Reference", "organization": "World Health Organization"}
        ],
        "evidence_quality_and_limitations": "Supportive rest, soft diet, and external comfort; no specific antiviral exists.",
        "ayurvedic_remedies": [
            {
                "remedy_name": "Punarnava-Dashamoola Warm Compress",
                "plant_name": "Punarnava (Boerhavia diffusa)",
                "botanical_name": "Boerhavia diffusa L.",
                "plant_part_used": "Root",
                "traditional_preparation_method": "External lukewarm paste or warm cloth compress over tender jaw margin",
                "documented_traditional_dosage": "External application twice daily alongside soft bland diet",
                "contraindications": ["Do not massage aggressively if bacterial suppuration is suspected"],
                "drug_interactions_and_safety": "Supportive anti-inflammatory comfort only",
                "primary_source_references": [{"title": "Ayurvedic Pharmacopoeia of India", "organization": "Ministry of AYUSH"}],
                "evidence_quality_and_limitations": "Traditional anti-edematous local comfort."
            }
        ]
    },
    {
        "disease_id": "DIS-104",
        "disease_name": "Herpes Zoster (Shingles)",
        "alternative_names": ["Shingles", "Visarpa", "Kaksha", "Zona"],
        "disease_category": "Infectious / Neurological / Dermatological",
        "description": "Painful reactivation of dormant Varicella-Zoster Virus in dorsal root or cranial nerve ganglia, causing intense burning/tingling nerve pain followed by a strictly one-sided band-like cluster of fluid-filled blisters along a single dermatome.",
        "common_symptoms": [
            "intense burning, tingling, or stabbing pain on one side of the body",
            "painful unilateral band-like cluster of fluid-filled blisters",
            "localized skin hypersensitivity to light touch (allodynia)",
            "itching and redness along the affected nerve band"
        ],
        "less_common_symptoms": [
            "mild fever",
            "headache",
            "fatigue"
        ],
        "characteristic_symptoms": [
            "unilateral dermatomal cluster of painful vesicular blisters strictly respecting the body midline without crossing to the other side"
        ],
        "distinguishing_symptoms": "Strictly one-sided band/stripe of painful blisters along a single nerve dermatome preceded by burning nerve pain; distinguished from Chickenpox (widespread bilateral crops) and Contact Dermatitis (painless/itchy rather than burning radicular pain).",
        "possible_causes": ["Reactivation of latent Varicella-Zoster Virus due to aging or lowered cell-mediated immunity"],
        "risk_factors": ["Prior history of chickenpox", "Age > 50 years", "Immunosuppression or high physiological stress"],
        "typical_symptom_combinations": [
            ["intense burning, tingling, or stabbing pain on one side of the body", "painful unilateral band-like cluster of fluid-filled blisters"],
            ["unilateral dermatomal cluster of painful vesicular blisters strictly respecting the body midline without crossing to the other side", "localized skin hypersensitivity to light touch (allodynia)"]
        ],
        "differential_diagnoses": ["Herpes Simplex Zosteriform", "Contact Dermatitis", "Chickenpox", "Renal Colic or Angina (during pre-rash pain phase)"],
        "recommended_diagnostic_tests": [
            "Clinical dermatomal vesicular exam",
            "VZV PCR swab (in atypical lesions)",
            "Ophthalmological slit-lamp evaluation if rash involves forehead, nose tip, or eye"
        ],
        "emergency_warning_signs": [
            "Blisters on the tip of the nose, forehead, or around the eye (Herpes Zoster Ophthalmicus — urgent risk to vision!)",
            "Ear pain with facial droop or vertigo (Ramsay Hunt syndrome)",
            "Widespread disseminated blisters across multiple body regions"
        ],
        "ayurvedic_classification": "Kaksha / Agni-Vataja Visarpa (Pitta-Vata Pradhana Twak-Nadi Vikara)",
        "plant_name": "Durva / Yashtimadhu / Guduchi",
        "botanical_name": "Cynodon dactylon / Glycyrrhiza glabra",
        "plant_part_used": "Whole grass / Root",
        "traditional_preparation_method": "Cooling Shatadhauta Ghrita (100-times washed ghee) or Durva-Yashtimadhu cooling paste applied gently alongside early physician-prescribed antivirals",
        "documented_traditional_dosage": "Early medical consultation within 72 hours of rash onset for antiviral therapy is essential to prevent post-herpetic neuralgia",
        "contraindications": ["Do not apply hot poultices or mustard oil onto acute burning blisters"],
        "drug_interactions_and_safety": "Antiviral medication started within 72 hours strongly reduces chronic nerve pain (post-herpetic neuralgia). Any eye/forehead involvement requires same-day ophthalmology care.",
        "primary_source_references": [
            {"title": "Charaka Samhita, Chikitsa Sthana, Visarpa Chikitsa", "organization": "Classical Compendium"},
            {"title": "CCRAS Clinical Guidelines on Visarpa & Cooling Ghrita", "organization": "CCRAS"}
        ],
        "evidence_quality_and_limitations": "Cooling topical ghrita soothes burning skin discomfort; oral antivirals remain first-line care.",
        "ayurvedic_remedies": [
            {
                "remedy_name": "Shatadhauta Ghrita & Guduchi",
                "plant_name": "Cow Ghee washed in copper vessel with Triphala/Durva decoction",
                "botanical_name": "Classical Shatadhauta Ghrita",
                "plant_part_used": "Clarified cooling lipid base",
                "traditional_preparation_method": "Gentle thin application to soothe localized burning (Daha) on intact or healing skin",
                "documented_traditional_dosage": "Topical cooling application twice daily alongside prescribed antivirals",
                "contraindications": ["Avoid on purulent superinfected wounds"],
                "drug_interactions_and_safety": "Does not replace early 72-hour antiviral window",
                "primary_source_references": [{"title": "Bhaishajya Ratnavali, Visarpa Chikitsa", "organization": "Classical Compendium"}],
                "evidence_quality_and_limitations": "Traditional burning-skin emollient relief."
            }
        ]
    },
    {
        "disease_id": "DIS-105",
        "disease_name": "Conjunctivitis (Pink Eye)",
        "alternative_names": ["Pink Eye", "Netrabhishyanda", "Aankh Aana", "Infectious Conjunctivitis"],
        "disease_category": "Ophthalmological / Infectious",
        "description": "Inflammation of the conjunctiva (clear membrane covering the white of the eye and inner eyelids), extremely common during Indian monsoon outbreaks, presenting with redness, gritty irritation, watering, and sticky discharge.",
        "common_symptoms": [
            "redness in one or both eyes",
            "gritty burning or sandy sensation in eyes",
            "sticky yellow-green or watery eye discharge",
            "eyelids stuck together with crusting on waking up",
            "swollen itchy eyelids"
        ],
        "less_common_symptoms": [
            "mild light sensitivity",
            "preauricular lymph node tenderness"
        ],
        "characteristic_symptoms": [
            "diffuse conjunctival redness (pink eye) with sticky mucopurulent or watery discharge and crusted morning eyelashes without severe vision loss"
        ],
        "distinguishing_symptoms": "Superficial conjunctival redness with discharge and preserved visual acuity; distinguished from Acute Glaucoma (severe eye pain, headache, halos, blurred vision) and Corneal Ulcer (focal white spot, severe photophobia, vision drop).",
        "possible_causes": ["Adenoviral infection, bacterial conjunctivitis (Staphylococcus/Haemophilus), or ocular allergy"],
        "risk_factors": ["Monsoon seasonal outbreaks", "Touch contamination (shared towels/hands)", "Contact lens wear"],
        "typical_symptom_combinations": [
            ["redness in one or both eyes", "sticky yellow-green or watery eye discharge", "eyelids stuck together with crusting on waking up"],
            ["gritty burning or sandy sensation in eyes", "swollen itchy eyelids"]
        ],
        "differential_diagnoses": ["Allergic Conjunctivitis", "Corneal Abrasion or Ulcer", "Acute Angle-Closure Glaucoma", "Uveitis / Iritis"],
        "recommended_diagnostic_tests": [
            "External ocular and visual acuity examination",
            "Slit-lamp fluorescein staining (to rule out corneal ulcer)",
            "Conjunctival swab culture if severe purulent or refractory"
        ],
        "emergency_warning_signs": [
            "Sudden blurred vision or loss of vision",
            "Severe deep throbbing eye pain or intense sensitivity to light",
            "Thick pus rapidly re-accumulating in newborns (neonatal conjunctivitis) or contact-lens wearers"
        ],
        "ayurvedic_classification": "Abhishyanda / Netrabhishyanda (Pittaja / Raktaja / Kaphaja Netra Roga)",
        "plant_name": "Triphala / Daruharidra",
        "botanical_name": "Emblica officinalis + Terminalia chebula + Terminalia bellirica",
        "plant_part_used": "Dried fruit pericarp",
        "traditional_preparation_method": "Sterile boiled-and-filtered cooled eyewash or external clean warm/cool compresses (strictly sterile preparation only); avoid unsterile home drops in the eye",
        "documented_traditional_dosage": "External lid cleansing with sterile boiled & cooled water or clean cloth; never put unsterile kitchen mixtures or steroid drops without an ophthalmologist",
        "contraindications": ["NEVER instill unsterile liquid or non-ophthalmic honey/oil directly into an infected eye", "Avoid OTC steroid eyedrops (risk of corneal perforation in viral/fungal keratitis)"],
        "drug_interactions_and_safety": "Maintain strict hand hygiene and separate towels. Contact lens wearers must stop wearing lenses immediately and see an eye doctor to rule out Pseudomonas keratitis.",
        "primary_source_references": [
            {"title": "Sushruta Samhita, Uttara Tantra (Abhishyanda Pratishedha)", "organization": "Classical Compendium"},
            {"title": "AIIMS / NPCB Guidelines on Conjunctivitis Outbreaks", "organization": "Govt of India Health Guidance"}
        ],
        "evidence_quality_and_limitations": "External lid hygiene and physician-prescribed targeted drops (when bacterial) are standard care.",
        "ayurvedic_remedies": [
            {
                "remedy_name": "Triphala External Lid Hygiene & Amalaki",
                "plant_name": "Triphala (Amalaki, Haritaki, Bibhitaki)",
                "botanical_name": "Triphala compound",
                "plant_part_used": "Fruit",
                "traditional_preparation_method": "Clean moist compress over closed eyelids for crusting comfort; internal Triphala/Amalaki dietary support",
                "documented_traditional_dosage": "External closed-eye compress; internal 3 g Triphala powder at bedtime if Pitta-constipation coexists",
                "contraindications": ["Do not instill unsterile homemade decoctions inside the eye"],
                "drug_interactions_and_safety": "Seek urgent eye doctor exam if pain or blurred vision occurs",
                "primary_source_references": [{"title": "Sushruta Samhita Uttara Tantra", "organization": "Classical Compendium"}],
                "evidence_quality_and_limitations": "Safe closed-lid hygiene; strict sterility rules apply."
            }
        ]
    },
    {
        "disease_id": "DIS-106",
        "disease_name": "Acute Otitis Media (Middle Ear Infection)",
        "alternative_names": ["Middle Ear Infection", "Karnashoola", "Karnapaka", "Ear Infection"],
        "disease_category": "Respiratory / ENT",
        "description": "Painful bacterial or viral infection of the middle ear space behind the eardrum, frequently following a common cold or upper respiratory infection, causing throbbing earache, muffled hearing, and fever.",
        "common_symptoms": [
            "throbbing earache (otalgia)",
            "muffled hearing or feeling of fullness in the ear",
            "fever",
            "fluid or pus draining from the ear (if eardrum ruptures)",
            "irritability or tugging at the ear in children"
        ],
        "less_common_symptoms": [
            "mild dizziness",
            "loss of appetite",
            "preceding cold or nasal congestion"
        ],
        "characteristic_symptoms": [
            "acute deep throbbing ear pain with muffled hearing and fever following a recent upper respiratory cold"
        ],
        "distinguishing_symptoms": "Deep ear pain with muffled hearing and fever; distinguished from Otitis Externa (pain worsened by pulling the outer ear pinna or pressing tragus) and TMJ pain (jaw clicking on chewing).",
        "possible_causes": ["Eustachian tube blockage after viral URI followed by secondary bacterial/viral middle ear inflammation (S. pneumoniae, H. influenzae)"],
        "risk_factors": ["Recent cold or sinusitis", "Early childhood (short horizontal Eustachian tube)", "Passive smoke exposure"],
        "typical_symptom_combinations": [
            ["throbbing earache (otalgia)", "muffled hearing or feeling of fullness in the ear", "fever"],
            ["throbbing earache (otalgia)", "fluid or pus draining from the ear (if eardrum ruptures)"]
        ],
        "differential_diagnoses": ["Otitis Externa (Swimmer's Ear)", "Eustachian Tube Dysfunction", "TMJ Disorder", "Referred Dental Pain"],
        "recommended_diagnostic_tests": [
            "Otoscopy (bulging erythematous tympanic membrane)",
            "Pneumatic otoscopy / tympanometry",
            "Ear discharge culture if chronic perforation is present"
        ],
        "emergency_warning_signs": [
            "Swelling, redness, or tenderness behind the ear bone (mastoiditis — urgent!)",
            "Severe vertigo, high fever, stiff neck, or facial asymmetry",
            "Persistent pus drainage or severe infant distress"
        ],
        "ayurvedic_classification": "Karnashoola / Karnapaka (Vata-Kapha Pradhana Karna Roga)",
        "plant_name": "Bilva / Tulsi / Nirgundi",
        "botanical_name": "Aegle marmelos / Ocimum sanctum",
        "plant_part_used": "Root / Leaf",
        "traditional_preparation_method": "Warm external compress around outer ear; NEVER pour warm oil or herbal juice into an ear with discharge or suspected eardrum perforation",
        "documented_traditional_dosage": "External warm dry compress for pain comfort; medical otoscopy required prior to any ear drops",
        "contraindications": ["STRICTLY DO NOT put oil or homemade drops into an ear with fluid/pus drainage or suspected perforated eardrum"],
        "drug_interactions_and_safety": "Physician otoscopy determines whether antibiotics are required; untreated bacterial otitis media can progress to mastoiditis or hearing loss.",
        "primary_source_references": [
            {"title": "Sushruta Samhita, Uttara Tantra (Karna Roga Pratishedha)", "organization": "Classical Compendium"},
            {"title": "IAP / WHO Acute Otitis Media Clinical Guidelines", "organization": "Pediatric ENT Guidance"}
        ],
        "evidence_quality_and_limitations": "External heat comfort only until otoscopy confirms eardrum integrity.",
        "ayurvedic_remedies": [
            {
                "remedy_name": "External Warm Compress & Dashamoola Kwatha",
                "plant_name": "Dashamoola (ten roots) / Tulsi",
                "botanical_name": "Classical Dashamoola",
                "plant_part_used": "Roots",
                "traditional_preparation_method": "Gentle external dry warm cloth over mastoid/jaw area (never inside discharging ear canal)",
                "documented_traditional_dosage": "External warm comfort alongside physician evaluation",
                "contraindications": ["Never instill oils when ear discharge or perforation is suspected"],
                "drug_interactions_and_safety": "Seek ENT/pediatric care for high fever or mastoid swelling",
                "primary_source_references": [{"title": "Sushruta Samhita Uttara Tantra", "organization": "Classical Compendium"}],
                "evidence_quality_and_limitations": "Adjunctive symptom comfort only."
            }
        ]
    },
    {
        "disease_id": "DIS-107",
        "disease_name": "Common Cold (Viral Nasopharyngitis)",
        "alternative_names": ["Acute Viral Rhinitis", "Pratishyaya", "Sardi Zukam", "Upper Respiratory Cold"],
        "disease_category": "Respiratory / Viral",
        "description": "Mild, self-limiting viral infection of the nose and upper throat (most often rhinoviruses), distinct from severe Influenza or bacterial pneumonia, causing runny/stuffy nose, sneezing, and mild scratchy throat.",
        "common_symptoms": [
            "runny or stuffy nose (nasal congestion)",
            "sneezing",
            "mild scratchy or sore throat",
            "watery eyes",
            "mild headache or low-grade fever"
        ],
        "less_common_symptoms": [
            "mild cough",
            "mild fatigue"
        ],
        "characteristic_symptoms": [
            "gradual onset runny/stuffy nose, sneezing, and mild scratchy throat without high fever or severe prostration"
        ],
        "distinguishing_symptoms": "Gradual onset mild nasal congestion and scratchy throat with absent or low-grade fever; distinguished from Influenza (sudden high fever, severe prostrating body aches), COVID-19 (loss of taste/smell), and Allergic Rhinitis (chronic seasonal pattern without fever or sore throat).",
        "possible_causes": ["Rhinovirus, seasonal coronavirus, or parainfluenza viral upper airway infection"],
        "risk_factors": ["Seasonal weather transitions", "Crowded indoor spaces", "Close contact with infected individuals"],
        "typical_symptom_combinations": [
            ["runny or stuffy nose (nasal congestion)", "sneezing", "mild scratchy or sore throat"]
        ],
        "differential_diagnoses": ["Influenza", "COVID-19", "Allergic Rhinitis", "Acute Sinusitis"],
        "recommended_diagnostic_tests": [
            "Clinical diagnosis (no lab test routinely needed for uncomplicated mild cold)",
            "COVID-19 rapid antigen/RT-PCR if anosmia or fever develops"
        ],
        "emergency_warning_signs": [
            "Shortness of breath, wheezing, or chest pain",
            "High fever > 102°F lasting more than 3 days",
            "Severe facial sinus pain or earache"
        ],
        "ayurvedic_classification": "Pratishyaya / Pinasa (Vata-Kapha Pradhana Urdhwajatrugata Roga)",
        "plant_name": "Tulsi / Ginger / Black Pepper",
        "botanical_name": "Ocimum sanctum L. / Zingiber officinale Roscoe",
        "plant_part_used": "Fresh leaves and rhizome",
        "traditional_preparation_method": "Warm Tulsi-Shunthi-Maricha herbal decoction (Kadha) with steam inhalation using warm plain water or ajwain seeds",
        "documented_traditional_dosage": "100-150 mL warm herbal decoction twice daily for 3-5 days",
        "contraindications": ["Avoid very concentrated spice decoctions in active gastritis or children < 2 years", "Do not give honey to infants < 1 year"],
        "drug_interactions_and_safety": "Self-limiting within 5-7 days. Avoid unnecessary antibiotics for uncomplicated viral colds.",
        "primary_source_references": [
            {"title": "Ministry of AYUSH Immunity & Pratishyaya Advisory", "organization": "Ministry of AYUSH"},
            {"title": "Ayurvedic Pharmacopoeia of India (Tulasi & Shunthi)", "organization": "Ministry of AYUSH"}
        ],
        "evidence_quality_and_limitations": "Traditional symptom-relieving warm infusions & steam inhalation supported by symptomatic clinical experience.",
        "ayurvedic_remedies": [
            {
                "remedy_name": "AYUSH Kwatha (Tulsi, Dalchini, Shunthi, Krishna Maricha)",
                "plant_name": "Tulsi, Cinnamon, Dry Ginger, Black Pepper",
                "botanical_name": "Ocimum sanctum + Zingiber officinale",
                "plant_part_used": "Leaves, bark, rhizome, fruit",
                "traditional_preparation_method": "Simmer 3 g coarse blend in 150 mL water for 5-10 min, strain and sip warm",
                "documented_traditional_dosage": "150 mL warm infusion once or twice daily",
                "contraindications": ["Active gastric ulcer", "Infants < 1 year (never add honey)"],
                "drug_interactions_and_safety": "Mild anticoagulation caution with concentrated Tulsi/Ginger",
                "primary_source_references": [{"title": "Ministry of AYUSH Kwatha Monograph", "organization": "Ministry of AYUSH"}],
                "evidence_quality_and_limitations": "Documented traditional symptomatic upper-respiratory comfort."
            }
        ]
    },
    {
        "disease_id": "DIS-108",
        "disease_name": "Aphthous Stomatitis & Mouth Ulcers",
        "alternative_names": ["Canker Sores", "Mukhapaka", "Recurrent Aphthous Ulcers", "Oral Ulcers"],
        "disease_category": "Gastrointestinal / Oral",
        "description": "Painful shallow round or oval ulcers on the inner cheeks, lips, tongue, or gums with a white/yellowish center and red halo, extremely common across India due to nutritional gaps, stress, local trauma, or spicy/acidic irritation.",
        "common_symptoms": [
            "painful round white or yellow ulcers inside mouth, cheeks, or tongue",
            "burning pain inside mouth worsened by spicy, salty, or hot foods",
            "red inflamed halo around mouth sores",
            "difficulty chewing or speaking due to oral soreness"
        ],
        "less_common_symptoms": [
            "mild local lymph node tenderness",
            "excess salivation"
        ],
        "characteristic_symptoms": [
            "shallow painful ovoid oral ulcers with yellowish-gray base and surrounding red ring on non-keratinized inner cheek/lip mucosa"
        ],
        "distinguishing_symptoms": "Well-demarcated shallow mucosal ulcers on inner lips/cheeks without external skin vesicles; distinguished from Oral Thrush (scrapable creamy white plaques leaving bleeding base) and Oral Cancer (painless persistent indurated ulcer > 3 weeks).",
        "possible_causes": ["Minor mucosal trauma, Vitamin B12/folate/iron deficiency, stress, acidic/spicy foods, or GI hyperacidity"],
        "risk_factors": ["Iron, folate, or Vitamin B12 deficiency", "Chronic stress or sleep loss", "Tobacco/betel nut irritation"],
        "typical_symptom_combinations": [
            ["painful round white or yellow ulcers inside mouth, cheeks, or tongue", "burning pain inside mouth worsened by spicy, salty, or hot foods"]
        ],
        "differential_diagnoses": ["Oral Candidiasis (Thrush)", "Herpes Simplex Gingivostomatitis", "Oral Squamous Cell Carcinoma (if non-healing > 3 weeks)", "Behcet Disease"],
        "recommended_diagnostic_tests": [
            "Oral cavity examination",
            "CBC, Serum Vitamin B12, Folate, and Ferritin (for recurrent ulcers)",
            "Biopsy mandatory for any solitary non-healing oral ulcer persisting > 2-3 weeks"
        ],
        "emergency_warning_signs": [
            "Any mouth ulcer or white/red patch lasting longer than 3 weeks (urgent evaluation to rule out oral malignancy)",
            "High fever, inability to swallow fluids, or widespread blistering"
        ],
        "ayurvedic_classification": "Mukhapaka (Pitta-Rakta Pradhana Mukha Roga)",
        "plant_name": "Yashtimadhu / Triphala / Jati",
        "botanical_name": "Glycyrrhiza glabra L. / Jasminum grandiflorum",
        "plant_part_used": "Root (Yashtimadhu) / Leaves (Jati)",
        "traditional_preparation_method": "Cooled Yashtimadhu or Triphala decoction used as gentle mouth rinse (Gandusha/Kavala), or Jatyadi Ghrita applied topically to soothe mucosal burning",
        "documented_traditional_dosage": "2-3 gentle cool mouth rinses daily; chew fennel/licorice sparingly; avoid spicy/tobacco irritants",
        "contraindications": ["Internal high-dose licorice contraindicated in hypertension or hypokalemia"],
        "drug_interactions_and_safety": "Any persistent ulcer > 3 weeks, especially in tobacco/pan-masala users, requires immediate dental/ENT biopsy.",
        "primary_source_references": [
            {"title": "Sushruta Samhita, Nidana Sthana (Mukha Roga)", "organization": "Classical Compendium"},
            {"title": "CCRAS Clinical Study on Yashtimadhu & Jatyadi in Mukhapaka", "organization": "CCRAS"}
        ],
        "evidence_quality_and_limitations": "Topical Yashtimadhu demulcent gels/rinses show clinical ulcer pain and healing-time reduction in minor aphthous stomatitis.",
        "ayurvedic_remedies": [
            {
                "remedy_name": "Yashtimadhu & Triphala Kavala (Soothing Mouth Rinse)",
                "plant_name": "Yashtimadhu (Licorice) and Triphala",
                "botanical_name": "Glycyrrhiza glabra L.",
                "plant_part_used": "Root and fruits",
                "traditional_preparation_method": "Boil 5 g coarse powder in 200 mL water, cool completely, swish gently and spit out",
                "documented_traditional_dosage": "Swish 1-2 minutes twice daily (spit out)",
                "contraindications": ["Do not swallow large amounts in hypertensive patients"],
                "drug_interactions_and_safety": "Seek urgent exam for ulcers persisting > 3 weeks",
                "primary_source_references": [{"title": "API Vol I (Yashtimadhu)", "organization": "Ministry of AYUSH"}],
                "evidence_quality_and_limitations": "Supported by controlled mucosal demulcent studies."
            }
        ]
    },
    {
        "disease_id": "DIS-109",
        "disease_name": "Polycystic Ovary Syndrome (PCOS)",
        "alternative_names": ["PCOS", "PCOD", "Artava Kshaya", "Nashtartava"],
        "disease_category": "Endocrine & Gynecological",
        "description": "Very prevalent reproductive-age endocrine-metabolic disorder in India characterized by ovulatory dysfunction (irregular or absent menstrual periods), clinical or biochemical hyperandrogenism (excess facial hair, acne), and polycystic ovarian morphology, often linked to insulin resistance.",
        "common_symptoms": [
            "irregular, infrequent, or missed menstrual periods",
            "excess facial or body hair growth (hirsutism)",
            "persistent adult acne and oily skin",
            "unexplained weight gain especially around abdomen",
            "scalp hair thinning"
        ],
        "less_common_symptoms": [
            "dark velvety skin patches on neck or underarms (acanthosis nigricans)",
            "difficulty conceiving (subfertility)",
            "fatigue and mood swings"
        ],
        "characteristic_symptoms": [
            "chronic oligomenorrhea or amenorrhea combined with signs of androgen excess (hirsutism, acne) and insulin resistance"
        ],
        "distinguishing_symptoms": "Irregular/missed periods paired with hirsutism, acne, and metabolic weight gain; distinguished from Hypothyroidism (cold intolerance, generalized slowing, dry skin) and Hyperprolactinemia (galactorrhea).",
        "possible_causes": ["Multifactorial insulin resistance, hyperinsulinemia, LH/FSH dysregulation, and excess ovarian androgen production"],
        "risk_factors": ["Sedentary lifestyle and refined-carbohydrate diet", "Family history of PCOS or Type 2 diabetes", "Central obesity"],
        "typical_symptom_combinations": [
            ["irregular, infrequent, or missed menstrual periods", "excess facial or body hair growth (hirsutism)", "unexplained weight gain especially around abdomen"],
            ["irregular, infrequent, or missed menstrual periods", "persistent adult acne and oily skin"]
        ],
        "differential_diagnoses": ["Hypothyroidism", "Hyperprolactinemia", "Non-Classical Congenital Adrenal Hyperplasia", "Cushing Syndrome"],
        "recommended_diagnostic_tests": [
            "Pelvic Ultrasound (ovarian morphology and follicle count)",
            "Serum Total/Free Testosterone, LH, FSH, Prolactin, TSH",
            "Fasting Glucose, Fasting Insulin / HOMA-IR, HbA1c, and Lipid Profile"
        ],
        "emergency_warning_signs": [
            "Prolonged heavy uterine bleeding causing dizziness or anemia",
            "Sudden severe unilateral lower pelvic pain (rule out ovarian torsion or ruptured cyst)"
        ],
        "ayurvedic_classification": "Artava Kshaya / Granthi-Artava Dushti (Kapha-Vata Pradhana Medo-Dhatu Vikara)",
        "plant_name": "Shatavari / Kanchanara / Ashoka",
        "botanical_name": "Asparagus racemosus / Bauhinia variegata / Saraca asoca",
        "plant_part_used": "Root and bark",
        "traditional_preparation_method": "Lifestyle & metabolic correction (daily brisk exercise, low-glycemic diet) paired with physician-supervised Shatavari/Kanchanara Guggulu/Kumaryasava regimens",
        "documented_traditional_dosage": "Physician-guided individualized regimen; lifestyle weight reduction of 5-10% is first-line clinical intervention",
        "contraindications": ["Pregnancy (avoid emmenagogue formulations like Kumaryasava or Guggulu during pregnancy)"],
        "drug_interactions_and_safety": "Screen for prediabetes and thyroid disorders. Coordinate herbal therapy with gynecologist/endocrinologist if taking metformin or hormonal contraceptives.",
        "primary_source_references": [
            {"title": "Sushruta Samhita, Sharira & Sutra Sthana (Artava Kshaya)", "organization": "Classical Compendium"},
            {"title": "CCRAS Clinical Research Dossier on PCOS Management", "organization": "CCRAS"}
        ],
        "evidence_quality_and_limitations": "Diet and exercise remain primary evidence-based therapy; preliminary clinical trials support insulin-sensitizing & cycle-regulating Ayurvedic adjuncts.",
        "ayurvedic_remedies": [
            {
                "remedy_name": "Kanchanara Guggulu & Shatavari-Cinnamon Regimen",
                "plant_name": "Kanchanara, Shatavari, Dalchini (Cinnamomum verum)",
                "botanical_name": "Bauhinia variegata / Asparagus racemosus",
                "plant_part_used": "Bark and root",
                "traditional_preparation_method": "Taken under Ayurvedic gynecologist supervision alongside regular physical activity",
                "documented_traditional_dosage": "Physician-prescribed tablet/churna dosing after meals",
                "contraindications": ["Pregnancy", "Unexplained heavy bleeding"],
                "drug_interactions_and_safety": "Monitor blood glucose if combined with metformin",
                "primary_source_references": [{"title": "CCRAS Research Portal (Artava Kshaya)", "organization": "CCRAS"}],
                "evidence_quality_and_limitations": "Adjunctive metabolic and cycle support."
            }
        ]
    },
    {
        "disease_id": "DIS-110",
        "disease_name": "Primary Dysmenorrhea (Menstrual Cramps)",
        "alternative_names": ["Painful Periods", "Kashtartava", "Udavartini Yonivyapad", "Menstrual Pain"],
        "disease_category": "Gynecological",
        "description": "Recurrent, cramping lower abdominal pain occurring just before or during menstruation in the absence of identifiable pelvic pathology, caused by prostaglandin-driven uterine contractions.",
        "common_symptoms": [
            "cramping throbbing pain in lower abdomen during menstruation",
            "pain radiating to lower back and inner thighs",
            "nausea or loose stools during period",
            "headache and fatigue during menses"
        ],
        "less_common_symptoms": [
            "dizziness",
            "bloating"
        ],
        "characteristic_symptoms": [
            "cyclic suprapubic cramping starting right around onset of menstrual flow and subsiding within 48-72 hours"
        ],
        "distinguishing_symptoms": "Cyclic pain locked to the first 1-3 days of menstruation with normal inter-menstrual intervals; distinguished from Endometriosis (progressive pain starting days before menses and lasting throughout, dyspareunia) and Ectopic Pregnancy (missed period + sharp unilateral pelvic pain).",
        "possible_causes": ["Excess uterine endometrial prostaglandin (PGF2-alpha) release causing myometrial ischemia and cramps"],
        "risk_factors": ["Adolescence and early 20s", "Heavy menstrual flow", "Stress and sedentary routine"],
        "typical_symptom_combinations": [
            ["cramping throbbing pain in lower abdomen during menstruation", "pain radiating to lower back and inner thighs"],
            ["cramping throbbing pain in lower abdomen during menstruation", "nausea or loose stools during period"]
        ],
        "differential_diagnoses": ["Endometriosis (secondary dysmenorrhea)", "Pelvic Inflammatory Disease", "Uterine Fibroids", "Ectopic Pregnancy"],
        "recommended_diagnostic_tests": [
            "Clinical menstrual history",
            "Pelvic ultrasound (indicated if pain worsens over time, starts after age 25, or fails conservative measures)",
            "Urine pregnancy test if cycle was delayed or atypical"
        ],
        "emergency_warning_signs": [
            "Sudden severe one-sided pelvic pain with fainting or missed period (rule out ectopic pregnancy)",
            "Fever with foul-smelling vaginal discharge (Pelvic Inflammatory Disease)"
        ],
        "ayurvedic_classification": "Kashtartava / Udavartini (Apana Vata Vaigunya)",
        "plant_name": "Ginger (Shunthi) / Ajwain / Dashamoola",
        "botanical_name": "Zingiber officinale Roscoe / Trachyspermum ammi",
        "plant_part_used": "Dried rhizome / Fruits",
        "traditional_preparation_method": "Warm ginger infusion or warm ajwain-fennel tea alongside external warm water bag over lower abdomen",
        "documented_traditional_dosage": "250-500 mg dry ginger powder infusion 2-3 times daily during days 1-3 of menses",
        "contraindications": ["Very heavy menorrhagia (excess bleeding)", "Pregnancy"],
        "drug_interactions_and_safety": "Randomized clinical trials show ginger powder demonstrates comparable pain-score reduction to standard NSAIDs in mild-to-moderate primary dysmenorrhea. Monitor if on anticoagulants.",
        "primary_source_references": [
            {"title": "Charaka Samhita, Chikitsa Sthana, Yonivyapad", "organization": "Classical Compendium"},
            {"title": "Clinical Trials on Zingiber officinale in Primary Dysmenorrhea", "organization": "Peer-Reviewed Literature / CCRAS"}
        ],
        "evidence_quality_and_limitations": "Supported by clinical RCT evidence for ginger in primary dysmenorrhea.",
        "ayurvedic_remedies": [
            {
                "remedy_name": "Shunthi (Dry Ginger) Infusion & Warm Compress",
                "plant_name": "Ginger (Zingiber officinale)",
                "botanical_name": "Zingiber officinale Roscoe",
                "plant_part_used": "Rhizome",
                "traditional_preparation_method": "Steep 1/2 tsp dry ginger powder in hot water for 5 min; apply warm water bag to lower belly",
                "documented_traditional_dosage": "2-3 cups daily during first 3 days of menses",
                "contraindications": ["Heavy menorrhagia", "Active peptic ulcer"],
                "drug_interactions_and_safety": "Mild antiplatelet effect; rule out endometriosis if progressive",
                "primary_source_references": [{"title": "API Vol I (Shunthi)", "organization": "Ministry of AYUSH"}],
                "evidence_quality_and_limitations": "Clinical RCT-backed prostaglandin-inhibiting analgesia."
            }
        ]
    },
    {
        "disease_id": "DIS-111",
        "disease_name": "Vulvovaginal Candidiasis (Yeast Infection)",
        "alternative_names": ["Vaginal Yeast Infection", "Shweta Pradara", "Kaphaja Yonivyapad", "Safed Pani"],
        "disease_category": "Gynecological / Infectious",
        "description": "Common fungal overgrowth (primarily Candida albicans) of the vaginal mucosa causing thick white curdy discharge, intense vulvar itching, and burning discomfort.",
        "common_symptoms": [
            "thick white curdy cottage-cheese vaginal discharge",
            "intense vulvar and vaginal itching",
            "burning soreness or redness around vulva",
            "burning discomfort on urination (external dysuria)"
        ],
        "less_common_symptoms": [
            "pain during intercourse (dyspareunia)"
        ],
        "characteristic_symptoms": [
            "odorless thick white curdy discharge paired with marked vulvar pruritus and erythema"
        ],
        "distinguishing_symptoms": "Thick white odorless curdy discharge with intense itching; distinguished from Bacterial Vaginosis (thin grayish fishy-odor discharge) and Trichomoniasis (frothy yellow-green foul-smelling discharge).",
        "possible_causes": ["Candida albicans overgrowth following broad-spectrum antibiotics, diabetes, pregnancy, or tight synthetic clothing"],
        "risk_factors": ["Recent antibiotic therapy", "Uncontrolled diabetes mellitus", "Humid climate and synthetic underwear", "Pregnancy"],
        "typical_symptom_combinations": [
            ["thick white curdy cottage-cheese vaginal discharge", "intense vulvar and vaginal itching"],
            ["burning soreness or redness around vulva", "thick white curdy cottage-cheese vaginal discharge"]
        ],
        "differential_diagnoses": ["Bacterial Vaginosis", "Trichomoniasis", "Contact Dermatitis", "Atrophic Vaginitis"],
        "recommended_diagnostic_tests": [
            "Vaginal pH and wet-mount KOH microscopy (pseudohyphae/budding yeast)",
            "Fasting blood glucose & HbA1c (mandatory if recurrent infections)",
            "Vaginal fungal culture if recurrent or non-albicans suspected"
        ],
        "emergency_warning_signs": [
            "Lower abdominal pain, fever, or foul-smelling purulent discharge (Pelvic Inflammatory Disease)",
            "Four or more episodes per year (screen for uncontrolled diabetes)"
        ],
        "ayurvedic_classification": "Kaphaja Yonivyapad / Shweta Pradara (Kapha-Kleda Vikara)",
        "plant_name": "Lodhra / Triphala / Neem",
        "botanical_name": "Symplocos racemosa Roxb. / Azadirachta indica",
        "plant_part_used": "Bark / Fruits",
        "traditional_preparation_method": "External lukewarm cleansing wash (Prakshalana) with Triphala or Neem decoction keeping area clean and dry; cotton breathable clothing",
        "documented_traditional_dosage": "External hygienic wash only; physician-prescribed topical/oral antifungals treat acute fungal overgrowth directly",
        "contraindications": ["Do not use aggressive internal douching during pregnancy"],
        "drug_interactions_and_safety": "Persistent or recurrent yeast infections require blood sugar screening for diabetes and targeted antifungal therapy.",
        "primary_source_references": [
            {"title": "Charaka Samhita, Chikitsa Sthana (Kaphaja Yonivyapad)", "organization": "Classical Compendium"},
            {"title": "CCRAS Monograph on Shweta Pradara & Lodhra", "organization": "CCRAS"}
        ],
        "evidence_quality_and_limitations": "External cleansing hygiene is supportive; targeted azole antifungals are primary clinical therapy.",
        "ayurvedic_remedies": [
            {
                "remedy_name": "Triphala-Nimba External Prakshalana & Lodhra",
                "plant_name": "Triphala and Lodhra",
                "botanical_name": "Symplocos racemosa Roxb.",
                "plant_part_used": "Bark and fruit",
                "traditional_preparation_method": "Lukewarm external hygienic rinse; keep skin dry and wear loose cotton garments",
                "documented_traditional_dosage": "External wash once daily alongside medical antifungal care",
                "contraindications": ["Avoid internal douching in pregnancy"],
                "drug_interactions_and_safety": "Check blood glucose if recurrent",
                "primary_source_references": [{"title": "API Vol I (Lodhra)", "organization": "Ministry of AYUSH"}],
                "evidence_quality_and_limitations": "Supportive hygiene; antifungal therapy recommended for acute candidiasis."
            }
        ]
    },
    {
        "disease_id": "DIS-112",
        "disease_name": "Pityriasis Versicolor (Tinea Versicolor)",
        "alternative_names": ["Tinea Versicolor", "Sidhma", "Sehua", "Sun Fungus"],
        "disease_category": "Dermatological / Infectious",
        "description": "Very common superficial fungal skin condition across humid regions of India caused by Malassezia yeast overgrowth, presenting as multiple oval fine-scaly lighter or darker patches on chest, upper back, neck, and arms.",
        "common_symptoms": [
            "multiple pale, tan, or pinkish-brown patches on chest, upper back, neck, or arms",
            "fine powdery scaling when patches are gently scratched",
            "mild itching especially when sweating in hot weather",
            "patches coalescing into larger uneven areas"
        ],
        "less_common_symptoms": [
            "cosmetic unevenness lasting weeks after treatment"
        ],
        "characteristic_symptoms": [
            "hypo- or hyperpigmented macules on upper trunk/neck exhibiting fine branny scale on scraping"
        ],
        "distinguishing_symptoms": "Fine branny scaling on upper trunk/back with intact touch/pain sensation; distinguished from Vitiligo (chalk-white amelanotic patches without scale), Leprosy (hypopigmented patch with LOSS of sensation), and Ringworm (raised annular red ring border).",
        "possible_causes": ["Overgrowth of commensal Malassezia furfur / globosa yeast in hot humid conditions"],
        "risk_factors": ["Hot humid Indian summer/monsoon climate", "Excessive sweating", "Oily skin"],
        "typical_symptom_combinations": [
            ["multiple pale, tan, or pinkish-brown patches on chest, upper back, neck, or arms", "fine powdery scaling when patches are gently scratched"]
        ],
        "differential_diagnoses": ["Vitiligo (must confirm pigmentation/Wood lamp)", "Hansen's Disease / Leprosy (test skin sensation!)", "Pityriasis Alba", "Tinea Corporis"],
        "recommended_diagnostic_tests": [
            "KOH skin scraping microscopy ('spaghetti and meatballs' yeast/hyphae pattern)",
            "Wood's lamp exam (pale yellow-green fluorescence)",
            "Sensory testing to rule out Leprosy in endemic regions"
        ],
        "emergency_warning_signs": [
            "Loss of hot/cold or touch sensation in a pale patch (must rule out Hansen's disease / leprosy immediately!)"
        ],
        "ayurvedic_classification": "Sidhma Kushta (Vata-Kapha Pradhana Kshudra Kushta)",
        "plant_name": "Chakramarda / Neem / Karanj",
        "botanical_name": "Cassia tora L. / Pongamia pinnata",
        "plant_part_used": "Seeds / Leaves",
        "traditional_preparation_method": "Topical Chakramarda (Cassia tora) or Karanja oil/paste applied gently on intact skin; keep skin cool and dry",
        "documented_traditional_dosage": "External application once or twice daily; topical antifungal washes (ketoconazole/selenium sulfide) clear Malassezia effectively",
        "contraindications": ["Do not apply irritant pastes on broken or weeping skin"],
        "drug_interactions_and_safety": "Pigment recovery takes weeks to months even after fungus is cleared. Always test skin sensation on pale patches to exclude leprosy.",
        "primary_source_references": [
            {"title": "Charaka Samhita, Chikitsa Sthana, Kushta Chikitsa (Sidhma)", "organization": "Classical Compendium"},
            {"title": "API Vol III (Chakramarda / Cassia tora)", "organization": "Ministry of AYUSH"}
        ],
        "evidence_quality_and_limitations": "Traditional antifungal use of Cassia tora/Karanja; topical ketoconazole/selenium sulfide is standard clinical treatment.",
        "ayurvedic_remedies": [
            {
                "remedy_name": "Chakramarda Beeja Lepa & Karanja Taila",
                "plant_name": "Chakramarda (Cassia tora) and Karanja",
                "botanical_name": "Cassia tora L.",
                "plant_part_used": "Seeds",
                "traditional_preparation_method": "Fine seed paste or medicated oil applied topically to scaly patches before bathing",
                "documented_traditional_dosage": "Topical use once daily for 2-3 weeks",
                "contraindications": ["Skin allergy or broken skin"],
                "drug_interactions_and_safety": "Confirm normal sensation on pale skin patches with a doctor",
                "primary_source_references": [{"title": "Charaka Samhita Kushta Chikitsa", "organization": "Classical Compendium"}],
                "evidence_quality_and_limitations": "Classical Kushta topical agent with preclinical antifungal activity."
            }
        ]
    },
    {
        "disease_id": "DIS-113",
        "disease_name": "Intestinal Helminthiasis (Worm Infestation)",
        "alternative_names": ["Intestinal Worms", "Krimi Roga", "Pet Ke Keede", "Ascariasis / Enterobiasis"],
        "disease_category": "Gastrointestinal / Parasitic",
        "description": "Very common parasitic infection of the human gastrointestinal tract in India (roundworm, pinworm, hookworm), causing nocturnal perianal itching, colicky abdominal pain, altered appetite, and iron-deficiency anemia in heavy hookworm burden.",
        "common_symptoms": [
            "intense itching around the anus especially at night (perianal itching)",
            "recurrent abdominal pain or periumbilical cramping",
            "nausea and bloating",
            "poor weight gain or chronic fatigue (anemia)",
            "visible small white thread-like worms in stool"
        ],
        "less_common_symptoms": [
            "teeth grinding during sleep (bruxism)",
            "diarrhea"
        ],
        "characteristic_symptoms": [
            "nocturnal perianal pruritus (pinworm) or passage of visible worms in stool accompanied by abdominal discomfort"
        ],
        "distinguishing_symptoms": "Nocturnal anal itching or visible worms in stool; distinguished from Hemorrhoids (painless bright red blood dripping) and IBS (chronic stress-linked bowel change without nocturnal anal pruritus).",
        "possible_causes": ["Ingestion of helminth eggs via contaminated hands/food/water (Enterobius, Ascaris) or barefoot soil penetration (hookworm)"],
        "risk_factors": ["Contaminated water or unwashed produce", "Walking barefoot on soil", "Childhood school/household spread"],
        "typical_symptom_combinations": [
            ["intense itching around the anus especially at night (perianal itching)", "recurrent abdominal pain or periumbilical cramping"],
            ["visible small white thread-like worms in stool", "nausea and bloating"]
        ],
        "differential_diagnoses": ["Hemorrhoids / Pruritus Ani", "Giardiasis", "Irritable Bowel Syndrome", "Iron Deficiency Anemia"],
        "recommended_diagnostic_tests": [
            "Stool microscopy for ova, cysts, and parasites (O&P)",
            "Cellophane tape perianal test early morning (for pinworm)",
            "Complete Blood Count (eosinophilia and microcytic anemia check)"
        ],
        "emergency_warning_signs": [
            "Severe colicky abdominal pain, persistent bilious vomiting, and inability to pass stool/gas (intestinal obstruction from heavy roundworm burden)",
            "Severe pallor and breathlessness (hookworm anemia)"
        ],
        "ayurvedic_classification": "Koshthagata Krimi Roga (Purishaja / Shleshmaja Krimi)",
        "plant_name": "Vidanga (False Black Pepper)",
        "botanical_name": "Embelia ribes Burm. f.",
        "plant_part_used": "Dried fruits (berries)",
        "traditional_preparation_method": "Vidanga powder or Vidangarishta used classically alongside strict hand/nail hygiene and standard physician-prescribed single-dose deworming (albendazole/mebendazole)",
        "documented_traditional_dosage": "2-4 g Vidanga fruit powder with warm water (adult traditional dose); standard single-dose anthelmintic medication is primary clinical treatment",
        "contraindications": ["Pregnancy (avoid Vidanga in pregnancy)", "Children < 2 years without pediatrician supervision"],
        "drug_interactions_and_safety": "Embelin in Vidanga shows traditional & preclinical anthelmintic activity, while standard albendazole/mebendazole provides proven single-dose eradication. Wash bedding/hands to prevent pinworm reinfection.",
        "primary_source_references": [
            {"title": "Charaka Samhita, Vimana Sthana, Krimi Vimana", "organization": "Classical Compendium"},
            {"title": "Ayurvedic Pharmacopoeia of India, Part I, Vol I (Vidanga)", "organization": "Ministry of AYUSH"}
        ],
        "evidence_quality_and_limitations": "Classical anthelmintic monograph (Vidanga); proven single-dose albendazole/mebendazole recommended clinically.",
        "ayurvedic_remedies": [
            {
                "remedy_name": "Vidanga Churna & Vidangarishta",
                "plant_name": "Vidanga (Embelia ribes)",
                "botanical_name": "Embelia ribes Burm. f.",
                "plant_part_used": "Dried fruit",
                "traditional_preparation_method": "Fine fruit powder mixed with lukewarm water; maintain strict nail trimming and handwashing",
                "documented_traditional_dosage": "2-3 g powder once daily in morning for adults (medical supervision for children)",
                "contraindications": ["Pregnancy", "Infants"],
                "drug_interactions_and_safety": "Confirm diagnosis with stool test and follow hygiene measures",
                "primary_source_references": [{"title": "API Vol I (Vidanga)", "organization": "Ministry of AYUSH"}],
                "evidence_quality_and_limitations": "Documented classical Krimighna (anthelmintic) monograph."
            }
        ]
    },
    {
        "disease_id": "DIS-114",
        "disease_name": "Heat Exhaustion & Heat Stroke",
        "alternative_names": ["Sunstroke", "Loo Lagna", "Ushnavata", "Hyperthermia / Heat Illness"],
        "disease_category": "Environmental / Emergency",
        "description": "Spectrum of acute heat-related illness during severe Indian summers: Heat Exhaustion (heavy sweating, weakness, dizziness, cramps) progressing to life-threatening Heat Stroke (core temperature >= 40°C / 104°F with hot dry skin and confusion/delirium).",
        "common_symptoms": [
            "high body temperature after sun or extreme heat exposure",
            "dizziness, faintness, or throbbing headache",
            "heavy sweating (heat exhaustion) OR hot dry flushed skin (heat stroke)",
            "painful muscle cramps in legs or abdomen",
            "nausea and vomiting"
        ],
        "less_common_symptoms": [
            "rapid shallow breathing and fast heartbeat",
            "dark concentrated urine"
        ],
        "characteristic_symptoms": [
            "core hyperthermia with neurological dysfunction (confusion, slurred speech, seizures) or collapse following intense heat exposure"
        ],
        "distinguishing_symptoms": "Direct onset after high ambient heat/sun exposure; confusion/delirium with hot skin distinguishes medical-emergency Heat Stroke from Heat Exhaustion and infectious fevers like Malaria/Typhoid.",
        "possible_causes": ["Failure of thermoregulation and severe fluid-electrolyte depletion during heatwaves or strenuous outdoor exertion"],
        "risk_factors": ["Outdoor manual labor in summer heatwaves", "Elderly and infants", "Dehydration", "Diuretics/anticholinergic drugs"],
        "typical_symptom_combinations": [
            ["high body temperature after sun or extreme heat exposure", "dizziness, faintness, or throbbing headache", "painful muscle cramps in legs or abdomen"],
            ["core hyperthermia with neurological dysfunction (confusion, slurred speech, seizures) or collapse following intense heat exposure", "nausea and vomiting"]
        ],
        "differential_diagnoses": ["Malaria / Cerebral Malaria", "Meningitis", "Sepsis", "Hypoglycemia"],
        "recommended_diagnostic_tests": [
            "Core rectal/oral temperature measurement & vital signs",
            "Serum Electrolytes (Sodium, Potassium), Renal Function (Creatinine), Creatine Kinase (rhabdomyolysis check)",
            "Malaria RDT / blood glucose to rule out febrile mimics"
        ],
        "emergency_warning_signs": [
            "HEAT STROKE EMERGENCY: Confusion, slurred speech, agitation, fainting, seizures, or hot dry skin with temp >= 104°F — CALL EMERGENCY SERVICES & START IMMEDIATE COOLING (shade, cold wet cloths, ice packs to neck/armpits/groin)!"
        ],
        "ayurvedic_classification": "Atapavyapat / Ushnavata (Pittaja-Vataja Santapa)",
        "plant_name": "Amla / Ushira (Vetiver) / Coriander",
        "botanical_name": "Phyllanthus emblica / Chrysopogon zizanioides",
        "plant_part_used": "Fruit / Root",
        "traditional_preparation_method": "For mild heat exhaustion ONLY (while alert and able to swallow): move to cool shade, apply cool water sponging, and sip oral rehydration fluids (ORS) or traditional Aam Panna / Dhanyaka-Ushira cooled water",
        "documented_traditional_dosage": "Immediate medical cooling & IV fluids required for Heat Stroke (never force fluids into a confused or drowsy person!)",
        "contraindications": ["NEVER force oral fluids if the patient is confused, drowsy, or vomiting"],
        "drug_interactions_and_safety": "Heat Stroke is a life-threatening emergency requiring rapid external cooling and hospital IV resuscitation.",
        "primary_source_references": [
            {"title": "National Disaster Management Authority (NDMA) Heatwave Medical Guidelines", "organization": "Govt of India"},
            {"title": "Charaka Samhita, Sutra Sthana (Cooling Hima & Panaka)", "organization": "Classical Compendium"}
        ],
        "evidence_quality_and_limitations": "Immediate physical cooling + ORS/IV electrolytes are critical standard care; traditional cooling drinks serve only as alert mild-heat hydration.",
        "ayurvedic_remedies": [
            {
                "remedy_name": "Dhanyaka-Ushira Hima & Cool Electrolyte Hydration",
                "plant_name": "Coriander (Coriandrum sativum) and Vetiver (Ushira)",
                "botanical_name": "Coriandrum sativum / Chrysopogon zizanioides",
                "plant_part_used": "Seeds and cooling root",
                "traditional_preparation_method": "Cold infusion (Hima) paired with ORS for alert mild heat exhaustion in cool shade",
                "documented_traditional_dosage": "Small sips only when fully conscious and alert",
                "contraindications": ["Confusion, unconsciousness, or persistent vomiting (hospital emergency!)"],
                "drug_interactions_and_safety": "Never delay rapid cooling or emergency hospital transport",
                "primary_source_references": [{"title": "Charaka Samhita & NDMA Heatwave Guidelines", "organization": "Govt of India"}],
                "evidence_quality_and_limitations": "Mild alert hydration support only; emergency cooling takes absolute priority."
            }
        ]
    },
    {
        "disease_id": "DIS-115",
        "disease_name": "Cataract",
        "alternative_names": ["Motiyabind", "Timira", "Linganasha", "Lens Opacity"],
        "disease_category": "Ophthalmological / Chronic",
        "description": "Leading cause of reversible blindness in India involving progressive clouding of the natural crystalline lens inside the eye, resulting in painless gradual blurred or foggy vision, glare sensitivity, and halos around lights.",
        "common_symptoms": [
            "gradual painless cloudy, foggy, or blurred vision",
            "increased sensitivity to bright sunlight or headlight glare",
            "halos around lights especially while driving at night",
            "faded or yellowish appearance of colors",
            "frequent changes in eyeglass prescription"
        ],
        "less_common_symptoms": [
            "double vision in a single eye (monocular diplopia)"
        ],
        "characteristic_symptoms": [
            "gradual painless progressive visual haze with glare/halos and white/gray pupillary opacity (leukocoria) in older adults"
        ],
        "distinguishing_symptoms": "Slow painless visual clouding with glare and preserved peripheral visual field early on; distinguished from Open-Angle Glaucoma (silent peripheral visual field tunnel loss without cloudiness) and Acute Glaucoma (sudden severe eye pain and redness).",
        "possible_causes": ["Age-related lens protein oxidation and clumping, UV exposure, diabetes mellitus, chronic corticosteroid use"],
        "risk_factors": ["Age > 55 years", "Diabetes mellitus", "High UV sun exposure", "Long-term steroid use", "Smoking"],
        "typical_symptom_combinations": [
            ["gradual painless cloudy, foggy, or blurred vision", "halos around lights especially while driving at night", "increased sensitivity to bright sunlight or headlight glare"]
        ],
        "differential_diagnoses": ["Refractive Error (Myopia/Presbyopia)", "Primary Open-Angle Glaucoma", "Diabetic Retinopathy", "Age-Related Macular Degeneration"],
        "recommended_diagnostic_tests": [
            "Visual Acuity Testing (Snellen chart)",
            "Dilated Slit-Lamp Biomicroscopy (lens opacity grading)",
            "Fundus / Retina examination & Intraocular Pressure (tonometry)"
        ],
        "emergency_warning_signs": [
            "Sudden painful red eye with severe headache and vision loss (rule out acute glaucoma or phacomorphic secondary glaucoma)",
            "Sudden curtain-like shadow over vision (retinal detachment)"
        ],
        "ayurvedic_classification": "Kaphaja Linganasha / Timira (Drishti Mandala Kapha-Vata Vikara)",
        "plant_name": "Triphala / Amalaki",
        "botanical_name": "Emblica officinalis Gaertn.",
        "plant_part_used": "Fruit pericarp",
        "traditional_preparation_method": "Internal dietary antioxidant support (Triphala Rasayana, Amla, leafy greens); mature visually disabling cataract requires ophthalmologic phacoemulsification surgery with IOL implant",
        "documented_traditional_dosage": "Internal antioxidant nourishment (3 g Triphala with ghee/water at night); surgical IOL replacement is the ONLY definitive cure for established cataract",
        "contraindications": ["Do NOT use unverified caustic eye drops claiming to 'dissolve cataracts' — risk of corneal damage"],
        "drug_interactions_and_safety": "Modern cataract surgery is safe, rapid, and restores clear vision. Never use unapproved over-the-counter drops in place of an ophthalmologist checkup.",
        "primary_source_references": [
            {"title": "Sushruta Samhita, Uttara Tantra (Timira & Linganasha)", "organization": "Classical Compendium"},
            {"title": "NPCBVI / WHO Cataract Management Guidelines", "organization": "World Health Organization / Govt of India"}
        ],
        "evidence_quality_and_limitations": "Surgical lens replacement is the sole definitive cure for cataract; oral antioxidant support is purely preventive/adjunctive.",
        "ayurvedic_remedies": [
            {
                "remedy_name": "Triphala & Amalaki Rasayana (Oral Antioxidant Support)",
                "plant_name": "Triphala (Amalaki, Haritaki, Bibhitaki)",
                "botanical_name": "Emblica officinalis compound",
                "plant_part_used": "Dried fruits",
                "traditional_preparation_method": "Oral dietary Rasayana taken at bedtime; protect eyes with UV sunglasses outdoors",
                "documented_traditional_dosage": "3 g Triphala powder with lukewarm water at night (consult ophthalmologist for vision loss)",
                "contraindications": ["Avoid unsterile topical drops claiming cataract reversal"],
                "drug_interactions_and_safety": "Cannot dissolve an established mature cataract; schedule ophthalmology evaluation",
                "primary_source_references": [{"title": "Sushruta Samhita Uttara Tantra", "organization": "Classical Compendium"}],
                "evidence_quality_and_limitations": "Nutritional antioxidant support only; surgery is curative."
            }
        ]
    }
]
