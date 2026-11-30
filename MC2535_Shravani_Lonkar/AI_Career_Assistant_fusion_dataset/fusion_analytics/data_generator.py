
import pandas as pd
import numpy as np

def generate_career_data(records=750):
    np.random.seed(42)

    skills = [
        "Python", "Java", "SQL", "React", "JavaScript",
        "Machine Learning", "Data Science", "Cloud Computing",
        "Cyber Security", "HTML CSS"
    ]

    education = ["BCA", "BSc CS", "MCA", "MSc CS", "BE Computer"]
    locations = ["Mumbai", "Pune", "Delhi", "Bangalore", "Hyderabad"]
    experience = ["Fresher", "1-2 Years", "3-5 Years", "5+ Years"]
    industries = ["IT", "Finance", "Healthcare", "Education", "E-commerce"]

    df = pd.DataFrame({
        "Candidate_ID": range(1001, 1001 + records),
        "Age": np.random.randint(20, 36, records),
        "Education": np.random.choice(education, records),
        "Primary_Skill": np.random.choice(skills, records),
        "Location": np.random.choice(locations, records),
        "Experience": np.random.choice(experience, records),
        "Industry": np.random.choice(industries, records),
        "Python_Score": np.random.randint(30, 101, records),
        "Communication_Score": np.random.randint(30, 101, records),
        "Technical_Score": np.random.randint(30, 101, records),
        "Expected_Salary_LPA": np.random.randint(2, 16, records),
        "Placement_Status": np.random.choice(
            ["Placed", "Not Placed", "Interviewing"],
            records,
            p=[0.55, 0.25, 0.20]
        )
    })

    df["Overall_Score"] = (
        df["Python_Score"] +
        df["Communication_Score"] +
        df["Technical_Score"]
    ) / 3

    return df
