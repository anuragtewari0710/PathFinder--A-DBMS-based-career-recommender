from database import Database

class RecommendationEngine:
    def __init__(self):
        self.db = Database()

    # ---------- Utility ----------
    def normalize_skill(self, skill_name):
        """Normalize skill for flexible matching"""
        return skill_name.lower().replace("-", " ").replace("/", " ").strip()

    # ---------- Matching ----------
    def calculate_skill_match(self, user_skills, career_skills):
        """Calculate skill match percentage"""
        if not career_skills:
            return 0

        user_normalized = [self.normalize_skill(s) for s in user_skills]
        total_weight = matched_weight = 0
        weight_map = {"Essential": 3, "Important": 2, "Nice to Have": 1}

        for s in career_skills:
            normalized = self.normalize_skill(s["skill_name"])
            weight = weight_map.get(s["importance_level"], 1)
            total_weight += weight
            if any(normalized == u or normalized in u or u in normalized for u in user_normalized):
                matched_weight += weight

        return (matched_weight / total_weight) * 100 if total_weight > 0 else 0

    def calculate_experience_score(self, user_experience):
        if user_experience >= 5:
            return 100
        elif user_experience >= 3:
            return 80
        elif user_experience >= 1:
            return 60
        else:
            return 40

    def calculate_education_score(self, user_education, career_education):
        levels = {
            "high school": 1, "diploma": 2, "associate": 3, "bachelor": 4,
            "master": 5, "mba": 5, "phd": 6, "doctorate": 6
        }

        u = levels.get(user_education.lower(), 0)
        c = 0
        for k, v in levels.items():
            if k in career_education.lower():
                c = max(c, v)

        if u >= c:
            return 100
        elif u == c - 1:
            return 70
        else:
            return 40

    # ---------- Recommendation Core ----------
    def get_recommendations(self, parsed_resume, top_n=5):
        user_skills = parsed_resume["skills"]
        user_education = parsed_resume["education"]
        user_experience = parsed_resume["experience_years"]

        careers = self.db.get_all_careers()
        recommendations = []
        user_normalized = [self.normalize_skill(s) for s in user_skills]

        for career in careers:
            career_id = career["career_id"]
            career_skills = self.db.get_career_skills(career_id)

            skill_score = self.calculate_skill_match(user_skills, career_skills)
            exp_score = self.calculate_experience_score(user_experience)
            edu_score = self.calculate_education_score(user_education, career["education_required"])
            overall = round((skill_score * 0.6) + (exp_score * 0.2) + (edu_score * 0.2), 2)

            # Matched Skills
            matched_skills = [
                s["skill_name"]
                for s in career_skills
                if any(
                    self.normalize_skill(s["skill_name"]) == u
                    or self.normalize_skill(s["skill_name"]) in u
                    or u in self.normalize_skill(s["skill_name"])
                    for u in user_normalized
                )
            ]

            # ✅ Missing Skills (Essential + Important)
            missing_skills = [
                s["skill_name"]
                for s in career_skills
                if s["importance_level"] in ["Essential", "Important"]
                and not any(
                    self.normalize_skill(s["skill_name"]) == u
                    or self.normalize_skill(s["skill_name"]) in u
                    or u in self.normalize_skill(s["skill_name"])
                    for u in user_normalized
                )
            ]

            recommendations.append({
                "career_id": career_id,
                "career_name": career["career_name"],
                "description": career["description"],
                "salary_range": career["salary_range"],
                "growth_rate": career["growth_rate"],
                "education_required": career["education_required"],
                "match_score": overall,
                "skill_match": round(skill_score, 2),
                "experience_match": round(exp_score, 2),
                "education_match": round(edu_score, 2),
                "matched_skills": list(set(matched_skills)),
                "missing_skills": list(set(missing_skills))[:5]
            })

        recommendations.sort(key=lambda x: x["match_score"], reverse=True)
        return recommendations[:top_n]
