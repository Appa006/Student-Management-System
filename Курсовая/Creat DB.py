import sqlite3
import random

# Для воспроизводимости
random.seed(42)

# Подключение / создание БД
conn = sqlite3.connect("StudentContingent.db")
cursor = conn.cursor()

# Включаем внешние ключи
cursor.execute("PRAGMA foreign_keys = ON;")

# Полное пересоздание схемы (можно запускать много раз)
cursor.executescript("""
PRAGMA foreign_keys = OFF;

DROP TABLE IF EXISTS Grades;
DROP TABLE IF EXISTS GroupSubjects;
DROP TABLE IF EXISTS Students;
DROP TABLE IF EXISTS Groups;
DROP TABLE IF EXISTS Subjects;
DROP TABLE IF EXISTS Teachers;
DROP TABLE IF EXISTS Departments;

PRAGMA foreign_keys = ON;
""")

# ---------------------------
# Таблицы
# ---------------------------

# Кафедра
cursor.execute("""
CREATE TABLE Departments (
    DepartmentID INTEGER PRIMARY KEY AUTOINCREMENT,
    DepartmentName TEXT NOT NULL UNIQUE
);
""")

# Группы
cursor.execute("""
CREATE TABLE Groups (
    GroupID INTEGER PRIMARY KEY AUTOINCREMENT,
    GroupName TEXT NOT NULL UNIQUE,
    CourseYear INTEGER NOT NULL,        -- 1, 2, 3, 4 курс
    Language TEXT NOT NULL,             -- 'KAZ' или 'RUS'
    Specialty TEXT NOT NULL,            -- 'Системное администрирование'
    DepartmentID INTEGER NOT NULL,
    FOREIGN KEY (DepartmentID) REFERENCES Departments(DepartmentID)
);
""")

# Предметы (дисциплины)
cursor.execute("""
CREATE TABLE Subjects (
    SubjectID INTEGER PRIMARY KEY AUTOINCREMENT,
    SubjectName TEXT NOT NULL,
    CourseYear INTEGER NOT NULL         -- к какому курсу относится предмет
);
""")

# Преподаватели
cursor.execute("""
CREATE TABLE Teachers (
    TeacherID INTEGER PRIMARY KEY AUTOINCREMENT,
    FullName TEXT NOT NULL,
    Position TEXT,
    DepartmentID INTEGER NOT NULL,
    FOREIGN KEY (DepartmentID) REFERENCES Departments(DepartmentID)
);
""")

# Студенты
cursor.execute("""
CREATE TABLE Students (
    StudentID INTEGER PRIMARY KEY AUTOINCREMENT,
    FullName TEXT NOT NULL,
    BirthDate TEXT NOT NULL,            -- 'YYYY-MM-DD'
    Nationality TEXT NOT NULL,
    GroupID INTEGER NOT NULL,
    EnrollmentYear INTEGER NOT NULL,    -- год поступления
    FOREIGN KEY (GroupID) REFERENCES Groups(GroupID)
);
""")

# Распределение предметов по группам + преподаватель
cursor.execute("""
CREATE TABLE GroupSubjects (
    GroupSubjectID INTEGER PRIMARY KEY AUTOINCREMENT,
    GroupID INTEGER NOT NULL,
    SubjectID INTEGER NOT NULL,
    TeacherID INTEGER NOT NULL,
    FOREIGN KEY (GroupID) REFERENCES Groups(GroupID),
    FOREIGN KEY (SubjectID) REFERENCES Subjects(SubjectID),
    FOREIGN KEY (TeacherID) REFERENCES Teachers(TeacherID)
);
""")

# Оценки
cursor.execute("""
CREATE TABLE Grades (
    GradeID INTEGER PRIMARY KEY AUTOINCREMENT,
    StudentID INTEGER NOT NULL,
    SubjectID INTEGER NOT NULL,
    Grade INTEGER NOT NULL,
    FOREIGN KEY (StudentID) REFERENCES Students(StudentID),
    FOREIGN KEY (SubjectID) REFERENCES Subjects(SubjectID)
);
""")


