from sqlalchemy import (
    Column, Integer, String, Float,
    ForeignKey, DateTime, Text
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from database import Base


# 1. Users Table
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    email = Column(String(150), unique=True, index=True)
    password = Column(String(255))
    created_at = Column(DateTime, server_default=func.now())


# 2. Companies Table
class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(200), unique=True)
    company_rating = Column(Float)
    company_size = Column(String(100))

    jobs = relationship("Job", back_populates="company")


# 3. Jobs Table
class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(100), unique=True, index=True)
    job_title = Column(String(200))
    role_category = Column(String(150))
    location = Column(String(200))
    experience_min_yrs = Column(Float)
    experience_max_yrs = Column(Float)
    salary_min_lpa = Column(Float)
    salary_max_lpa = Column(Float)
    salary_midpoint_lpa = Column(Float)
    work_mode = Column(String(50))
    job_description = Column(Text)

    company_id = Column(
        Integer,
        ForeignKey("companies.id")
    )

    company = relationship("Company", back_populates="jobs")


# 4. Skills Table
class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    skill_name = Column(String(500), unique=True, nullable=False)


# 5. Job Skills Table
class JobSkill(Base):
    __tablename__ = "job_skills"

    id = Column(Integer, primary_key=True, index=True)

    job_id = Column(
        Integer,
        ForeignKey("jobs.id")
    )

    skill_id = Column(
        Integer,
        ForeignKey("skills.id")
    )


# 6. Predictions Table
class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    role_category = Column(String(150))
    experience_min_yrs = Column(Float)
    experience_max_yrs = Column(Float)
    scraped_city = Column(String(100))
    work_mode = Column(String(50))
    company_size_bucket = Column(String(100))
    predicted_salary_lpa = Column(Float)
    created_at = Column(DateTime, server_default=func.now())