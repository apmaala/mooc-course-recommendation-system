document.getElementById('searchBtn').addEventListener('click', async () => {
    const jobDesc = document.getElementById('jobDescription').value;
    const maxCost = document.getElementById('maxCost').value;
    const minRating = document.getElementById('minRating').value;

    // Limits fixed to 10 for better UI
    const kAmmount = 10;

    if (!jobDesc.trim()) {
        alert("Please enter a job description!");
        return;
    }

    // UI State
    document.getElementById('loading').classList.remove('hidden');
    document.getElementById('resultsSection').classList.add('hidden');

    try {
        const response = await fetch('http://localhost:8000/recommend', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                job_description: jobDesc,
                max_paid_cost: parseFloat(maxCost),
                k_free: kAmmount,
                k_paid: kAmmount,
                min_rating: parseFloat(minRating)
            })
        });

        const data = await response.json();
        renderResults(data);

    } catch (error) {
        alert("Error fetching recommendations: " + error.message);
    } finally {
        document.getElementById('loading').classList.add('hidden');
    }
});

function renderResults(data) {
    // 1. Render Extracted Skills
    const skillsList = document.getElementById('skillsList');
    skillsList.innerHTML = '';
    if (data.extracted_skills && data.extracted_skills.length > 0) {
        data.extracted_skills.forEach(skill => {
            const tag = document.createElement('div');
            tag.className = 'tag';
            tag.textContent = skill;
            skillsList.appendChild(tag);
        });
    } else {
        skillsList.innerHTML = '<span style="color:var(--text-muted)">No skills extracted. Try adding improved keywords.</span>';
    }

    // 2. Render Courses
    renderCourseList(data.free_courses, 'freeCoursesList', true);
    renderCourseList(data.paid_courses, 'paidCoursesList', false);

    document.getElementById('resultsSection').classList.remove('hidden');
}

function renderCourseList(courses, elementId, isFree) {
    const container = document.getElementById(elementId);
    container.innerHTML = '';

    if (!courses || courses.length === 0) {
        container.innerHTML = '<p style="color:var(--text-muted)">No courses found matching these criteria.</p>';
        return;
    }

    courses.forEach(course => {
        const card = document.createElement('div');
        card.className = 'card';

        const priceClass = isFree ? 'price-free' : 'price-paid';
        const priceText = isFree ? 'FREE' : `$${course.cost.toFixed(2)}`;

        // Skill highlighting
        const skillsText = course.matched_skills.join(', ');

        card.innerHTML = `
            <div class="card-header">
                <div class="course-title">${course.title}</div>
                <div class="score-badge">Matches: ${(course.final_score * 100).toFixed(0)}%</div>
            </div>
            <div class="provider"><strong>Available on:</strong> ${course.provider}</div>
            <div class="meta">
                <div class="${priceClass}">${priceText}</div>
                <div>⭐ ${course.rating.toFixed(1)} <span style="font-size:0.8em; opacity:0.7">(${course.reviews} reviews)</span></div>
            </div>
            <div class="skills-match">
                <strong>Skills Covered:</strong> ${skillsText}
            </div>
            <a href="${course.url}" target="_blank" class="visit-btn">Visit Course ↗</a>
        `;
        container.appendChild(card);
    });
}
