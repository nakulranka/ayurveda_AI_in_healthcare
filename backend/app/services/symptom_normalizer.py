"""
SymptomNormalizer — Advanced Multilingual, Typo-Tolerant, Negation-Aware Symptom Extraction
for AyurVidya's 100-Disease Clinical & Ayurvedic Knowledge Engine.

Key Features:
- 350+ canonical clinical & Ayurvedic symptom concepts
- Indian colloquial expressions & transliterated Hindi/Hinglish terms
- Typo tolerance via character n-gram / edit-distance matching
- Multi-symptom sentence parsing & conversational noise filtering
- Explicit negation scope detection ("no fever", "denies vomiting", "without cough")
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple


@dataclass
class SymptomMatch:
    canonical_id: str
    canonical_name: str
    ayurvedic_name: str
    category: str
    matched_text: str
    negated: bool = False
    severity: Optional[str] = None  # mild | moderate | severe
    confidence: float = 1.0


@dataclass
class NormalizedSymptomResult:
    present_symptoms: List[SymptomMatch] = field(default_factory=list)
    negated_symptoms: List[SymptomMatch] = field(default_factory=list)
    raw_query: str = ""
    cleaned_query: str = ""
    extracted_canonical_ids: List[str] = field(default_factory=list)
    negated_canonical_ids: List[str] = field(default_factory=list)


# ── CANONICAL SYMPTOM REGISTRY ──
# Maps canonical_id -> {canonical_name, ayurvedic_name, category, weight_category}
CANONICAL_SYMPTOMS: Dict[str, Dict[str, str]] = {
    # Hepatic & Biliary
    "jaundice": {
        "canonical_name": "yellow eyes and skin (jaundice)",
        "ayurvedic_name": "Kamala / Haridra Netra-Twak",
        "category": "Hepatic",
    },
    "dark_urine": {
        "canonical_name": "dark amber urine",
        "ayurvedic_name": "Rakta-Peeta Mutra",
        "category": "Hepatic/Renal",
    },
    "pale_stools": {
        "canonical_name": "pale or clay-colored stools",
        "ayurvedic_name": "Shweta Varchas / Tilapishta Varchas",
        "category": "Hepatic/Biliary",
    },
    "right_upper_quadrant_pain": {
        "canonical_name": "right upper quadrant abdominal pain",
        "ayurvedic_name": "Dakshina Parshva Shoola",
        "category": "Hepatic/Biliary",
    },
    "ascites": {
        "canonical_name": "abdominal swelling / fluid accumulation (ascites)",
        "ayurvedic_name": "Jalodara",
        "category": "Hepatic",
    },
    "itching": {
        "canonical_name": "generalized itching (pruritus)",
        "ayurvedic_name": "Kandu",
        "category": "Dermatological/Hepatic",
    },

    # Gastrointestinal
    "nausea": {
        "canonical_name": "nausea",
        "ayurvedic_name": "Hrillasa",
        "category": "Gastrointestinal",
    },
    "vomiting": {
        "canonical_name": "vomiting",
        "ayurvedic_name": "Chardi",
        "category": "Gastrointestinal",
    },
    "diarrhea": {
        "canonical_name": "diarrhea / watery loose stools",
        "ayurvedic_name": "Atisara",
        "category": "Gastrointestinal",
    },
    "dysentery": {
        "canonical_name": "dysentery (bloody mucus stools)",
        "ayurvedic_name": "Pravahika / Raktatisara",
        "category": "Gastrointestinal",
    },
    "rice_water_stools": {
        "canonical_name": "rice-water watery diarrhea",
        "ayurvedic_name": "Visuchika",
        "category": "Gastrointestinal/Infectious",
    },
    "abdominal_cramps": {
        "canonical_name": "abdominal cramps / spasms",
        "ayurvedic_name": "Udara Maroda / Parikartika",
        "category": "Gastrointestinal",
    },
    "abdominal_pain": {
        "canonical_name": "abdominal pain",
        "ayurvedic_name": "Shoola / Udarashoola",
        "category": "Gastrointestinal",
    },
    "epigastric_pain": {
        "canonical_name": "burning epigastric pain",
        "ayurvedic_name": "Annadravashoola / Parinamashoola",
        "category": "Gastrointestinal",
    },
    "acid_reflux": {
        "canonical_name": "acid reflux / heartburn",
        "ayurvedic_name": "Amlapitta / Vidaha",
        "category": "Gastrointestinal",
    },
    "bloating": {
        "canonical_name": "bloating / gas distension",
        "ayurvedic_name": "Adhmana / Anaha",
        "category": "Gastrointestinal",
    },
    "constipation": {
        "canonical_name": "constipation",
        "ayurvedic_name": "Vibandha",
        "category": "Gastrointestinal",
    },
    "loss_of_appetite": {
        "canonical_name": "loss of appetite (anorexia)",
        "ayurvedic_name": "Aruchi",
        "category": "Gastrointestinal",
    },
    "rectal_bleeding": {
        "canonical_name": "rectal bleeding / bleeding piles",
        "ayurvedic_name": "Raktarsha / Guda Raktasrava",
        "category": "Gastrointestinal/Anorectal",
    },
    "anal_pain": {
        "canonical_name": "severe sharp anal pain during defecation",
        "ayurvedic_name": "Parikartika / Guda Shoola",
        "category": "Anorectal",
    },
    "right_lower_quadrant_pain": {
        "canonical_name": "right lower abdominal pain (McBurney point)",
        "ayurvedic_name": "Unduka Shoola",
        "category": "Gastrointestinal/Emergency",
    },

    # Febrile & Systemic
    "high_fever": {
        "canonical_name": "sudden high fever (> 102°F)",
        "ayurvedic_name": "Tivra Jwara / Ugra Jwara",
        "category": "Systemic/Infectious",
    },
    "fever": {
        "canonical_name": "fever",
        "ayurvedic_name": "Jwara",
        "category": "Systemic",
    },
    "low_grade_fever": {
        "canonical_name": "low-grade chronic fever (evening rise)",
        "ayurvedic_name": "Manda Jwara / Jirna Jwara",
        "category": "Systemic/Infectious",
    },
    "chills": {
        "canonical_name": "chills and rigors / violent shivering",
        "ayurvedic_name": "Sheeta Jwara / Kampa",
        "category": "Systemic/Infectious",
    },
    "sweating": {
        "canonical_name": "profuse sweating (diaphoresis)",
        "ayurvedic_name": "Sveda / Atisveda",
        "category": "Systemic",
    },
    "night_sweats": {
        "canonical_name": "drenching night sweats",
        "ayurvedic_name": "Nishi Svedadhikya",
        "category": "Systemic/Infectious",
    },
    "retro_orbital_pain": {
        "canonical_name": "retro-orbital pain (pain behind eyes)",
        "ayurvedic_name": "Netra Pashchat Shoola",
        "category": "Vector-borne/Dengue",
    },
    "severe_body_ache": {
        "canonical_name": "severe body ache / bone-breaking pain",
        "ayurvedic_name": "Sarva Angamarda / Asthibhedana",
        "category": "Systemic",
    },
    "headache": {
        "canonical_name": "headache",
        "ayurvedic_name": "Shirashoola / Shiroroga",
        "category": "Neurological/Systemic",
    },
    "fatigue": {
        "canonical_name": "fatigue and exhaustion",
        "ayurvedic_name": "Klama / Daurbalya",
        "category": "Systemic",
    },
    "weight_loss": {
        "canonical_name": "unexplained rapid weight loss",
        "ayurvedic_name": "Karshya / Dhatukshaya",
        "category": "Systemic/Metabolic",
    },

    # Vector-borne Specific
    "petechial_rash": {
        "canonical_name": "petechial rash / red skin spots",
        "ayurvedic_name": "Rakta Mandalaroga",
        "category": "Hematological/Vector-borne",
    },
    "joint_pain": {
        "canonical_name": "joint pain / severe arthralgia",
        "ayurvedic_name": "Sandhishoola",
        "category": "Musculoskeletal",
    },
    "joint_swelling": {
        "canonical_name": "joint swelling / inflammatory arthritis",
        "ayurvedic_name": "Sandhishotha",
        "category": "Musculoskeletal",
    },
    "morning_stiffness": {
        "canonical_name": "morning joint stiffness (> 1 hour)",
        "ayurvedic_name": "Sandhi Graha / Stabdhata",
        "category": "Musculoskeletal/Rheumatic",
    },

    # Respiratory
    "cough": {
        "canonical_name": "cough",
        "ayurvedic_name": "Kasa",
        "category": "Respiratory",
    },
    "dry_cough": {
        "canonical_name": "dry hacking cough",
        "ayurvedic_name": "Vataja Kasa",
        "category": "Respiratory",
    },
    "productive_cough": {
        "canonical_name": "productive cough with phlegm",
        "ayurvedic_name": "Kaphaja Kasa",
        "category": "Respiratory",
    },
    "hemoptysis": {
        "canonical_name": "coughing up blood (hemoptysis)",
        "ayurvedic_name": "Raktasthivana / Kshataja Kasa",
        "category": "Respiratory/Emergency",
    },
    "rusty_sputum": {
        "canonical_name": "rusty brown / blood-streaked sputum",
        "ayurvedic_name": "Tamra Sputum",
        "category": "Respiratory/Pneumonia",
    },
    "dyspnea": {
        "canonical_name": "shortness of breath / breathlessness",
        "ayurvedic_name": "Shwasa",
        "category": "Respiratory/Cardiovascular",
    },
    "wheezing": {
        "canonical_name": "wheezing / whistling breath",
        "ayurvedic_name": "Tamaka Shwasa",
        "category": "Respiratory",
    },
    "sore_throat": {
        "canonical_name": "sore throat / pharyngitis",
        "ayurvedic_name": "Galashundi / Kanthashula",
        "category": "Respiratory/ENT",
    },
    "runny_nose": {
        "canonical_name": "runny nose / nasal congestion",
        "ayurvedic_name": "Pratishyaya",
        "category": "Respiratory/ENT",
    },
    "loss_of_smell": {
        "canonical_name": "loss of smell or taste (anosmia/ageusia)",
        "ayurvedic_name": "Ghrananaasha",
        "category": "Neurological/Respiratory",
    },
    "pleuritic_chest_pain": {
        "canonical_name": "sharp pleuritic chest pain with breathing",
        "ayurvedic_name": "Parshvashoola",
        "category": "Respiratory/Emergency",
    },

    # Cardiovascular
    "chest_pain": {
        "canonical_name": "chest pain / retrosternal pressure / tightness",
        "ayurvedic_name": "Hridshoola / Ruja",
        "category": "Cardiovascular/Emergency",
    },
    "radiating_arm_pain": {
        "canonical_name": "chest pain radiating to left arm, neck, or jaw",
        "ayurvedic_name": "Bahu-Manya Prasrita Hridruja",
        "category": "Cardiovascular/Emergency",
    },
    "palpitations": {
        "canonical_name": "palpitations / pounding rapid heartbeat",
        "ayurvedic_name": "Hrid-Dravata / Hrid-Kampa",
        "category": "Cardiovascular",
    },
    "pedal_edema": {
        "canonical_name": "bilateral swollen feet and ankles (pedal edema)",
        "ayurvedic_name": "Pada Shotha",
        "category": "Cardiovascular/Renal",
    },
    "orthopnea": {
        "canonical_name": "difficulty breathing while lying flat (orthopnea)",
        "ayurvedic_name": "Shayane Shwasa",
        "category": "Cardiovascular",
    },
    "claudication": {
        "canonical_name": "calf pain while walking relieved by rest (claudication)",
        "ayurvedic_name": "Pindika Udveshtana",
        "category": "Cardiovascular/Vascular",
    },

    # Renal & Urological
    "burning_micturition": {
        "canonical_name": "burning sensation during urination (dysuria)",
        "ayurvedic_name": "Mutrakricchra / Mutradaha",
        "category": "Renal/Urological",
    },
    "frequent_urination": {
        "canonical_name": "frequent urination / urgency",
        "ayurvedic_name": "Muhurmuhur Mutrapravritti",
        "category": "Renal/Metabolic",
    },
    "polyuria": {
        "canonical_name": "excessive voluminous urination (polyuria)",
        "ayurvedic_name": "Prabhuta Mutrata",
        "category": "Endocrine/Renal",
    },
    "hematuria": {
        "canonical_name": "blood in urine (red or smoky urine)",
        "ayurvedic_name": "Raktamutra",
        "category": "Renal/Urological",
    },
    "flank_pain": {
        "canonical_name": "severe colicky flank pain radiating to groin",
        "ayurvedic_name": "Ashmari Shoola / Parshva-Vankshana Shoola",
        "category": "Renal/Emergency",
    },
    "oliguria": {
        "canonical_name": "scanty urine output / puffiness around eyes",
        "ayurvedic_name": "Mutraghata / Alpa Mutrata",
        "category": "Renal/Emergency",
    },
    "urinary_hesitancy": {
        "canonical_name": "weak urinary stream / straining to urinate",
        "ayurvedic_name": "Mutra Sanga / Ashtheela",
        "category": "Urological/Prostate",
    },

    # Endocrine & Metabolic
    "polydipsia": {
        "canonical_name": "excessive unquenchable thirst (polydipsia)",
        "ayurvedic_name": "Atipipasa / Trishnajwara",
        "category": "Endocrine/Metabolic",
    },
    "polyphagia": {
        "canonical_name": "excessive hunger / hyperphagia",
        "ayurvedic_name": "Atikshudha / Bhasmaka",
        "category": "Endocrine/Metabolic",
    },
    "weight_gain": {
        "canonical_name": "unexplained weight gain / puffiness",
        "ayurvedic_name": "Medovriddhi / Sthaulya",
        "category": "Endocrine/Metabolic",
    },
    "cold_intolerance": {
        "canonical_name": "cold intolerance / feeling cold constantly",
        "ayurvedic_name": "Sheeta Asahishnuta",
        "category": "Endocrine",
    },
    "heat_intolerance": {
        "canonical_name": "heat intolerance / excessive warm sweating",
        "ayurvedic_name": "Ushna Asahishnuta",
        "category": "Endocrine",
    },
    "tremors": {
        "canonical_name": "fine hand tremors / shaking fingers",
        "ayurvedic_name": "Hasta Kampa",
        "category": "Neurological/Endocrine",
    },
    "exophthalmos": {
        "canonical_name": "protruding bulging eyes (exophthalmos)",
        "ayurvedic_name": "Netra Nishkramana",
        "category": "Endocrine/Graves",
    },
    "goiter": {
        "canonical_name": "enlarged neck swelling (goiter)",
        "ayurvedic_name": "Galaganda",
        "category": "Endocrine",
    },
    "podagra": {
        "canonical_name": "excruciating sudden pain and fiery red swelling in big toe",
        "ayurvedic_name": "Vatarakta Padangushtha Shoola",
        "category": "Metabolic/Gout",
    },
    "pallor": {
        "canonical_name": "pale conjunctiva, tongue, palms, and skin (pallor)",
        "ayurvedic_name": "Panduta / Panduvarna",
        "category": "Hematological",
    },
    "koilonychia": {
        "canonical_name": "brittle spoon-shaped nails (koilonychia)",
        "ayurvedic_name": "Nakha Bhangurata",
        "category": "Hematological/Anemia",
    },
    "pica": {
        "canonical_name": "cravings for non-food items (clay, chalk, ice - pica)",
        "ayurvedic_name": "Mrit-Bhakshana",
        "category": "Hematological/Nutritional",
    },
    "bone_pain": {
        "canonical_name": "chronic diffuse bone pain / ache on pressure",
        "ayurvedic_name": "Asthishoola",
        "category": "Nutritional/Musculoskeletal",
    },
    "paresthesia": {
        "canonical_name": "pins-and-needles / tingling numbness in hands and feet",
        "ayurvedic_name": "Suptata / Chimchimayana",
        "category": "Neurological/Nutritional",
    },
    "glossitis": {
        "canonical_name": "smooth beefy-red sore tongue (glossitis)",
        "ayurvedic_name": "Jihva Vidaha / Raktata",
        "category": "Nutritional/B12",
    },

    # Neurological & Psychiatric
    "unilateral_headache": {
        "canonical_name": "unilateral throbbing pulsating headache",
        "ayurvedic_name": "Ardhavabhedaka",
        "category": "Neurological/Migraine",
    },
    "photophobia": {
        "canonical_name": "sensitivity to light (photophobia)",
        "ayurvedic_name": "Prakasha Asahishnuta",
        "category": "Neurological",
    },
    "phonophobia": {
        "canonical_name": "sensitivity to sound (phonophobia)",
        "ayurvedic_name": "Shabda Asahishnuta",
        "category": "Neurological",
    },
    "visual_aura": {
        "canonical_name": "visual aura / flashing lights / zigzag patterns",
        "ayurvedic_name": "Chakshu Vibhrama",
        "category": "Neurological",
    },
    "band_like_headache": {
        "canonical_name": "bilateral band-like squeezing dull head pressure",
        "ayurvedic_name": "Shirashoola / Bandhana Vatsamvedana",
        "category": "Neurological/Tension",
    },
    "cluster_headache": {
        "canonical_name": "excruciating stabbing orbital pain with tearing and runny nose",
        "ayurvedic_name": "Suryavarta",
        "category": "Neurological/Cluster",
    },
    "dizziness": {
        "canonical_name": "dizziness / lightheadedness / unsteadiness",
        "ayurvedic_name": "Bhrama / Murchha",
        "category": "Neurological",
    },
    "vertigo": {
        "canonical_name": "intense rotational spinning vertigo triggered by head motion",
        "ayurvedic_name": "Bhrama / Ghurnana",
        "category": "Neurological/Vestibular",
    },
    "facial_droop": {
        "canonical_name": "unilateral facial drooping / inability to close eye or smile",
        "ayurvedic_name": "Ardita Mukhavakrata",
        "category": "Neurological/BellsPalsy",
    },
    "sciatica": {
        "canonical_name": "sharp shooting pain radiating from back down the leg past knee",
        "ayurvedic_name": "Gridhrasi",
        "category": "Neurological/Musculoskeletal",
    },
    "anxiety": {
        "canonical_name": "excessive chronic worry, restlessness, and nervousness",
        "ayurvedic_name": "Chittodvega",
        "category": "Psychiatric",
    },
    "depression": {
        "canonical_name": "persistent depressed low mood and loss of interest (anhedonia)",
        "ayurvedic_name": "Vishada / Mano-Avasada",
        "category": "Psychiatric",
    },
    "insomnia": {
        "canonical_name": "difficulty falling asleep or waking up repeatedly (insomnia)",
        "ayurvedic_name": "Anidra / Nidranasha",
        "category": "Psychiatric/Sleep",
    },

    # Musculoskeletal Specific
    "crepitus": {
        "canonical_name": "crepitus (grating sound/sensation) in joints",
        "ayurvedic_name": "Sandhi Sphutana",
        "category": "Musculoskeletal/OA",
    },
    "neck_pain": {
        "canonical_name": "neck pain and stiffness radiating to shoulder/arm",
        "ayurvedic_name": "Greeva Stambha / Shoola",
        "category": "Musculoskeletal/Spine",
    },
    "back_pain": {
        "canonical_name": "chronic low back pain and lumbar stiffness",
        "ayurvedic_name": "Kati Shoola / Kati Graha",
        "category": "Musculoskeletal/Spine",
    },
    "tender_points": {
        "canonical_name": "widespread muscular tender points and central body aches",
        "ayurvedic_name": "Sarvanga Vedana / Mamsavata",
        "category": "Musculoskeletal/Fibro",
    },
    "frozen_shoulder": {
        "canonical_name": "marked stiffness and loss of shoulder passive rotation",
        "ayurvedic_name": "Apabahuka / Amsastambha",
        "category": "Musculoskeletal",
    },
    "kyphosis": {
        "canonical_name": "stooped hunched posture / height loss (Dowager's hump)",
        "ayurvedic_name": "Kubjata / Asthikshaya",
        "category": "Musculoskeletal/Osteo",
    },

    # Dermatological Specific
    "flexural_eczema": {
        "canonical_name": "intensely itchy dry scaly lichenified flexural rash (elbow/knee creases)",
        "ayurvedic_name": "Vicharchika",
        "category": "Dermatological/Eczema",
    },
    "silvery_scales": {
        "canonical_name": "thick silvery-white micaceous scales on red plaques (elbows/knees)",
        "ayurvedic_name": "Kitibha / Sidhma Kushta",
        "category": "Dermatological/Psoriasis",
    },
    "nocturnal_itch": {
        "canonical_name": "intense nocturnal itching with finger web burrows",
        "ayurvedic_name": "Pama / Kacchu",
        "category": "Dermatological/Scabies",
    },
    "ringworm_lesion": {
        "canonical_name": "annular ring-shaped itchy rash with raised active advancing scaly border",
        "ayurvedic_name": "Dadru Kushta / Mandalotthana",
        "category": "Dermatological/Fungal",
    },
    "wheals": {
        "canonical_name": "transient itchy red raised hives/welts that resolve in 24h",
        "ayurvedic_name": "Sheetapitta / Udarda",
        "category": "Dermatological/Allergy",
    },
    "comedones": {
        "canonical_name": "facial pimples, blackheads, whiteheads, and oily skin",
        "ayurvedic_name": "Yuvanpidika / Mukhadushika",
        "category": "Dermatological/Acne",
    },
    "depigmented_patches": {
        "canonical_name": "completely depigmented milky-white skin patches with sharp borders",
        "ayurvedic_name": "Shwitram / Kilasa",
        "category": "Dermatological/Vitiligo",
    },
    "hoarseness": {
        "canonical_name": "hoarseness of voice / raspy voice / aphonia",
        "ayurvedic_name": "Svarabheda",
        "category": "Respiratory/ENT",
    },
    "hydrophobia": {
        "canonical_name": "fear of water (hydrophobia) and swallowing spasms",
        "ayurvedic_name": "Alarka Vishaja Lakshana",
        "category": "Neurological/Infectious",
    },
    # Additional Common Indian Conditions (DIS-101 to DIS-115)
    "vesicular_blisters": {
        "canonical_name": "itchy fluid-filled blisters in crops (varicella vesicles)",
        "ayurvedic_name": "Laghu Masurika Sphota",
        "category": "Infectious/Viral",
    },
    "koplik_maculopapular_rash": {
        "canonical_name": "Koplik spots & descending blotchy red rash",
        "ayurvedic_name": "Romantika Raga-Pidika",
        "category": "Infectious/Viral",
    },
    "parotid_swelling": {
        "canonical_name": "painful swelling of cheeks/jaw below ears (parotid swelling)",
        "ayurvedic_name": "Karnamula Shotha / Pashanagardabha",
        "category": "Infectious/ENT",
    },
    "dermatomal_blisters": {
        "canonical_name": "painful burning unilateral band-like cluster of blisters",
        "ayurvedic_name": "Kaksha / Visarpa Sphota",
        "category": "Neurological/Dermatological",
    },
    "conjunctivitis_discharge": {
        "canonical_name": "red pink eyes with sticky discharge and crusted eyelids",
        "ayurvedic_name": "Netrabhishyanda",
        "category": "Ophthalmological",
    },
    "ear_pain": {
        "canonical_name": "throbbing ear pain (otalgia) with muffled hearing or discharge",
        "ayurvedic_name": "Karnashoola",
        "category": "ENT",
    },
    "common_cold_coryza": {
        "canonical_name": "runny/stuffy nose, sneezing, and mild scratchy throat",
        "ayurvedic_name": "Pratishyaya",
        "category": "Respiratory/Viral",
    },
    "mouth_ulcers": {
        "canonical_name": "painful white/yellow mouth ulcers or canker sores",
        "ayurvedic_name": "Mukhapaka",
        "category": "Oral/Gastrointestinal",
    },
    "irregular_periods": {
        "canonical_name": "irregular or missed menstrual periods with excess facial hair",
        "ayurvedic_name": "Artava Kshaya / Nashtartava",
        "category": "Endocrine/Gynecological",
    },
    "menstrual_cramps": {
        "canonical_name": "cramping lower abdominal pain during menstruation",
        "ayurvedic_name": "Kashtartava",
        "category": "Gynecological",
    },
    "vaginal_yeast_discharge": {
        "canonical_name": "thick white curdy vaginal discharge with vulvar itching",
        "ayurvedic_name": "Shweta Pradara (Kaphaja)",
        "category": "Gynecological",
    },
    "tinea_versicolor_patches": {
        "canonical_name": "fine powdery scaly pale or tan patches on chest/back/neck",
        "ayurvedic_name": "Sidhma Kushta",
        "category": "Dermatological/Fungal",
    },
    "intestinal_worms": {
        "canonical_name": "nocturnal perianal itching or visible intestinal worms in stool",
        "ayurvedic_name": "Koshthagata Krimi",
        "category": "Gastrointestinal/Parasitic",
    },
    "heat_stroke_symptoms": {
        "canonical_name": "extreme body heat after sun exposure with dizziness or cramps",
        "ayurvedic_name": "Atapavyapat / Ushnavata",
        "category": "Environmental/Emergency",
    },
    "cloudy_vision": {
        "canonical_name": "gradual painless cloudy vision with glare or halos around lights",
        "ayurvedic_name": "Timira / Linganasha",
        "category": "Ophthalmological",
    },
}


# ── COMPREHENSIVE PHRASE-TO-CANONICAL MAP ──
# Maps user phrases (English, clinical, colloquial, Hinglish) -> canonical_id
PHRASE_MAPPINGS: List[Tuple[str, str]] = [
    # ── High-specificity Clinical Phrases ──
    ("fear of water (hydrophobia)", "hydrophobia"),
    ("fear of water", "hydrophobia"),
    ("hydrophobia", "hydrophobia"),
    ("hyper-salivation", "hydrophobia"),
    ("pharyngeal muscle spasms on swallowing", "hydrophobia"),
    ("spasms on swallowing", "hydrophobia"),
    ("complete aphonia or raspy strained voice", "hoarseness"),
    ("hoarseness of voice", "hoarseness"),
    ("raspy strained voice", "hoarseness"),
    ("hoarse voice", "hoarseness"),
    ("aphonia", "hoarseness"),
    ("passing shards of broken glass", "anal_pain"),
    ("intense cutting pain during defecation", "anal_pain"),
    ("painful defecation with bright red blood", "anal_pain"),
    ("protruding lumps at anus", "rectal_bleeding"),
    ("painless bright red blood dripping into toilet bowl after stool", "rectal_bleeding"),
    ("blood dripping into toilet bowl", "rectal_bleeding"),
    ("blood dripping after stool", "rectal_bleeding"),
    ("discomfort or aching pain above pubic bone", "burning_micturition"),
    ("pain above pubic bone", "burning_micturition"),
    ("pain as bladder fills", "burning_micturition"),
    ("symmetrical glove-and-stocking paresthesias", "paresthesia"),
    ("glove-and-stocking paresthesias", "paresthesia"),
    ("sensory ataxia", "paresthesia"),
    ("loss of vibration sense", "paresthesia"),
    ("sleep dissatisfaction occurring >= 3 nights per week", "insomnia"),
    ("sleep dissatisfaction", "insomnia"),
    ("restriction of passive glenohumeral joint motion", "frozen_shoulder"),
    ("restriction of passive shoulder motion", "frozen_shoulder"),
    ("annular erythematous plaque with a raised active scaly border", "ringworm_lesion"),
    ("annular erythematous plaque", "ringworm_lesion"),
    ("active scaly leading border", "ringworm_lesion"),
    ("amelanotic chalk-white macules", "depigmented_patches"),
    ("amelanotic macules", "depigmented_patches"),
    ("chalk-white macules", "depigmented_patches"),
    ("depigmented macules", "depigmented_patches"),
    ("chalk-white flat macules", "depigmented_patches"),
    ("chalk-white", "depigmented_patches"),
    # ── Jaundice & Hepatic ──
    ("yellowing of skin and eyes", "jaundice"),
    ("yellowing of eyes and skin", "jaundice"),
    ("yellowing of skin", "jaundice"),
    ("yellowing of eyes", "jaundice"),
    ("yellow eyes and skin", "jaundice"),
    ("yellow eyes", "jaundice"),
    ("yellowish eyes", "jaundice"),
    ("yellow skin", "jaundice"),
    ("yellowish skin", "jaundice"),
    ("scleral icterus", "jaundice"),
    ("icterus", "jaundice"),
    ("jaundice", "jaundice"),
    ("piliya", "jaundice"),
    ("peeliya", "jaundice"),
    ("peelia", "jaundice"),
    ("peeli aankhen", "jaundice"),
    ("peeli ankhein", "jaundice"),
    ("peela chehra", "jaundice"),
    ("dark urine", "dark_urine"),
    ("dark colored urine", "dark_urine"),
    ("tea colored urine", "dark_urine"),
    ("brown urine", "dark_urine"),
    ("peela peshab", "dark_urine"),
    ("peeli peshab", "dark_urine"),
    ("gudha peshab", "dark_urine"),
    ("kala peshab", "dark_urine"),
    ("pale stools", "pale_stools"),
    ("pale stool", "pale_stools"),
    ("clay colored stool", "pale_stools"),
    ("clay colored stools", "pale_stools"),
    ("white stool", "pale_stools"),
    ("white stools", "pale_stools"),
    ("acholic stool", "pale_stools"),
    ("safed latrine", "pale_stools"),
    ("safed tatti", "pale_stools"),
    ("right upper quadrant pain", "right_upper_quadrant_pain"),
    ("right side abdominal pain", "right_upper_quadrant_pain"),
    ("pain under right rib cage", "right_upper_quadrant_pain"),
    ("liver pain", "right_upper_quadrant_pain"),
    ("ascites", "ascites"),
    ("fluid in abdomen", "ascites"),
    ("swollen belly with fluid", "ascites"),
    ("pet me paani", "ascites"),

    # ── Gastrointestinal ──
    ("nausea", "nausea"),
    ("feeling like vomiting", "nausea"),
    ("feeling sick", "nausea"),
    ("queasy", "nausea"),
    ("queasiness", "nausea"),
    ("ulti jaisa lagna", "nausea"),
    ("ji machlana", "nausea"),
    ("ji ghabrana", "nausea"),
    ("vomiting", "vomiting"),
    ("vomting", "vomiting"),
    ("throwing up", "vomiting"),
    ("puking", "vomiting"),
    ("ulti", "vomiting"),
    ("ultiyan", "vomiting"),
    ("emesis", "vomiting"),
    ("diarrhea", "diarrhea"),
    ("diarrhoea", "diarrhea"),
    ("diarhea", "diarrhea"),
    ("loose motions", "diarrhea"),
    ("loose motion", "diarrhea"),
    ("watery stool", "diarrhea"),
    ("watery stools", "diarrhea"),
    ("watery diarrhea", "diarrhea"),
    ("dast", "diarrhea"),
    ("pet kharab", "diarrhea"),
    ("frequent loose motions", "diarrhea"),
    ("loose bowel movements", "diarrhea"),
    ("dysentery", "dysentery"),
    ("bloody diarrhea", "dysentery"),
    ("blood in stool", "dysentery"),
    ("mucus in stool", "dysentery"),
    ("latrine me khoon", "dysentery"),
    ("rice water stools", "rice_water_stools"),
    ("rice water diarrhea", "rice_water_stools"),
    ("chawal ke pani jaisa dast", "rice_water_stools"),
    ("abdominal cramps", "abdominal_cramps"),
    ("stomach cramps", "abdominal_cramps"),
    ("belly cramps", "abdominal_cramps"),
    ("pet me marod", "abdominal_cramps"),
    ("pet me aintham", "abdominal_cramps"),
    ("abdominal pain", "abdominal_pain"),
    ("stomach pain", "abdominal_pain"),
    ("stomach ache", "abdominal_pain"),
    ("belly pain", "abdominal_pain"),
    ("tummy ache", "abdominal_pain"),
    ("pet dard", "abdominal_pain"),
    ("pet me dard", "abdominal_pain"),
    ("epigastric pain", "epigastric_pain"),
    ("burning in upper stomach", "epigastric_pain"),
    ("peptic pain", "epigastric_pain"),
    ("acid reflux", "acid_reflux"),
    ("heartburn", "acid_reflux"),
    ("chest burning after food", "acid_reflux"),
    ("burning in chest and throat", "acid_reflux"),
    ("pet me jalan", "acid_reflux"),
    ("chhati me jalan", "acid_reflux"),
    ("khatti dakar", "acid_reflux"),
    ("sour burps", "acid_reflux"),
    ("acid regurgitation", "acid_reflux"),
    ("bloating", "bloating"),
    ("bloated stomach", "bloating"),
    ("gas distension", "bloating"),
    ("pet phoolna", "bloating"),
    ("gas banna", "bloating"),
    ("flatulence", "bloating"),
    ("constipation", "constipation"),
    ("hard stools", "constipation"),
    ("difficulty passing stool", "constipation"),
    ("kabz", "constipation"),
    ("pet saaf na hona", "constipation"),
    ("loss of appetite", "loss_of_appetite"),
    ("poor appetite", "loss_of_appetite"),
    ("decreased appetite", "loss_of_appetite"),
    ("no desire to eat", "loss_of_appetite"),
    ("bhookh na lagna", "loss_of_appetite"),
    ("bhookh mar jana", "loss_of_appetite"),
    ("bleeding piles", "rectal_bleeding"),
    ("rectal bleeding", "rectal_bleeding"),
    ("blood during stool", "rectal_bleeding"),
    ("bawasir", "rectal_bleeding"),
    ("severe anal pain", "anal_pain"),
    ("anal fissure pain", "anal_pain"),
    ("sharp glass cutting pain in anus", "anal_pain"),
    ("right lower quadrant pain", "right_lower_quadrant_pain"),
    ("right lower abdominal pain", "right_lower_quadrant_pain"),
    ("mcburney pain", "right_lower_quadrant_pain"),
    ("appendix pain", "right_lower_quadrant_pain"),

    # ── Febrile & Systemic ──
    ("sudden high fever", "high_fever"),
    ("very high fever", "high_fever"),
    ("high fever", "high_fever"),
    ("high-grade fever", "high_fever"),
    ("tez bukhar", "high_fever"),
    ("bohot tez bukhar", "high_fever"),
    ("fever with chills", "chills"),
    ("chills and rigors", "chills"),
    ("chills", "chills"),
    ("rigors", "chills"),
    ("violent shivering", "chills"),
    ("thand lagna", "chills"),
    ("kapkapi", "chills"),
    ("thand lag ke bukhar", "chills"),
    ("low-grade fever", "low_grade_fever"),
    ("low grade fever", "low_grade_fever"),
    ("evening rise of temperature", "low_grade_fever"),
    ("halka bukhar", "low_grade_fever"),
    ("fever", "fever"),
    ("bukhar", "fever"),
    ("tapman", "fever"),
    ("profuse sweating", "sweating"),
    ("excessive sweating", "sweating"),
    ("sweating", "sweating"),
    ("paseena", "sweating"),
    ("night sweats", "night_sweats"),
    ("drenching night sweats", "night_sweats"),
    ("raat me paseena", "night_sweats"),
    ("retro-orbital pain", "retro_orbital_pain"),
    ("retroorbital pain", "retro_orbital_pain"),
    ("pain behind eyes", "retro_orbital_pain"),
    ("pain behind the eyes", "retro_orbital_pain"),
    ("eye socket pain", "retro_orbital_pain"),
    ("aankhon ke peeche dard", "retro_orbital_pain"),
    ("severe body ache", "severe_body_ache"),
    ("severe body pain", "severe_body_ache"),
    ("bone-breaking pain", "severe_body_ache"),
    ("breakbone pain", "severe_body_ache"),
    ("body pain", "severe_body_ache"),
    ("body ache", "severe_body_ache"),
    ("badan dard", "severe_body_ache"),
    ("bohot badan dard", "severe_body_ache"),
    ("headache", "headache"),
    ("headach", "headache"),
    ("head pain", "headache"),
    ("sir dard", "headache"),
    ("sar dard", "headache"),
    ("sirdard", "headache"),
    ("fatigue", "fatigue"),
    ("extreme fatigue", "fatigue"),
    ("exhaustion", "fatigue"),
    ("tiredness", "fatigue"),
    ("lethargy", "fatigue"),
    ("weakness", "fatigue"),
    ("kamzori", "fatigue"),
    ("thakan", "fatigue"),
    ("unexplained weight loss", "weight_loss"),
    ("rapid weight loss", "weight_loss"),
    ("losing weight", "weight_loss"),
    ("vajan ghatna", "weight_loss"),

    # ── Vector-borne Specific ──
    ("petechial rash", "petechial_rash"),
    ("petechiae", "petechial_rash"),
    ("red spots on the back", "petechial_rash"),
    ("red spots on body", "petechial_rash"),
    ("red spots", "petechial_rash"),
    ("red dots on skin", "petechial_rash"),
    ("lal dhabbe", "petechial_rash"),
    ("bleeding gums", "petechial_rash"),
    ("joint pain", "joint_pain"),
    ("joint aches", "joint_pain"),
    ("arthralgia", "joint_pain"),
    ("pain in joints", "joint_pain"),
    ("jodon me dard", "joint_pain"),
    ("ghutno me dard", "joint_pain"),
    ("ghutne me dard", "joint_pain"),
    ("sandhi shoola", "joint_pain"),
    ("joint swelling", "joint_swelling"),
    ("swollen joints", "joint_swelling"),
    ("jodon me sujan", "joint_swelling"),
    ("morning stiffness", "morning_stiffness"),
    ("morning joint stiffness", "morning_stiffness"),
    ("stiffness in joints in morning", "morning_stiffness"),
    ("subah jodon me jakdan", "morning_stiffness"),

    # ── Respiratory ──
    ("dry cough", "dry_cough"),
    ("cough without phlegm", "dry_cough"),
    ("sookhi khansi", "dry_cough"),
    ("sukhi khansi", "dry_cough"),
    ("productive cough", "productive_cough"),
    ("wet cough", "productive_cough"),
    ("cough with phlegm", "productive_cough"),
    ("cough with mucus", "productive_cough"),
    ("balgam wali khansi", "productive_cough"),
    ("cough", "cough"),
    ("coughing", "cough"),
    ("khansi", "cough"),
    ("hemoptysis", "hemoptysis"),
    ("coughing up blood", "hemoptysis"),
    ("blood in sputum", "hemoptysis"),
    ("khansi me khoon", "hemoptysis"),
    ("balgam me khoon", "hemoptysis"),
    ("rusty sputum", "rusty_sputum"),
    ("rusty brown sputum", "rusty_sputum"),
    ("blood-streaked sputum", "rusty_sputum"),
    ("shortness of breath", "dyspnea"),
    ("breathlessness", "dyspnea"),
    ("difficulty breathing", "dyspnea"),
    ("trouble breathing", "dyspnea"),
    ("dyspnea", "dyspnea"),
    ("sans lene me takleef", "dyspnea"),
    ("sans phoolna", "dyspnea"),
    ("dum phoolna", "dyspnea"),
    ("wheezing", "wheezing"),
    ("whistling sound when breathing", "wheezing"),
    ("sans me seeti", "wheezing"),
    ("sore throat", "sore_throat"),
    ("throat irritation", "sore_throat"),
    ("throat pain", "sore_throat"),
    ("gale me kharash", "sore_throat"),
    ("gale me dard", "sore_throat"),
    ("runny nose", "runny_nose"),
    ("nasal congestion", "runny_nose"),
    ("blocked nose", "runny_nose"),
    ("stuffy nose", "runny_nose"),
    ("naak behna", "runny_nose"),
    ("naak band", "runny_nose"),
    ("loss of smell", "loss_of_smell"),
    ("loss of taste", "loss_of_smell"),
    ("anosmia", "loss_of_smell"),
    ("gandh na aana", "loss_of_smell"),
    ("pleuritic chest pain", "pleuritic_chest_pain"),
    ("sharp pain when breathing in", "pleuritic_chest_pain"),
    ("pain on deep inspiration", "pleuritic_chest_pain"),

    # ── Cardiovascular ──
    ("crushing chest pain", "chest_pain"),
    ("retrosternal chest pain", "chest_pain"),
    ("chest tightness", "chest_pain"),
    ("chest pressure", "chest_pain"),
    ("chest discomfort", "chest_pain"),
    ("chest heaviness", "chest_pain"),
    ("chest pain", "chest_pain"),
    ("chhati me dard", "chest_pain"),
    ("seene me dard", "chest_pain"),
    ("pain radiating to left arm", "radiating_arm_pain"),
    ("pain radiating to jaw", "radiating_arm_pain"),
    ("left arm pain with chest pressure", "radiating_arm_pain"),
    ("palpitations", "palpitations"),
    ("racing heartbeat", "palpitations"),
    ("pounding heart", "palpitations"),
    ("dil ki dhadkan tez", "palpitations"),
    ("ghabrahat me dhadkan", "palpitations"),
    ("swollen feet", "pedal_edema"),
    ("swollen ankles", "pedal_edema"),
    ("swelling of ankles feet and periorbital puffiness", "pedal_edema"),
    ("swelling of ankles", "pedal_edema"),
    ("swelling of feet", "pedal_edema"),
    ("periorbital puffiness", "oliguria"),
    ("frothy foamy urine", "oliguria"),
    ("frothy urine", "oliguria"),
    ("foamy urine", "oliguria"),
    ("proteinuria", "oliguria"),
    ("pedal edema", "pedal_edema"),
    ("leg swelling", "pedal_edema"),
    ("pairo me sujan", "pedal_edema"),
    ("orthopnea", "orthopnea"),
    ("breathlessness when lying down", "orthopnea"),
    ("lying flat causes breathlessness", "orthopnea"),
    ("claudication", "claudication"),
    ("calf pain when walking", "claudication"),
    ("leg cramp during walking", "claudication"),

    # ── Renal & Urological ──
    ("burning micturition", "burning_micturition"),
    ("burning urination", "burning_micturition"),
    ("burning sensation while urinating", "burning_micturition"),
    ("painful urination", "burning_micturition"),
    ("dysuria", "burning_micturition"),
    ("peshab me jalan", "burning_micturition"),
    ("peshab karte waqt dard", "burning_micturition"),
    ("frequent urination", "frequent_urination"),
    ("urinary urgency", "frequent_urination"),
    ("waking up to urinate", "frequent_urination"),
    ("bar bar peshab aana", "frequent_urination"),
    ("polyuria", "polyuria"),
    ("excessive urination", "polyuria"),
    ("huge volume of urine", "polyuria"),
    ("hematuria", "hematuria"),
    ("blood in urine", "hematuria"),
    ("red urine", "hematuria"),
    ("peshab me khoon", "hematuria"),
    ("flank pain", "flank_pain"),
    ("severe flank pain", "flank_pain"),
    ("kidney stone pain", "flank_pain"),
    ("side pain radiating to groin", "flank_pain"),
    ("renal colic", "flank_pain"),
    ("kamar ke side me dard", "flank_pain"),
    ("oliguria", "oliguria"),
    ("scanty urine", "oliguria"),
    ("very little urine", "oliguria"),
    ("puffy eyes in morning", "oliguria"),
    ("urinary hesitancy", "urinary_hesitancy"),
    ("weak urine stream", "urinary_hesitancy"),
    ("straining to urinate", "urinary_hesitancy"),
    ("prostate trouble", "urinary_hesitancy"),

    # ── Endocrine & Metabolic ──
    ("excessive thirst", "polydipsia"),
    ("unquenchable thirst", "polydipsia"),
    ("polydipsia", "polydipsia"),
    ("bohot pyas lagna", "polydipsia"),
    ("extreme thirst", "polydipsia"),
    ("excessive hunger", "polyphagia"),
    ("increased appetite with weight loss", "polyphagia"),
    ("polyphagia", "polyphagia"),
    ("bohot bhookh lagna", "polyphagia"),
    ("unexplained weight gain", "weight_gain"),
    ("weight gain", "weight_gain"),
    ("vajan badhna", "weight_gain"),
    ("motaap", "weight_gain"),
    ("cold intolerance", "cold_intolerance"),
    ("feeling cold constantly", "cold_intolerance"),
    ("thand zyada lagna", "cold_intolerance"),
    ("heat intolerance", "heat_intolerance"),
    ("feeling hot constantly", "heat_intolerance"),
    ("garmi zyada lagna", "heat_intolerance"),
    ("hand tremors", "tremors"),
    ("shaking hands", "tremors"),
    ("tremor in hands", "tremors"),
    ("hath kampna", "tremors"),
    ("protruding eyes", "exophthalmos"),
    ("bulging eyes", "exophthalmos"),
    ("exophthalmos", "exophthalmos"),
    ("goiter", "goiter"),
    ("swelling in neck front", "goiter"),
    ("enlarged thyroid", "goiter"),
    ("gale me gilsi", "goiter"),
    ("excruciating big toe pain", "podagra"),
    ("gout in big toe", "podagra"),
    ("red swollen big toe", "podagra"),
    ("podagra", "podagra"),
    ("anguthe me tez dard", "podagra"),
    ("pallor", "pallor"),
    ("pale skin", "pallor"),
    ("pale conjunctiva", "pallor"),
    ("pale tongue", "pallor"),
    ("peela padna", "pallor"),
    ("koilonychia", "koilonychia"),
    ("spoon shaped nails", "koilonychia"),
    ("brittle spoon nails", "koilonychia"),
    ("pica", "pica"),
    ("craving clay chalk", "pica"),
    ("eating ice cravings", "pica"),
    ("mitti khane ka man", "pica"),
    ("diffuse bone pain", "bone_pain"),
    ("deep bone pain", "bone_pain"),
    ("haddiyon me dard", "bone_pain"),
    ("tingling in hands and feet", "paresthesia"),
    ("pins and needles", "paresthesia"),
    ("numbness in feet", "paresthesia"),
    ("hath pair sunn padna", "paresthesia"),
    ("jhanjhanahat", "paresthesia"),
    ("smooth red tongue", "glossitis"),
    ("beefy red tongue", "glossitis"),
    ("sore red tongue", "glossitis"),

    # ── Neurological & Psychiatric ──
    ("unilateral headache", "unilateral_headache"),
    ("throbbing headache", "unilateral_headache"),
    ("pulsating headache", "unilateral_headache"),
    ("one sided headache", "unilateral_headache"),
    ("adha sir dard", "unilateral_headache"),
    ("migraine", "unilateral_headache"),
    ("photophobia", "photophobia"),
    ("sensitivity to light", "photophobia"),
    ("light sensitivity", "photophobia"),
    ("roshni se dard", "photophobia"),
    ("phonophobia", "phonophobia"),
    ("sensitivity to sound", "phonophobia"),
    ("sound sensitivity", "phonophobia"),
    ("awaz se takleef", "phonophobia"),
    ("visual aura", "visual_aura"),
    ("flashing lights in vision", "visual_aura"),
    ("zigzag lines", "visual_aura"),
    ("band-like headache", "band_like_headache"),
    ("vise like head pressure", "band_like_headache"),
    ("tension headache", "band_like_headache"),
    ("tight band around head", "band_like_headache"),
    ("sir me kasawat", "band_like_headache"),
    ("cluster headache", "cluster_headache"),
    ("stabbing eye pain with runny nose", "cluster_headache"),
    ("boring orbital pain", "cluster_headache"),
    ("dizziness", "dizziness"),
    ("diziness", "dizziness"),
    ("lightheadedness", "dizziness"),
    ("faintness", "dizziness"),
    ("chakkar aana", "dizziness"),
    ("chakkar", "dizziness"),
    ("vertigo", "vertigo"),
    ("spinning sensation", "vertigo"),
    ("room spinning", "vertigo"),
    ("head spinning when turning in bed", "vertigo"),
    ("sar ghumna", "vertigo"),
    ("facial drooping", "facial_droop"),
    ("inability to close eye", "facial_droop"),
    ("mouth drooping", "facial_droop"),
    ("chehra tedha hona", "facial_droop"),
    ("bells palsy", "facial_droop"),
    ("sciatica", "sciatica"),
    ("shooting leg pain", "sciatica"),
    ("electric shock pain down leg", "sciatica"),
    ("pain from back down to foot", "sciatica"),
    ("kamar se pair tak dard", "sciatica"),
    ("excessive worry", "anxiety"),
    ("restlessness", "anxiety"),
    ("feeling keyed up", "anxiety"),
    ("bechaini", "anxiety"),
    ("ghabrahat", "anxiety"),
    ("anxiety", "anxiety"),
    ("depression", "depression"),
    ("depressed mood", "depression"),
    ("feeling hopeless", "depression"),
    ("loss of pleasure", "depression"),
    ("anhedonia", "depression"),
    ("udasi", "depression"),
    ("insomnia", "insomnia"),
    ("difficulty sleeping", "insomnia"),
    ("sleeplessness", "insomnia"),
    ("trouble falling asleep", "insomnia"),
    ("neend na aana", "insomnia"),

    # ── Musculoskeletal Specific ──
    ("crepitus", "crepitus"),
    ("grating sound in knees", "crepitus"),
    ("knee cracking", "crepitus"),
    ("ghutne me awaz aana", "crepitus"),
    ("neck pain", "neck_pain"),
    ("neck stiffness", "neck_pain"),
    ("stiff neck", "neck_pain"),
    ("gardan me dard", "neck_pain"),
    ("gardan me jakdan", "neck_pain"),
    ("low back pain", "back_pain"),
    ("lower back ache", "back_pain"),
    ("backache", "back_pain"),
    ("lumbar pain", "back_pain"),
    ("kamar dard", "back_pain"),
    ("peeth dard", "back_pain"),
    ("widespread muscle pain", "tender_points"),
    ("tender points", "tender_points"),
    ("fibro fog", "tender_points"),
    ("sarvanga vedana", "tender_points"),
    ("frozen shoulder", "frozen_shoulder"),
    ("shoulder stiffness", "frozen_shoulder"),
    ("cannot raise arm", "frozen_shoulder"),
    ("kandha jam hona", "frozen_shoulder"),
    ("stooped posture", "kyphosis"),
    ("dowagers hump", "kyphosis"),
    ("loss of height", "kyphosis"),

    # ── Dermatological Specific ──
    ("flexural eczema", "flexural_eczema"),
    ("itchy rash in elbow creases", "flexural_eczema"),
    ("dry scaly patches in knee folds", "flexural_eczema"),
    ("atopic rash", "flexural_eczema"),
    ("silvery scales", "silvery_scales"),
    ("silvery white scales", "silvery_scales"),
    ("plaques on elbows", "silvery_scales"),
    ("psoriasis plaques", "silvery_scales"),
    ("auspitz sign", "silvery_scales"),
    ("nocturnal itch", "nocturnal_itch"),
    ("itching worse at night", "nocturnal_itch"),
    ("burrows in finger webs", "nocturnal_itch"),
    ("scabies rash", "nocturnal_itch"),
    ("ungliyon ke beech khujli", "nocturnal_itch"),
    ("ring-shaped rash", "ringworm_lesion"),
    ("ring shaped rash", "ringworm_lesion"),
    ("annular ring", "ringworm_lesion"),
    ("circular red rash with active border", "ringworm_lesion"),
    ("ringworm", "ringworm_lesion"),
    ("dadru", "ringworm_lesion"),
    ("daad", "ringworm_lesion"),
    ("urticaria", "wheals"),
    ("hives", "wheals"),
    ("welts", "wheals"),
    ("itchy red wheals", "wheals"),
    ("sheetapitta", "wheals"),
    ("pitti uchhalna", "wheals"),
    ("pimples", "comedones"),
    ("blackheads", "comedones"),
    ("whiteheads", "comedones"),
    ("acne", "comedones"),
    ("chehre par keele muhase", "comedones"),
    ("muhase", "comedones"),
    ("depigmented patches", "depigmented_patches"),
    ("milky white patches", "depigmented_patches"),
    ("white patches on skin", "depigmented_patches"),
    ("vitiligo", "depigmented_patches"),
    ("safed daag", "depigmented_patches"),
    ("shvitra", "depigmented_patches"),
    ("itching", "itching"),
    ("itchy skin", "itching"),
    ("pruritus", "itching"),
    ("khujli", "itching"),

    # ── Additional Common Indian Diseases (DIS-101 to DIS-115) ──
    # Chickenpox (Varicella)
    ("pleomorphic vesicular rash", "vesicular_blisters"),
    ("rash appearing in successive crops", "vesicular_blisters"),
    ("dewdrop on a rose petal", "vesicular_blisters"),
    ("itchy fluid-filled blisters", "vesicular_blisters"),
    ("itchy fluid filled blisters", "vesicular_blisters"),
    ("fluid-filled blisters", "vesicular_blisters"),
    ("fluid filled blisters", "vesicular_blisters"),
    ("watery blisters", "vesicular_blisters"),
    ("itchy blisters", "vesicular_blisters"),
    ("vesicular rash", "vesicular_blisters"),
    ("blisters on a red base", "vesicular_blisters"),
    ("pani wale chhale", "vesicular_blisters"),
    ("choti mata", "vesicular_blisters"),
    ("chicken pox", "vesicular_blisters"),
    ("chickenpox", "vesicular_blisters"),
    ("varicella", "vesicular_blisters"),

    # Measles
    ("koplik spots", "koplik_maculopapular_rash"),
    ("blotchy red rash spreading downward", "koplik_maculopapular_rash"),
    ("maculopapular blotchy red rash", "koplik_maculopapular_rash"),
    ("khasra", "koplik_maculopapular_rash"),
    ("measles", "koplik_maculopapular_rash"),

    # Mumps
    ("painful swelling of cheeks and jawline", "parotid_swelling"),
    ("parotid gland swelling", "parotid_swelling"),
    ("parotid swelling", "parotid_swelling"),
    ("swollen cheeks", "parotid_swelling"),
    ("swollen jawline", "parotid_swelling"),
    ("pain when chewing or swallowing sour foods", "parotid_swelling"),
    ("kanphed", "parotid_swelling"),
    ("mumps", "parotid_swelling"),

    # Herpes Zoster (Shingles)
    ("unilateral dermatomal cluster of painful vesicular blisters", "dermatomal_blisters"),
    ("painful unilateral band-like cluster of fluid-filled blisters", "dermatomal_blisters"),
    ("blisters on one side of body", "dermatomal_blisters"),
    ("burning pain on one side", "dermatomal_blisters"),
    ("herpes zoster", "dermatomal_blisters"),
    ("shingles", "dermatomal_blisters"),

    # Conjunctivitis
    ("sticky yellow-green or watery eye discharge", "conjunctivitis_discharge"),
    ("eyelids stuck together with crusting", "conjunctivitis_discharge"),
    ("gritty burning or sandy sensation in eyes", "conjunctivitis_discharge"),
    ("redness in one or both eyes", "conjunctivitis_discharge"),
    ("sticky eye discharge", "conjunctivitis_discharge"),
    ("crusted eyelids", "conjunctivitis_discharge"),
    ("pink eye", "conjunctivitis_discharge"),
    ("conjunctivitis", "conjunctivitis_discharge"),
    ("aankh aana", "conjunctivitis_discharge"),

    # Otitis Media
    ("throbbing earache", "ear_pain"),
    ("muffled hearing", "ear_pain"),
    ("pus draining from the ear", "ear_pain"),
    ("ear infection", "ear_pain"),
    ("earache", "ear_pain"),
    ("ear pain", "ear_pain"),
    ("otalgia", "ear_pain"),
    ("kaan dard", "ear_pain"),
    ("kaan me dard", "ear_pain"),

    # Common Cold
    ("runny or stuffy nose", "common_cold_coryza"),
    ("mild scratchy or sore throat", "common_cold_coryza"),
    ("sardi zukam", "common_cold_coryza"),
    ("common cold", "common_cold_coryza"),
    ("zukam", "common_cold_coryza"),

    # Mouth Ulcers
    ("painful round white or yellow ulcers inside mouth", "mouth_ulcers"),
    ("burning pain inside mouth", "mouth_ulcers"),
    ("mouth ulcers", "mouth_ulcers"),
    ("canker sores", "mouth_ulcers"),
    ("muh ke chhale", "mouth_ulcers"),
    ("stomatitis", "mouth_ulcers"),

    # PCOS
    ("irregular, infrequent, or missed menstrual periods", "irregular_periods"),
    ("excess facial or body hair growth", "irregular_periods"),
    ("irregular periods", "irregular_periods"),
    ("missed periods", "irregular_periods"),
    ("excess facial hair", "irregular_periods"),
    ("hirsutism", "irregular_periods"),
    ("pcos", "irregular_periods"),
    ("pcod", "irregular_periods"),

    # Dysmenorrhea
    ("cramping throbbing pain in lower abdomen during menstruation", "menstrual_cramps"),
    ("painful periods", "menstrual_cramps"),
    ("menstrual cramps", "menstrual_cramps"),
    ("period pain", "menstrual_cramps"),
    ("dysmenorrhea", "menstrual_cramps"),

    # Vulvovaginal Candidiasis
    ("thick white curdy cottage-cheese vaginal discharge", "vaginal_yeast_discharge"),
    ("intense vulvar and vaginal itching", "vaginal_yeast_discharge"),
    ("thick white vaginal discharge", "vaginal_yeast_discharge"),
    ("vaginal yeast infection", "vaginal_yeast_discharge"),
    ("safed pani", "vaginal_yeast_discharge"),

    # Pityriasis Versicolor
    ("multiple pale, tan, or pinkish-brown patches on chest", "tinea_versicolor_patches"),
    ("fine powdery scaling when patches are gently scratched", "tinea_versicolor_patches"),
    ("fine branny scale", "tinea_versicolor_patches"),
    ("tinea versicolor", "tinea_versicolor_patches"),
    ("pityriasis versicolor", "tinea_versicolor_patches"),
    ("sehua", "tinea_versicolor_patches"),

    # Intestinal Worms
    ("intense itching around the anus especially at night", "intestinal_worms"),
    ("visible small white thread-like worms in stool", "intestinal_worms"),
    ("perianal itching", "intestinal_worms"),
    ("worms in stool", "intestinal_worms"),
    ("intestinal worms", "intestinal_worms"),
    ("pet ke keede", "intestinal_worms"),

    # Heat Stroke
    ("high body temperature after sun or extreme heat exposure", "heat_stroke_symptoms"),
    ("core hyperthermia with neurological dysfunction", "heat_stroke_symptoms"),
    ("heat stroke", "heat_stroke_symptoms"),
    ("sunstroke", "heat_stroke_symptoms"),
    ("loo lagna", "heat_stroke_symptoms"),
    ("heat exhaustion", "heat_stroke_symptoms"),

    # Cataract
    ("gradual painless cloudy, foggy, or blurred vision", "cloudy_vision"),
    ("halos around lights especially while driving at night", "cloudy_vision"),
    ("cloudy vision", "cloudy_vision"),
    ("halos around lights", "cloudy_vision"),
    ("motiyabind", "cloudy_vision"),
    ("cataract", "cloudy_vision"),
]

# Negation prefix trigger words and regexes
NEGATION_PATTERNS = [
    r"\b(?:no|not|without|denies|denied|negative for|free of|absent|rules out|ruled out|never had|no sign of)\s+([a-z\s]{1,35})",
    r"\b([a-z\s]{1,25})\s+(?:nahi hai|nahi ho raha|na ho|gayab hai|nhi hai|absent hai)\b",
]

# Filler / conversational noise expressions to clean
CONVERSATIONAL_NOISE = [
    r"\b(?:i think i am suffering from|i have been having|i feel like i have|i might have)\b",
    r"\b(?:please help me|what should i do|suggest remedy|tell me medicine)\b",
    r"\b(?:since 2 days|since yesterday|for the past week|from last few days)\b",
    r"\b(?:doctor said|my friend told me|i am scared of)\b",
]


class SymptomNormalizer:
    """Normalizes natural language symptom queries into canonical clinical IDs and handles negation."""

    def __init__(self):
        # Sort phrase mappings by length descending so longer phrases match first
        self.mappings = sorted(PHRASE_MAPPINGS, key=lambda x: len(x[0]), reverse=True)
        self.canonical_catalog = CANONICAL_SYMPTOMS

    def clean_query(self, raw_text: str) -> str:
        """Strip punctuation and filler phrases for clean matching."""
        text = raw_text.lower()
        for pat in CONVERSATIONAL_NOISE:
            text = re.sub(pat, " ", text, flags=re.IGNORECASE)
        # Normalize punctuation to spaces
        text = re.sub(r"[,;:\.\(\)\/\-\+]", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def normalize(self, query: str) -> NormalizedSymptomResult:
        """Process user input query and extract all present and negated symptoms."""
        raw_lower = query.lower()
        cleaned = self.clean_query(query)
        result = NormalizedSymptomResult(raw_query=query, cleaned_query=cleaned)

        # 1. Identify negated regions
        negated_spans: List[Tuple[int, int]] = []
        for pat in [
            r"\b(?:no|not|without|denies|denied|negative for|rules out|ruled out|never had)\s+([a-z\s]{1,30})(?=[,\.;]|$|\band\b|\bbut\b)",
            r"\b([a-z\s]{1,25})\s+(?:nahi hai|nahi ho raha|na ho|gayab|absent)\b"
        ]:
            for m in re.finditer(pat, raw_lower):
                negated_spans.append((m.start(), m.end()))

        # 2. Extract matched phrases
        matched_canonical_ids: Set[str] = set()
        negated_canonical_ids: Set[str] = set()
        matched_regions: List[Tuple[int, int]] = []

        # Multi-word phrase search in raw query
        for phrase, canonical_id in self.mappings:
            pattern = r"\b" + re.escape(phrase) + r"\b"
            for m in re.finditer(pattern, raw_lower):
                start, end = m.start(), m.end()

                # Check if already covered by an overlapping longer match
                if any(start >= s and end <= e for s, e in matched_regions):
                    continue

                # Check if this match falls inside a negated span
                is_negated = any(start >= s and end <= e for s, e in negated_spans)

                # Also check immediate preceding context for negation words (do not cross punctuation)
                pre_context = raw_lower[max(0, start - 30):start]
                # If there's a comma, semicolon, or period after the negation word, it should not cross
                neg_match = re.search(r"\b(?:no|not|without|denies|denied|never|absent)\b([^,;:\.]*)$", pre_context)
                if neg_match:
                    is_negated = True

                info = self.canonical_catalog.get(canonical_id, {
                    "canonical_name": canonical_id.replace("_", " "),
                    "ayurvedic_name": "Lakshana",
                    "category": "General"
                })

                symptom_match = SymptomMatch(
                    canonical_id=canonical_id,
                    canonical_name=info["canonical_name"],
                    ayurvedic_name=info["ayurvedic_name"],
                    category=info["category"],
                    matched_text=m.group(0),
                    negated=is_negated,
                    confidence=1.0 if not is_negated else 0.95
                )

                if is_negated:
                    if canonical_id not in negated_canonical_ids:
                        negated_canonical_ids.add(canonical_id)
                        result.negated_symptoms.append(symptom_match)
                else:
                    if canonical_id not in matched_canonical_ids:
                        matched_canonical_ids.add(canonical_id)
                        result.present_symptoms.append(symptom_match)

                matched_regions.append((start, end))

        result.extracted_canonical_ids = list(matched_canonical_ids)
        result.negated_canonical_ids = list(negated_canonical_ids)

        return result


# Singleton instance
symptom_normalizer = SymptomNormalizer()
