# 1. Connect
import sqlite3
conn=sqlite3.connect('bugs.db')
cursor=conn.cursor()
cursor.execute("PRAGMA foreign_keys = ON")
#print("Connected to database successfully.")
# 2. Create table
cursor.execute("DROP TABLE IF EXISTS comments")
cursor.execute("DROP TABLE IF EXISTS bugs")

cursor.execute('''CREATE TABLE IF NOT EXISTS bugs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    status TEXT NOT NULL,
    severity TEXT NOT NULL,
    component TEXT,
    created_at TEXT
)''')
cursor.execute('''CREATE TABLE IF NOT EXISTS comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bug_id INTEGER NOT NULL REFERENCES bugs(id),
    text TEXT NOT NULL,
    author TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
)''')
#print("Table 'bugs' created successfully.")
#print(cursor.execute("SELECT sql FROM sqlite_master WHERE name='bugs'").fetchone())
# 3. prepare data
bugs = [
    ("Login button not responsive", "The login button does not respond when clicked on the homepage.", "Open", "High", "UI", "2026-11-02 09:14:22"),
    ("Error 500 on profile page", "Users receive a 500 Internal Server Error when accessing their profile.", "Open", "Critical", "Backend", "2026-11-03 13:47:05"),
    ("Typo in the About Us section", "There is a spelling mistake in the About Us section of the website.", "Closed", "Low", "Content", "2026-11-05 08:31:40"),
    ("Remote services gateway not responding", "The remote services gateway is not responding to requests.", "Open", "Critical", "Backend", "2026-11-06 16:02:11"),
    ("Ecall can't be triggered", "The Ecall feature fails to activate during emergency situations.", "Closed", "High", "Safety", "2026-11-09 10:25:37"),
    ("ESP not available", "The Electronic Stability Program (ESP) is not functioning as expected.", "Open", "Medium", "Safety", "2026-11-10 14:58:09"),
    ("ADAS camera calibration issue", "The Advanced Driver Assistance System (ADAS) camera is not calibrating correctly.", "Open", "High", "Safety", "2026-11-12 11:19:44"),
    ("Navigation system freezes", "The in-car navigation system freezes and becomes unresponsive.", "Open", "Medium", "Infotainment", "2026-11-13 15:36:28"),
    ("Bluetooth connectivity drops", "Bluetooth connection drops frequently when paired with certain devices.", "Closed", "Medium", "Infotainment", "2026-11-16 09:03:52"),
    ("Voice command not recognized", "The voice command feature does not recognize certain commands.", "Open", "Low", "Infotainment", "2026-11-17 12:41:16"),
    ("Climate control temperature fluctuates", "The climate control system's temperature fluctuates unexpectedly.", "Open", "Medium", "Comfort", "2026-11-19 17:22:03"),
    ("Seat adjustment motor noise", "The seat adjustment motor makes unusual noises during operation.", "Open", "Low", "Comfort", "2026-11-20 08:55:49"),
    ("Bluetooth toggle always turns off", "The Bluetooth toggle in the settings menu always turns off after a few seconds.", "Open", "Medium", "Infotainment", "2026-11-23 13:10:31"),
    ("Voice command feature not working", "The voice command feature does not respond to any commands.", "Open", "High", "Infotainment", "2026-11-24 10:47:58"),
    ("Climate control system not maintaining temperature", "The climate control system fails to maintain the set temperature.", "Open", "High", "Comfort", "2026-11-26 15:29:14"),
    ("Seat adjustment controls unresponsive", "The seat adjustment controls do not respond when pressed.", "Open", "Medium", "Comfort", "2026-11-27 09:38:06"),
    ("Sunroof motor making grinding noise", "The sunroof motor makes a grinding noise when opening or closing.", "Open", "Medium", "Exterior", "2026-11-30 14:16:47"),
    ("Windshield wiper motor failure", "The windshield wiper motor fails to operate, leaving the wipers stuck.", "Open", "High", "Exterior", "2026-12-02 11:05:25"),
    ("Tire pressure monitoring system not calibrating", "The TPMS does not calibrate correctly after tire changes.", "Open", "High", "Safety", "2026-12-04 16:44:39"),
    ("User can't log in to the system", "The system does not allow users to log in, displaying an authentication error.", "Closed", "Critical", "Backend", "2026-12-08 08:27:13"),
    ("Connected services backend unreachable", "The connected services backend is unreachable, causing failures in related functionalities.", "Open", "Critical", "Backend", "2026-12-09 12:53:50"),
    ("Online services are not available", "The online services are down, preventing users from accessing certain features.", "Closed", "Critical", "Backend", "2026-12-11 10:12:34"),
]
##print(len(bugs), "bugs prepared")
##print(bugs[0])
# 4. Insert rows

cursor.executemany(
    "INSERT INTO bugs (title,description,status,severity,component,created_at) VALUES (?,?,?,?,?,?)",
    bugs
    )
# TEST cursor.execute("INSERT INTO comments (bug_id, text, author) VALUES (999, 'test', 'cristian')")
print(cursor.rowcount,"rows inserted")
# 5. save and close
conn.commit()
conn.close()
print("database saved and closed")
# 6. Verify
conn=sqlite3.connect('bugs.db')
cursor=conn.cursor()
cursor.execute("SELECT COUNT(*) FROM bugs")   
print("Total bugs:", cursor.fetchone()[0])                             
cursor.execute("SELECT MIN(id), MAX(id) FROM bugs")
print("first and last id:",cursor.fetchone())
cursor.execute("SELECT status, COUNT(*) FROM bugs GROUP BY status")
print("Status:",cursor.fetchall())
conn.close()