# ---------------------------
# 1. Кафедра
# ---------------------------
cursor.execute("""
INSERT INTO Departments (DepartmentName)
VALUES ('Кафедра информационных технологий');
""")
department_id = cursor.lastrowid

# ---------------------------
# 2. Группы: 4 курса * 2 языка
# ---------------------------

groups_info = []  # список словарей: {group_id, name, course, lang}

specialty_name = "Системное администрирование"

for course in range(1, 5):  # 1..4 курс
    for lang_code, lang_label in [("KAZ", "KZ"), ("RUS", "RU")]:
        group_name = f"SA-{course}0{lang_label}"  # типа SA-10KZ, SA-10RU и т.д.
        cursor.execute("""
            INSERT INTO Groups (GroupName, CourseYear, Language, Specialty, DepartmentID)
            VALUES (?, ?, ?, ?, ?);
        """, (group_name, course, lang_code, specialty_name, department_id))
        group_id = cursor.lastrowid
        groups_info.append({
            "GroupID": group_id,
            "GroupName": group_name,
            "CourseYear": course,
            "Language": lang_code
        })

# ---------------------------
# 3. Предметы по курсам (по 8 на каждый)
# ---------------------------

course_subjects = {
    1: [
        "Введение в ИТ",
        "Математический анализ",
        "Алгоритмы и структуры данных",
        "Архитектура компьютеров",
        "Основы программирования",
        "Казахский язык",
        "Русский язык",
        "Английский язык"
    ],
    2: [
        "Операционные системы",
        "Компьютерные сети (базовый курс)",
        "Базы данных",
        "Web-технологии",
        "Теория вероятностей и статистика",
        "Администрирование Windows",
        "Администрирование Linux",
        "Информационная безопасность (введение)"
    ],
    3: [
        "Сетевые технологии",
        "Администрирование серверов",
        "Сетевые сервисы и протоколы",
        "Виртуализация и контейнеры",
        "Скриптовые языки (Python Bash)",
        "Мониторинг и резервное копирование",
        "Продвинутая информационная безопасность",
        "Управление ИТ-проектами"
    ],
    4: [
        "Проектирование ИТ-инфраструктуры",
        "Высокодоступные системы",
        "Облачные технологии",
        "DevOps-практики",
        "Аудит и управление ИБ",
        "Эксплуатация и сопровождение систем",
        "ИТ-сервисы и SLA",
        "Дипломный проект"
    ]
}

subjects_by_course = {}  # course -> list of (subject_id, name)

for course_year, subj_list in course_subjects.items():
    subjects_by_course[course_year] = []
    for subj_name in subj_list:
        cursor.execute("""
            INSERT INTO Subjects (SubjectName, CourseYear)
            VALUES (?, ?);
        """, (subj_name, course_year))
        subj_id = cursor.lastrowid
        subjects_by_course[course_year].append((subj_id, subj_name))

# ---------------------------
# 4. Преподаватели
# ---------------------------

teachers_data = [
    ("Иванов Иван Петрович", "Доцент"),
    ("Серикбаева Айгуль Нурлановна", "Профессор"),
    ("Ким Алексей Геннадьевич", "Старший преподаватель"),
    ("Ахметов Даурен Еркинович", "Доцент"),
    ("Мухамедьярова Жанна Бауыржановна", "Старший преподаватель"),
    ("Петрова Мария Сергеевна", "Ассистент"),
    ("Нуркеев Асхат Болатович", "Доцент"),
    ("Ли Чан Хо", "Приглашенный преподаватель"),
    ("Смит Джон", "Приглашенный преподаватель"),
    ("Абдурахманов Фарид Рафаилович", "Доцент"),
    ("Танабай Ажар Ерболовна", "Старший преподаватель"),
    ("Кузнецова Ольга Владимировна", "Профессор")
]

teacher_ids = []

for full_name, position in teachers_data:
    cursor.execute("""
        INSERT INTO Teachers (FullName, Position, DepartmentID)
        VALUES (?, ?, ?);
    """, (full_name, position, department_id))
    teacher_ids.append(cursor.lastrowid)

# ---------------------------
# 5. Распределение предметов по группам + преподаватели
# ---------------------------

