import sqlite3

def init_db():
    # Connect to SQLite (it will automatically create database.db if it doesn't exist)
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # Enable foreign keys support in SQLite
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Create the 'resumes' table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS resumes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_id TEXT NOT NULL,
        label TEXT NOT NULL,
        summary TEXT
    );
    ''')

    # 2. Create the 'education' table (with start and end years)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS education (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        resume_id INTEGER,
        institution TEXT NOT NULL,
        degree TEXT NOT NULL,
        start_year INTEGER NOT NULL,
        end_year INTEGER NOT NULL,
        FOREIGN KEY (resume_id) REFERENCES resumes (id) ON DELETE CASCADE
    );
    ''')

    # 3. Create the 'projects' table (tools used and contribution)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        resume_id INTEGER,
        title TEXT NOT NULL,
        tools TEXT NOT NULL,
        contribution TEXT NOT NULL,
        FOREIGN KEY (resume_id) REFERENCES resumes (id) ON DELETE CASCADE
    );
    ''')

    # 4. Create the 'skills' table (with mandatory evidence)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS skills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        resume_id INTEGER,
        name TEXT NOT NULL,
        evidence TEXT NOT NULL,
        FOREIGN KEY (resume_id) REFERENCES resumes (id) ON DELETE CASCADE
    );
    ''')

    # Save changes and close connection
    conn.commit()
    conn.close()
    print("🎉 Database and tables initialized successfully!")

if __name__ == '__main__':
    init_db()
