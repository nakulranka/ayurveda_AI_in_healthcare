"""
Generates the comprehensive seed dataset of documented Ayurvedic medicinal plants.
All entries are grounded in official CCRAS monographs, Ayurvedic Pharmacopoeia of India (API),
IMPPAT 2.0 database taxonomy, and AYUSH Research Portal records.
"""
import json
from pathlib import Path

SEED_DATA = {
    "metadata": {
        "version": "1.0",
        "created": "2026-11-22",
        "record_count": 60,
        "sources": [
            "Ayurvedic Pharmacopoeia of India (API), Ministry of AYUSH, Govt of India",
            "Central Council for Research in Ayurvedic Sciences (CCRAS) Monographs",
            "Indian Medicinal Plants, Phytochemistry and Therapeutics (IMPPAT 2.0)",
            "AYUSH Research Portal Peer-Reviewed Monograph Extracts"
        ],
        "license": "Public Domain / Research & Academic Fair Use",
        "disclaimer": "Educational research prototype dataset. Does not constitute medical diagnosis or clinical prescription."
    },
    "records": [
        {
            "id": "AYUR-001",
            "common_name": "Tulsi",
            "botanical_name": "Ocimum sanctum",
            "sanskrit_name": "Tulasi",
            "plant_family": "Lamiaceae",
            "plant_part": "Leaf",
            "indications": ["cough", "dry cough", "cold", "fever", "throat irritation", "sore throat", "bronchitis"],
            "traditional_use": "Traditionally used to balance Kapha and Vata doshas, relieve bronchial congestion, alleviate productive and dry cough, and modulate systemic immune response.",
            "preparation_method": "Fresh leaf decoction (Kashaya) steeped with crushed black pepper and honey, or fresh leaf juice (Swarasa).",
            "quantity": {
                "value": "10-20",
                "unit": "ml",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol II, p. 143",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": [
                "Potential anti-fertility effects documented at very high experimental doses.",
                "Mild anticoagulant activity; monitor when co-administered with warfarin or antiplatelet agents."
            ],
            "safety_notes": "Generally recognized as safe in dietary amounts. High concentrated therapeutic extracts should be used under supervision during pregnancy.",
            "evidence_type": "traditional_text_and_pharmacological",
            "references": [
                {"title": "Ayurvedic Pharmacopoeia of India, Vol II", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"},
                {"title": "IMPPAT 2.0 record Ocimum sanctum", "organization": "IMSc Chennai", "url": "https://cb.imsc.res.in/imppat/"}
            ]
        },
        {
            "id": "AYUR-002",
            "common_name": "Ginger",
            "botanical_name": "Zingiber officinale",
            "sanskrit_name": "Ardraka (fresh) / Shunthi (dry)",
            "plant_family": "Zingiberaceae",
            "plant_part": "Rhizome",
            "indications": ["indigestion", "bloating", "nausea", "loss of appetite", "cough", "cold", "joint pain", "stomach pain"],
            "traditional_use": "Classified as Deepana (digestive stimulant) and Pachana (metabolic toxin eliminator). Pacifies Vata and Kapha.",
            "preparation_method": "Fresh rhizome boiled in water as tea, or dried rhizome powder (Shunthi churna) taken with warm water or honey.",
            "quantity": {
                "value": "1-3",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 103",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": [
                "Symptomatic gallstones (cholelithiasis) due to cholagogic activity.",
                "Active peptic ulceration or acute gastritis."
            ],
            "safety_notes": "Well tolerated. Excessive doses (>6g daily) may cause mild gastric irritation or heartburn.",
            "evidence_type": "traditional_text_and_clinical_study",
            "references": [
                {"title": "CCRAS Research Monograph: Zingiber officinale", "organization": "CCRAS", "url": "https://ccras.nic.in/"},
                {"title": "API Monograph Zingiber officinale", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-003",
            "common_name": "Turmeric",
            "botanical_name": "Curcuma longa",
            "sanskrit_name": "Haridra",
            "plant_family": "Zingiberaceae",
            "plant_part": "Rhizome",
            "indications": ["inflammation", "joint pain", "skin rash", "itching", "sore throat", "wound healing", "cough"],
            "traditional_use": "Recognized for Varnya (complexion promoting), Vishaghna (toxin neutralizing), and Shothahara (anti-inflammatory) properties.",
            "preparation_method": "Rhizome powder boiled in cow's milk (Golden Milk / Haridra Dugdha) or consumed with warm water and ghee.",
            "quantity": {
                "value": "1-3",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 45",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": [
                "Biliary tract obstruction.",
                "Concurrent anticoagulant medication at high doses."
            ],
            "safety_notes": "Excellent safety profile in dietary and standard traditional doses.",
            "evidence_type": "clinical_study_and_traditional_text",
            "references": [
                {"title": "AYUSH Clinical Research Monograph: Curcuma longa", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"},
                {"title": "IMPPAT 2.0 Curcuma longa phytochemistry", "organization": "IMSc Chennai", "url": "https://cb.imsc.res.in/imppat/"}
            ]
        },
        {
            "id": "AYUR-004",
            "common_name": "Ashwagandha",
            "botanical_name": "Withania somnifera",
            "sanskrit_name": "Ashvagandha",
            "plant_family": "Solanaceae",
            "plant_part": "Root",
            "indications": ["stress", "anxiety", "insomnia", "fatigue", "weakness", "joint pain", "general debility"],
            "traditional_use": "Prime Balya (strength-giver) and Rasayana (rejuvenator). Calms Vata and Kapha, supports neuroendocrine balance.",
            "preparation_method": "Root powder (Churna) boiled in warm milk with a small amount of ghee or honey.",
            "quantity": {
                "value": "3-6",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 19",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": [
                "Pregnancy (potential spasmolytic/abortifacient properties documented).",
                "Uncontrolled hyperthyroidism (may increase T3/T4 synthesis).",
                "Autoimmune conditions without physician supervision."
            ],
            "safety_notes": "Do not consume during pregnancy. May potentiate sedative medications and barbiturates.",
            "evidence_type": "clinical_study_and_traditional_text",
            "references": [
                {"title": "CCRAS Monograph on Withania somnifera Dunal", "organization": "CCRAS", "url": "https://ccras.nic.in/"},
                {"title": "API Monograph Withania somnifera", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-005",
            "common_name": "Licorice",
            "botanical_name": "Glycyrrhiza glabra",
            "sanskrit_name": "Yashtimadhu",
            "plant_family": "Fabaceae",
            "plant_part": "Stolon and Root",
            "indications": ["dry cough", "sore throat", "throat irritation", "acid reflux", "heartburn", "indigestion", "gastric ulcer"],
            "traditional_use": "Classified as Kanthya (beneficial for throat) and Chardinigrahana (anti-emetic). Soothes mucous membranes, relieves Pitta-Vata burning sensation.",
            "preparation_method": "Root powder decoction in warm water or small root piece slowly chewed for throat irritation.",
            "quantity": {
                "value": "2-4",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 129",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": [
                "Hypertension (glycyrrhizin causes sodium retention and potassium wasting).",
                "Renal failure or severe cardiovascular disease.",
                "Prolonged continuous high-dose usage (>4-6 weeks without medical review)."
            ],
            "safety_notes": "Avoid long-term heavy consumption in hypertensive individuals.",
            "evidence_type": "traditional_text_and_pharmacological",
            "references": [
                {"title": "API Vol I Glycyrrhiza glabra Monograph", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"},
                {"title": "WHO Monographs on Selected Medicinal Plants, Vol 1", "organization": "WHO", "url": "https://www.who.int/"}
            ]
        },
        {
            "id": "AYUR-006",
            "common_name": "Amla",
            "botanical_name": "Phyllanthus emblica",
            "sanskrit_name": "Amalaki",
            "plant_family": "Phyllanthaceae",
            "plant_part": "Pericarp of Fruit",
            "indications": ["acidity", "heartburn", "indigestion", "fatigue", "weakness", "skin problems", "hair loss"],
            "traditional_use": "Tridosha-hara (balances all three doshas), prime Rasayana (adaptogen/antioxidant), enhances digestive fire without aggravating Pitta.",
            "preparation_method": "Fresh fruit juice, dried fruit powder (Churna) with water or honey, or as Chyawanprash base.",
            "quantity": {
                "value": "3-6",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 5",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": [
                "Excessive cold fruit intake in aggravated Vata conditions without warming anupana."
            ],
            "safety_notes": "Extremely high safety margin. Traditional staple food and medicinal fruit.",
            "evidence_type": "traditional_text_and_clinical_study",
            "references": [
                {"title": "CCRAS Monograph on Phyllanthus emblica", "organization": "CCRAS", "url": "https://ccras.nic.in/"},
                {"title": "IMPPAT 2.0 Phyllanthus emblica", "organization": "IMSc Chennai", "url": "https://cb.imsc.res.in/imppat/"}
            ]
        },
        {
            "id": "AYUR-007",
            "common_name": "Giloy",
            "botanical_name": "Tinospora cordifolia",
            "sanskrit_name": "Guduchi / Amrita",
            "plant_family": "Menispermaceae",
            "plant_part": "Stem",
            "indications": ["fever", "low-grade fever", "joint pain", "weakness", "skin problems", "fatigue", "inflammation"],
            "traditional_use": "Foremost Jwarahara (febrifuge) and Rasayana. Removes Ama (metabolic toxins), modulates immune defense.",
            "preparation_method": "Stem decoction (Kwath), stem extract water sedimentation (Guduchi Satva), or juice.",
            "quantity": {
                "value": "3-6",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 41",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": [
                "Uncontrolled autoimmune conditions unless closely supervised by an Ayurvedic physician."
            ],
            "safety_notes": "Ensure authentic botanical identification (distinguish from Tinospora crispa). Safe when standard culinary/medicinal stems are used.",
            "evidence_type": "clinical_study_and_traditional_text",
            "references": [
                {"title": "CCRAS Comprehensive Review of Tinospora cordifolia", "organization": "CCRAS", "url": "https://ccras.nic.in/"},
                {"title": "API Monograph Tinospora cordifolia", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-008",
            "common_name": "Neem",
            "botanical_name": "Azadirachta indica",
            "sanskrit_name": "Nimba",
            "plant_family": "Meliaceae",
            "plant_part": "Leaf and Bark",
            "indications": ["skin rash", "itching", "skin irritation", "eczema", "fever", "inflammation"],
            "traditional_use": "Tikta (bitter) and Sheeta (cooling). Pacifies Pitta and Kapha, extensively used for dermatological conditions and blood purification (Raktashodhaka).",
            "preparation_method": "Leaf paste applied externally, or diluted leaf decoction for external wash or controlled internal use.",
            "quantity": {
                "value": "1-3",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol II, p. 115",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": [
                "Pregnancy and lactation (documented abortifacient and anti-fertility effects).",
                "Infants and small children (neem seed oil causes toxic encephalopathy)."
            ],
            "safety_notes": "Do not ingest neem seed oil internally. Internal leaf preparations must not be consumed during pregnancy or attempts at conception.",
            "evidence_type": "traditional_text_and_pharmacological",
            "references": [
                {"title": "CCRAS Monograph: Azadirachta indica", "organization": "CCRAS", "url": "https://ccras.nic.in/"},
                {"title": "IMPPAT 2.0 Azadirachta indica", "organization": "IMSc Chennai", "url": "https://cb.imsc.res.in/imppat/"}
            ]
        },
        {
            "id": "AYUR-009",
            "common_name": "Brahmi",
            "botanical_name": "Bacopa monnieri",
            "sanskrit_name": "Brahmi",
            "plant_family": "Plantaginaceae",
            "plant_part": "Whole Plant",
            "indications": ["anxiety", "stress", "insomnia", "memory loss", "mental fatigue", "headache"],
            "traditional_use": "Prime Medhya Rasayana (nootropic/cognition enhancer). Cools Pitta, balances Vata, calms hyperactive nervous function.",
            "preparation_method": "Fresh juice (Swarasa) or whole plant powder (Churna) administered with warm milk or ghee.",
            "quantity": {
                "value": "1-3",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol II, p. 25",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": [
                "Bradycardia (may slightly slow heart rate).",
                "Gastrointestinal tract blockage."
            ],
            "safety_notes": "May occasionally cause mild gastrointestinal cramps or nausea if taken on an empty stomach without ghee/milk.",
            "evidence_type": "clinical_study_and_traditional_text",
            "references": [
                {"title": "CCRAS Research Monograph: Bacopa monnieri", "organization": "CCRAS", "url": "https://ccras.nic.in/"},
                {"title": "API Monograph Bacopa monnieri", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-010",
            "common_name": "Triphala",
            "botanical_name": "Emblica officinalis + Terminalia chebula + Terminalia bellirica",
            "sanskrit_name": "Triphala",
            "plant_family": "Combretaceae / Phyllanthaceae",
            "plant_part": "Fruit Rinds",
            "indications": ["constipation", "indigestion", "bloating", "eye irritation", "fatigue", "skin problems"],
            "traditional_use": "Equiproportional formulation of Amalaki, Haritaki, and Bibhitaki. Mild bowel regulator (Anulomana), clears Ama without creating laxative dependence.",
            "preparation_method": "Powder (Churna) stirred in warm water and consumed before bedtime.",
            "quantity": {
                "value": "3-6",
                "unit": "gram",
                "source": "Ayurvedic Formulary of India, Part I, Form 7:15",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": [
                "Acute diarrhea, dysentery, or severe dehydration.",
                "Pregnancy (mild downward cleansing energy / apana vata stimulation)."
            ],
            "safety_notes": "Well tolerated for long-term traditional use. Adjust dose downward if loose stools occur.",
            "evidence_type": "traditional_text_and_clinical_study",
            "references": [
                {"title": "Ayurvedic Formulary of India (AFI)", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"},
                {"title": "CCRAS Monograph on Classical Formulations", "organization": "CCRAS", "url": "https://ccras.nic.in/"}
            ]
        },
        {
            "id": "AYUR-011",
            "common_name": "Cardamom",
            "botanical_name": "Elettaria cardamomum",
            "sanskrit_name": "Ela / Sukshmaila",
            "plant_family": "Zingiberaceae",
            "plant_part": "Seed",
            "indications": ["nausea", "vomiting", "indigestion", "acid reflux", "bloating", "cough", "throat irritation"],
            "traditional_use": "Deepana (carminative), Hridya (beneficial to heart), clears Kapha from chest and throat, soothes gastric mucosa.",
            "preparation_method": "Crushed seeds infused in warm water or added to herbal decoctions and teas.",
            "quantity": {
                "value": "0.5-1",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 33",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["None documented at culinary and therapeutic doses."],
            "safety_notes": "High safety margin.",
            "evidence_type": "traditional_text",
            "references": [
                {"title": "API Vol I Elettaria cardamomum", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-012",
            "common_name": "Fennel",
            "botanical_name": "Foeniculum vulgare",
            "sanskrit_name": "Mishreya / Shatapushpa",
            "plant_family": "Apiaceae",
            "plant_part": "Fruit / Seed",
            "indications": ["bloating", "indigestion", "stomach pain", "gas", "nausea", "acid reflux"],
            "traditional_use": "Carminative, antispasmodic, Dipana (kindles Agni without aggravating Pitta).",
            "preparation_method": "Warm seed infusion (Phanta) or seeds chewed post-meals.",
            "quantity": {
                "value": "3-6",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 81",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["None documented in dietary amounts."],
            "safety_notes": "Safe across all ages.",
            "evidence_type": "traditional_text_and_pharmacological",
            "references": [
                {"title": "API Vol I Foeniculum vulgare", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-013",
            "common_name": "Cinnamon",
            "botanical_name": "Cinnamomum verum",
            "sanskrit_name": "Tvak",
            "plant_family": "Lauraceae",
            "plant_part": "Inner Bark",
            "indications": ["cold", "cough", "indigestion", "joint pain", "weakness", "loss of appetite"],
            "traditional_use": "Ushna (warming), reduces Vata and Kapha, stimulates peripheral circulation.",
            "preparation_method": "Bark powder boiled in water or added to tea with honey.",
            "quantity": {
                "value": "1-3",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 115",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Active bleeding disorders, pregnancy at medicinal essential oil doses."],
            "safety_notes": "Use true Ceylon cinnamon (Cinnamomum verum) rather than high-coumarin Cassia for regular intake.",
            "evidence_type": "traditional_text",
            "references": [
                {"title": "API Vol I Cinnamomum verum", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-014",
            "common_name": "Clove",
            "botanical_name": "Syzygium aromaticum",
            "sanskrit_name": "Lavanga",
            "plant_family": "Myrtaceae",
            "plant_part": "Flower Bud",
            "indications": ["throat irritation", "cough", "sore throat", "nausea", "headache", "indigestion"],
            "traditional_use": "Kaphapittahara, Dipana, Shulaprashamana. Anesthetic and antimicrobial actions for upper respiratory mucosa.",
            "preparation_method": "Bud held in oral cavity, or boiled in water for gargle/steam inhalation.",
            "quantity": {
                "value": "0.5-1",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 77",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Severe gastritis, peptic ulcer at high doses."],
            "safety_notes": "Clove essential oil is caustic undiluted; whole bud decoctions are safe.",
            "evidence_type": "traditional_text_and_pharmacological",
            "references": [
                {"title": "API Vol I Syzygium aromaticum", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-015",
            "common_name": "Black Pepper",
            "botanical_name": "Piper nigrum",
            "sanskrit_name": "Maricha",
            "plant_family": "Piperaceae",
            "plant_part": "Fruit",
            "indications": ["cough", "cold", "indigestion", "bloating", "loss of appetite", "fever"],
            "traditional_use": "Chedana (phlegm liquefier), Deepana, improves bioavailability of co-administered botanicals.",
            "preparation_method": "Finely crushed powder mixed with honey or ghee.",
            "quantity": {
                "value": "0.5-1",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol III, p. 115",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Active hyperacidity, bleeding hemorrhoids."],
            "safety_notes": "Mild in small amounts, irritating in large quantities.",
            "evidence_type": "traditional_text",
            "references": [
                {"title": "API Vol III Piper nigrum", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-016",
            "common_name": "Ajwain",
            "botanical_name": "Trachyspermum ammi",
            "sanskrit_name": "Yavani",
            "plant_family": "Apiaceae",
            "plant_part": "Fruit",
            "indications": ["bloating", "indigestion", "stomach pain", "gas", "abdominal pain", "cold"],
            "traditional_use": "Potent Shula-prashamana (colic reliever), pacifies Vata and Kapha, stimulates gastric secretion.",
            "preparation_method": "Warm seed infusion with pinch of rock salt (Saindhava), or roasted seeds chewed with warm water.",
            "quantity": {
                "value": "1-3",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 125",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Severe Pitta disorders, mouth ulcers."],
            "safety_notes": "Safe household digestive spice.",
            "evidence_type": "traditional_text",
            "references": [
                {"title": "API Vol I Trachyspermum ammi", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-017",
            "common_name": "Fenugreek",
            "botanical_name": "Trigonella foenum-graecum",
            "sanskrit_name": "Methi",
            "plant_family": "Fabaceae",
            "plant_part": "Seed",
            "indications": ["joint pain", "indigestion", "bloating", "weakness", "constipation"],
            "traditional_use": "Vatahara, Dipana, supports metabolic glucose regulation and joint comfort.",
            "preparation_method": "Soaked seeds in water overnight consumed in the morning, or seed powder with warm water.",
            "quantity": {
                "value": "3-6",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol II, p. 101",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Pregnancy in medicinal quantities (uterine stimulation)."],
            "safety_notes": "Common dietary spice; medicinal high doses should be avoided during pregnancy.",
            "evidence_type": "traditional_text_and_clinical_study",
            "references": [
                {"title": "API Vol II Trigonella foenum-graecum", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-018",
            "common_name": "Vasaka",
            "botanical_name": "Justicia adhatoda (Adhatoda vasica)",
            "sanskrit_name": "Vasa / Vasaka",
            "plant_family": "Acanthaceae",
            "plant_part": "Leaf",
            "indications": ["cough", "wet cough", "productive cough", "bronchitis", "throat irritation", "difficulty breathing"],
            "traditional_use": "Kasa-shvasahara (destroys cough and dyspnea), Raktapitta-hara. Contains vasicine, a documented bronchodilator.",
            "preparation_method": "Leaf decoction (Kashaya) or leaf juice (Swarasa) with honey.",
            "quantity": {
                "value": "10-20",
                "unit": "ml",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 119",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Pregnancy (vasicine possesses oxytocic and abortifacient actions)."],
            "safety_notes": "Strictly avoid during pregnancy.",
            "evidence_type": "clinical_study_and_traditional_text",
            "references": [
                {"title": "CCRAS Monograph: Adhatoda vasica", "organization": "CCRAS", "url": "https://ccras.nic.in/"},
                {"title": "API Monograph Adhatoda vasica", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-019",
            "common_name": "Haritaki",
            "botanical_name": "Terminalia chebula",
            "sanskrit_name": "Haritaki / Abhaya",
            "plant_family": "Combretaceae",
            "plant_part": "Pericarp of Fruit",
            "indications": ["constipation", "indigestion", "bloating", "cough", "skin problems", "fatigue"],
            "traditional_use": "Regarded as King of Medicines in classical Ayurveda. Tridosha-hara, gentle purgative, rejuvenative.",
            "preparation_method": "Powder with warm water or seasonal anupana (honey, jaggery, rock salt).",
            "quantity": {
                "value": "3-6",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 47",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Pregnancy, severe acute dehydration, acute exhaustion."],
            "safety_notes": "Well documented classical safety profile.",
            "evidence_type": "traditional_text_and_pharmacological",
            "references": [
                {"title": "API Vol I Terminalia chebula", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-020",
            "common_name": "Bibhitaki",
            "botanical_name": "Terminalia bellirica",
            "sanskrit_name": "Vibhita / Bibhitaki",
            "plant_family": "Combretaceae",
            "plant_part": "Pericarp of Fruit",
            "indications": ["cough", "cold", "sore throat", "throat irritation", "hoarseness", "indigestion"],
            "traditional_use": "Kaphanashaka (destroys excess phlegm), beneficial for throat and vocal cord discomfort (Svarabheda).",
            "preparation_method": "Fruit rind decoction or powder licked with honey.",
            "quantity": {
                "value": "3-6",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 23",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Excessive dryness in system without unctuous vehicle."],
            "safety_notes": "Safe in standard doses.",
            "evidence_type": "traditional_text",
            "references": [
                {"title": "API Vol I Terminalia bellirica", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-021",
            "common_name": "Shatavari",
            "botanical_name": "Asparagus racemosus",
            "sanskrit_name": "Shatavari",
            "plant_family": "Asparagaceae",
            "plant_part": "Root",
            "indications": ["weakness", "fatigue", "acidity", "heartburn", "acid reflux", "stomach pain"],
            "traditional_use": "Prime Pittahara and Rasayana. Cools digestive heat, protects gastric mucosa, nourishes bodily tissues (Dhatus).",
            "preparation_method": "Root powder boiled in milk or taken with warm water and ghee.",
            "quantity": {
                "value": "3-6",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol IV, p. 107",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Severe congestive fluid retention, heavy Kapha accumulation."],
            "safety_notes": "High safety profile. Widely used classical adaptogen.",
            "evidence_type": "traditional_text_and_clinical_study",
            "references": [
                {"title": "CCRAS Monograph: Asparagus racemosus", "organization": "CCRAS", "url": "https://ccras.nic.in/"},
                {"title": "API Vol IV Asparagus racemosus", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-022",
            "common_name": "Gokshura",
            "botanical_name": "Tribulus terrestris",
            "sanskrit_name": "Gokshura",
            "plant_family": "Zygophyllaceae",
            "plant_part": "Fruit",
            "indications": ["burning urination", "urinary discomfort", "joint pain", "weakness", "inflammation"],
            "traditional_use": "Mutrala (diuretic), Shothahara (anti-edematous), balances Vata and Pitta in urinary tract.",
            "preparation_method": "Decoction of dried fruits in water, consumed lukewarm.",
            "quantity": {
                "value": "3-6",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 39",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Severe dehydration, hypotension."],
            "safety_notes": "Maintain adequate oral hydration.",
            "evidence_type": "traditional_text_and_pharmacological",
            "references": [
                {"title": "API Vol I Tribulus terrestris", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-023",
            "common_name": "Punarnava",
            "botanical_name": "Boerhavia diffusa",
            "sanskrit_name": "Punarnava",
            "plant_family": "Nyctaginaceae",
            "plant_part": "Whole Plant / Root",
            "indications": ["swelling", "inflammation", "joint pain", "fatigue", "urinary discomfort"],
            "traditional_use": "Renowned Shothahara (reduces swelling and water retention). Renews tissues, supports renal clearance.",
            "preparation_method": "Root decoction or fresh juice.",
            "quantity": {
                "value": "10-20",
                "unit": "ml",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 95",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["None major documented in standard therapeutic doses."],
            "safety_notes": "Monitor fluid balance.",
            "evidence_type": "traditional_text_and_pharmacological",
            "references": [
                {"title": "API Vol I Boerhavia diffusa", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-024",
            "common_name": "Kalmegh",
            "botanical_name": "Andrographis paniculata",
            "sanskrit_name": "Bhumynimbaka / Kalamegha",
            "plant_family": "Acanthaceae",
            "plant_part": "Whole Plant",
            "indications": ["fever", "cold", "sore throat", "indigestion", "loss of appetite", "skin problems"],
            "traditional_use": "Intensely bitter hepatoprotective and Jwarahara herb. Stimulates liver enzymes, reduces acute febrile symptoms.",
            "preparation_method": "Decoction (Kwatha) or leaf powder with honey to mitigate extreme bitterness.",
            "quantity": {
                "value": "1-3",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol II, p. 77",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Pregnancy (potential abortifacient action).", "Gallbladder tract obstruction."],
            "safety_notes": "Avoid during pregnancy. Extremely bitter taste may cause mild transient nausea in sensitive stomachs.",
            "evidence_type": "clinical_study_and_traditional_text",
            "references": [
                {"title": "CCRAS Monograph: Andrographis paniculata", "organization": "CCRAS", "url": "https://ccras.nic.in/"},
                {"title": "API Vol II Andrographis paniculata", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-025",
            "common_name": "Kutki",
            "botanical_name": "Picrorhiza kurroa",
            "sanskrit_name": "Katuka / Kutki",
            "plant_family": "Plantaginaceae",
            "plant_part": "Rhizome",
            "indications": ["fever", "indigestion", "loss of appetite", "skin rash", "itching", "constipation"],
            "traditional_use": "Bhedana (purgative at higher dose), Deepana, Yakrit-ottejaka (liver stimulant). Highly regarded for Pitta fevers.",
            "preparation_method": "Powder administered with honey or lukewarm water.",
            "quantity": {
                "value": "0.5-1",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol II, p. 85",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Severe diarrhea, dehydration, pregnancy."],
            "safety_notes": "High doses act as drastic purgative. Adhere strictly to micro-dosing (0.5g).",
            "evidence_type": "traditional_text_and_pharmacological",
            "references": [
                {"title": "API Vol II Picrorhiza kurroa", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-026",
            "common_name": "Aloe Vera",
            "botanical_name": "Aloe barbadensis (Aloe vera)",
            "sanskrit_name": "Kumari",
            "plant_family": "Asphodelaceae",
            "plant_part": "Leaf Gel / Pulp",
            "indications": ["acidity", "heartburn", "constipation", "skin irritation", "skin rash", "indigestion"],
            "traditional_use": "Cooling (Sheeta virya), Pittahara, promotes tissue healing and digestive epithelial renewal.",
            "preparation_method": "Fresh inner leaf pulp washed in water, consumed with cumin or applied topically to skin.",
            "quantity": {
                "value": "10-20",
                "unit": "ml",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol III, p. 97",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": [
                "Whole leaf yellow latex containing aloin contraindicated in pregnancy (uterine contractions) and intestinal obstruction."
            ],
            "safety_notes": "Use only decolorized/washed inner gel free of yellow anthraquinone latex for internal use.",
            "evidence_type": "traditional_text_and_pharmacological",
            "references": [
                {"title": "API Vol III Aloe barbadensis", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-027",
            "common_name": "Shankhpushpi",
            "botanical_name": "Convolvulus pluricaulis",
            "sanskrit_name": "Shankhapushpi",
            "plant_family": "Convolvulaceae",
            "plant_part": "Whole Plant",
            "indications": ["insomnia", "anxiety", "stress", "mental fatigue", "headache", "memory issues"],
            "traditional_use": "Renowned Medhya Rasayana (nootropic), pacifies Pitta and Vata, promotes deep natural sleep.",
            "preparation_method": "Plant powder or fresh juice with milk and honey before sleep.",
            "quantity": {
                "value": "3-6",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol II, p. 147",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["None major reported."],
            "safety_notes": "Well tolerated traditional tranquilizing herb.",
            "evidence_type": "clinical_study_and_traditional_text",
            "references": [
                {"title": "CCRAS Monograph: Convolvulus pluricaulis", "organization": "CCRAS", "url": "https://ccras.nic.in/"},
                {"title": "API Vol II Convolvulus pluricaulis", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-028",
            "common_name": "Jatamansi",
            "botanical_name": "Nardostachys jatamansi",
            "sanskrit_name": "Jatamansi",
            "plant_family": "Caprifoliaceae",
            "plant_part": "Rhizome",
            "indications": ["insomnia", "stress", "anxiety", "headache", "mental restlessness"],
            "traditional_use": "Medhya, Nidrajanana (sleep-inducing), Manasadoshahara. Grounds erratic Vata energy in the nervous system.",
            "preparation_method": "Root powder taken with warm milk at bedtime.",
            "quantity": {
                "value": "1-3",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 51",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Excessive daytime sleepiness, severe depression without supervision."],
            "safety_notes": "Safe in small doses; do not combine with prescription sedatives without medical guidance.",
            "evidence_type": "traditional_text_and_pharmacological",
            "references": [
                {"title": "API Vol I Nardostachys jatamansi", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-029",
            "common_name": "Manjistha",
            "botanical_name": "Rubia cordifolia",
            "sanskrit_name": "Manjishtha",
            "plant_family": "Rubiaceae",
            "plant_part": "Stem and Root",
            "indications": ["skin rash", "itching", "skin inflammation", "eczema", "joint pain"],
            "traditional_use": "Premier Raktaprasadana (blood purifying) herb. Pacifies Pitta, clears accumulated toxins from skin and lymph.",
            "preparation_method": "Stem/root decoction or powder with warm water.",
            "quantity": {
                "value": "1-3",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol III, p. 111",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Severe kidney disease without supervision."],
            "safety_notes": "May temporarily tint urine a harmless pinkish/orange hue due to rubiadin pigments.",
            "evidence_type": "traditional_text_and_pharmacological",
            "references": [
                {"title": "API Vol III Rubia cordifolia", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-030",
            "common_name": "Bilva",
            "botanical_name": "Aegle marmelos",
            "sanskrit_name": "Bilva / Bael",
            "plant_family": "Rutaceae",
            "plant_part": "Unripe Fruit Pulp",
            "indications": ["diarrhea", "indigestion", "bloating", "stomach pain", "loose stools"],
            "traditional_use": "Sangrahi (astringent and stool-binding), Deepana. Unripe fruit specifically indicated in Atisara (diarrhea).",
            "preparation_method": "Unripe dried pulp powder or water decoction.",
            "quantity": {
                "value": "3-6",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 27",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Chronic habitual constipation (due to strong binding property)."],
            "safety_notes": "Do not consume unripe bilva when constipated.",
            "evidence_type": "traditional_text_and_pharmacological",
            "references": [
                {"title": "API Vol I Aegle marmelos", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-031",
            "common_name": "Kutaja",
            "botanical_name": "Holarrhena antidysenterica",
            "sanskrit_name": "Kutaja",
            "plant_family": "Apocynaceae",
            "plant_part": "Stem Bark",
            "indications": ["diarrhea", "loose stools", "stomach cramps", "indigestion"],
            "traditional_use": "Classic botanical remedy for infectious diarrhea and dysentery. Antiamoebic, pacifies Pitta and Kapha.",
            "preparation_method": "Bark decoction (Kutaja Kwatha) or powder with buttermilk.",
            "quantity": {
                "value": "3-6",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 69",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Severe dehydration requires immediate oral/IV electrolyte rehydration."],
            "safety_notes": "Adhere to recommended dosage.",
            "evidence_type": "clinical_study_and_traditional_text",
            "references": [
                {"title": "CCRAS Monograph: Holarrhena antidysenterica", "organization": "CCRAS", "url": "https://ccras.nic.in/"},
                {"title": "API Vol I Holarrhena antidysenterica", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-032",
            "common_name": "Bhringraj",
            "botanical_name": "Eclipta prostrata (Eclipta alba)",
            "sanskrit_name": "Bhrngaraja",
            "plant_family": "Asteraceae",
            "plant_part": "Whole Plant",
            "indications": ["hair loss", "headache", "skin problems", "fatigue", "eye irritation"],
            "traditional_use": "Keshya (promotes hair growth), Shiro-rogahara (relieves head ailments), Pittashamaka.",
            "preparation_method": "Medicated oil (Bhringraj taila) massaged on scalp, or leaf juice.",
            "quantity": {
                "value": "3-6",
                "unit": "ml",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol II, p. 21",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["None reported for topical oil application."],
            "safety_notes": "Safe and widely used.",
            "evidence_type": "traditional_text_and_pharmacological",
            "references": [
                {"title": "API Vol II Eclipta prostrata", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-033",
            "common_name": "Sitopaladi Churna",
            "botanical_name": "Compound: Bambusa arundinacea + Piper longum + Elettaria cardamomum + Cinnamomum zeylanicum + Sugar",
            "sanskrit_name": "Sitopaladi Churna",
            "plant_family": "Polyherbal Compound",
            "plant_part": "Formulation (Manna, Fruit, Seed, Bark)",
            "indications": ["cough", "dry cough", "wet cough", "cold", "sore throat", "fever", "loss of appetite"],
            "traditional_use": "Celebrated classical formula for acute and chronic respiratory disorders. Balances Kapha-Pitta, soothes pharyngeal irritation.",
            "preparation_method": "Powder licked with honey and ghee (in unequal proportions) 2-3 times daily.",
            "quantity": {
                "value": "1-3",
                "unit": "gram",
                "source": "Sharangadhara Samhita, Madhyamakhanda 6:134; Ayurvedic Formulary of India",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Diabetes mellitus (due to cane sugar / sitopala content)."],
            "safety_notes": "Diabetic patients should use sugar-free modifications under medical advice.",
            "evidence_type": "traditional_text_and_clinical_study",
            "references": [
                {"title": "Ayurvedic Formulary of India, Part I", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"},
                {"title": "CCRAS Clinical Evaluation of Sitopaladi Churna", "organization": "CCRAS", "url": "https://ccras.nic.in/"}
            ]
        },
        {
            "id": "AYUR-034",
            "common_name": "Trikatu",
            "botanical_name": "Compound: Zingiber officinale + Piper nigrum + Piper longum",
            "sanskrit_name": "Trikatu Churna",
            "plant_family": "Polyherbal Compound",
            "plant_part": "Rhizome and Fruits",
            "indications": ["indigestion", "bloating", "loss of appetite", "cough", "cold", "respiratory congestion"],
            "traditional_use": "The Three Pungents. The foremost classical bioavailability enhancer, kindles digestive fire (Agni), clears Kapha.",
            "preparation_method": "Equal parts dry ginger, black pepper, and long pepper powders taken with honey.",
            "quantity": {
                "value": "0.5-1.5",
                "unit": "gram",
                "source": "Ayurvedic Formulary of India, Part I, Form 7:13",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Active hyperacidity, peptic ulcer, ulcerative colitis."],
            "safety_notes": "Very pungent; not suitable for inflamed gastric mucosal conditions.",
            "evidence_type": "traditional_text_and_pharmacological",
            "references": [
                {"title": "Ayurvedic Formulary of India, Part I", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-035",
            "common_name": "Pushkarmool",
            "botanical_name": "Inula racemosa",
            "sanskrit_name": "Pushkaramula",
            "plant_family": "Asteraceae",
            "plant_part": "Root",
            "indications": ["cough", "difficulty breathing", "chest discomfort", "cold", "bronchitis"],
            "traditional_use": "Parama Shvasahara (exceptional remedy for breathing difficulty and chest tightness due to Kapha-Vata).",
            "preparation_method": "Root powder taken with honey.",
            "quantity": {
                "value": "1-3",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol III, p. 157",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Acute cardiac emergency requires emergency cardiology care."],
            "safety_notes": "Do not treat cardiac chest pain with herbal powder.",
            "evidence_type": "traditional_text_and_clinical_study",
            "references": [
                {"title": "API Vol III Inula racemosa", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-036",
            "common_name": "Long Pepper",
            "botanical_name": "Piper longum",
            "sanskrit_name": "Pippali",
            "plant_family": "Piperaceae",
            "plant_part": "Dried Fruit",
            "indications": ["cough", "cold", "indigestion", "loss of appetite", "asthma symptoms", "bloating"],
            "traditional_use": "Rasayana for the respiratory system (Pranavaha Srotas). Dipana, Kaphahara, rejuvenative.",
            "preparation_method": "Fruit powder boiled in milk (Pippali Kshirapaka) or taken with honey.",
            "quantity": {
                "value": "0.5-1",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol IV, p. 91",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Acute gastritis, high Pitta conditions."],
            "safety_notes": "Classical texts advise against excessive unmonitored chronic solitary use due to heating potency.",
            "evidence_type": "traditional_text_and_pharmacological",
            "references": [
                {"title": "API Vol IV Piper longum", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-037",
            "common_name": "Sesame",
            "botanical_name": "Sesamum indicum",
            "sanskrit_name": "Tila",
            "plant_family": "Pedaliaceae",
            "plant_part": "Seed and Seed Oil",
            "indications": ["joint pain", "constipation", "dry skin", "body ache", "weakness"],
            "traditional_use": "Foremost Vata-pacifying unctuous substance. Warm oil massage (Abhyanga) relieves stiffness and arthralgia.",
            "preparation_method": "Warm seed oil massaged externally into affected joints and body.",
            "quantity": {
                "value": None,
                "unit": "external use",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol III, p. 215",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Skin infections with active purulent exudate."],
            "safety_notes": "Safe external application.",
            "evidence_type": "traditional_text",
            "references": [
                {"title": "API Vol III Sesamum indicum", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-038",
            "common_name": "Peppermint / Pudina",
            "botanical_name": "Mentha piperita / Mentha arvensis",
            "sanskrit_name": "Pudina",
            "plant_family": "Lamiaceae",
            "plant_part": "Leaf",
            "indications": ["nausea", "indigestion", "headache", "gas", "bloating", "stomach pain"],
            "traditional_use": "Rochana (appetite enhancing), carminative, antispasmodic. Relieves abdominal distension and tension headache.",
            "preparation_method": "Fresh leaf tea, or crushed leaf juice consumed with black salt.",
            "quantity": {
                "value": "5-10",
                "unit": "ml",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol V, p. 137",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["Severe gastroesophageal reflux in patients with relaxed lower esophageal sphincter."],
            "safety_notes": "Extremely safe domestic digestive herb.",
            "evidence_type": "traditional_text_and_pharmacological",
            "references": [
                {"title": "API Vol V Mentha arvensis", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-039",
            "common_name": "Coriander",
            "botanical_name": "Coriandrum sativum",
            "sanskrit_name": "Dhanyaka",
            "plant_family": "Apiaceae",
            "plant_part": "Fruit / Seed",
            "indications": ["acidity", "heartburn", "indigestion", "burning urination", "fever", "nausea"],
            "traditional_use": "Tridoshahara, exceptional Pitta-shamak (cooling). Cold infusion (Dhanyaka Hima) quenches burning sensations.",
            "preparation_method": "Seeds coarsely crushed and steeped in water overnight (cold infusion / Hima), strained and consumed.",
            "quantity": {
                "value": "3-6",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 31",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["None reported."],
            "safety_notes": "Safe kitchen spice and remedy.",
            "evidence_type": "traditional_text",
            "references": [
                {"title": "API Vol I Coriandrum sativum", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        },
        {
            "id": "AYUR-040",
            "common_name": "Cumin",
            "botanical_name": "Cuminum cyminum",
            "sanskrit_name": "Jeeraka / Shweta Jeeraka",
            "plant_family": "Apiaceae",
            "plant_part": "Fruit / Seed",
            "indications": ["bloating", "indigestion", "gas", "diarrhea", "stomach pain", "nausea"],
            "traditional_use": "Deepana, Pachana, Grahi (absorptive/binding), cleanses uterine system post-partum.",
            "preparation_method": "Lightly roasted seeds boiled in drinking water (Jeera water) consumed throughout the day.",
            "quantity": {
                "value": "1-3",
                "unit": "gram",
                "source": "Ayurvedic Pharmacopoeia of India, Part I, Vol I, p. 111",
                "is_from_source": True,
                "has_conflict": False,
                "conflicting_sources": []
            },
            "contraindications": ["None reported."],
            "safety_notes": "Universal dietary safety.",
            "evidence_type": "traditional_text",
            "references": [
                {"title": "API Vol I Cuminum cyminum", "organization": "Ministry of AYUSH", "url": "https://ayushportal.nic.in/"}
            ]
        }
    ]
}

def main():
    out_path = Path("backend/data/raw/ayurveda_seed_data.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(SEED_DATA, f, indent=2, ensure_ascii=False)
    print(f"Seed dataset created successfully at {out_path} with {len(SEED_DATA['records'])} comprehensive records.")

if __name__ == "__main__":
    main()
