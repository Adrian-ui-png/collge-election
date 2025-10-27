import firebase_admin
from firebase_admin import credentials, db

# --- Firebase Configuration ---
cred = credentials.Certificate("college-project-4e69b-firebase-adminsdk-fbsvc-45dbe17a77.json")
firebase_admin.initialize_app(cred, {
    'databaseURL': 'https://college-project-4e69b-default-rtdb.asia-southeast1.firebasedatabase.app/'
})

ref = db.reference('/')

# -----------------------------
# 1. Insert Students
# -----------------------------
students_data = {
    "NIAXBCA001": {"name": "AKSHAYA SHAJAN", "roll_number": "NIAXBCA001", "admission_number": "5767", "year": 3, "has_voted": False},
    "NIAXBCA002": {"name": "DAYA C S", "roll_number": "NIAXBCA002", "admission_number": "5701", "year": 3, "has_voted": False},
    "NIAXBCA003": {"name": "HELNA THOMAS", "roll_number": "NIAXBCA003", "admission_number": "5924", "year": 3, "has_voted": False},
    "NIAXBCA004": {"name": "IRINE MANDAKAN", "roll_number": "NIAXBCA004", "admission_number": "5904", "year": 3, "has_voted": False},
    "NIAXBCA006": {"name": "MEENAKSHY K S", "roll_number": "NIAXBCA006", "admission_number": "5920", "year": 3, "has_voted": False},
    "NIAXBCA007": {"name": "NANDANA M S", "roll_number": "NIAXBCA007", "admission_number": "5893", "year": 3, "has_voted": False},
    "NIAXBCA008": {"name": "PARVATHY S MENON", "roll_number": "NIAXBCA008", "admission_number": "5897", "year": 3, "has_voted": False},
    "NIAXBCA010": {"name": "SONA THOMAS", "roll_number": "NIAXBCA010", "admission_number": "5729", "year": 3, "has_voted": False},
    "NIAXBCA011": {"name": "ABHIMANYU K B", "roll_number": "NIAXBCA011", "admission_number": "5908", "year": 3, "has_voted": False},
    "NIAXBCA012": {"name": "ABLE FRANCIS", "roll_number": "NIAXBCA012", "admission_number": "5889", "year": 3, "has_voted": False},
    "NIAXBCA013": {"name": "ADRIAN JACOB ANTONY", "roll_number": "NIAXBCA013", "admission_number": "5698", "year": 3, "has_voted": False},
    "NIAXBCA016": {"name": "ALVIN T G", "roll_number": "NIAXBCA016", "admission_number": "6041", "year": 3, "has_voted": False},
    "NIAXBCA022": {"name": "NAVIN BIJU", "roll_number": "NIAXBCA022", "admission_number": "5918", "year": 3, "has_voted": False},
    "NIAXBCA023": {"name": "PETER JIJO MANAVALAN", "roll_number": "NIAXBCA023", "admission_number": "6163", "year": 3, "has_voted": False},
    "NIAXBCA024": {"name": "RISHIKESH M S", "roll_number": "NIAXBCA024", "admission_number": "5722", "year": 3, "has_voted": False},
    "NIAXBCA025": {"name": "SARATH R", "roll_number": "NIAXBCA025", "admission_number": "5708", "year": 3, "has_voted": False},
    "NIAXBCA027": {"name": "VYSHNAVU V", "roll_number": "NIAXBCA027", "admission_number": "5905", "year": 3, "has_voted": False},
    "NIAXBCA031": {"name": "LAYA THERESE PRINCE", "roll_number": "NIAXBCA031", "admission_number": "6090", "year": 3, "has_voted": False},
    "NIAXBCA032": {"name": "MEENAKSHI GOVIND P", "roll_number": "NIAXBCA032", "admission_number": "6042", "year": 3, "has_voted": False},
    "NIAXBCA035": {"name": "NIKHITHA JOY", "roll_number": "NIAXBCA035", "admission_number": "5915", "year": 3, "has_voted": False},
    "NIAXBCA036": {"name": "SANDRA K S", "roll_number": "NIAXBCA036", "admission_number": "5707", "year": 3, "has_voted": False},
    "NIAXBCA038": {"name": "ASHIN WILSON", "roll_number": "NIAXBCA038", "admission_number": "6045", "year": 3, "has_voted": False},
    "NIAXBCA042": {"name": "MUJEEB RAHMAN V B", "roll_number": "NIAXBCA042", "admission_number": "6155", "year": 3, "has_voted": False},
    "NIAXBCA044": {"name": "REJOY SHIJU", "roll_number": "NIAXBCA044", "admission_number": "5919", "year": 3, "has_voted": False},
    "NIAXBCA045": {"name": "SREEJESH C VISWAMBHARAN", "roll_number": "NIAXBCA045", "admission_number": "5794", "year": 3, "has_voted": False},
    "NIAXBCA046": {"name": "STEFFIN CIJO", "roll_number": "NIAXBCA046", "admission_number": "5875", "year": 3, "has_voted": False},
    "NIAXBCA048": {"name": "ANNA MARIYA SHAJU", "roll_number": "NIAXBCA048", "admission_number": "6052", "year": 3, "has_voted": False},
    "NIAXBCA050": {"name": "ATHULYA JOHNY", "roll_number": "NIAXBCA050", "admission_number": "5903", "year": 3, "has_voted": False},
    "NIAXBCA051": {"name": "AYSHA AZIZ", "roll_number": "NIAXBCA051", "admission_number": "6099", "year": 3, "has_voted": False},
    "NIAXBCA052": {"name": "KRISHNAPRIYA VIJAY", "roll_number": "NIAXBCA052", "admission_number": "5898", "year": 3, "has_voted": False},
    "NIAXBCA054": {"name": "MANEESHA K M", "roll_number": "NIAXBCA054", "admission_number": "5895", "year": 3, "has_voted": False},
    "NIAXBCA059": {"name": "AASHWIN BABU", "roll_number": "NIAXBCA059", "admission_number": "5896", "year": 3, "has_voted": False},
    "NIAXBCA062": {"name": "ALBERT DEVASSY", "roll_number": "NIAXBCA062", "admission_number": "5925", "year": 3, "has_voted": False},
    "NIAXBCA066": {"name": "AMAL N D", "roll_number": "NIAXBCA066", "admission_number": "5914", "year": 3, "has_voted": False},
    "NIAXBCA068": {"name": "ATHIL A B", "roll_number": "NIAXBCA068", "admission_number": "5746", "year": 3, "has_voted": False},
    "NIAXBCA069": {"name": "JOSHUA JOSEPH", "roll_number": "NIAXBCA069", "admission_number": "6116", "year": 3, "has_voted": False}
}

