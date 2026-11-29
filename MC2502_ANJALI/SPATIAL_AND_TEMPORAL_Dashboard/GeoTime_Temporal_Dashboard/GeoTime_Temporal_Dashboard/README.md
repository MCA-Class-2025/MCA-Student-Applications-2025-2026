# GeoTime — Temporal Dashboard
# 1.  Project Overview
The GeoTime Temporal dashboard explores how earthquake activity changes over time: day to day, month to month, by weekday and hour, and in the gaps between events. It is the temporal half of the GeoTime project; the spatial half is a separate dashboard.
It is an exploratory tool for spotting trends, unusual days and daily or weekly rhythms. It is not an earthquake prediction or seismic hazard tool.



<img width="884" height="499" alt="Screenshot 2026-11-28 180701" src="https://github.com/user-attachments/assets/06ffa0ec-eded-40cb-8ee9-a5b2f4baedf4" />

# 2. Data Source
Earthquake events come from the U.S. Geological Survey (USGS) FDSN event service, which is public domain. On
opening, the dashboard tries the following in order:

•1. Live feed: the last 30 days of events of magnitude 2.5 and above (up to 20,000 events).

•	2. Demo data: synthetic events, flagged by an orange banner, used only when USGS cannot be reached.

•	3. Your own file: the Upload cleaned CSV button loads a CSV (for example the 2021 to 2025 history from the project pipeline) with the columns time, latitude, longitude, depth, mag and place.
The original project package contained the pipeline but no data, so no historical observations are embedded in the dashboard.
# 3. Graph Definitions
What each graph type is and how it is built. These are general definitions of the chart types used in this dashboard.
# Graph	Definition
1	Line chart	Data points joined by straight lines along a time axis to show change over time. A rolling mean is the average of the most recent 30 days, which smooths daily noise.

2	Stacked area chart	A line chart with the area below each line filled and the series stacked on top of each other, so both the total and its composition are visible.

3	Heatmap	A grid in which the colour of each cell shows its value. Here rows are weekdays, columns are hours and colour is the number of events.

4	Box plot	Summarises a distribution with a box from the first to the third quartile, a line at the median and whiskers for the range.

5	Scatter plot (WebGL)	Each record is a point placed by two numeric variables, with a third variable shown by colour. WebGL draws large numbers of points quickly.

6	Polar bar chart	Bars arranged around a circle, where the angle represents a category (hour of the day) and the length represents a value. Suited to cyclical data.

7	Waterfall chart	Bars that show the increase or decrease from one period to the next, so successive changes can be seen one after another.

8	Histogram	Counts how many values fall into equal-width intervals (bins), showing the shape of a distribution.

9	Candlestick chart	For each period, a box and thin line show the opening value, closing value, highest value and lowest value.

# 4. KPI Definitions
KPI	Definition

Events	Number of events loaded.

Mean mag	Average magnitude of all events.

Max mag	Largest magnitude in the data.

Peak day	Highest number of events on a single day.

Anomaly days	Days whose count exceeds the 30-day rolling mean plus 3 standard deviations.

Period	First and last event dates (UTC).


# 5. Chart Guide
Hover over any chart for exact values, click legend entries to hide or show series, and use the toolbar that appears on hover to zoom, pan or reset the view.
# 	Chart type	What it shows and how to read it
1	Line	Daily event counts, the 30-day rolling mean and red markers on anomaly days. Shows trend and spikes.

2	Stacked area	Events per month (per week when the data spans under 6 months), stacked by magnitude class. Shows how the mix of event sizes changes.

3	Heatmap	Event counts for each weekday and hour of day (UTC). Brighter cells mean more events.

4	Box plot	Magnitude distribution for each year: median, quartiles and range.

5	Scatter (WebGL)	Every event as a point: time against magnitude, coloured by depth. Fast even with tens of thousands of points.

6	Polar bar	A 24-hour clock of event counts by hour (UTC). Longer bars mean more events in that hour.

7	Waterfall	Change in event count compared with the previous month (or week). Red is an increase, green a decrease.

8	Histogram	Distribution of the time gap between consecutive events on a log10 scale of minutes. The peak shows the typical gap.

9	Candlestick	Magnitude range per month (or week): first event, last event, maximum and minimum.

# 6. Example Snapshot and How to Read Results
The figures below come from the dashboard screenshot supplied for this project, using the live USGS feed for 29 October to 28 November 2026. The live feed changes, so a new load will differ.

•	Volume: 1,735 events, mean magnitude 3.73, maximum 6.8.

•	Busiest day: 88 events; no day exceeded the anomaly threshold, so the Anomaly days KPI was 0.

•	Trend: daily counts moved between roughly 20 and 88 per day, with the 30-day mean drifting down from about 70 to about 57 over the window.

•	Gaps: the histogram peaks at roughly 10 to 30 minutes between consecutive events, typical of a busy global catalogue.

•	Weekday and hour: no strong weekday or hourly pattern is expected for natural earthquakes; large differences usually reflect small sample sizes or catalogue effects.

•	Short window: with only 30 days, the box plot shows a single year and the waterfall and candlestick charts switch to weekly buckets.

# 7. Definitions and Method
•	Time zone: all timestamps are UTC.

•	Anomaly rule: daily count greater than the 30-day rolling mean plus 3 standard deviations (needs at least 7 days of history).

•	Weeks: when data spans fewer than 6 months, weeks start on Monday.

•	Sampling: the scatter chart shows at most 20,000 points; all KPIs and other charts use every event.

# 8. Technology and Deployment
•	Built with: HTML, CSS and JavaScript with Plotly.js 2.35.2 (MIT licence), loaded from the Plotly CDN. No installation or server is required.

•	Run locally: Double-click index.html. An internet connection is needed to load the chart library and the live earthquake data.

•	Publish online: Upload the contents of the dashboard folder to a GitHub repository and enable GitHub Pages (Settings, then Pages, then deploy from the main branch root). Netlify, Vercel and Cloudflare Pages also work by drag and drop.

•	Use your own data: Use the Upload cleaned CSV button with a file containing the columns time, latitude, longitude, depth, mag and place. The file is read in the browser and is not uploaded anywhere.
