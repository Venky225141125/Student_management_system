-- Admin Table
CREATE TABLE IF NOT EXISTS admin (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    password TEXT NOT NULL
);

-- Faculty Table
CREATE TABLE IF NOT EXISTS faculty (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    password TEXT NOT NULL
);

-- Family Table
CREATE TABLE IF NOT EXISTS family (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entry_date TEXT,
    reg_fee REAL,
    status TEXT,
    name TEXT,
    surname TEXT,
    nric TEXT,
    address1 TEXT,
    address2 TEXT,
    postalcode TEXT,
    contact_home TEXT,
    contact_office TEXT,
    contact_hp TEXT,
    email TEXT,
    nationality TEXT,
    referred_by TEXT,
    remarks TEXT
);

-- Student Table
CREATE TABLE IF NOT EXISTS student (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    family_id INTEGER,
    name TEXT,
    surname TEXT,
    sex TEXT,
    dob TEXT,
    status TEXT,
    FOREIGN KEY (family_id) REFERENCES family(id)
);

-- Educator Table
CREATE TABLE IF NOT EXISTS educator (
    nric TEXT PRIMARY KEY,
    name TEXT
);

-- Curricula Table
CREATE TABLE IF NOT EXISTS curricula (
    grp TEXT,
    theme TEXT PRIMARY KEY
);

-- Client Table
CREATE TABLE IF NOT EXISTS client (
    code TEXT PRIMARY KEY,
    name TEXT
);

-- Class Schedule Table
CREATE TABLE IF NOT EXISTS class_schedule (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT,
    clientcode TEXT,
    clientname TEXT,
    educatorname TEXT,
    educatornric TEXT,
    curriculatheme TEXT,
    startdate TEXT,
    enddate TEXT,
    starttime TEXT,
    endtime TEXT,
    FOREIGN KEY (code) REFERENCES client(code),
    FOREIGN KEY (clientname) REFERENCES client(name),
    FOREIGN KEY (educatorname) REFERENCES educator(name),
    FOREIGN KEY (educatornric) REFERENCES educator(nric),
    FOREIGN KEY (curriculatheme) REFERENCES curricula(theme)
);

-- Class Timetable Table
CREATE TABLE IF NOT EXISTS class_timetable (
    class_schedule_id INTEGER,
    class_date TEXT,
    FOREIGN KEY (class_schedule_id) REFERENCES class_schedule(id)
);

-- Student Class Table
CREATE TABLE IF NOT EXISTS student_class (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    class_schedule_id INTEGER,
    remark TEXT,
    FOREIGN KEY (student_id) REFERENCES student(id),
    FOREIGN KEY (class_schedule_id) REFERENCES class_schedule(id)
);

-- Attendance Code Table
CREATE TABLE IF NOT EXISTS attendance_code (
    attendance_code TEXT PRIMARY KEY,
    attendance_status TEXT
);

-- Attendance Table
CREATE TABLE IF NOT EXISTS attendance (
    student_class_id INTEGER,
    class_date TEXT,
    status TEXT,
    FOREIGN KEY (student_class_id) REFERENCES student_class(id)
);