students_ref = ref.child("students")
students_ref.set(students_data)
print("✅ Students inserted successfully!")

# -----------------------------
# 2. Insert Candidates
# -----------------------------
candidates_ref = ref.child("candidates")
candidates_ref.delete()  # Clear old candidates

candidates_data = {
    "THE CHAIRMAN": [
        "Rahul Nair",
        "Anjali Menon",
        "Vivek R",
        "Sandra Thomas",
        "Adithya B"
    ],
    "I DC REPRESENTATIVE": [
        "Meera S",
        "Kiran P",
        "Athira N",
        "Jose Mathew",
        "Sneha V"
    ],
    "II DC REPRESENTATIVE": [
        "Manu R",
        "Arya R",
        "Kevin M",
        "Neha L",
        "Arjun K"
    ],
    "III DC REPRESENTATIVE": [
        "Alok C",
        "Amrutha J",
        "Vishnu S",
        "Fathima N",
        "Joel T"
    ],
    "PG REPRESENTATIVE": [
        "Alan K",
        "Merin J",
        "Thomas A",
        "Reshma M",
        "George P"
    ]
}

for pos, names in candidates_data.items():
    for name in names:
        candidates_ref.push({
            "name": name,
            "position": pos
        })
    # Add NOTA for each position
    candidates_ref.push({
        "name": "NOTA",
        "position": pos
    })

print("✅ Candidates inserted successfully with real names!")


# -----------------------------
# 3. Insert Admin
# -----------------------------
admins_ref = ref.child("admins")
admins_ref.set({
    "admin": {
        "username": "admin",
        "password": "admin123"
    }
})

print("✅ Admin inserted successfully!")
