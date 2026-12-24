
import pandas as pd

from pathlib import Path
from database import SessionLocal
from models import Job, Skill, JobSkill



# Load dataset
BASE_DIR = Path(__file__).resolve().parent.parent

csv_path = BASE_DIR / "dataset" / "processed" / "ml_jobs.csv"

df = pd.read_csv(csv_path, dtype={"job_id": "string"})

db = SessionLocal()

csv_ids = set(
    df["job_id"].dropna().astype(str).str.strip()
)

db_ids = {
    str(job_id).strip()
    for (job_id,) in db.query(Job.job_id).all()
}

print("\nCSV unique IDs:", len(csv_ids))
print("Database unique IDs:", len(db_ids))
print("Matching IDs:", len(csv_ids.intersection(db_ids)))

print("\nSample CSV IDs:", list(csv_ids)[:5])
print("Sample DB IDs:", list(db_ids)[:5])

csv_ids = set(
    df["job_id"].dropna().astype(str).str.strip()
)

db_ids = {
    str(job_id).strip()
    for (job_id,) in db.query(Job.job_id).all()
}

print("\nCSV unique IDs:", len(csv_ids))
print("Database unique IDs:", len(db_ids))
print("Matching IDs:", len(csv_ids.intersection(db_ids)))

print("\nSample CSV IDs:", list(csv_ids)[:5])
print("Sample DB IDs:", list(db_ids)[:5])

print("Importer CSV rows:", len(df))

print("\nMissing skills:")
print(df["skills_required"].isna().sum())

print("\nUnavailable skills:")
print(
    df["skills_required"].astype(str)
    .str.strip()
    .str.lower()
    .eq("not available").sum()
)

print("\nFirst 10 skills:")
print(df["skills_required"].head(10).to_list())
try:
    # Cache existing skills
    skill_cache = {
        skill.skill_name.lower(): skill
        for skill in db.query(Skill).all()
    }

    # Cache existing job-skill relationships
    existing_links = {
        (link.job_id, link.skill_id)
        for link in db.query(JobSkill).all()
    }

    new_skills = 0
    new_links = 0
    skipped_jobs = 0

    for _, row in df.iterrows():

        job_id = row.get("job_id")
        skills_text = row.get("skills_required")

        if pd.isna(job_id) or pd.isna(skills_text):
            skipped_jobs += 1
            continue

        if str(skills_text).strip().lower() in [
            "", "not available", "nan", "none"
        ]:
            skipped_jobs += 1
            continue

        # Find corresponding job in MySQL
        job = db.query(Job).filter(
            Job.job_id == str(job_id).strip()
        ).first()

        if job is None:
            skipped_jobs += 1
            continue

        # Split comma-separated skills
        skill_names = [
            item.strip()
            for item in str(skills_text).split(",")
            if item.strip()
        ]

        # Remove unavailable values and duplicates
        cleaned_skills = {}

        for name in skill_names:
            if name.lower() in [
                "not available", "nan", "none"
            ]:
                continue

            cleaned_skills[name.lower()] = name

        for key, name in cleaned_skills.items():

            # Reuse existing skill or create a new one
            skill = skill_cache.get(key)

            if skill is None:
                skill = Skill(skill_name=name)
                db.add(skill)
                db.flush()

                skill_cache[key] = skill
                new_skills += 1

            # Create job-skill relationship
            relationship = (job.id, skill.id)

            if relationship not in existing_links:

                db.add(
                    JobSkill(
                        job_id=job.id,
                        skill_id=skill.id
                    )
                )

                existing_links.add(relationship)
                new_links += 1

    db.commit()

    print("SKILL IMPORT COMPLETED")
    print("New Skills:", new_skills)
    print("New Job-Skill Relationships:", new_links)
    print("Skipped Jobs:", skipped_jobs)

except Exception as error:
    db.rollback()
    print("Import failed:", error)

finally:
    db.close()
