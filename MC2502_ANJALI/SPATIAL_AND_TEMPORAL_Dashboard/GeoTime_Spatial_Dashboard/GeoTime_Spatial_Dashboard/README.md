# GeoTime — Spatial Dashboard
# 1. Project Overview
The GeoTime Spatial dashboard explores where earthquakes occur: their locations on a world map, how densely they cluster, how deep they are, and which regions are most active. It is the spatial half of the GeoTime project; the temporal half is a separate dashboard.
It is an exploratory tool for understanding geographic and depth patterns. It is not an earthquake prediction or seismic hazard tool.
<img width="896" height="497" alt="Screenshot 2026-11-28 180725" src="https://github.com/user-attachments/assets/b991291f-d3e9-4891-ac7b-1817fd95b58c" />

# 2. Graph Definitions
What each graph type is and how it is built. These are general definitions of the chart types used in this dashboard.

# 	Graph	Definition
1	Geographic bubble map	A world map on which markers are placed at latitude and longitude positions; marker size and colour represent a value, here magnitude.

2	Density contour plot	A smoothed two-dimensional density of points. Bands of colour join places with a similar number of events per area.

3	3D scatter plot	Points placed in three-dimensional space by three numeric variables (longitude, latitude and depth). The view can be rotated.

4	Sunburst chart	A circular hierarchy chart made of concentric rings. The inner ring holds the main categories and the outer ring splits them into sub-categories, with arc angle proportional to value.

5	Treemap	Nested rectangles whose area is proportional to a value, grouped by category so that parts of a whole can be compared.

6	Bar chart	Rectangular bars whose length is proportional to a value. Here the bars are horizontal so that region names are easy to read.

7	Violin plot	A mirrored density shape for each category that shows where values are concentrated, with a small box plot inside.

8	2D histogram	Counts of records in rectangular bins of two variables, shown by colour, to reveal where the two variables occur together most often.

9	Sankey diagram	A flow diagram of nodes joined by links whose width is proportional to the quantity flowing between them.

# 3. Dashboard Design
The dashboard follows the standard dashboard sizes discussed for desktop and Power BI style reports: a 16:9 canvas designed for 1366 × 768 (also fits 1280 × 720) that scales to larger screens, with no scrolling.
•	Top band: Header with the dashboard title, subtitle and the current data source.
•	KPI row: Six key performance indicators (KPIs) summarising the data at a glance.
•	Chart grid: A 3 × 3 grid of nine interactive charts. Every chart is a different type; no chart type is repeated.
•	Style: Dark theme with consistent colours so species, classes and scales are easy to compare.

# 4. KPI Definitions
KPI	Definition
Events	Number of events loaded.
Regions	Number of distinct regions parsed from the USGS place text.
Max mag	Largest magnitude in the data.
Mean depth	Average depth in kilometres (events with a depth value).
Shallow share	Percentage of events shallower than 70 km.
Top region	Region with the most events.

# 5. Chart Guide
Hover over any chart for exact values, click legend entries to hide or show series, and use the toolbar that appears on hover to zoom, pan or reset the view.
# 	Chart type	What it shows and how to read it
1	World map	Epicentres on a world map; marker size and colour show magnitude. Reveals the Pacific Ring of Fire and plate boundaries.

2	Density contour	Smoothed density of events by longitude and latitude. Darker-to-brighter contours mean more events.

3	3D scatter	Longitude, latitude and depth together, coloured by magnitude. Drag to rotate and see subduction-zone depth structure.

4	Sunburst	Inner ring: depth class. Outer ring: magnitude class within it. Click to zoom in.

5	Treemap	Events by region; area is event count and colour is mean magnitude.

6	Bar	The 12 regions with the most events.

7	Violin	Depth distribution for each magnitude class, with an inner box plot. Depth increases downward.

8	2D histogram	Event counts in depth and magnitude bins; brighter means more events.

9	Sankey	Flow from the 8 most active regions to the three depth classes.

# 6. Example Snapshot and How to Read Results
The figures below come from the dashboard screenshot supplied for this project, using the live USGS feed for 29 October to 28 November 2026. The live feed changes, so a new load will differ.
•	Volume: 1,735 events across 124 regions, maximum magnitude 6.8.

•	Depth: mean depth 63 km and 77% of events shallow (under 70 km).

•	Geography: events cluster around the Pacific rim, matching the Ring of Fire; Alaska is the most active region 
in this window, followed by Indonesia and California (CA).

•	Depth and size: the violin and 2D histogram show most events at shallow depths, with deeper events spread across magnitudes.

•	Flow: the Sankey shows that most events in the top regions are shallow, with Alaska also contributing intermediate-depth events.

# 7. Definitions and Method
•	Depth classes: Shallow under 70 km, Intermediate 70 to 300 km, Deep over 300 km. These cut-offs are a common convention, not an official standard.

•	Magnitude classes: under 3, 3.0 to 3.9, 4.0 to 4.9, 5.0 to 5.9, 6.0 to 6.9, 7.0 to 7.9, 8.0 and above.

•	Region: the text after the last comma in the USGS place field. For US events this is often a state code, so regions are approximate and not always countries.

•	Sampling: the map, contour and 3D charts show at most 8,000, all and 6,000 points respectively; KPIs and other 
charts use every event.

# 8. Technology and Deployment
•	Built with: HTML, CSS and JavaScript with Plotly.js 2.35.2 (MIT licence), loaded from the Plotly CDN. No installation or server is required.

•	Run locally: Double-click index.html. An internet connection is needed to load the chart library and the live earthquake data.

•	Publish online: Upload the contents of the dashboard folder to a GitHub repository and enable GitHub Pages (Settings, then Pages, then deploy from the main branch root). Netlify, Vercel and Cloudflare Pages also work by drag and drop.

•	Use your own data: Use the Upload cleaned CSV button with a file containing the columns time, latitude, longitude, depth, mag and place. The file is read in the browser and is not uploaded anywhere.
