const API_URL = 'http://localhost:5000';

// ========== GLOBAL DOM ELEMENTS ==========
const fileInput = document.getElementById('fileInput');
const uploadArea = document.getElementById('uploadArea');
const fileName = document.getElementById('fileName');
const analyzeBtn = document.getElementById('analyzeBtn');
const uploadSection = document.getElementById('uploadSection');
const loadingSection = document.getElementById('loadingSection');
const resultsSection = document.getElementById('resultsSection');
const resumeSummary = document.getElementById('resumeSummary');
const recommendationsList = document.getElementById('recommendationsList');
const newAnalysisBtn = document.getElementById('newAnalysisBtn');

// Logged-in user (if exists)
let user = JSON.parse(localStorage.getItem('pathfinder_user'));
let selectedFile = null;

// Redirect helper
function redirectTo(page) {
    window.location.href = page;
}

/* ==============================
   🔐 REGISTER USER
============================== */
async function registerUser(event) {
    event.preventDefault();

    const name = document.getElementById('regName').value.trim();
    const email = document.getElementById('regEmail').value.trim();
    const password = document.getElementById('regPassword').value.trim();
    const msgBox = document.getElementById('registerMessage');

    msgBox.textContent = "⏳ Registering...";
    msgBox.style.color = "#333";

    try {
        const response = await fetch(`${API_URL}/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, email, password })
        });

        const data = await response.json();

        if (data.success) {
            msgBox.style.color = "green";
            msgBox.textContent = "✅ Registered successfully! Redirecting to login...";
            setTimeout(() => redirectTo('login.html'), 1500);
        } else {
            msgBox.style.color = "red";
            msgBox.textContent = data.error || "Registration failed!";
        }
    } catch (error) {
        msgBox.style.color = "red";
        msgBox.textContent = "⚠️ Unable to connect to server.";
    }
}

/* ==============================
   🔓 LOGIN USER
============================== */
async function loginUser(event) {
    event.preventDefault();

    const email = document.getElementById('loginEmail').value.trim();
    const password = document.getElementById('loginPassword').value.trim();
    const msgBox = document.getElementById('loginMessage');

    msgBox.textContent = "⏳ Logging in...";
    msgBox.style.color = "#333";

    try {
        const response = await fetch(`${API_URL}/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();

        if (data.success) {
            msgBox.style.color = "green";
            msgBox.textContent = "✅ Login successful! Redirecting...";

            // Store full user session
            localStorage.setItem('pathfinder_user', JSON.stringify({
                user_id: data.user_id,
                name: data.name || "User",
                session_token: data.session_token
            }));

            setTimeout(() => redirectTo('index.html'), 1000);
        } else {
            msgBox.style.color = "red";
            msgBox.textContent = data.error || "Login failed!";
        }
    } catch (error) {
        msgBox.style.color = "red";
        msgBox.textContent = "⚠️ Unable to connect to server.";
    }
}

/* ==============================
   📄 FILE UPLOAD SECTION
============================== */
if (uploadArea && fileInput) {
    uploadArea.addEventListener('click', () => fileInput.click());

    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) handleFileSelect(files[0]);
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) handleFileSelect(e.target.files[0]);
    });
}

function handleFileSelect(file) {
    const validTypes = [
        'application/pdf',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    ];

    if (!validTypes.includes(file.type)) {
        alert('⚠️ Please upload a PDF or DOCX file.');
        return;
    }

    if (file.size > 16 * 1024 * 1024) {
        alert('⚠️ File size must be less than 16MB.');
        return;
    }

    selectedFile = file;
    fileName.textContent = `📂 Selected: ${file.name}`;
    fileName.classList.add('show');
    analyzeBtn.style.display = 'block';
}

