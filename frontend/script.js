
// 1. API CONFIGURATION

const API_BASE = "https://jobmarketanalytics-production.up.railway.app";

const PALETTE = [
    "#6d28d9",
    "#be185d",
    "#0f766e",
    "#f59e0b",
    "#0369a1",
    "#dc2626",
    "#4d7c0f"
];


// 2. CHART INSTANCES

window.salaryChartInstance = null;
window.locationChartInstance = null;
window.workModeChartInstance = null;
window.skillsChartInstance = null;


// 3. API FETCH FUNCTION

async function fetchAPI(endpoint) {

    const response = await fetch(`${API_BASE}${endpoint}`);

    if (!response.ok) {
        throw new Error(
            `API Error ${response.status}: ${endpoint}`
        );
    }

    return await response.json();
}


// ==========================================
// 4. OVERVIEW ANALYTICS
// ==========================================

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


// ==========================================
// 5. SALARY BY JOB ROLE
// ==========================================

async function loadSalary() {

    try {

        const data = await fetchAPI("/analytics/salary");

        const canvas = document.getElementById("salaryChart");

        if (!canvas) {
            throw new Error("salaryChart canvas not found in HTML");
        }

        if (window.salaryChartInstance) {
            window.salaryChartInstance.destroy();
        }

        window.salaryChartInstance = new Chart(canvas, {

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


// ==========================================
// 6. LOCATION ANALYTICS
// ==========================================

async function loadLocations() {

    try {

        const data = await fetchAPI("/analytics/locations");

        const canvas = document.getElementById("locationChart");

        if (!canvas) {
            throw new Error("locationChart canvas not found in HTML");
        }

        if (window.locationChartInstance) {
            window.locationChartInstance.destroy();
        }

        window.locationChartInstance = new Chart(canvas, {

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


// ==========================================
// 7. WORK MODE DISTRIBUTION
// ==========================================

async function loadWorkMode() {

    try {

        const data = await fetchAPI("/analytics/work-mode");

        const canvas = document.getElementById("workModeChart");

        if (!canvas) {
            throw new Error("workModeChart canvas not found in HTML");
        }

        if (window.workModeChartInstance) {
            window.workModeChartInstance.destroy();
        }

        window.workModeChartInstance = new Chart(canvas, {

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


// ==========================================
// 8. TOP SKILLS ANALYTICS
// ==========================================

async function loadSkills() {

    try {

        const data = await fetchAPI("/analytics/skills?limit=15");

        const canvas = document.getElementById("skillsChart");

        if (!canvas) {
            throw new Error("skillsChart canvas not found in HTML");
        }

        if (window.skillsChartInstance) {
            window.skillsChartInstance.destroy();
        }

        window.skillsChartInstance = new Chart(canvas, {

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


// ==========================================
// 9. LOAD COMPLETE DASHBOARD
// ==========================================

async function loadDashboard() {

    console.log("Loading Job Market Analytics Dashboard...");

    if (typeof Chart === "undefined") {

        console.error(
            "Chart.js is not loaded. Check Chart.js CDN in index.html."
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


// ==========================================
// 10. INITIALIZE DASHBOARD
// ==========================================

document.addEventListener("DOMContentLoaded", function () {

    loadDashboard();

});