for g in groups_info:
    group_id = g["GroupID"]
    course_year = g["CourseYear"]
    # Предметы, которые относятся к этому курсу
    for subject_id, subject_name in subjects_by_course[course_year]:
        teacher_id = random.choice(teacher_ids)  # один и тот же преп может вести в разных группах
        cursor.execute("""
            INSERT INTO GroupSubjects (GroupID, SubjectID, TeacherID)
            VALUES (?, ?, ?);
        """, (group_id, subject_id, teacher_id))

# ---------------------------
# 6. Студенты: 140 человек, разные ФИО, нации, даты
# ---------------------------

# Распределяем 140 студентов по 8 группам
# 18,18,18,18,18,18,16,16 = 140
group_sizes = [18, 18, 18, 18, 18, 18, 16, 16]

first_names = [
    "Алихан", "Ерасыл", "Темирлан", "Айдос", "Максат",
    "Руслан", "Нурсултан", "Даурен", "Айбек", "Бауыржан",
    "Аружан", "Айгерим", "Дана", "Мадина", "Жанель",
    "Камиля", "София", "Алексей", "Илья", "Владислав"
]

last_names = [
    "Иванов", "Петров", "Сидоров", "Нуркенов", "Ахметов",
    "Таиров", "Ким", "Ли", "Ибраев", "Муканов",
    "Степанов", "Кузнецов", "Фролов", "Садыков", "Калиев",
    "Жунусов", "Абдрахманов", "Баймуханов", "Турсынов", "Корнилов"
]

nationalities = [
    "Казах", "Русский", "Узбек", "Кыргыз", "Татарин",
    "Украинец", "Немец", "Кореец", "Уйгур", "Таджик"
]

# Генерируем 400 разных комбинаций ФИО и берём первые 140
full_names_pool = []
for ln in last_names:
    for fn in first_names:
        full_names_pool.append(f"{ln} {fn}")

full_names_pool = full_names_pool[:140]

# Связь: курс -> год поступления
enrollment_by_course = {
    1: 2024,
    2: 2023,
    3: 2022,
    4: 2021
}

# Связь: курс -> год рождения (примерно)
birth_year_by_course = {
    1: 2007,
    2: 2006,
    3: 2005,
    4: 2004
}

student_counter = 0

# Словарь: group_id -> course_year (для последующего заполнения оценок)
group_course_map = {g["GroupID"]: g["CourseYear"] for g in groups_info}

for idx, g in enumerate(groups_info):
    group_id = g["GroupID"]
    course_year = g["CourseYear"]
    size = group_sizes[idx]  # сколько студентов в этой группе

    for i in range(size):
        full_name = full_names_pool[student_counter]
        nationality = random.choice(nationalities)
        birth_year = birth_year_by_course[course_year]
        month = random.randint(1, 12)
        day = random.randint(1, 28)  # чтобы не париться с длиной месяцев
        birth_date = f"{birth_year:04d}-{month:02d}-{day:02d}"
        enrollment_year = enrollment_by_course[course_year]

        cursor.execute("""
            INSERT INTO Students (FullName, BirthDate, Nationality, GroupID, EnrollmentYear)
            VALUES (?, ?, ?, ?, ?);
        """, (full_name, birth_date, nationality, group_id, enrollment_year))

        student_counter += 1

# Проверка, что ровно 140 студентов
cursor.execute("SELECT COUNT(*) FROM Students;")
count_students = cursor.fetchone()[0]
print(f"Создано студентов: {count_students}")

# ---------------------------
# 7. Оценки: всем студентам по всем предметам их курса
# ---------------------------

cursor.execute("SELECT StudentID, GroupID FROM Students;")
students_rows = cursor.fetchall()

for student_id, group_id in students_rows:
    course_year = group_course_map[group_id]
    subjects_for_course = subjects_by_course[course_year]
    for subject_id, subject_name in subjects_for_course:
        grade_value = random.randint(60, 100)  # от 60 до 100
        cursor.execute("""
            INSERT INTO Grades (StudentID, SubjectID, Grade)
            VALUES (?, ?, ?);
        """, (student_id, subject_id, grade_value))

conn.commit()
conn.close()

print("База данных StudentContingent.db успешно создана и заполнена!")
