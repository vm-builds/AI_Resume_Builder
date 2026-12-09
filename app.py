import sqlite3
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Helper function to connect to SQLite database
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row  # This helps us read column names easily
    return conn

# 1. ROUTE: Load the main Webpage
@app.route('/')
def home():
    return render_template('index.html')

# 2. ROUTE: Save Resume Data to Database (With Validations!)
@app.route('/api/save_resume', methods=['POST'])
def save_resume():
    data = request.json
    if not data:
        return jsonify({"error": "No data received"}), 400

    # Extract fields from the request
    owner_id = "student_user_1"  # Static owner ID for first-year demo purposes
    label = data.get('label')
    summary = data.get('summary')
    
    # Education fields
    institution = data.get('institution')
    degree = data.get('degree')
    try:
        start_year = int(data.get('start_year'))
        end_year = int(data.get('end_year'))
    except (ValueError, TypeError):
        return jsonify({"error": "Years must be valid numbers"}), 400

    # Project fields
    project_title = data.get('project_title')
    project_tools = data.get('project_tools')
    project_contribution = data.get('project_contribution')

    # Skill fields
    skill_name = data.get('skill_name')
    skill_evidence = data.get('skill_evidence')

    # ================= VALIDATION RULE 1: Years Check =================
    if end_year < start_year:
        return jsonify({
            "error": "Validation Error: Education end year cannot be earlier than start year."
        }), 400

    # ================= VALIDATION RULE 2: Skills Evidence Check =================
    if not skill_evidence or len(skill_evidence.strip()) < 5:
        return jsonify({
            "error": "Validation Error: You must provide verifiable evidence/proof for the listed skill."
        }), 400

    # Save to SQLite Database using transactions
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Insert into 'resumes' table
        cursor.execute(
            "INSERT INTO resumes (owner_id, label, summary) VALUES (?, ?, ?)",
            (owner_id, label, summary)
        )
        resume_id = cursor.lastrowid  # Get the ID of the newly saved resume

        # Insert into 'education' table
        cursor.execute(
            "INSERT INTO education (resume_id, institution, degree, start_year, end_year) VALUES (?, ?, ?, ?, ?)",
            (resume_id, institution, degree, start_year, end_year)
        )

        # Insert into 'projects' table
        cursor.execute(
            "INSERT INTO projects (resume_id, title, tools, contribution) VALUES (?, ?, ?, ?)",
            (resume_id, project_title, project_tools, project_contribution)
        )

        # Insert into 'skills' table
        cursor.execute(
            "INSERT INTO skills (resume_id, name, evidence) VALUES (?, ?, ?)",
            (resume_id, skill_name, skill_evidence)
        )

        conn.commit()
        conn.close()
        return jsonify({"message": "Success", "resume_id": resume_id}), 200

    except Exception as e:
        return jsonify({"error": f"Database Error: {str(e)}"}), 500


# 3. ROUTE: Fetch all Saved Resumes for the user
@app.route('/api/get_resumes', methods=['GET'])
def get_resumes():
    owner_id = "student_user_1"
    conn = get_db_connection()
    
    # We will perform a SQL JOIN to pull resume labels along with education, project and skill info
    query = '''
        SELECT r.id, r.label, r.summary, 
               e.institution, e.degree, e.start_year, e.end_year,
               p.title as p_title, p.tools as p_tools, p.contribution as p_contribution,
               s.name as s_name, s.evidence as s_evidence
        FROM resumes r
        LEFT JOIN education e ON r.id = e.resume_id
        LEFT JOIN projects p ON r.id = p.resume_id
        LEFT JOIN skills s ON r.id = s.resume_id
        WHERE r.owner_id = ?
        ORDER BY r.id DESC
    '''
    rows = conn.execute(query, (owner_id,)).fetchall()
    conn.close()

    resumes_list = []
    for row in rows:
        resumes_list.append({
            "id": row["id"],
            "label": row["label"],
            "summary": row["summary"],
            "institution": row["institution"],
            "degree": row["degree"],
            "start_year": row["start_year"],
            "end_year": row["end_year"],
            "project_title": row["p_title"],
            "project_tools": row["p_tools"],
            "project_contribution": row["p_contribution"],
            "skill_name": row["s_name"],
            "skill_evidence": row["s_evidence"]
        })

    return jsonify(resumes_list)

if __name__ == '__main__':
    app.run(debug=True)
