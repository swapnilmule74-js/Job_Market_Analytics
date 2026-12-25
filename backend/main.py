from fastapi import FastAPI, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from schemas import SalaryPredictionInput
from sqlalchemy.orm import Session

from database import SessionLocal, Base, engine

from models import (
    User,
    Company,
    Job,
    Skill,
    JobSkill,
    Prediction
)
import joblib
import pandas as pd


from sqlalchemy import func, distinct


from fastapi import HTTPException


# Create database tables if they do not exist
Base.metadata.create_all(bind=engine)



app = FastAPI(
    title="Job Market Analytics API",
    description="Salary Predication API",
    version="1.0"
)

# Enable frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Load ML Model

model = joblib.load("../machine_learning/models/salary_model.pkl")
preprocessor = joblib.load("../machine_learning/models/preprocessor.pkl")


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

@app.get("/jobs")
def get_jobs(
    search: str = None,
    city: str = None,
    role: str = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):

    query = db.query(Job)

    # Search by job title
    if search:
        query = query.filter(
            Job.job_title.ilike(f"%{search}%")
        )

    # Filter by city
    if city:
        query = query.filter(
            Job.location.ilike(f"%{city}%")
        )

    # Filter by job role
    if role:
        query = query.filter(
            Job.role_category.ilike(f"%{role}%")
        )

    # Total matching records
    total_jobs = query.count()

    # Pagination
    jobs = (
        query
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    results = []

    for job in jobs:
        results.append({
            "job_id": job.job_id,
            "job_title": job.job_title,
            "role_category": job.role_category,
            "location": job.location,
            "experience_min_yrs": job.experience_min_yrs,
            "experience_max_yrs": job.experience_max_yrs,
            "salary_min_lpa": job.salary_min_lpa,
            "salary_max_lpa": job.salary_max_lpa,
            "work_mode": job.work_mode,
            "company": (
                job.company.company_name
                if job.company else None
            )
        })

    return {
        "total_jobs": total_jobs,
        "page": page,
        "limit": limit,
        "results": results
    }


@app.get("/jobs/{job_id}")
def get_job_details(
    job_id: str,
    db: Session = Depends(get_db)
):
    job = db.query(Job).filter(
        Job.job_id == job_id
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    skill_rows = (
      db.query(Skill.skill_name)
      .join(JobSkill, Skill.id == JobSkill.skill_id)
      .filter(JobSkill.job_id == job.id)
      .all()
    )

    required_skills = [row[0] for row in skill_rows]


    return {
        "job_id": job.job_id,
        "job_title": job.job_title,
        "role_category": job.role_category,
        "location": job.location,
        "experience_min_yrs": job.experience_min_yrs,
        "experience_max_yrs": job.experience_max_yrs,
        "salary_min_lpa": job.salary_min_lpa,
        "salary_max_lpa": job.salary_max_lpa,
        "salary_midpoint_lpa": job.salary_midpoint_lpa,
        "work_mode": job.work_mode,
        "job_description": job.job_description,
        "company": job.company.company_name if job.company else None,
        "company_rating": job.company.company_rating if job.company else None,
        "required_skills": required_skills
    }


@app.get("/analytics/skills")
def skill_analytics(
    limit: int = Query(15, ge=1, le=100),
    db: Session = Depends(get_db)
):

    results = db.query(
        Skill.skill_name,
        func.count(
            distinct(JobSkill.job_id)
        ).label("job_count")
    ).join(
        JobSkill,
        Skill.id == JobSkill.skill_id
    ).group_by(
        Skill.id,
        Skill.skill_name
    ).order_by(
        func.count(
            distinct(JobSkill.job_id)
        ).desc()
    ).limit(limit).all()

    return [
        {
            "skill": row.skill_name,
            "job_count": row.job_count
        }
        for row in results
    ]


@app.get("/analytics/skills/by-role")
def skills_by_role(
    role: str,
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):

    results = db.query(
        Skill.skill_name,
        func.count(
            distinct(JobSkill.job_id)
        ).label("job_count")
    ).join(
        JobSkill,
        Skill.id == JobSkill.skill_id
    ).join(
        Job,
        Job.id == JobSkill.job_id
    ).filter(
        Job.role_category.ilike(f"%{role}%")
    ).group_by(
        Skill.id,
        Skill.skill_name
    ).order_by(
        func.count(
            distinct(JobSkill.job_id)
        ).desc()
    ).limit(limit).all()

    return [
        {
            "skill": row.skill_name,
            "job_count": row.job_count
        }
        for row in results
    ]

@app.get("/analytics/overview")
def analytics_overview(db: Session = Depends(get_db)):

    total_jobs = db.query(func.count(Job.id)).scalar() or 0

    total_companies = db.query(
        func.count(distinct(Job.company_id))
    ).scalar() or 0

    total_locations = db.query(
        func.count(distinct(Job.location))
    ).scalar() or 0

    average_salary = db.query(
        func.avg(Job.salary_midpoint_lpa)
    ).scalar()

    return {
        "total_jobs": total_jobs,
        "total_companies": total_companies,
        "total_locations": total_locations,
        "average_salary_lpa": round(float(average_salary), 2)
            if average_salary is not None else 0
    }


@app.get("/analytics/salary")
def salary_analytics(db: Session = Depends(get_db)):

    results = db.query(
        Job.role_category,
        func.avg(Job.salary_midpoint_lpa).label("average_salary"),
        func.count(Job.id).label("job_count")
    ).filter(
        Job.salary_midpoint_lpa > 0,
        Job.role_category.isnot(None)
    ).group_by(
        Job.role_category
    ).order_by(
        func.avg(Job.salary_midpoint_lpa).desc()
    ).all()

    return [
        {
            "role": row.role_category,
            "average_salary_lpa": round(float(row.average_salary), 2),
            "job_count": row.job_count
        }
        for row in results
    ]


@app.get("/analytics/work-mode")
def work_mode_analytics(db: Session = Depends(get_db)):

    results = db.query(
        Job.work_mode,
        func.count(Job.id).label("job_count")
    ).filter(
        Job.work_mode.isnot(None)
    ).group_by(
        Job.work_mode
    ).all()

    return [
        {
            "work_mode": row.work_mode,
            "job_count": row.job_count
        }
        for row in results
    ]


# LOCATION ANALYTICS
@app.get("/analytics/locations")
def get_location_analytics(db: Session = Depends(get_db)):

    results = (
        db.query(
            Job.location,
            func.count(Job.id).label("job_count")
        )
        .filter(
            Job.location.isnot(None),
            Job.location != ""
        )
        .group_by(Job.location)
        .order_by(func.count(Job.id).desc())
        .limit(10)
        .all()
    )

    return [
        {
            "location": row.location,
            "job_count": row.job_count
        }
        for row in results
    ]


# JOB RECOMMENDATION SYSTEM
@app.get("/recommendations")
def recommend_jobs(
    skills: str = Query(..., min_length=1),
    experience: float = Query(0, ge=0),
    role: str = None,
    city: str = None,
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):

    # Convert user skills into a normalized list
    user_skills = {
        skill.strip().lower()
        for skill in skills.split(",")
        if skill.strip()
    }

    if not user_skills:
        raise HTTPException(
            status_code=400,
            detail="Please provide at least one valid skill."
        )

    # Fetch all jobs
    jobs = db.query(Job).all()

    # Fetch job skills using JobSkill relationship
    skill_rows = (
        db.query(
            JobSkill.job_id,
            Skill.skill_name
        )
        .join(
            Skill,
            Skill.id == JobSkill.skill_id
        )
        .all()
    )

    # Create job ID -> skills mapping
    job_skills_map = {}

    for job_id, skill_name in skill_rows:

        job_skills_map.setdefault(job_id, set()).add(
            skill_name.strip().lower()
        )

    recommendations = []

    # Calculate matching score for each job
    for job in jobs:

        required_skills = job_skills_map.get(job.id, set())

        # 1. Skills matching (50%)
        matched_skills = user_skills.intersection(
            required_skills
        )

        skill_score = (
            len(matched_skills) / len(user_skills)
        ) * 50

        # 2. Role matching (20%)
        role_score = 0

        if role and job.role_category:

            if role.lower() in job.role_category.lower():
                role_score = 20

        # 3. Experience matching (20%)
        experience_score = 0

        min_exp = job.experience_min_yrs
        max_exp = job.experience_max_yrs

        experience_matches = (
            (min_exp is None or experience >= min_exp)
            and
            (max_exp is None or experience <= max_exp)
        )

        if min_exp is not None or max_exp is not None:
            if experience_matches:
                experience_score = 20

        # 4. Location matching (10%)
        location_score = 0

        if city and job.location:

            if city.lower() in job.location.lower():
                location_score = 10

        # Total score
        total_score = (
            skill_score
            + role_score
            + experience_score
            + location_score
        )

        recommendations.append({

            "job_id": job.job_id,
            "job_title": job.job_title,
            "role_category": job.role_category,
            "company": (
                job.company.company_name
                if job.company else None
            ),
            "location": job.location,
            "experience_min_yrs": min_exp,
            "experience_max_yrs": max_exp,
            "salary_min_lpa": job.salary_min_lpa,
            "salary_max_lpa": job.salary_max_lpa,
            "work_mode": job.work_mode,

            "matched_skills": sorted(matched_skills),

            "match_percentage": round(total_score, 2)

        })

    # Sort by highest matching percentage
    recommendations.sort(
        key=lambda x: (
            x["match_percentage"],
            len(x["matched_skills"])
        ),
        reverse=True
    )

    # Return top recommendations
    return {

        "total_jobs_analyzed": len(jobs),

        "user_profile": {
            "skills": sorted(user_skills),
            "experience": experience,
            "preferred_role": role,
            "preferred_city": city
        },

        "recommendations": recommendations[:limit]

    }


# Predication
@app.post("/predict")
def predict_salary(data: SalaryPredictionInput):

    try:
        # Convert input data into a DataFrame
        input_data = pd.DataFrame([{
            "role_category": data.role_category,
            "experience_min_yrs": data.experience_min_yrs,
            "experience_max_yrs": data.experience_max_yrs,
            "scraped_city": data.scraped_city,
            "work_mode": data.work_mode,
            "company_size_bucket": data.company_size_bucket
        }])

        # Apply the saved preprocessing
        transformed_data = preprocessor.transform(input_data)

        # Predict salary
        prediction = model.predict(transformed_data)[0]

        return {
            "success": True,
            "predicted_salary_lpa": round(float(prediction), 2),
            "message": "Salary predicted successfully"
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