/* ==============================
   🔍 ANALYZE RESUME
============================== */
if (analyzeBtn) {
    analyzeBtn.addEventListener('click', async () => {
        if (!selectedFile) {
            alert('Please select a file first.');
            return;
        }

        if (!user) {
            alert('⚠️ Please log in first.');
            redirectTo('login.html');
            return;
        }

        const formData = new FormData();
        formData.append('resume', selectedFile);
        formData.append('user_id', user.user_id);

        uploadSection.style.display = 'none';
        loadingSection.style.display = 'block';

        try {
            const response = await fetch(`${API_URL}/upload`, {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (data.success) {
                displayResults(data);
            } else {
                alert('❌ Error: ' + (data.error || 'Failed to analyze resume.'));
                resetToUpload();
            }
        } catch (error) {
            console.error('Error:', error);
            alert('⚠️ Failed to connect to server. Make sure backend is running.');
            resetToUpload();
        }
    });
}

/* ==============================
   📊 DISPLAY RESULTS
============================== */
function displayResults(data) {
    loadingSection.style.display = 'none';
    resultsSection.style.display = 'block';

    const { parsed_data } = data;

    resumeSummary.innerHTML = `
        <div class="summary-item"><strong>🎓 Education Level:</strong> ${parsed_data.education}</div>
        <div class="summary-item"><strong>💼 Years of Experience:</strong> ${parsed_data.experience_years} years</div>
        <div class="summary-item"><strong>🛠️ Skills Identified:</strong><br>
            ${parsed_data.skills.map(skill => `<span class="skill-tag">${skill}</span>`).join('')}
        </div>
    `;

    recommendationsList.innerHTML = data.recommendations.map((career, index) => `
        <div class="career-card">
            <div class="career-header">
                <div class="career-title">${index + 1}. ${career.career_name}</div>
                <div class="match-score">${career.match_score}% Match</div>
            </div>

            <div class="career-description">${career.description}</div>

            <div class="career-details">
                <div class="detail-item"><strong>💰 Salary Range:</strong> ${career.salary_range}</div>
                <div class="detail-item"><strong>📈 Growth Rate:</strong> ${career.growth_rate}</div>
                <div class="detail-item"><strong>🎓 Education:</strong> ${career.education_required}</div>
            </div>

            ${career.matched_skills.length > 0 ? `
                <div class="skills-section">
                    <h4>✅ Matching Skills:</h4>
                    ${career.matched_skills.map(skill => `<span class="matched-skill">${skill}</span>`).join('')}
                </div>` : ''}

            ${career.missing_skills.length > 0 ? `
                <div class="skills-section">
                    <h4>📋 Skills to Develop:</h4>
                    ${career.missing_skills.map(skill => `<span class="missing-skill">${skill}</span>`).join('')}
                </div>` : ''}
        </div>
    `).join('');
}

/* ==============================
   🔁 NEW ANALYSIS
============================== */
if (newAnalysisBtn) {
    newAnalysisBtn.addEventListener('click', () => resetToUpload());
}

function resetToUpload() {
    selectedFile = null;
    fileInput.value = '';
    fileName.textContent = '';
    fileName.classList.remove('show');
    analyzeBtn.style.display = 'none';
    uploadSection.style.display = 'block';
    loadingSection.style.display = 'none';
    resultsSection.style.display = 'none';
}

/* ==============================
   🚪 LOGOUT FUNCTION
============================== */
function logoutUser() {
    localStorage.removeItem('pathfinder_user');
    alert('You have been logged out.');
    redirectTo('login.html');
}

// Attach logout if button exists
const logoutBtn = document.getElementById('logoutBtn');
if (logoutBtn) {
    logoutBtn.addEventListener('click', logoutUser);
}

/* ==============================
   🎉 WELCOME MESSAGE (on index.html)
============================== */
document.addEventListener('DOMContentLoaded', () => {
    const userNameDisplay = document.getElementById('userNameDisplay');
    if (user && userNameDisplay) {
        userNameDisplay.textContent = `👤 Logged in as: ${user.name}`;
    }
});
