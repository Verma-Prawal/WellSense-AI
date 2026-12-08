"""
Mock symptom -> health condition dataset for WellSense AI.
"""

DATASET = [
    # Flu
    {"symptoms": "fever cough fatigue body ache chills", "condition": "Flu"},
    {"symptoms": "high fever chills body ache fatigue", "condition": "Flu"},
    {"symptoms": "cough fever sore throat fatigue", "condition": "Flu"},
    {"symptoms": "fever body ache headache fatigue chills", "condition": "Flu"},
    {"symptoms": "chills fever cough muscle ache", "condition": "Flu"},

    # Common Cold
    {"symptoms": "runny nose sneezing sore throat mild cough", "condition": "Common Cold"},
    {"symptoms": "sneezing nasal congestion sore throat", "condition": "Common Cold"},
    {"symptoms": "runny nose cough mild fatigue", "condition": "Common Cold"},
    {"symptoms": "nasal congestion sneezing runny nose", "condition": "Common Cold"},
    {"symptoms": "sore throat sneezing mild headache", "condition": "Common Cold"},

    # Migraine
    {"symptoms": "headache nausea light sensitivity", "condition": "Migraine"},
    {"symptoms": "throbbing headache nausea sound sensitivity", "condition": "Migraine"},
    {"symptoms": "headache light sensitivity vomiting", "condition": "Migraine"},
    {"symptoms": "severe headache nausea dizziness", "condition": "Migraine"},
    {"symptoms": "headache sound sensitivity light sensitivity nausea", "condition": "Migraine"},

    # Allergic Rhinitis
    {"symptoms": "sneezing itchy eyes watery eyes runny nose", "condition": "Allergic Rhinitis"},
    {"symptoms": "itchy eyes sneezing nasal congestion", "condition": "Allergic Rhinitis"},
    {"symptoms": "watery eyes itching sneezing runny nose", "condition": "Allergic Rhinitis"},
    {"symptoms": "sneezing itchy eyes nasal congestion runny nose", "condition": "Allergic Rhinitis"},
    {"symptoms": "itchy eyes watery eyes sneezing", "condition": "Allergic Rhinitis"},

    # Food Poisoning
    {"symptoms": "nausea vomiting abdominal pain diarrhea", "condition": "Food Poisoning"},
    {"symptoms": "vomiting diarrhea abdominal cramping fever", "condition": "Food Poisoning"},
    {"symptoms": "nausea diarrhea stomach cramping", "condition": "Food Poisoning"},
    {"symptoms": "vomiting abdominal pain fever chills", "condition": "Food Poisoning"},
    {"symptoms": "diarrhea nausea vomiting loss of appetite", "condition": "Food Poisoning"},

    # Angina
    {"symptoms": "chest pain shortness of breath sweating", "condition": "Angina"},
    {"symptoms": "chest tightness shortness of breath dizziness", "condition": "Angina"},
    {"symptoms": "chest pain sweating rapid heartbeat", "condition": "Angina"},
    {"symptoms": "tightness in chest shortness of breath sweating", "condition": "Angina"},
    {"symptoms": "chest pain dizziness shortness of breath", "condition": "Angina"},

    # Asthma
    {"symptoms": "wheezing shortness of breath chest tightness", "condition": "Asthma"},
    {"symptoms": "shortness of breath wheezing cough", "condition": "Asthma"},
    {"symptoms": "chest tightness wheezing cough at night", "condition": "Asthma"},
    {"symptoms": "wheezing cough shortness of breath", "condition": "Asthma"},
    {"symptoms": "shortness of breath chest tightness wheezing cough", "condition": "Asthma"},

    # Gastroenteritis
    {"symptoms": "abdominal pain bloating diarrhea cramping", "condition": "Gastroenteritis"},
    {"symptoms": "bloating cramping diarrhea nausea", "condition": "Gastroenteritis"},
    {"symptoms": "abdominal pain bloating loss of appetite", "condition": "Gastroenteritis"},
    {"symptoms": "cramping diarrhea bloating fever", "condition": "Gastroenteritis"},
    {"symptoms": "abdominal pain diarrhea bloating", "condition": "Gastroenteritis"},

    # Urinary Tract Infection
    {"symptoms": "burning urination frequent urination pelvic pain", "condition": "Urinary Tract Infection"},
    {"symptoms": "frequent urination burning urination fever", "condition": "Urinary Tract Infection"},
    {"symptoms": "pelvic pain burning urination cloudy urine", "condition": "Urinary Tract Infection"},
    {"symptoms": "frequent urination pelvic pain burning sensation", "condition": "Urinary Tract Infection"},
    {"symptoms": "burning urination pelvic pain frequent urination fatigue", "condition": "Urinary Tract Infection"},

    # Conjunctivitis
    {"symptoms": "red eyes itching watery eyes", "condition": "Conjunctivitis"},
    {"symptoms": "itchy eyes redness watery discharge", "condition": "Conjunctivitis"},
    {"symptoms": "watery eyes itching eye redness", "condition": "Conjunctivitis"},
    {"symptoms": "red eyes itchy eyes discharge", "condition": "Conjunctivitis"},
    {"symptoms": "eye redness itching watery eyes", "condition": "Conjunctivitis"},

    # Dehydration
    {"symptoms": "dry mouth thirst dizziness fatigue", "condition": "Dehydration"},
    {"symptoms": "thirst dizziness dry mouth", "condition": "Dehydration"},
    {"symptoms": "fatigue dry mouth dizziness headache", "condition": "Dehydration"},
    {"symptoms": "thirst fatigue dizziness dry skin", "condition": "Dehydration"},
    {"symptoms": "dry mouth thirst headache fatigue", "condition": "Dehydration"},

    # Anxiety Disorder
    {"symptoms": "restlessness rapid heartbeat sweating muscle tension", "condition": "Anxiety Disorder"},
    {"symptoms": "rapid heartbeat restlessness dizziness", "condition": "Anxiety Disorder"},
    {"symptoms": "muscle tension restlessness sweating", "condition": "Anxiety Disorder"},
    {"symptoms": "rapid heartbeat sweating muscle tension restlessness", "condition": "Anxiety Disorder"},
    {"symptoms": "restlessness muscle tension dizziness sweating", "condition": "Anxiety Disorder"},

    # Sinusitis
    {"symptoms": "facial pain nasal congestion headache", "condition": "Sinusitis"},
    {"symptoms": "nasal congestion facial pain sore throat", "condition": "Sinusitis"},
    {"symptoms": "headache facial pain nasal congestion fatigue", "condition": "Sinusitis"},
    {"symptoms": "facial pain headache nasal congestion cough", "condition": "Sinusitis"},
    {"symptoms": "nasal congestion headache facial pain", "condition": "Sinusitis"},
]

ALL_CONDITIONS = sorted({row["condition"] for row in DATASET})

# A flat vocabulary of individual recognised symptoms, mainly useful for
# the frontend to offer as suggestions/checkboxes.
KNOWN_SYMPTOMS = sorted({
    token
    for row in DATASET
    for token in row["symptoms"].replace(",", " ").split()
})
