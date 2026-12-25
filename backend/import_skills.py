
import pandas as pd
from pathlib import Path

from database import SessionLocal
from models import Job, Skill, JobSkill


# Locate dataset
BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "dataset" / "processed" / "ml_jobs.csv"

df = pd.read_csv(CSV_PATH, dtype={"job_id": "string"})

print("Total CSV records:", len(df))


def normalize_skill(name):
    return " ".join(str(name).strip().split()).casefold()


db = SessionLocal()

# Avoid unnecessary refresh queries after commits
db.expire_on_commit = False


try:
    # 1. Load all jobs once
    job_map = {
        str(job.job_id).strip(): job.id
        for job in db.query(Job).all()
    }

    print("Jobs loaded:", len(job_map))

    # 2. Load existing skills once
    skill_cache = {
        normalize_skill(skill.skill_name): skill
        for skill in db.query(Skill).all()
    }

    print("Existing skills:", len(skill_cache))

    # 3. Load existing relationships once
    existing_links = {
        (link.job_id, link.skill_id)
        for link in db.query(JobSkill).all()
    }

    print("Existing relationships:", len(existing_links))

    new_skills = 0
    new_links = 0
    skipped_jobs = 0
    processed_jobs = 0

    # 4. Process CSV
    for _, row in df.iterrows():

        job_id = row.get("job_id")
        skills_text = row.get("skills_required")

        if pd.isna(job_id) or pd.isna(skills_text):
            skipped_jobs += 1
            continue

        job_id = str(job_id).strip()
        skills_text = str(skills_text).strip()

        if skills_text.lower() in [
            "", "not available", "nan", "none"
        ]:
            skipped_jobs += 1
            continue

        # Find job from memory instead of querying MySQL
        job_db_id = job_map.get(job_id)

        if job_db_id is None:
            skipped_jobs += 1
            continue

        # Extract unique skills
        cleaned_skills = {}

        for name in skills_text.split(","):

            name = " ".join(name.strip().split())

            if not name or name.casefold() in [
                "not available", "nan", "none"
            ]:
                continue

            key = normalize_skill(name)
            cleaned_skills[key] = name

        # Create skills and relationships
        for key, name in cleaned_skills.items():

            skill = skill_cache.get(key)

            if skill is None:

                skill = Skill(skill_name=name)

                db.add(skill)
                db.flush()

                skill_cache[key] = skill
                new_skills += 1

            relationship = (job_db_id, skill.id)

            if relationship not in existing_links:

                db.add(
                    JobSkill(
                        job_id=job_db_id,
                        skill_id=skill.id
                    )
                )

                existing_links.add(relationship)
                new_links += 1

        processed_jobs += 1

        # Commit every 250 processed jobs
        if processed_jobs % 250 == 0:

            db.commit()

            print(
                f"Processed jobs: {processed_jobs}/{len(df)} "
                f"| New skills: {new_skills} "
                f"| New relationships: {new_links}"
            )

    # Final commit
    db.commit()

    # 5. Final database counts
    total_skills = db.query(Skill).count()
    total_links = db.query(JobSkill).count()

    print("\n========== SKILL IMPORT COMPLETED ==========")
    print("Processed jobs:", processed_jobs)
    print("New Skills:", new_skills)
    print("New Job-Skill Relationships:", new_links)
    print("Skipped Jobs:", skipped_jobs)
    print("Total Skills in Database:", total_skills)
    print("Total Job-Skill Relationships:", total_links)
    print("============================================")

except Exception as error:

    db.rollback()

    print("\nSKILL IMPORT FAILED:", error)

    raise
finally:
    db.close()
