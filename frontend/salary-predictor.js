
window.PREDICTION_API = "https://jobmarketanalytics-production.up.railway.app";

document.addEventListener("DOMContentLoaded", function () {

    const form = document.getElementById("salaryForm");

    if (!form) {
        console.warn("Salary prediction form not found on this page.");
        return;
    }

    form.addEventListener("submit", async function(event) {

    event.preventDefault();

    const resultBox = document.getElementById("predictionResult");
    const salaryOutput = document.getElementById("predictedSalary");
    const errorOutput = document.getElementById("predictionError");

    // Clear previous results
    resultBox.style.display = "none";
    errorOutput.textContent = "";

    // Collect form values
    const minExperience = Number(
        document.getElementById("experience_min_yrs").value
    );

    const maxExperience = Number(
        document.getElementById("experience_max_yrs").value
    );

    // Validate experience
    if (minExperience > maxExperience) {
        errorOutput.textContent =
            "Minimum experience cannot exceed maximum experience.";
        return;
    }

    // Prepare API request
    const inputData = {
        role_category: document.getElementById("role_category").value,
        experience_min_yrs: minExperience,
        experience_max_yrs: maxExperience,
        scraped_city: document.getElementById("scraped_city").value,
        work_mode: document.getElementById("work_mode").value,
        company_size_bucket: document.getElementById("company_size_bucket").value
    };

    const predictButton = document.querySelector(".predict-button");

    predictButton.disabled = true;
    predictButton.textContent = "Predicting...";

    try {

        const response = await fetch(
            `${PREDICTION_API}/predict`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(inputData)
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || "Salary prediction failed."
            );
        }

        // Display prediction
        salaryOutput.textContent =
            `₹${Number(data.predicted_salary_lpa).toFixed(2)} LPA`;

        resultBox.style.display = "block";

        console.log("Salary prediction:", data);

    } catch (error) {

        console.error("Prediction error:", error);

        errorOutput.textContent =
            error.message || "Unable to predict salary.";

    } finally {

        predictButton.disabled = false;
        predictButton.textContent = "Predict Salary";

    }

    }); 

});