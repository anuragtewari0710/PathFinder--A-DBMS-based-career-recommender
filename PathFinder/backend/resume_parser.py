import PyPDF2
import docx
import re

class ResumeParser:
    def __init__(self):
        # Core skills dictionary with normalization mapping
        self.skill_groups = {
            'html css': ['html', 'css', 'html/css', 'html & css', 'css/html'],
            'agile scrum': ['agile', 'scrum', 'agile/scrum', 'scrum/agile'],
            'machine learning': ['machine learning', 'ml'],
            'data analysis': ['data analysis', 'data analytics', 'analytical skills'],
            'sql': ['sql', 'mysql', 'postgresql', 'sqlite', 'oracle'],
            'communication': ['communication', 'verbal communication', 'written communication'],
            'leadership': ['leadership', 'team lead', 'management'],
            'problem solving': ['problem solving', 'analytical thinking', 'critical thinking'],
            'project management': ['project management', 'project planning', 'team coordination'],
            'python': ['python'],
            'java': ['java'],
            'javascript': ['javascript', 'js'],
            'react': ['react', 'react.js', 'reactjs'],
            'figma': ['figma'],
            'adobe photoshop': ['adobe photoshop', 'photoshop'],
            'seo': ['seo', 'search engine optimization'],
            'google analytics': ['google analytics'],
            'network security': ['network security', 'cybersecurity'],
            'risk assessment': ['risk assessment', 'risk analysis'],
            'excel': ['excel', 'microsoft excel', 'ms excel'],
            'powerbi': ['powerbi', 'power bi']
        }

        # Education hierarchy
        self.education_keywords = {
            'phd': 6,
            'doctorate': 6,
            'mba': 5,
            'master': 4,
            'm.tech': 4,
            'b.tech': 3,
            'bachelor': 3,
            'associate': 2,
            'diploma': 1,
            'high school': 0,
            'intermediate': 0
        }

    # ---------------- TEXT EXTRACTION ----------------
    def extract_text_from_pdf(self, file_path):
        """Extract text from PDF file"""
        try:
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() or ""
                return text
        except Exception as e:
            print(f"[Error] PDF reading failed: {e}")
            return ""

    def extract_text_from_docx(self, file_path):
        """Extract text from DOCX file"""
        try:
            doc = docx.Document(file_path)
            return "\n".join([p.text for p in doc.paragraphs])
        except Exception as e:
            print(f"[Error] DOCX reading failed: {e}")
            return ""

    def extract_text(self, file_path):
        """Automatically detect and extract text"""
        if file_path.lower().endswith('.pdf'):
            return self.extract_text_from_pdf(file_path)
        elif file_path.lower().endswith('.docx'):
            return self.extract_text_from_docx(file_path)
        return ""

    # ---------------- SKILL EXTRACTION ----------------
    def extract_skills(self, text):
        """Extract and normalize skills from resume"""
        text_lower = text.lower()
        found_skills = set()

        # Search for normalized keywords
        for canonical_skill, variations in self.skill_groups.items():
            for variant in variations:
                pattern = r'\b' + re.escape(variant) + r'\b'
                if re.search(pattern, text_lower):
                    found_skills.add(canonical_skill)
                    break  # stop after first match of any synonym

        # Special merge logic: detect if both HTML and CSS found separately
        if {'html', 'css'} <= found_skills:
            found_skills.discard('html')
            found_skills.discard('css')
            found_skills.add('html css')

        # Similarly merge Agile + Scrum
        if {'agile', 'scrum'} <= found_skills:
            found_skills.discard('agile')
            found_skills.discard('scrum')
            found_skills.add('agile scrum')

        return sorted(list(found_skills))

    # ---------------- EDUCATION EXTRACTION ----------------
    def extract_education(self, text):
        """Detect highest education level"""
        text_lower = text.lower()
        detected = "Not Specified"
        highest_level = -1

        for edu, level in self.education_keywords.items():
            if edu in text_lower and level > highest_level:
                highest_level = level
                detected = edu.title()

        # Smart fallback for Indian resumes
        if re.search(r'\bb\.?tech\b|\bengineering\b', text_lower):
            detected = "B.Tech"
        elif re.search(r'\bm\.?tech\b|\bmaster of technology\b', text_lower):
            detected = "M.Tech"
        elif re.search(r'\bmba\b', text_lower):
            detected = "MBA"

        return detected

    # ---------------- EXPERIENCE EXTRACTION ----------------
    def extract_experience(self, text):
        """Extract years of experience"""
        patterns = [
            r'(\d+)\+?\s*years?\s*(?:of)?\s*experience',
            r'experience\s*:\s*(\d+)\+?\s*years?',
            r'(\d+)\s*yrs'
        ]

        matches = []
        for pattern in patterns:
            found = re.findall(pattern, text.lower())
            matches.extend([int(m) for m in found if m.isdigit()])

        return max(matches) if matches else 0

    # ---------------- MAIN PARSER ----------------
    def parse_resume(self, file_path):
        """Main function to extract all info"""
        text = self.extract_text(file_path)

        if not text.strip():
            return None

        skills = self.extract_skills(text)
        education = self.extract_education(text)
        experience = self.extract_experience(text)

        return {
            'text': text,
            'skills': skills,
            'education': education,
            'experience_years': experience
        }

# ---------------- Example Usage ----------------
if __name__ == "__main__":
    parser = ResumeParser()
    result = parser.parse_resume("Anuragresume[1].pdf")  # replace with your test resume
    print(result)
