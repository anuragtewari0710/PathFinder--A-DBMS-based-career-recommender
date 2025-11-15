-- ==========================================
-- DATABASE SETUP
-- ==========================================
CREATE DATABASE IF NOT EXISTS pathfinder;
USE pathfinder;

-- ==========================================
-- USERS TABLE (for registration & login)
-- ==========================================
CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ==========================================
-- SESSION TABLE (optional, for tracking logins)
-- ==========================================
CREATE TABLE sessions (
    session_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    session_token VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- ==========================================
-- CAREERS TABLE
-- ==========================================
CREATE TABLE careers (
    career_id INT PRIMARY KEY AUTO_INCREMENT,
    career_name VARCHAR(200) NOT NULL,
    description TEXT,
    salary_range VARCHAR(100),
    growth_rate VARCHAR(50),
    education_required VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ==========================================
-- SKILLS TABLE
-- ==========================================
CREATE TABLE skills (
    skill_id INT PRIMARY KEY AUTO_INCREMENT,
    skill_name VARCHAR(100) NOT NULL UNIQUE,
    category VARCHAR(50)
);

-- ==========================================
-- CAREER-SKILL MAPPING TABLE
-- ==========================================
CREATE TABLE career_skills (
    id INT PRIMARY KEY AUTO_INCREMENT,
    career_id INT,
    skill_id INT,
    importance_level ENUM('Essential', 'Important', 'Nice to Have') DEFAULT 'Important',
    FOREIGN KEY (career_id) REFERENCES careers(career_id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skills(skill_id) ON DELETE CASCADE
);

-- ==========================================
-- RESUME ANALYSIS HISTORY
-- ==========================================
CREATE TABLE resume_analysis (
    analysis_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    resume_text LONGTEXT,
    extracted_skills TEXT,
    education_level VARCHAR(100),
    experience_years INT,
    analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- ==========================================
-- RECOMMENDATIONS TABLE
-- ==========================================
CREATE TABLE recommendations (
    recommendation_id INT PRIMARY KEY AUTO_INCREMENT,
    analysis_id INT,
    career_id INT,
    match_score DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (analysis_id) REFERENCES resume_analysis(analysis_id) ON DELETE CASCADE,
    FOREIGN KEY (career_id) REFERENCES careers(career_id) ON DELETE CASCADE
);

-- ==========================================
-- INSERT SAMPLE CAREER DATA
-- ==========================================
INSERT INTO careers (career_name, description, salary_range, growth_rate, education_required) VALUES
('Software Developer', 'Design, develop, and maintain software applications', '$70k - $150k', 'High (22%)', 'Bachelor\'s in Computer Science'),
('Data Scientist', 'Analyze complex data to help companies make data-driven decisions', '$80k - $160k', 'Very High (35%)', 'Bachelor\'s/Master\'s in Data Science'),
('Web Developer', 'Build and maintain websites and web applications', '$60k - $120k', 'High (23%)', 'Bachelor\'s or Bootcamp'),
('Digital Marketing Specialist', 'Plan and execute digital marketing campaigns', '$50k - $100k', 'Medium (10%)', 'Bachelor\'s in Marketing'),
('Graphic Designer', 'Create visual content for brands and digital media', '$45k - $90k', 'Low (3%)', 'Bachelor\'s in Design'),
('Project Manager', 'Plan, execute, and deliver projects efficiently and successfully', '$75k - $140k', 'Medium (11%)', 'Bachelor\'s + PMP Certification'),
('Business Analyst', 'Analyze business processes and recommend improvements', '$65k - $120k', 'Medium (14%)', 'Bachelor\'s in Business Administration'),
('Cybersecurity Analyst', 'Protect computer systems and networks from cyber threats', '$80k - $150k', 'Very High (33%)', 'Bachelor\'s in Cybersecurity'),
('UI/UX Designer', 'Design engaging and user-friendly interfaces and experiences', '$70k - $130k', 'High (16%)', 'Bachelor\'s in Design/HCI'),
('Database Administrator', 'Manage and maintain database systems for organizations', '$70k - $130k', 'Medium (8%)', 'Bachelor\'s in IT/CS');

-- ==========================================
-- INSERT SKILLS DATA
-- ==========================================
INSERT INTO skills (skill_name, category) VALUES
('Python', 'Programming'),
('Java', 'Programming'),
('JavaScript', 'Programming'),
('HTML', 'Web Development'),
('CSS', 'Web Development'),
('React', 'Web Development'),
('SQL', 'Database'),
('Machine Learning', 'Data Science'),
('Data Analysis', 'Data Science'),
('Communication', 'Soft Skills'),
('Problem Solving', 'Soft Skills'),
('Leadership', 'Soft Skills'),
('Adobe Photoshop', 'Design'),
('Figma', 'Design'),
('SEO', 'Marketing'),
('Google Analytics', 'Marketing'),
('Network Security', 'Cybersecurity'),
('Risk Assessment', 'Cybersecurity'),
('Agile', 'Project Management'),
('Scrum', 'Project Management'),
('Excel', 'Business'),
('PowerBI', 'Business');

-- ==========================================
-- MAP SKILLS TO CAREERS
-- ==========================================
-- Software Developer
INSERT INTO career_skills (career_id, skill_id, importance_level) VALUES
(1, 1, 'Essential'), (1, 2, 'Essential'), (1, 3, 'Important'), (1, 10, 'Important');

-- Data Scientist
INSERT INTO career_skills (career_id, skill_id, importance_level) VALUES
(2, 1, 'Essential'), (2, 7, 'Essential'), (2, 8, 'Essential'), (2, 9, 'Essential');

-- Web Developer
INSERT INTO career_skills (career_id, skill_id, importance_level) VALUES
(3, 3, 'Essential'), (3, 4, 'Essential'), (3, 5, 'Essential'), (3, 6, 'Essential');

-- Digital Marketing
INSERT INTO career_skills (career_id, skill_id, importance_level) VALUES
(4, 10, 'Essential'), (4, 15, 'Essential'), (4, 16, 'Important');

-- Graphic Designer
INSERT INTO career_skills (career_id, skill_id, importance_level) VALUES
(5, 13, 'Essential'), (5, 14, 'Important');

-- Project Manager
INSERT INTO career_skills (career_id, skill_id, importance_level) VALUES
(6, 12, 'Essential'), (6, 19, 'Essential'), (6, 20, 'Essential'), (6, 10, 'Important');

-- Business Analyst
INSERT INTO career_skills (career_id, skill_id, importance_level) VALUES
(7, 21, 'Essential'), (7, 22, 'Important'), (7, 9, 'Important');

-- Cybersecurity Analyst
INSERT INTO career_skills (career_id, skill_id, importance_level) VALUES
(8, 17, 'Essential'), (8, 18, 'Essential'), (8, 1, 'Important');

-- UI/UX Designer
INSERT INTO career_skills (career_id, skill_id, importance_level) VALUES
(9, 14, 'Essential'), (9, 13, 'Important'), (9, 4, 'Important');

-- Database Administrator
INSERT INTO career_skills (career_id, skill_id, importance_level) VALUES
(10, 7, 'Essential'), (10, 1, 'Important'), (10, 2, 'Important');

-- ==========================================
-- ✅ END OF FILE
-- ==========================================
