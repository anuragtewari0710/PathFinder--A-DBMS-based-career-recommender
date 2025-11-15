from flask import Flask, request, jsonify, session, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import uuid
import bcrypt
import mysql.connector
from resume_parser import ResumeParser
from recommendation import RecommendationEngine
from database import Database

# ==========================================
# Flask Configuration
# ==========================================
app = Flask(__name__)
CORS(app, supports_credentials=True)

app.secret_key = "supersecretkey_pathfinder"
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'docx'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize components
parser = ResumeParser()
recommendation_engine = RecommendationEngine()
db = Database()

# ==========================================
# Helper Functions
# ==========================================
def allowed_file(filename):
    """Check if uploaded file is valid"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def hash_password(password):
    """Hash password securely"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())


def check_password(password, hashed):
    """Verify password"""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))


# ==========================================
# HOME ROUTE
# ==========================================
@app.route('/')
def home():
    return jsonify({
        "message": "✅ PathFinder API is running successfully",
        "version": "2.0",
        "routes": {
            "/register": "POST - Register user",
            "/login": "POST - User login",
            "/upload": "POST - Upload resume and get recommendations",
            "/careers": "GET - Get all careers",
            "/skills": "GET - Get all skills"
        }
    })


# ==========================================
# REGISTER ROUTE
# ==========================================
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not all([name, email, password]):
        return jsonify({"error": "All fields are required"}), 400

    try:
        conn = db.get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        if cursor.fetchone():
            return jsonify({"error": "User already exists"}), 400

        hashed_pw = hash_password(password)
        cursor.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
            (name, email, hashed_pw)
        )
        conn.commit()

        return jsonify({"success": True, "message": "User registered successfully!"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()


# ==========================================
# LOGIN ROUTE
# ==========================================
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    if not all([email, password]):
        return jsonify({"error": "All fields are required"}), 400

    try:
        conn = db.get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()

        if not user:
            return jsonify({"error": "User not found"}), 404

        if not check_password(password, user['password_hash']):
            return jsonify({"error": "Incorrect password"}), 401

        # Generate session token
        session_token = str(uuid.uuid4())
        cursor.execute(
            "INSERT INTO sessions (user_id, session_token) VALUES (%s, %s)",
            (user['user_id'], session_token)
        )
        conn.commit()

        return jsonify({
            "success": True,
            "message": "Login successful!",
            "user_id": user['user_id'],
            "session_token": session_token
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()


# ==========================================
# UPLOAD RESUME ROUTE
# ==========================================
@app.route('/upload', methods=['POST'])
def upload_resume():
    """Upload resume and get career recommendations"""
    if 'resume' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['resume']
    user_id = request.form.get('user_id')

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Only PDF and DOCX allowed'}), 400

    try:
        # Save the file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Parse resume
        parsed_data = parser.parse_resume(filepath)
        if not parsed_data:
            return jsonify({'error': 'Failed to parse resume'}), 500

        # Get recommendations
        recommendations = recommendation_engine.get_recommendations(parsed_data)

        # Save analysis to DB
        skills_str = ', '.join(parsed_data['skills'])
        analysis_id = db.save_analysis(
            parsed_data['text'][:2000],
            skills_str,
            parsed_data['education'],
            parsed_data['experience_years']
        )

        if analysis_id:
            db.save_recommendations(analysis_id, recommendations)

        os.remove(filepath)

        return jsonify({
            "success": True,
            "parsed_data": parsed_data,
            "recommendations": recommendations
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==========================================
# GET CAREERS
# ==========================================
@app.route('/careers', methods=['GET'])
def get_careers():
    careers = db.get_all_careers()
    return jsonify({'careers': careers})


# ==========================================
# GET SKILLS
# ==========================================
@app.route('/skills', methods=['GET'])
def get_skills():
    skills = db.get_all_skills()
    return jsonify({'skills': skills})


# ==========================================
# STATIC FILE ROUTES (for frontend)
# ==========================================
@app.route('/<path:filename>')
def serve_frontend(filename):
    """Serve frontend files"""
    return send_from_directory('.', filename)


# ==========================================
# MAIN
# ==========================================
if __name__ == '__main__':
    app.run(debug=True, port=5000)
