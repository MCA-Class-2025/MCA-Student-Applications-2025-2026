# FishFusion Analytics Dashboard
# 1. Project Overview
The FishFusion dashboard presents the FishFusion dataset on a single interactive page. The dataset contains 7,007 fish images across six species. Each image is linked to enrichment attributes: biodiversity records from GBIF, nutrition values from the USDA FoodData Central, and a weather snapshot.
The dashboard helps a reader see how the images are distributed across species and the train/test split, compare the nutrition profiles of the species, and understand where each species is recorded and under what climate conditions.
<img width="892" height="496" alt="Screenshot 2026-11-28 180741" src="https://github.com/user-attachments/assets/ead666fc-024f-4055-b82c-5d055f605408" />

# 2. Data Source
The source file is final_fusion_dataset.csv, with one row per image (7,007 rows). All enrichment values are constant within a species, so the dashboard embeds one summary row per species rather than reading the CSV.
•	Images: 5,609 train and 1,398 test (an 80/20 split).
•	Species: Pomfret (1,579 images), Black Pomfret (1,471), Black Snapper (1,328), Prawn (1,136), Indian Carp (974) and Pink Perch (519).
•	GBIF: occurrence count, number of countries, mean latitude and longitude, and top country per species.
•	USDA: calories, protein, fat and carbohydrate of the matched USDA food entry.
•	Weather: temperature, humidity, pressure, wind speed and cloud cover at one location per species.
# 3. Graph Definitions
What each graph type is and how it is built. These are general definitions of the chart types used in this dashboard.
# 	Graph	Definition
1	Sunburst chart	A circular hierarchy chart made of concentric rings. The inner ring holds the main categories and each outer ring splits them into sub-categories. The angle of each arc is proportional to its value.

2	Radar chart	Also called a spider chart. Several numeric variables are drawn as axes radiating from a common centre, and each item's values are joined into a polygon, so whole profiles can be compared.

3	Bubble scatter plot	A scatter plot with two numeric axes in which a third variable is shown by the size of each bubble.

4	Geographic bubble map	A world map on which markers are placed at latitude and longitude positions; marker size or colour represents a value.

5	Heatmap	A grid in which the colour of each cell shows its value. Here the values are z-scores, which express how far a value is above or below the average in standard deviations.

6	Parallel coordinates plot	Each variable is a vertical axis and each record is a line crossing all axes at its values, which allows many variables to be compared at once.

7	Sankey diagram	A flow diagram of nodes joined by links whose width is proportional to the quantity flowing between them.

8	Treemap	Nested rectangles whose area is proportional to a value, grouped by category so that parts of a whole can be compared.

9	Funnel chart	Horizontal bars arranged in descending order and centred, showing how a quantity decreases from the largest to the smallest item.

# 4. KPI Definitions
KPI	Definition
Images	Total number of images in the dataset (7,007).
Species	Number of distinct fish species (6).
Train / Test	Images in the training split and the test split (5,609 / 1,398).
GBIF occurrences	Sum of GBIF occurrence counts across the six species (171,213).
Avg calories	Mean of the per-species USDA calorie values (186 kcal).
Avg temp	Mean of the per-species weather temperatures (26.0 °C).

# 5. Chart Guide
Hover over any chart for exact values, click legend entries to hide or show series, and use the toolbar that appears on hover to zoom, pan or reset the view.
# 	Chart type	What it shows and how to read it

1	Sunburst	Inner ring: species sized by image count. Outer ring: train and test share of each species. Click a species to zoom in.

2	Radar	Calories, protein, fat and carbohydrate per species, each axis scaled to the highest species (100%). A larger shape means richer nutrition.

3	Bubble scatter	Protein (x) against fat (y); bubble size is calories. Shows high-protein, high-fat species versus lean ones.

4	World map	Mean GBIF location of each species; bubble size reflects occurrence count. Hover for scientific name, countries and top country.

5	Heatmap	Temperature, humidity, pressure, wind and cloud cover as z-scores. Red is above the species average, blue is below.

6	Parallel coordinates	One line per species across nutrition, weather and range attributes. Drag along an axis to filter.

7	Sankey	Flow of images from each species into train or test; band thickness is the number of images.

8	Treemap	GBIF occurrences grouped by top country, then species. Area is the number of occurrences.

9	Funnel	Species ranked by number of images, with each as a percentage of the largest.

# 6. Key Observations

•	Class balance: Pomfret has the most images (1,579, about 22.5% of the dataset) and Pink Perch the fewest (519, about 7.4%), a three-to-one gap. This imbalance matters if the images are used to train a classifier.

•	Split: Every species keeps roughly the same 80/20 train/test proportion.

•	Nutrition: Black Pomfret has the highest protein (24.6 g) and fat (17.9 g) values; Pomfret the highest calories (277 kcal); Prawn and Pink Perch are the leanest (1.2 g and 1.5 g fat). Pink Perch has no carbohydrate value (0 g).

•	Biodiversity: Pink Perch has by far the most GBIF occurrences (158,881), dominated by the US, while Black Snapper has the fewest (59).

•	Climate: Pomfret's location is the most humid (93%) and cloudy (94%); Pink Perch's is the coolest (19.8 °C) with the lowest wind (2.3 m/s).
# 7. Definitions and Method

•	z-score: (species value minus the mean of all species) divided by the standard deviation. Used in the climate heatmap so different units can be compared.

•	Radar scaling: each nutrition value divided by the highest value among species, times 100.

•	Bubble size: proportional to calories; map bubble size uses the logarithm of the occurrence count so one very large value does not hide the others.

# 9. Technology and Deployment

•	Built with: HTML, CSS and JavaScript with Plotly.js 2.35.2 (MIT licence), loaded from the Plotly CDN. No installation or server is required.

•	Run locally: Double-click index.html. An internet connection is needed to load the chart library.

![Uploading Screenshot 2026-11-28 180741.png…]()
•	Publish online: Upload the contents of the dashboard folder to a GitHub repository and enable GitHub Pages (Settings, then Pages, then deploy from the main branch root). Netlify, Vercel and Cloudflare Pages also work by drag and drop.
