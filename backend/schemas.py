from pydantic import BaseModel

class SalaryPredictionInput(BaseModel):
    role_category : str
    experience_min_yrs : float
    experience_max_yrs : float
    scraped_city : str
    work_mode : str
    company_size_bucket:str