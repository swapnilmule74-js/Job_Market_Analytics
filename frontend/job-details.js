
const API = "https://jobmarketanalytics-production.up.railway.app";



async function loadJobDetails() {

    const params = new URLSearchParams(
        window.location.search
    );

    const jobId = params.get("id");

    const titleElement =
        document.getElementById("jobTitle");

    if (!jobId) {

        titleElement.textContent = "Job ID missing";

        return;
    }

    try {

        const response = await fetch(
            `${API}/jobs/${encodeURIComponent(jobId)}`
        );

        if (!response.ok) {

            throw new Error("Job not found");

        }

        const job = await response.json();

        // Job Title
        titleElement.textContent =
            job.job_title || "Untitled Job";


        // JOB INFORMATION
        const information = [

            `Job ID: ${job.job_id}`,

            `Company: ${job.company || "Not specified"}`,

            `Role: ${job.role_category || "Not specified"}`,

            `Location: ${job.location || "Not specified"}`,

            `Experience: ${job.experience_min_yrs ?? "?"} - ${job.experience_max_yrs ?? "?"} years`,

            `Minimum Salary: ${job.salary_min_lpa ?? "Not disclosed"} LPA`,

            `Maximum Salary: ${job.salary_max_lpa ?? "Not disclosed"} LPA`,

            `Average Salary: ${job.salary_midpoint_lpa ?? "Not available"} LPA`,

            `Work Mode: ${job.work_mode || "Not specified"}`,

            `Company Rating: ${job.company_rating ?? "Not available"}`

        ];

        const informationContainer =
            document.getElementById("jobInformation");

        informationContainer.replaceChildren();

        information.forEach(item => {

            const p = document.createElement("p");

            p.textContent = item;

            informationContainer.appendChild(p);

        });


        // JOB DESCRIPTION
        document.getElementById("jobDescription").textContent =

            job.job_description ||
            "Job description not available.";


        // REQUIRED SKILLS
        const skillsContainer =
            document.getElementById("jobSkills");

        skillsContainer.replaceChildren();

        if (
            Array.isArray(job.required_skills) &&
            job.required_skills.length > 0
        ) {

            job.required_skills.forEach(skill => {

                const tag = document.createElement("span");

                tag.className = "skill-tag";

                tag.textContent = skill;

                skillsContainer.appendChild(tag);

            });

        } else {

            skillsContainer.textContent =
                "No skills information available.";

        }


       
        // ORIGINAL JOB URL
    
        if (job.job_url) {

            const link =
                document.getElementById("originalJobLink");

            link.href = job.job_url;

            link.hidden = false;

        }

    } catch (error) {

        console.error("Job details error:", error);

        titleElement.textContent =
            "Unable to load job details.";

        document.getElementById("jobDescription").textContent =
            "Please check your backend server and job ID.";

    }

}



// INITIAL LOAD
loadJobDetails();
