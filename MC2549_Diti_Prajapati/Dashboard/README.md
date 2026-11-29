Amazon Hub Analytics Dashboard
1. Project Overview
   <img width="1376" height="768" alt="Dashboard" src="https://github.com/user-attachments/assets/0ea92360-413b-4868-bf2b-bb11cf1443d0" />

   The Amazon Hub Analytics Dashboard is part of the Multi-API Retail Intelligence Engine, presenting ten distinct visualizations of original Amazon product data combined with fused external API data on an interactive web interface. The dashboard enables users to explore category-level product distributions, pricing and discount trends, customer rating behaviors, and cross-API comparisons across four external retail data sources.
3. Data Source
   The dashboard integrates an original Amazon retail dataset with enrichment records fetched from four external product APIs:
     - Amazon Products: 1,351 products across categories including Electronics, Home & Kitchen, Computers & Accessories, Office Products, Musical Instruments, Home Improvement, Toys & Games, Health & Personal Care, and Car & Motorbike.
     - External API Records: 220 product records collected across 4 API sources:
           DummyJSON API (45.5% share)
           Makeup API (22.7% share)
           OpenFoodFacts API (22.7% share)
           FakeStore API (9.09% share)
    - Variables Analyzed: Clean discounted prices (discounted_price_clean), discount percentages (discount_percentage_clean), Amazon ratings (rating_clean), Amazon review counts (rating_count_clean), API prices in INR (api_price_inr), API ratings (api_rating), API review counts (api_rating_count), and API stock levels (api_stock).
4. Graph Definitions
   - 1.	Horizontal Bar Chart - Rectangular bars plotted horizontally where bar length is proportional to the value of each category, ideal for comparing counts across long category labels.
   - 2.	Donut Chart	- A circular chart divided into proportional arcs with a hollow center, showing how individual parts contribute to a whole.
   - 3.	Histogram -	A frequency distribution chart that groups continuous numerical data into bins and displays the count of observations falling into each interval.
   - 4.	Violin Plot -	A hybrid visualization combining a box plot with a mirrored kernel density curve, showing both summary statistics (median, interquartile range) and the full distribution shape.
   - 5.	Lollipop Chart -	A variation of a bar chart consisting of a thin line segment ending in a circular marker, reducing visual clutter while highlighting exact data points.
   - 6.	Pie Chart -	A circular statistical graphic divided into slices where each slice's arc length and area represent its percentage share of the total.
   - 7.	Box Plot -	A standardized display of data distribution based on a five-number summary (minimum, first quartile, median, third quartile, and maximum) along with outliers.
   - 8.	Radar Chart - Also known as a spider chart; plots multivariate values along axes radiating from a central point, connecting them into a polygon to compare overall profiles.
   - 9.	Scatter Plot -	A two-dimensional Cartesian plot displaying individual data points to reveal relationships, clusters, or trends between two numeric variables.
   - 10. Correlation Heatmap - A color-coded matrix displaying pairwise Pearson correlation coefficients (from $-1$ to $+1$) between multiple numeric variables.
5. KPI Definitions
     - Amazon Products - Total number of original Amazon products analyzed in the dataset (1,351).
     - API Records - Total number of external product records fused from third-party APIs (220).
     - Average Amazon Rating -	Mean customer star rating across the Amazon product catalog (4.09 / 5).
     - API Product Sources - Number of distinct external product APIs integrated into the engine (4).
6. Chart Guide
   - 1	Products by Category — Horizontal Bar	Ranks Amazon product categories by item count, shaded on a blue gradient scale. Longer bars indicate categories with higher product volume.
   - 2	Average Category Price — Donut	Displays the relative share of average product pricing across categories. Larger arcs represent higher-priced product categories.
   - 3	Amazon Rating Distribution — Histogram	Shows the frequency count of products across star ratings from 0 to 5, highlighting where customer ratings cluster.
   - 4	Discount Percentage — Violin Plot	Illustrates the spread, median, and density of discount percentages offered across Amazon products.
   - 5	Most Reviewed Products — Lollipop	Lists top-reviewed Amazon products along the y-axis with markers indicating their rating/review performance.
   - 6	API Records by Source — Pie	Breaks down the 220 fused API records by percentage contribution from DummyJSON, Makeup, OpenFoodFacts, and FakeStore APIs.
   - 7	API Price by Source — Box Plot	Compares price distributions (in ₹, plotted on a logarithmic scale) across the four API sources, highlighting medians, spreads, and high-price outliers.
   - 8	Average API Ratings — Radar	Compares average product ratings (on a 0–5 scale) across the four API sources along four radial axes.
   - 9	API Rating vs Reviews — Scatter	Plots api_rating_count (x-axis) against api_rating (y-axis) for FakeStore API records to examine whether review volume correlates with higher ratings.
   - 10 Original + API Variables — Correlation Heatmap Displays correlation coefficients across 8 combined Amazon and API numeric features. Deep red indicates strong positive correlation ($+1.00$), deep blue indicates negative correlation ($-1.00$), and white indicates near-zero correlation.
7. Key Observations
     - Catalog Concentration: Electronics, Home & Kitchen, and Computers & Accessories account for the vast majority of the 1,351 Amazon products, whereas categories like Toys & Games, Health & Personal Care, and Car & Motorbike have minimal representation.
     - Pricing vs. Volume: Electronics holds both the highest product count and the largest share of average category price (45.4%), while Car & Motorbike accounts for 17.1% of average price share despite having very few listings.
     - Rating Skew & Discounts: Amazon ratings are heavily concentrated between 4.0 and 4.5 stars (overall average of 4.09/5), and discount percentages cluster densely around a median of roughly 50%.
     - API Source Distribution & Pricing: DummyJSON API contributes nearly half of all external records (45.5%) and exhibits the widest price spread with extreme outliers reaching up to ₹1M on a log scale, whereas OpenFoodFacts API has the lowest and tightest price range.
     - API Ratings & Feature Independence: Makeup API achieves the highest average API rating (~4.5), followed by OpenFoodFacts API (~4.3). The correlation heatmap shows weak linear relationships across combined variables, with the strongest notable inverse correlation ($-0.23$) occurring between discounted price and discount percentage.
8. Definitions and Method
     - Logarithmic Price Scaling: Applied to the y-axis in Chart 7 (API Price by Source — Box Plot) so low-cost items (~₹100) and extreme high-value outliers (~₹1M) can be compared clearly on the same visual scale.
     - Pearson Correlation ($r$): Measures linear association between pairs of cleaned Amazon and API variables in Chart 10, bounded between $-1$ and $+1$.
     - Data Cleaning & Normalization: Raw price, discount, and rating fields are parsed into standardized numeric columns (_clean and _inr suffixes) prior to visualization.
9. Technology and Deployment
     - Built with: Python, Streamlit (running locally on localhost:8501), and interactive Plotly visualizations.
     - Run locally: Navigate to the project directory in your terminal and run:
                    streamlit run app.py
     - Publish online: Push the project files (including requirements.txt and datasets) to a GitHub repository and deploy directly via Streamlit Community Cloud, Render, or Hugging Face Spaces.
   
   
