# PlatePal – Exploratory Data Analysis (EDA) Report

## 1. Introduction

Exploratory Data Analysis (EDA) is performed to understand the structure, quality, distribution, and characteristics of the datasets used in the PlatePal project.

This analysis covers two datasets:
1. fused_dataset.csv
2. PlatePal_ML_Fused_Dataset.csv

## 2. Dataset 1: fused_dataset.csv

### Dataset Overview
- Total Records: 10,525
- Total Columns: 33
- Data Types: Integer, Float, Boolean, and Object

### Dataset Features
The dataset contains information about:
- Food names and cuisines
- Food categories and meal types
- Nutritional values such as calories, protein, carbohydrates, and fat
- Allergens and health scores
- Recipe information
- Weather conditions
- Food prices in INR, USD, and EUR

### Missing Value Analysis
The following 10 columns contain 1,050 missing values each:
- recipe_category
- recipe_area
- weather_city
- weather_country
- weather_temp_c
- weather_condition
- weather_suitability_score
- cost_inr
- cost_usd
- cost_eur

### Duplicate Analysis
- Duplicate Records: 25

### Statistical Observations
- Average Calories: 324.21 kcal
- Average Protein: 11.90 g
- Average Carbohydrates: 47.38 g
- Average Fat: 9.65 g
- Average Health Score: 54.93
- Average Cooking Time: 25.72 minutes

### Categorical Observations
- Indian cuisine has the highest number of records (2,018).
- Main Course is the most common category (4,509 records).
- Lunch is the most common meal type (2,588 records).
- Nutri-Score C is the most frequent grade (3,642 records).

## 3. Dataset 2: PlatePal_ML_Fused_Dataset.csv

### Dataset Overview
- Total Records: 10,550
- Total Columns: 31
- Data Types: Integer, Float, and Object

### Dataset Features
The dataset contains information about:
- Food names and cuisines
- Calories and nutritional values
- Recipe categories and ingredients
- Weather conditions and food suitability
- Cultural origin information
- Food prices in multiple currencies
- Nutri-Score and NOVA group
- Estimated walking time to burn calories
- Serving-size multiplier

### Missing Value Analysis
- No missing values were detected.

### Duplicate Analysis
- Duplicate Records: 0

### Statistical Observations
- Average Calories: 541.53 kcal
- Average Protein: 22.90 g
- Average Carbohydrates: 49.78 g
- Average Fat: 25.76 g
- Average Temperature: 19.58°C
- Average NOVA Group: 3.71
- Average Walking Time: 108.31 minutes

### Categorical Observations
- Chinese cuisine has the highest number of records (1,055).
- Vegetarian is the most common recipe category (2,532 records).
- Nutri-Score D is the most frequent grade (3,607 records).

## 4. Comparison of Both Datasets

| Parameter | fused_dataset.csv | PlatePal_ML_Fused_Dataset.csv |
|---|---:|---:|
| Records | 10,525 | 10,550 |
| Columns | 33 | 31 |
| Missing Values | Present | None |
| Duplicate Records | 25 | 0 |
| Average Calories | 324.21 kcal | 541.53 kcal |
| Average Protein | 11.90 g | 22.90 g |

The datasets contain different features and have different nutritional distributions. They serve different purposes within the PlatePal project.

## 5. EDA Visualizations

The following visualizations were generated using Python, Pandas, and Matplotlib:
- Numerical feature distributions
- Categorical feature distributions
- Missing-value visualizations
- Correlation heatmaps

All generated charts are stored in the EDA/Visualizations folder.

## 6. Conclusion

EDA helped identify the structure, data types, missing values, duplicate records, statistical distributions, and categorical patterns in both datasets.

The first dataset contains some missing values and duplicate records that should be considered during data preparation.

The second dataset has no missing or duplicate records in the analysis performed.

These findings provide an understanding of the datasets and help prepare them for further data preprocessing, visualization, and machine learning tasks.

## 7. Tools and Libraries Used

- Python
- Pandas
- Matplotlib
- NumPy
