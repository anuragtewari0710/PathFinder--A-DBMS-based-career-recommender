# PathFinder - Career Recommendation System

A web-based career recommendation system that analyzes resumes and suggests suitable career paths based on skills, education, and experience.

## Features

- 📄 Resume upload (PDF/DOCX support)
- 🤖 Automatic skill extraction from resumes
- 🎯 Intelligent career matching algorithm
- 📊 Match scores and detailed recommendations
- 💾 MySQL database for storing careers, skills, and analysis history
- 🎨 Modern, responsive UI

## Tech Stack

- **Backend**: Python, Flask
- **Frontend**: HTML, CSS, JavaScript
- **Database**: MySQL
- **Libraries**: PyPDF2, python-docx, Flask-CORS

## Prerequisites

Before you begin, ensure you have installed:
- Python 3.8 or higher
- MySQL Server 8.0 or higher
- pip (Python package manager)

## Installation Steps

### 1. Set Up MySQL Database

Open MySQL and run:
```sql
source /path/to/PathFinder/database/schema.sql
```

Or manually copy and paste the SQL from schema.sql

### 2. Configure Database Connection

Edit `backend/database.py`:
```python
self.user = "root"        # Your MySQL username
self.password = "your_password"  # Your MySQL password
```

### 3. Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 4. Create Uploads Folder
```bash
mkdir uploads
```

### 5. Run Backend Server
```bash
python app.py
```

### 6. Run Frontend

Open `frontend/index.html` in your browser or use:
```bash
cd frontend
python -m http.server 8000
```

Then visit: `http://localhost:8000`

## Usage

1. Upload your resume (PDF/DOCX)
2. Click "Analyze Resume"
3. View your top 5 career recommendations
4. See matched skills and skills to develop

## API Endpoints

- `GET /` - API info
- `POST /upload` - Upload resume
- `GET /careers` - Get all careers
- `GET /skills` - Get all skills

## Customization

### Add More Careers
```sql
INSERT INTO careers (career_name, description, salary_range, growth_rate, education_required)
VALUES ('Career Name', 'Description', '$XX-$XX', 'XX%', 'Education');
```

### Modify Matching Algorithm

Edit `backend/recommendation.py`:
```python
overall_score = (skill_score * 0.6) + (experience_score * 0.2) + (education_score * 0.2)
```

## Troubleshooting

- **Backend won't start**: Check Python version and dependencies
- **Database error**: Verify MySQL is running and credentials are correct
- **CORS error**: Ensure Flask-CORS is installed
- **File parsing fails**: Check file format (PDF/DOCX only)

## Project Structure
```
PathFinder/
├── backend/
│   ├── app.py
│   ├── resume_parser.py
│   ├── recommendation.py
│   ├── database.py
│   ├── requirements.txt
│   └── uploads/
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── database/
│   └── schema.sql
└── README.md
```

## License

Open source - Educational purposes

---

**Built with ❤️ for career exploration**