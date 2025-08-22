import sqlite3
from itertools import combinations
import os

DB_NAME = "team_builder.db"

def setup_database():
    """Create DB & sample data if not already exists"""
    first_time = not os.path.exists(DB_NAME)
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Create tables if not exists
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        emp_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        skills TEXT,
        personality TEXT,
        collaboration_score REAL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS project_requirements (
        project_id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_name TEXT,
        required_skills TEXT,
        team_size INTEGER
    )
    """)

    # Insert sample data if first time
    if first_time:
        employees_data = [
            ("Alice", "Python, ML, SQL", "Analytical", 0.9),
            ("Bob", "UX Design, Creativity", "Creative", 0.7),
            ("Clara", "Project Mgmt, Agile", "Leader", 0.85),
            ("David", "DevOps, Cloud", "Analytical", 0.8),
            ("Eva", "AI Ethics, Research", "Visionary", 0.75)
        ]
        cursor.executemany("INSERT INTO employees (name, skills, personality, collaboration_score) VALUES (?, ?, ?, ?)", employees_data)

        projects_data = [
            ("AI Dashboard Project", "Python, UX Design, Agile", 3),
            ("Cloud Migration Project", "Cloud, DevOps, Leadership", 3)
        ]
        cursor.executemany("INSERT INTO project_requirements (project_name, required_skills, team_size) VALUES (?, ?, ?)", projects_data)

        print("✅ Database created & sample data added!\n")
    else:
        print("✅ Database already exists. Using existing data.\n")

    conn.commit()
    conn.close()


def fetch_projects(cursor):
    cursor.execute("SELECT project_id, project_name FROM project_requirements")
    return cursor.fetchall()


def fetch_project_details(cursor, project_id):
    cursor.execute("SELECT project_name, required_skills, team_size FROM project_requirements WHERE project_id=?", (project_id,))
    project = cursor.fetchone()
    if not project:
        return None
    project_name, required_skills, team_size = project
    return project_name, set(required_skills.split(", ")), team_size


def fetch_employees(cursor):
    cursor.execute("SELECT name, skills, personality, collaboration_score FROM employees")
    employees = cursor.fetchall()
    emp_list = []
    for name, skills, personality, collab_score in employees:
        emp_list.append({
            "name": name,
            "skills": set(skills.split(", ")),
            "personality": personality,
            "collab": collab_score
        })
    return emp_list


def find_best_team(employees, req_skills, team_size):
    best_team = None
    best_score = -1
    best_team_skills = set()

    for team in combinations(employees, team_size):
        team_skills = set()
        personalities = set()
        synergy = 0

        for member in team:
            team_skills |= member["skills"]
            personalities.add(member["personality"])
            synergy += member["collab"]

        skill_coverage = len(req_skills & team_skills) / len(req_skills)
        personality_diversity = len(personalities) / team_size
        synergy_score = synergy / team_size

        total_score = (skill_coverage * 0.5) + (personality_diversity * 0.3) + (synergy_score * 0.2)

        if total_score > best_score:
            best_score = total_score
            best_team = team
            best_team_skills = team_skills

    # Find missing skills if any
    missing_skills = req_skills - best_team_skills
    return best_team, best_score, missing_skills


def add_employee(cursor):
    print("\n➕ Add New Employee")
    name = input("Enter name: ")
    skills = input("Enter skills (comma-separated): ")
    personality = input("Enter personality type (Analytical/Creative/Leader/etc.): ")
    collab_score = float(input("Enter collaboration score (0.1 - 1.0): "))
    cursor.execute("INSERT INTO employees (name, skills, personality, collaboration_score) VALUES (?, ?, ?, ?)",
                   (name, skills, personality, collab_score))
    print(f"✅ Employee {name} added!")


def add_project(cursor):
    print("\n➕ Add New Project")
    project_name = input("Enter project name: ")
    required_skills = input("Enter required skills (comma-separated): ")
    team_size = int(input("Enter team size: "))
    cursor.execute("INSERT INTO project_requirements (project_name, required_skills, team_size) VALUES (?, ?, ?)",
                   (project_name, required_skills, team_size))
    print(f"✅ Project '{project_name}' added!")


def main_menu():
    print("\n=== Dynamic Team Composition Engine ===")
    print("1️⃣  Build Best Team for a Project")
    print("2️⃣  Add New Employee")
    print("3️⃣  Add New Project")
    print("4️⃣  Exit")
    return input("Choose an option: ")


# === MAIN PROGRAM ===
setup_database()  # Ensure DB exists

while True:
    choice = main_menu()

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    if choice == "1":
        projects = fetch_projects(cursor)
        if not projects:
            print("❌ No projects available. Add one first!")
        else:
            print("\n📌 Available Projects:")
            for pid, pname in projects:
                print(f"{pid}. {pname}")

            project_id = int(input("\nEnter Project ID to build team: "))
            project_details = fetch_project_details(cursor, project_id)

            if project_details:
                project_name, req_skills, team_size = project_details
                print(f"\n🚀 Finding best team for: {project_name}")
                print(f"Required Skills: {', '.join(req_skills)} | Team Size: {team_size}")

                employees = fetch_employees(cursor)
                best_team, best_score, missing_skills = find_best_team(employees, req_skills, team_size)

                if best_team:
                    print("\n🤝 Best Team Suggestion:")
                    for member in best_team:
                        print(f" - {member['name']} ({', '.join(member['skills'])}, {member['personality']})")

                    print(f"\n✅ Team Synergy Score: {round(best_score * 100, 2)}%")

                    if missing_skills:
                        print(f"⚠ Missing Skills in Team: {', '.join(missing_skills)}")
                else:
                    print("❌ No suitable team found!")

    elif choice == "2":
        add_employee(cursor)

    elif choice == "3":
        add_project(cursor)

    elif choice == "4":
        print("👋 Exiting. Bye!")
        conn.commit()
        conn.close()
        break

    else:
        print("❌ Invalid choice, try again!")

    conn.commit()
    conn.close()
