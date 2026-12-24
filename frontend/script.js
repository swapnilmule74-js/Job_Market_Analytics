
window.API = "http://127.0.0.1:8000";

const PALETTE = ["#6d28d9","#be185d","#0f766e","#f59e0b","#0369a1","#dc2626","#4d7c0f"];

// Chart instances
window.salaryChartInstance = null;
window.locationChartInstance = null;
window.workModeChartInstance = null;
window.skillsChartInstance = null;


async function fetchAPI(endpoint) {
    const response = await fetch(`${API}${endpoint}`);

    if (!response.ok) {
        throw new Error(
            `API Error ${response.status}: ${endpoint}`
        );
    }

    return await response.json();
}




async function loadOverview() {
    try {
        const data = await fetchAPI("/analytics/overview");

        document.getElementById("totalJobs").textContent =
            Number(data.total_jobs).toLocaleString("en-IN");

        document.getElementById("totalCompanies").textContent =
            Number(data.total_companies).toLocaleString("en-IN");

        document.getElementById("totalLocations").textContent =
            Number(data.total_locations).toLocaleString("en-IN");

        document.getElementById("averageSalary").textContent =
            `₹${Number(data.average_salary_lpa).toFixed(2)} LPA`;

        console.log("Overview loaded successfully:", data);

    } catch (error) {
        console.error("Overview loading error:", error);
    }
}


// 2. SALARY BY JOB ROLE
async function loadSalary() {
    try {
        const data = await fetchAPI("/analytics/salary");

        const canvas = document.getElementById("salaryChart");

        if (!canvas) {
            throw new Error("salaryChart canvas not found in HTML");
        }

        if (salaryChartInstance) {
            salaryChartInstance.destroy();
        }

        salaryChartInstance = new Chart(canvas, {
            type: "bar",

            data: {
                labels: data.map(item => item.role),

                datasets: [{
                    label: "Average Salary (LPA)",
                    data: data.map(item =>
                        Number(item.average_salary_lpa)
                    ),
                    backgroundColor: PALETTE,
                    borderWidth: 1
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: "Salary (LPA)"
                        }
                    }
                }
            }
        });

        console.log("Salary chart loaded:", data);

    } catch (error) {
        console.error("Salary chart error:", error);
    }
}



// 3. LOCATION ANALYTICS
async function loadLocations() {
    try {
        const data = await fetchAPI("/analytics/locations");

        const canvas = document.getElementById("locationChart");

        if (!canvas) {
            throw new Error("locationChart canvas not found in HTML");
        }

        if (locationChartInstance) {
            locationChartInstance.destroy();
        }

        locationChartInstance = new Chart(canvas, {
            type: "bar",

            data: {
                labels: data.map(item => item.location),

                datasets: [{
                    label: "Number of Jobs",
                    data: data.map(item =>
                        Number(item.job_count)
                    ),
                    backgroundColor: PALETTE,
                    borderWidth: 1
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: "y",

                scales: {
                    x: {
                        beginAtZero: true
                    }
                }
            }
        });

        console.log("Location chart loaded:", data);

    } catch (error) {
        console.error("Location chart error:", error);
    }
}



// 4. WORK MODE DISTRIBUTION
async function loadWorkMode() {
    try {
        const data = await fetchAPI("/analytics/work-mode");

        const canvas = document.getElementById("workModeChart");

        if (!canvas) {
            throw new Error("workModeChart canvas not found in HTML");
        }

        if (workModeChartInstance) {
            workModeChartInstance.destroy();
        }

        workModeChartInstance = new Chart(canvas, {
            type: "doughnut",

            data: {
                labels: data.map(item => item.work_mode),

                datasets: [{
                    label: "Number of Jobs",
                    data: data.map(item =>
                        Number(item.job_count)
                    ),
                    backgroundColor: PALETTE,
                    borderWidth: 1
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false
            }
        });

        console.log("Work mode chart loaded:", data);

    } catch (error) {
        console.error("Work mode chart error:", error);
    }
}


// 5. TOP SKILLS ANALYTICS
async function loadSkills() {
    try {
        const data = await fetchAPI("/analytics/skills?limit=15");

        const canvas = document.getElementById("skillsChart");

        if (!canvas) {
            throw new Error("skillsChart canvas not found in HTML");
        }

        if (skillsChartInstance) {
            skillsChartInstance.destroy();
        }

        skillsChartInstance = new Chart(canvas, {
            type: "bar",

            data: {
                labels: data.map(item => item.skill),

                datasets: [{
                    label: "Jobs Requiring Skill",
                    data: data.map(item =>
                        Number(item.job_count)
                    ),
                    backgroundColor: PALETTE,
                    borderWidth: 1
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: "y",

                scales: {
                    x: {
                        beginAtZero: true
                    }
                }
            }
        });

        console.log("Skills chart loaded:", data);

    } catch (error) {
        console.error("Skills chart error:", error);
    }
}


// 6. LOAD COMPLETE DASHBOARD
async function loadDashboard() {
    console.log("Loading Job Market Analytics Dashboard...");

    if (typeof Chart === "undefined") {
        console.error(
            "Chart.js is not loaded. Check the Chart.js CDN script in index.html."
        );
        return;
    }

    await Promise.allSettled([
        loadOverview(),
        loadSalary(),
        loadLocations(),
        loadWorkMode(),
        loadSkills()
    ]);

    console.log("Dashboard loading process completed.");
}


// 7. INITIALIZE DASHBOARD


document.addEventListener("DOMContentLoaded", function () {
    loadDashboard();
});
