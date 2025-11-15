import mysql.connector
from mysql.connector import Error

class Database:
    def __init__(self):
        self.host = "localhost"
        self.user = "root"        # ✅ Change if needed
        self.password = "#@Anu123" # ✅ Your MySQL password
        self.database = "pathfinder"
        
    def get_connection(self):
        """Establish database connection"""
        try:
            connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            return connection
        except Error as e:
            print(f"[DB ERROR] Unable to connect: {e}")
            return None

    # ------------------- FETCH ALL CAREERS -------------------
    def get_all_careers(self):
        """Fetch all careers with safe defaults"""
        connection = self.get_connection()
        if not connection:
            return []

        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM careers")
            careers = cursor.fetchall()

            # ✅ Add defaults for any None/NULL values
            normalized_careers = []
            for c in careers:
                normalized_careers.append({
                    'career_id': c.get('career_id', 0),
                    'career_name': c.get('career_name') or 'Unknown Career',
                    'description': c.get('description') or 'No description available.',
                    'salary_range': c.get('salary_range') or 'N/A',
                    'growth_rate': c.get('growth_rate') or 'N/A',
                    'education_required': c.get('education_required') or 'Not specified'
                })
            return normalized_careers

        except Error as e:
            print(f"[DB ERROR] Fetching careers failed: {e}")
            return []
        finally:
            cursor.close()
            connection.close()

    # ------------------- FETCH CAREER SKILLS -------------------
    def get_career_skills(self, career_id):
        """Fetch all skills for a specific career"""
        connection = self.get_connection()
        if not connection:
            return []

        try:
            cursor = connection.cursor(dictionary=True)
            query = """
                SELECT s.skill_name, cs.importance_level
                FROM career_skills cs
                JOIN skills s ON cs.skill_id = s.skill_id
                WHERE cs.career_id = %s
            """
            cursor.execute(query, (career_id,))
            skills = cursor.fetchall()

            # ✅ Add fallback values to prevent undefined
            return [
                {
                    'skill_name': s.get('skill_name', 'Unknown Skill'),
                    'importance_level': s.get('importance_level', 'Essential')
                }
                for s in skills
            ]

        except Error as e:
            print(f"[DB ERROR] Fetching career skills failed: {e}")
            return []
        finally:
            cursor.close()
            connection.close()

    # ------------------- FETCH ALL SKILLS -------------------
    def get_all_skills(self):
        """Fetch all skills"""
        connection = self.get_connection()
        if not connection:
            return []

        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM skills")
            skills = cursor.fetchall()

            return [
                {'skill_id': s.get('skill_id', 0), 'skill_name': s.get('skill_name', 'Unknown Skill')}
                for s in skills
            ]

        except Error as e:
            print(f"[DB ERROR] Fetching skills failed: {e}")
            return []
        finally:
            cursor.close()
            connection.close()

    # ------------------- SAVE ANALYSIS -------------------
    def save_analysis(self, resume_text, extracted_skills, education, experience):
        """Save resume analysis"""
        connection = self.get_connection()
        if not connection:
            return None

        try:
            cursor = connection.cursor()
            query = """
                INSERT INTO resume_analysis 
                (resume_text, extracted_skills, education_level, experience_years)
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(query, (resume_text, extracted_skills, education, experience))
            connection.commit()
            return cursor.lastrowid

        except Error as e:
            print(f"[DB ERROR] Saving analysis failed: {e}")
            return None
        finally:
            cursor.close()
            connection.close()

    # ------------------- SAVE RECOMMENDATIONS -------------------
    def save_recommendations(self, analysis_id, recommendations):
        """Save career recommendations"""
        connection = self.get_connection()
        if not connection:
            return False

        try:
            cursor = connection.cursor()
            query = """
                INSERT INTO recommendations 
                (analysis_id, career_id, match_score)
                VALUES (%s, %s, %s)
            """
            for rec in recommendations:
                cursor.execute(query, (
                    analysis_id,
                    rec.get('career_id', 0),
                    rec.get('match_score', 0)
                ))
            connection.commit()
            return True

        except Error as e:
            print(f"[DB ERROR] Saving recommendations failed: {e}")
            return False
        finally:
            cursor.close()
            connection.close()
