import pandas as pd

from database import SessionLocal
from models import Job, Company

# Load CSV dataset
df = pd.read_csv("../dataset/processed/ml_jobs.csv")

db = SessionLocal()

try:
    for _, row in df.iterrows():

        # Find or create company
        company_name = row.get("company_name")

        company = None

        if pd.notna(company_name):
            company = db.query(Company).filter(
                Company.company_name == str(company_name)
            ).first()

            if company is None:
                company = Company(
                    company_name=str(company_name),
                    company_rating=(
                        float(row["company_rating"])
                        if pd.notna(row.get("company_rating"))
                        else None
                    ),
                    company_size=(
                        str(row["company_size_bucket"])
                        if pd.notna(row.get("company_size_bucket"))
                        else None
                    )
                )

                db.add(company)
                db.flush()

        # Create job
        job = Job(
            job_id=str(row["job_id"]),
            job_title=row.get("job_title"),
            role_category=row.get("role_category"),
            location=row.get("location"),
            experience_min_yrs=row.get("experience_min_yrs"),
            experience_max_yrs=row.get("experience_max_yrs"),
            salary_min_lpa=row.get("salary_min_lpa"),
            salary_max_lpa=row.get("salary_max_lpa"),
            salary_midpoint_lpa=row.get("salary_midpoint_lpa"),
            work_mode=row.get("work_mode"),
            job_description=row.get("job_description"),
            company_id=company.id if company else None
        )

        db.add(job)

    db.commit()

    print("Job dataset imported successfully!")

except Exception as e:
    db.rollback()
    print("Import failed:", e)

finally:
    db.close()