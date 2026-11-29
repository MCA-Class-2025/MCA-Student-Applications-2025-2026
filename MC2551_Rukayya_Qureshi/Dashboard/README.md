# IngredientCheck AI – Interactive Analytics Dashboard

## 1. Overview

The IngredientCheck AI Interactive Analytics Dashboard is developed using Python and Streamlit to explore nutritional information, food product categories, API matching coverage, and allergen indicators.

The dashboard uses the **Phase 1 Five-API Enriched Dataset**, containing:

| Dataset Information | Details |
|---|---:|
| Total Products | 4,959 |
| Original Columns | 25 |
| Final Columns | 66 |
| Integrated Food APIs | 5 |

The dashboard contains nine interactive visualizations divided into two analytics views.

### Key Analysis Areas

- Food API matching coverage
- Calorie distribution
- Top food product categories
- Nutritional value distribution
- Calories vs protein relationship
- Nutritional correlation
- Allergen indicator frequency
- Average nutrition by category
- API matching score distribution

---

## 2. Interactive Analytics Overview – View 1

This view presents the first three visualizations of the dashboard. It provides an overview of API identifier availability, calorie distribution, and the most frequently represented food product categories.

![Interactive Analytics Overview - View 1](analytics-overview-1.png)

### 2.1 Five-API Match Coverage

**Chart Type:** Horizontal Bar Chart

**Description:**

This chart compares the number of usable product identifiers available from the five integrated food-data APIs.

**APIs displayed:**

- Edamam
- Open Food Facts
- FatSecret
- COR API
- USDA FoodData Central

**Values displayed:**

| API Source | Usable Identifiers |
|---|---:|
| Edamam | 45 |
| Open Food Facts | 30 |
| FatSecret | 20 |
| COR API | 14 |
| USDA FoodData Central | 2 |

**Purpose:**

- Compare usable identifier availability across APIs.
- Understand the contribution of each API to product enrichment.
- Examine external product identification coverage.

**Interpretation:**

Edamam has the highest number of usable identifiers in this chart, while USDA FoodData Central has the lowest. This comparison helps understand the recorded identifier availability across the five sources.

### 2.2 Calories Distribution

**Chart Type:** Histogram

**Description:**

This histogram represents the distribution of API calorie values per 100g across food products.

**X-axis:** Calories (kcal) per 100g

**Y-axis:** Number of products

**Purpose:**

- Understand the distribution of calorie values.
- Identify calorie ranges containing more products.
- Examine variations in energy content.
- Observe products with comparatively high or low calorie values.

**Interpretation:**

Each bar represents the number of products within a particular calorie range. Taller bars indicate that more products fall within that range.

### 2.3 Top Product Categories

**Chart Type:** Horizontal Bar Chart

**Description:**

This chart displays the eight most represented food product categories based on their product counts.

**X-axis:** Number of products

**Y-axis:** Food product categories

**Purpose:**

- Identify frequently represented food categories.
- Understand the composition of the dataset.
- Compare product counts across categories.
- Explore the diversity of food products.

**Interpretation:**

The chart includes categories such as dairy products, snacks, beverages, and plant-based foods. Longer bars indicate categories containing more product records.

---

## 3. Interactive Analytics Overview – View 2

This view contains six additional visualizations focusing on nutritional distributions, relationships between nutritional attributes, allergen indicators, and API matching scores.

![Interactive Analytics Overview - View 2](analytics-overview-2.png)

### 3.1 Nutrition Distribution

**Chart Type:** Box Plot

**Description:**

This visualization compares the distribution of four nutritional attributes per 100g:

- Fat
- Sugars
- Proteins
- Carbohydrates

**X-axis:** Nutritional attributes

**Y-axis:** Grams per 100g

**Purpose:**

- Compare the distribution of different nutrients.
- Understand median nutritional values.
- Examine the spread and variation of nutrient values.
- Identify potential outliers.

**Interpretation:**

The box plot displays the median, lower quartile, upper quartile, and spread of observations. Individual points beyond the whiskers represent potential outliers.

### 3.2 Calories vs Protein

**Chart Type:** Scatter Plot

**Description:**

This chart examines the relationship between calorie content and protein content in food products.

**X-axis:** Calories (kcal) per 100g

**Y-axis:** Protein (grams) per 100g

**Purpose:**

- Explore the relationship between energy and protein content.
- Identify products with high calorie and protein values.
- Observe clusters and patterns.
- Identify unusual observations.

**Interpretation:**

