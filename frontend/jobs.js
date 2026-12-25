

const API = "https://jobmarketanalytics-production.up.railway.app";

let currentPage = 1;
const limit = 10;



// LOAD JOBS


async function loadJobs() {

    const search = document.getElementById("search").value.trim();
    const city = document.getElementById("city").value.trim();
    const role = document.getElementById("role").value.trim();

    const params = new URLSearchParams({
        page: currentPage,
        limit: limit
    });

    if (search) {
        params.append("search", search);
    }

    if (city) {
        params.append("city", city);
    }

    if (role) {
        params.append("role", role);
    }

    const jobList = document.getElementById("jobList");

    jobList.textContent = "Loading jobs...";

    try {

        const response = await fetch(
            `${API}/jobs?${params.toString()}`
        );

        if (!response.ok) {
            throw new Error("Failed to fetch jobs");
        }

        const data = await response.json();

        document.getElementById("jobCount").textContent =
            `Total matching jobs: ${data.total_jobs}`;

        document.getElementById("pageInfo").textContent =
            `Page ${currentPage}`;

        jobList.replaceChildren();

        if (data.results.length === 0) {

            jobList.textContent = "No jobs found.";

        }

        // Display each job
        data.results.forEach(job => {

            const card = document.createElement("div");

            card.className = "job-card";

            // Job title
            const title = document.createElement("h3");

            title.textContent =
                job.job_title || "Untitled Job";

            card.appendChild(title);

            // Job information
            const details = [

                `Company: ${job.company || "Not specified"}`,

                `Role: ${job.role_category || "Not specified"}`,

                `Location: ${job.location || "Not specified"}`,

                `Experience: ${job.experience_min_yrs ?? "?"} - ${job.experience_max_yrs ?? "?"} years`,

                `Salary: ${job.salary_min_lpa ?? "Not disclosed"} - ${job.salary_max_lpa ?? "Not disclosed"} LPA`,

                `Work Mode: ${job.work_mode || "Not specified"}`

            ];

            details.forEach(detail => {

                const p = document.createElement("p");

                p.textContent = detail;

                card.appendChild(p);

            });

            // View Details Button
            const detailsButton =
                document.createElement("button");

            detailsButton.textContent = "View Details";

            detailsButton.addEventListener("click", () => {

                window.location.href =
                    `job-details.html?id=${encodeURIComponent(job.job_id)}`;

            });

            card.appendChild(detailsButton);

            jobList.appendChild(card);

        });

        // Pagination buttons
        document.getElementById("prevBtn").disabled =
            currentPage === 1;

        document.getElementById("nextBtn").disabled =
            currentPage * limit >= data.total_jobs;

    } catch (error) {

        console.error("Job loading error:", error);

        jobList.textContent =
            "Unable to load jobs. Check your backend server.";

        document.getElementById("jobCount").textContent =
            "Could not retrieve job count.";

        document.getElementById("prevBtn").disabled = true;

        document.getElementById("nextBtn").disabled = true;

    }

}


// =====================================
// SEARCH JOBS
// =====================================

function searchJobs() {

    currentPage = 1;

    loadJobs();

}


// =====================================
// RESET FILTERS
// =====================================

function resetFilters() {

    document.getElementById("search").value = "";

    document.getElementById("city").value = "";

    document.getElementById("role").value = "";

    currentPage = 1;

    loadJobs();

}




function changePage(direction) {

    const nextPage = currentPage + direction;

    if (nextPage < 1) {
        return;
    }

    currentPage = nextPage;

    loadJobs();

}




loadJobs();
