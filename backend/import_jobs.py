
import pandas as pd
from pathlib import Path

from database import SessionLocal
from models import Job, Company


# Locate dataset
BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "dataset" / "processed" / "ml_jobs.csv"

# Load CSV
df = pd.read_csv(CSV_PATH, dtype={"job_id": "string"})

print("Total CSV records:", len(df))

db = SessionLocal()


# Clean text values
def clean_text(value):
    if pd.isna(value):
        return None

    value = str(value).strip()

    if not value or value.lower() in ["nan", "none"]:
        return None

    return value


# Clean numeric values
def clean_float(value):
    if pd.isna(value):
        return None

    value = str(value).strip()

    if value.lower() in ["", "nan", "none"]:
        return None

    return float(value)


# Normalize company names to avoid duplicate entries
def normalize_company(name):
    return " ".join(str(name).strip().split()).casefold()


try:

    # Cache existing companies using normalized names
    company_cache = {
        normalize_company(company.company_name): company
        for company in db.query(Company).all()
        if company.company_name
    }

    # Cache existing job IDs
    existing_jobs = {
        str(job_id).strip()
        for (job_id,) in db.query(Job.job_id).all()
    }

    new_companies = 0
    new_jobs = 0
    skipped_jobs = 0

    # Process CSV records
    for _, row in df.iterrows():

        job_id = clean_text(row.get("job_id"))

        # Skip missing or already imported jobs
        if not job_id or job_id in existing_jobs:
            skipped_jobs += 1
            continue

        # Find or create company
        company_name = clean_text(row.get("company_name"))

        company_key = (
            normalize_company(company_name)
            if company_name
            else None
        )

        company = (
            company_cache.get(company_key)
            if company_key
            else None
        )

        if company_name and company is None:

            company = Company(
                company_name=company_name,
                company_rating=clean_float(row.get("company_rating")),
                company_size=clean_text(row.get("company_size_bucket"))
            )

            db.add(company)
            db.flush()

            # Store using normalized key
            company_cache[company_key] = company

            new_companies += 1

        # Create job record
        job = Job(
            job_id=job_id,
            job_title=clean_text(row.get("job_title")),
            role_category=clean_text(row.get("role_category")),
            location=clean_text(row.get("location")),
            experience_min_yrs=clean_float(row.get("experience_min_yrs")),
            experience_max_yrs=clean_float(row.get("experience_max_yrs")),
            salary_min_lpa=clean_float(row.get("salary_min_lpa")),
            salary_max_lpa=clean_float(row.get("salary_max_lpa")),
            salary_midpoint_lpa=clean_float(row.get("salary_midpoint_lpa")),
            work_mode=clean_text(row.get("work_mode")),
            job_description=clean_text(row.get("job_description")),
            company_id=company.id if company else None
        )

        db.add(job)

        # Track imported job ID
        existing_jobs.add(job_id)
        new_jobs += 1

        # Commit every 500 new jobs
        if new_jobs % 500 == 0:
            db.commit()
            print("Imported jobs:", new_jobs)

    # Commit remaining records
    db.commit()

    print("\n========== JOB IMPORT COMPLETED ==========")
    print("New companies:", new_companies)
    print("New jobs:", new_jobs)
    print("Skipped jobs:", skipped_jobs)
    print("Total jobs in database:", len(existing_jobs))
    print("==========================================")

except Exception as error:

    db.rollback()

    print("\nJOB IMPORT FAILED")
    print("Error:", error)

    raise

finally:
    db.close()