Each point represents a food product. Its position indicates the calorie and protein values of that product. The scatter plot helps explore whether higher calorie values are associated with higher protein values.

### 3.3 Nutrition Correlation

**Chart Type:** Pearson Correlation Heatmap

**Description:**

This heatmap displays pairwise Pearson correlations between selected nutritional attributes.

**Features included:**

- Energy (kcal)
- Fat (100g)
- Sugars (100g)
- Proteins (100g)
- API Calories
- FatSecret Calories

**Purpose:**

- Identify relationships between nutritional variables.
- Understand the strength and direction of correlations.
- Compare original nutritional values with API-provided values.
- Identify features showing similar patterns.

**Interpretation:**

Pearson correlation values range from -1 to +1:

- **+1:** Perfect positive correlation.
- **0:** No linear correlation.
- **-1:** Perfect negative correlation.

For example, the heatmap shows a correlation of **0.73 between energy (kcal) and fat (100g)**, indicating a positive linear relationship in the dataset.

### 3.4 Allergen Indicator Frequency

**Chart Type:** Bar Chart

**Description:**

This chart displays the frequency of food products flagged by different allergen indicators in the dataset.

**Allergen indicators displayed:**

- Gluten
- Dairy
- Nuts
- Soy
- Eggs
- Fish

**X-axis:** Allergen indicators

**Y-axis:** Number of products

**Purpose:**

- Understand the frequency of recorded allergen indicators.
- Compare allergen-related product counts.
- Identify commonly represented allergen categories.
- Explore allergen-related information in the dataset.

**Interpretation:**

Each bar represents the number of products associated with a particular allergen indicator. Taller bars indicate higher recorded frequencies.

**Note:** These indicators are based on available dataset information and do not guarantee that a food product is safe for an individual with an allergy.

### 3.5 Average Nutrition by Category

**Chart Type:** Grouped Bar Chart

**Description:**

This visualization compares average nutritional values across selected food product categories.

**Nutritional features displayed:**

- Average fat per 100g
- Average sugars per 100g
- Average proteins per 100g

**X-axis:** Food product categories

**Y-axis:** Average nutritional values in grams per 100g

**Purpose:**

- Compare nutritional composition across food categories.
- Understand differences in average fat, sugar, and protein values.
- Identify categories with relatively higher or lower nutrient levels.
- Explore nutritional patterns across product groups.

**Interpretation:**

Each category contains grouped bars representing average fat, sugar, and protein values. Comparing the bars helps identify differences in nutritional composition between food categories.

### 3.6 API Match Score Distribution

**Chart Type:** Score Distribution Plot

**Description:**

This visualization displays recorded API matching scores for the available external data sources.

**APIs displayed:**

- Edamam
- COR API
- USDA
- FatSecret

**Y-axis:** Match score (0–1)

**Purpose:**

- Examine the distribution of recorded API matching scores.
- Compare matching-score patterns across API sources.
- Understand variations in recorded similarity scores.
- Identify higher and lower recorded matching scores.

**Interpretation:**

The matching score ranges from 0 to 1.

- A score closer to 1 indicates higher recorded similarity.
- A score closer to 0 indicates lower recorded similarity.

This visualization helps examine the recorded matching-score information available for different API sources.

---

## 4. Technologies and Libraries Used

| Technology / Library | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Interactive dashboard development |
| Pandas | Data loading, cleaning, and manipulation |
| NumPy | Numerical operations |
| Plotly | Interactive charts and visualizations |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualizations and correlation heatmaps |

---

## 5. Dataset Information

The dashboard uses the Phase 1 enriched food dataset developed through the integration of five external food-data APIs.

| Dataset Attribute | Value |
|---|---:|
| Total Food Products | 4,959 |
| Original Columns | 25 |
| Final Columns | 66 |
| Integrated Food APIs | 5 |

The original cleaned dataset was enriched sequentially using Open Food Facts, Edamam, COR API, USDA FoodData Central, and FatSecret.

The enrichment process retained the original product records while adding additional product and nutritional attributes.

---

## 6. Conclusion

The IngredientCheck AI Interactive Analytics Dashboard provides an interactive way to explore the five-API enriched food dataset.

The nine visualizations cover API identifier availability, calorie distribution, product categories, nutritional distributions, calorie-protein relationships, nutritional correlations, allergen indicators, category-wise nutrition, and API matching scores.

Together, these visualizations support better understanding of the dataset and help identify useful patterns in food products and nutritional information.