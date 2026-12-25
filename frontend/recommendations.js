
// JOB RECOMMENDATION SYSTEM


const API = "https://jobmarketanalytics-production.up.railway.app";


// GET HTML ELEMENTS
const recommendationForm =
    document.getElementById("recommendationForm");

const recommendationMessage =
    document.getElementById("recommendationMessage");

const recommendationList =
    document.getElementById("recommendationList");



// FORM SUBMISSION
recommendationForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    // Get user inputs
    const skills = document
        .getElementById("skills")
        .value
        .trim();

    const experience = document
        .getElementById("experience")
        .value;

    const role = document
        .getElementById("role")
        .value
        .trim();

    const city = document
        .getElementById("city")
        .value
        .trim();


    // Validate skills
    if (!skills) {

        recommendationMessage.textContent =
            "Please enter at least one skill.";

        return;
    }


    // Show loading message
    recommendationMessage.textContent =
        "Finding the best jobs for your profile...";

    recommendationList.innerHTML = "";


    try {

        // Create API parameters
        const params = new URLSearchParams();

        params.append("skills", skills);
        params.append("experience", experience);
        params.append("limit", "10");

        if (role) {
            params.append("role", role);
        }

        if (city) {
            params.append("city", city);
        }


        // Call FastAPI
        const response = await fetch(
            `${API}/recommendations?${params.toString()}`
        );


        // Handle API errors
        if (!response.ok) {

            const errorData = await response.json();

            throw new Error(
                errorData.detail || "Failed to fetch recommendations."
            );

        }


        // Convert response to JSON
        const data = await response.json();


        // Display recommendations
        displayRecommendations(data);


    } catch (error) {

        console.error("Recommendation Error:", error);

        recommendationMessage.textContent =
            error.message || "Something went wrong. Please try again.";

    }

});


// =====================================
// DISPLAY RECOMMENDED JOBS
// =====================================

function displayRecommendations(data) {

    const jobs = data.recommendations || [];

    recommendationList.innerHTML = "";


    // Check if recommendations exist
    if (jobs.length === 0) {

        recommendationMessage.textContent =
            "No matching jobs found. Try changing your skills or preferences.";

        return;
    }


    // Display total recommendations
    recommendationMessage.textContent =
        `${jobs.length} recommended jobs found out of ${data.total_jobs_analyzed} analyzed jobs.`;


    // Create job cards
    jobs.forEach(job => {

        const card = document.createElement("div");

        card.className = "recommendation-card";


        // Matched skills
        const matchedSkills = job.matched_skills || [];

        const skillsContainer = document.createElement("div");

        skillsContainer.className = "matched-skills";

        const skillsTitle = document.createElement("strong");

        skillsTitle.textContent = "Matched Skills: ";

        skillsContainer.appendChild(skillsTitle);


        if (matchedSkills.length > 0) {

            matchedSkills.forEach(skill => {

                const skillTag = document.createElement("span");

                skillTag.textContent = skill;

                skillsContainer.appendChild(skillTag);

            });

        } else {

            skillsContainer.appendChild(
                document.createTextNode("No matching skills")
            );

        }


        // Job title
        const title = document.createElement("h3");

        title.textContent = job.job_title || "Job Title";


        // Company
        const company = createInfo(
            "Company",
            job.company
        );


        // Role
        const role = createInfo(
            "Role",
            job.role_category
        );


        // Location
        const location = createInfo(
            "Location",
            job.location
        );


        // Experience
        const experience = createInfo(
            "Experience",
            `${job.experience_min_yrs ?? "N/A"} - ${job.experience_max_yrs ?? "N/A"} years`
        );


        // Salary
        const salary = createInfo(
            "Salary",
            `${job.salary_min_lpa ?? "N/A"} - ${job.salary_max_lpa ?? "N/A"} LPA`
        );


        // Work mode
        const workMode = createInfo(
            "Work Mode",
            job.work_mode
        );


        // Match percentage
        const match = document.createElement("p");

        match.className = "match-score";

        const percentage = Number(job.match_percentage);

        match.textContent =
            `Match Score: ${Number.isFinite(percentage) ? percentage.toFixed(2) : "0.00"}%`;


        // View details button
        const detailsButton = document.createElement("a");

        detailsButton.className = "view-job-btn";

        detailsButton.textContent = "View Details";

        detailsButton.href =
            `job-details.html?id=${encodeURIComponent(job.job_id)}`;


        // Add all elements to card
        card.appendChild(title);

        card.appendChild(company);

        card.appendChild(role);

        card.appendChild(location);

        card.appendChild(experience);

        card.appendChild(salary);

        card.appendChild(workMode);

        card.appendChild(match);

        card.appendChild(skillsContainer);

        card.appendChild(detailsButton);


        recommendationList.appendChild(card);

    });

}


// CREATE JOB INFORMATION
function createInfo(label, value) {

    const paragraph = document.createElement("p");

    const strong = document.createElement("strong");

    strong.textContent = `${label}: `;

    paragraph.appendChild(strong);

    paragraph.appendChild(
        document.createTextNode(
            value === null || value === undefined || value === ""
                ? "Not Available"
                : String(value)
        )
    );

    return paragraph;

}
