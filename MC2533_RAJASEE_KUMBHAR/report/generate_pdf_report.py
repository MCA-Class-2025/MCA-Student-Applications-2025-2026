"""Generate the Phase 1, Phase 2 and final PDF reports from the current artifacts."""
from html import escape
import json
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, KeepTogether, LongTable, Paragraph, SimpleDocTemplate, Spacer, TableStyle

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "report"
QUALITY = REPORT / "data_quality"
SCREENSHOTS = ROOT / "SCREENSHOTS"

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def data_sections():
    original = pd.read_csv(ROOT / "data/original_dataset.csv")
    api = pd.read_csv(ROOT / "data/api_dataset.csv")
    val = read_json(QUALITY / "fusion_validation.json")
    quality = read_json(QUALITY / "quality_summary.json")
    analysis = read_json(QUALITY / "analysis_summary.json")
    comp = pd.read_csv(QUALITY / "fusion_comparison.csv")
    profile = pd.read_csv(QUALITY / "column_quality_profile.csv")
    checks = pd.read_csv(QUALITY / "consistency_checks.csv")
    outliers = pd.read_csv(QUALITY / "outlier_records.csv").fillna("")
    stats = pd.read_csv(QUALITY / "eda_statistics.csv")
    res = pd.read_csv(REPORT / "llm_evaluation_results.csv", keep_default_na=False)
    summary = pd.read_csv(REPORT / "llm_before_after_summary.csv")
    if len(res) != 20 or "Correctness" not in res or summary.empty:
        raise ValueError("Reports require the current reviewed 20-answer benchmark.")
    totals = summary.set_index("Evaluation Parameter")
    api_trace = read_json(REPORT / "api_request_response.json")
    sample = api.loc[api["API_Record_ID"].eq(api_trace["record_id"])].iloc[0]
    sample_values = api_trace["response"]["daily"]
    consistent_values = (
        float(sample_values["temperature_2m_max"][0]) == sample["Temperature_Max_C"]
        and float(sample_values["precipitation_sum"][0]) == sample["Precipitation_mm"]
    )
    if api_trace["http_status"] != 200 or not consistent_values:
        raise ValueError("The sample request did not reproduce the structured record.")

    def p(text):
        return ("p", text)

    def chart(name, caption):
        return ("image", name, caption)

    def table(frame, widths=None):
        return ("table", frame, widths)

    sources = pd.DataFrame([
        ("Nominatim (OpenStreetMap)", "Campus geocoding", "Coordinates and display address, WGS84 decimal degrees"),
        ("Open-Meteo historical weather", "Weather model context", "Daily max/min temperature (°C), precipitation (mm), weather code and maximum wind (km/h)"),
        ("Open-Meteo Air Quality", "Historical modeled air quality", "Mean of available hourly PM2.5/PM10 (µg/m³) and US AQI values"),
        ("Hipo Universities", "University registry comparison", "Published institution name, domain and first portal URL"),
    ], columns=["Provider/API", "Purpose", "Important fields"])
    providers = pd.DataFrame(
        [(column.removesuffix("_API_Status"), int(api[column].eq("ok").sum()),
          "; ".join(f"{status} {count}" for status, count in api[column].value_counts().items()))
         for column in api if column.endswith("_API_Status")],
        columns=["Source", "Complete rows", "Status counts in API CSV"],
    )
    coverage = pd.DataFrame(list(analysis["usable_api_fields"].items()), columns=["Field", "Populated requested rows"])
    fusion = pd.DataFrame([
        ("Matching and unmatched notices", f"{val['Matching_Records']} matched rows, {val['Unmatched_Original_Records']} unmatched"),
        ("Unique matched campus-dates", str(val["Matching_Unique_Key_Pairs"])),
        ("Unmatched keys", f"{val['Unmatched_Original_Key_Pairs']} complete original keys, {val['Unmatched_API_Key_Pairs']} API keys"),
        ("Raw duplicate API keys and IDs", f"{val['Duplicate_API_Composite_Keys']} and {val['Duplicate_API_IDs']}"),
        ("Repeated complete original keys", str(val["Repeated_Original_Complete_Keys"])),
        ("Notices lost and added", f"{val['Records_Lost_During_Fusion']} lost, {val['Records_Added_Through_API']} added"),
        ("Row multiplication", str(val["Fused_Row_Multiplication"])),
        ("Source conflict flags", str(val["Conflicting_Values_Detected"])),
        ("Weather and AQ coverage", f"{val['Notices_With_Weather_Data']} and {val['Notices_With_Air_Quality_Data']} notices respectively"),
    ], columns=["Validation check", "Result"])
    category_counts = ", ".join(f"{category} {count}" for category, count in original["Category"].value_counts().items())
    outlook = [
        p("All ten questions were asked of both systems using the same corpus, model, prompt instructions, retrieval limit and paired question order. Original-only uses the original attributes and the fused system adds provider context. The historical upload interface remains available as the independent original-app demonstration."),
        p(f"Model {res.iloc[0]['Model']}. The first query in the preserved run was recorded at {res.iloc[0]['Run_UTC']}. Exact dates, page counts, numeric values with units, and complete URLs were checked by source. Correctness also requires the absence of unsupported assertions. Factual completeness measures the share of requested facts supplied. Appropriate abstentions were relevant but have zero factual completeness for absent API facts."),
        table(summary, [0.50, .25, .25]),
        chart("18_llm_evaluation_outcomes.png", "Reviewed outcomes for the two systems on the same ten questions."),
        chart("17_llm_evaluation_ui.png", "Current Streamlit evaluation view."),
        p(f"Original-only answered {totals.at['Set 2 API correct','Original-only']} API-dependent questions correctly and the fused index answered {totals.at['Set 2 API correct','Enhanced fused']}. The five original-only abstentions accurately reflected missing provider context. One original-only response gave the correct fee but invented an API ID, so it was rated partial. The evaluation demonstrates API coverage in this fixed benchmark of ten questions."),
        ("appendix", "Paired response evidence", res),
    ]

    return [
        (1, "Introduction", [
            p("NoticeSenseAI answers questions about higher-education circulars. This study integrates the existing notice corpus with archived geocoding, weather, air quality and university-registry data and evaluates whether those fields improve grounded question answering.")
        ]),
        (2, "Original Dataset & Existing LLM", [
            p(f"Original reviewed notice dataset: {len(original)} PDFs and {len(original.columns)} attributes from SNDT Women’s University, VJTI and IIT Bombay. The source manifest preserves each PDF path and official institution URL where available. The initial SNDT admission checklist is a local departmental source."),
            p("Key fields include Notice_ID, institution, category, title, campus, issue or scheduled publication date, event dates, application opening, deadline and purpose, certificate validity, fee applicability, page count and provenance. Metadata dates are preserved as metadata and never used as issue dates. Reviewed source notes explain individual decisions."),
            p(f"Category counts are {category_counts}. Figure 2 shows the original category and institution distributions. The original uploaded-PDF assistant extracts and chunks selectable text, embeds with MiniLM, retrieves through ChromaDB and answers document-grounded questions via Groq. It handles topics such as required documents, fees and contact details."),
            chart("14_original_llm.png", "Original uploaded-PDF assistant answering an admissions question."),
            chart("06_eda_original_dataset.png", "Original-data EDA. Counts reflect this curated sample of local source PDFs."),
        ]),
        (3, "API Data Collection", [
            p("All contributing clients used HTTP GET and JSON without an API key in the recorded academic collection. Nominatim received an identifying User-Agent and rate-limited requests. Archived payloads are reused by campus-date. The older REST Countries experiment produced no usable fields and is excluded from the analytical dataset."),
            table(sources, [.28,.26,.46]), table(providers, [.26,.23,.51]),
            p(f"The API dataset contains {len(api)} requested campus-dates and {len(api.columns)} attributes. A concrete request is {api_trace['method']} {api_trace['url']}. The HTTP {api_trace['http_status']} JSON response was parsed by the daily date array, checked against the reviewed key, standardized and stored as {sample.API_Record_ID}, max temperature {sample.Temperature_Max_C:g} °C and rain {sample.Precipitation_mm:g} mm. The full request and response are in report/api_request_response.json. Collection and cleaning code are in src/api_collection.py and src/data_cleaning.py."),
            chart("15_api_request_response.png", "Successful public request showing its URL, status and actual JSON response."),
        ]),
        (4, "Data Fusion Methodology", [
            p("Common attributes are canonical Campus and reviewed Analysis_Date on the original side, matched to Campus and Date on the API side. Campus determines coordinates, while time-varying data are keyed to the exact date. Analysis_Date uses issue or scheduled publication dates where appropriate, and the first in-person event date for two specifically reviewed notices whose issue date is unknown."),
            p("The many-to-one left join preserves all original IDs, including notices without a usable date or location. Rows without valid coordinates retain their provider status and null environmental values. A structural matched key is distinct from successful environmental coverage."),
            table(comp),
        ]),
        (5, "Fusion Validation", [
            table(fusion, [.47,.53]),
            p("The unmatched notices have incomplete or ambiguous campus-date information. The Churchgate issuing campus was identified in the PDFs, but the geocoder returned no result for its exact lookup. Those two API rows retain registry and status evidence and no weather or AQ values. The conflict log preserves observed disagreements including Hipo/source-domain differences and the contradictory dates printed on one SNDT circular."),
            table(pd.read_csv(QUALITY / "fusion_conflicts.csv").fillna("")[["Notice_ID","Conflict_Type","Original_Value","API_Value"]], [.20,.41,.22,.17]),
        ]),
        (6, "Data Quality Assessment", [
            p(f"The fused dataset has {quality['rows']} rows, {quality['columns']} columns, {quality['duplicate_rows']} identical rows and {quality['duplicate_notice_ids']} duplicated notice IDs. There are {quality['total_missing_cells']} missing cells out of {quality['total_cells']} ({quality['overall_missing_pct']:.2f}%). The full profile lists types, unique counts and null percentages. Unresolved source or API values remain blank. Each EDA calculation states its population."),
            table(profile[["Column","Dtype","Unique_Values","Missing_Count","Missing_Pct"]].head(8), [.40,.15,.15,.15,.15]),
            table(checks, [.39,.12,.49]),
            p("IQR and Z-score checks were run independently for document fields and unique campus-dates. PDF length flags reflect the documented file extent. Archived provider extremes are retained as estimates and linked to their raw records. Fees with ambiguous applicability are blank; the confirmed MCA demand-draft amount has an explicit context. Negative or ambiguous notice durations are omitted."),
            table(outliers[["Attribute","Notice_ID","Value","IQR","ZScore"]].head(10), [.40,.23,.15,.11,.11]),
            chart("13_data_quality_missingness.png", "Fields with the highest missing percentages."),
        ]),
        (7, "EDA", [
            p("The first two figures describe univariate distributions. The two relationship charts examine rainfall with temperature and with notice category. The Pearson matrix gives pairwise sample sizes. The dedicated fusion figure combines the original notice category with an AQI threshold. Weather and AQ outputs are gridded model estimates and are not campus instrument measurements."),
            table(stats.drop(columns=["Unit_of_analysis"]), [.23,.085,.085,.085,.085,.085,.085,.085,.085]),
            chart("07_eda_univariate_distribution.png", "Distribution of maximum daily temperature and original document word counts."),
            chart("08_eda_univariate_boxplot.png", "Modeled US AQI by campus. Group sizes are shown."),
            chart("09_eda_bivariate_rainfall_temperature.png", "Rainfall and maximum temperature by unique campus-date."),
            chart("10_eda_bivariate_rainfall_by_category.png", "Rainfall in millimetres by original notice category."),
            chart("11_eda_multivariate_correlation_heatmap.png", "Correlation matrix with pairwise sample sizes."),
            chart("12_eda_fusion_aqi_by_category.png", "Fusion result. Each bar gives the share of linked notices in that category with modeled US AQI above 100."),
        ]),
        (8, "Before vs After Fusion Analysis", [
            table(pd.DataFrame(analysis["before_after"]), [.25,.75]),
            table(coverage, [.59,.41]),
        ]),
        (9, "Insights", [
            p("\n".join(f"{label} — {text}" for label, text in item.items())) for item in analysis["findings"]
        ]),
        (10, "LLM/RAG Integration", [
            p("Workflow: reviewed original/fused CSV → preparation and provenance → one text document per notice → MiniLM embedding → versioned ChromaDB collection → exact ID or date/institution and semantic retrieval → Groq response and citations. Uploaded PDFs are separately chunked. Tabular records are short enough to index whole. A content fingerprint isolates revised datasets; reopening the app with revised data uses the corresponding collection."),
            p("The enhanced record includes provider fields, units, API ID and raw archive names. The original-only index contains the same notice IDs without API fields. The shared prompt directs the LLM to use only context, cite a literal notice and API record where appropriate, and abstain when required information is missing."),
            chart("16_enhanced_llm.png", "Enhanced assistant answering an API-dependent question about the verified Pune test date."),
        ]),
        (11, "LLM Evaluation", outlook),
        (12, "Conclusion", [
            p(f"The reviewed pipeline preserves all {len(original)} originals and contributes usable historical weather context to {val['Notices_With_Weather_Data']} notices. The paired benchmark observed an API-dependent improvement from {totals.at['Set 2 API correct','Original-only']} to {totals.at['Set 2 API correct','Enhanced fused']}. The result applies to these questions and source records. Lookups without verified location/date are explicitly incomplete."),
            p("The local submission is organized under data, src, utils, notebooks, screenshots and report. The repository publication and historical course submission dates are separate from implementation verification."),
        ]),
        (13, "References", [
            p("Institutional source URLs and PDF paths: data/official_notice_manifest.csv and data/notice_source_review.csv."),
            p("OpenStreetMap Nominatim: https://nominatim.org/release-docs/latest/api/Search/ and https://operations.osmfoundation.org/policies/nominatim/. © OpenStreetMap contributors."),
            p("Open-Meteo historical weather: https://open-meteo.com/en/docs/historical-weather-api. Open-Meteo air quality and CAMS data sources: https://open-meteo.com/en/docs/air-quality-api."),
            p("Hipo University Domains: https://github.com/Hipo/university-domains-list-api. REST Countries legacy API status: https://github.com/restcountries/restcountries/blob/master/README.md."),
            p("Groq: https://console.groq.com/docs. ChromaDB: https://docs.trychroma.com/. LangChain: https://docs.langchain.com/."),
        ]),
    ]


def styles():
    paths = [Path("C:/Windows/Fonts/arial.ttf"), Path("C:/Windows/Fonts/arialbd.ttf")]
    if all(path.is_file() for path in paths):
        for name, path in zip(("NoticeBody", "NoticeBold"), paths):
            pdfmetrics.registerFont(TTFont(name, str(path)))
        regular, bold = "NoticeBody", "NoticeBold"
    else:
        regular, bold = "Helvetica", "Helvetica-Bold"
    basic = getSampleStyleSheet()
    basic.add(ParagraphStyle(name="NoticeText", fontName=regular, fontSize=10, leading=14, spaceAfter=8,
                             textColor=colors.HexColor("#1c303a")))
    basic.add(ParagraphStyle(name="NoticeTitle", fontName=bold, fontSize=26, leading=30, spaceAfter=14,
                             textColor=colors.HexColor("#143f49")))
    basic.add(ParagraphStyle(name="NoticeHeading", fontName=bold, fontSize=16, leading=20, spaceBefore=13, spaceAfter=7,
                             keepWithNext=True, textColor=colors.HexColor("#143f49")))
    basic.add(ParagraphStyle(name="NoticeCell", fontName=regular, fontSize=7.8, leading=10,
                             wordWrap="CJK", alignment=TA_LEFT))
    basic.add(ParagraphStyle(name="NoticeTableHeading", parent=basic["NoticeCell"], fontName=bold, textColor=colors.white))
    basic.add(ParagraphStyle(name="NoticeCaption", parent=basic["NoticeText"], fontSize=8.5, leading=11))
    return basic


def make_pdf(filename, title, sections):
    s = styles()
    doc = SimpleDocTemplate(str(REPORT / filename), pagesize=A4, leftMargin=43, rightMargin=43,
                            topMargin=44, bottomMargin=43, title=f"NoticeSenseAI - {title}")
    width = doc.width
    flow = [Paragraph("NoticeSenseAI", s["NoticeTitle"]), Paragraph(escape(title), s["NoticeHeading"]),
            Paragraph("Rajasee Kumbhar · MCA · P.G. Department of Computer Science, SNDT Women’s University", s["NoticeText"])]
    appendices = []
    def para(value, style):
        txt = escape(str(value)).replace("\n", "<br/>")
        return Paragraph(txt, s[style])

    for number, heading, blocks in sections:
        flow.append(para(f"{number}. {heading}", "NoticeHeading"))
        for kind, *values in blocks:
            if kind == "p":
                flow.append(para(values[0], "NoticeText"))
            elif kind == "table":
                df, relative = values
                relative = relative or [1 / len(df.columns)] * len(df.columns)
                rows = [[para(column, "NoticeTableHeading") for column in df]]
                rows.extend([para(value, "NoticeCell") for value in row] for row in df.itertuples(index=False, name=None))
                tbl = LongTable(rows, colWidths=[width * col / sum(relative) for col in relative], repeatRows=1, hAlign="LEFT")
                tbl.setStyle(TableStyle([
                    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#205666")),
                    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.whitesmoke, colors.HexColor("#e9f1f3")]),
                    ("VALIGN", (0,0), (-1,-1), "TOP"), ("TOPPADDING", (0,0), (-1,-1), 4),
                    ("BOTTOMPADDING", (0,0), (-1,-1), 4),
                ]))
                flow.extend([tbl, Spacer(1, 9)])
            elif kind == "image":
                name, caption = values
                file = SCREENSHOTS / name
                if not file.is_file():
                    flow.append(para(f"Evidence pending — {caption}", "NoticeCaption"))
                    continue
                iw, ih = ImageReader(str(file)).getSize()
                factor = min(width / iw, 405 / ih)
                flow.append(KeepTogether([Image(str(file), width=iw*factor, height=ih*factor),
                                          para(caption, "NoticeCaption"), Spacer(1, 8)]))
            elif kind == "appendix":
                appendices.append(tuple(values))

    for caption, frame in appendices:
        flow.extend([Spacer(1, 16), para(caption, "NoticeHeading")])
        for qid, group in frame.groupby("Question_ID"):
            sample = group.iloc[0]
            flow.append(para(f"{qid} · {sample.Question}", "NoticeHeading"))
            flow.append(para(f"Expected: {sample.Expected_Answer}\nSupporting record: {sample.Supporting_Record}", "NoticeText"))
            for row in group.itertuples():
                flow.append(para(
                    f"{row.System} · {row.Correctness} · {row.Latency_ms:.1f} ms\n{row.Actual_Response}\n"
                    f"Retrieved: {row.Retrieved_Sources}\nReview: {row.Review_Reason}\n"
                    f"Completeness: {row.Completeness:.0%} · Relevant: {row.Relevance} · Unsupported claims: {row.Unsupported_Claims}", "NoticeText"
                ))

    def footer(canvas, document):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#4c6872"))
        canvas.drawString(43, 26, "NoticeSenseAI  |  " + title)
        canvas.drawRightString(A4[0] - 43, 26, str(document.page))
        canvas.restoreState()
    doc.build(flow, onFirstPage=footer, onLaterPages=footer)


def write_markdown(sections):
    parts = ["# NoticeSenseAI · Technical report"]
    for number, heading, blocks in sections:
        parts.append(f"## {number}. {heading}")
        for kind, *values in blocks:
            if kind == "p":
                parts.append(values[0])
            elif kind == "image":
                filename, caption = values
                if (SCREENSHOTS / filename).is_file():
                    parts.append(f"![{caption}](../SCREENSHOTS/{filename})")
                else:
                    parts.append(f"Evidence pending — {caption}")
            elif kind == "table":
                df, _ = values
                rows = ["| " + " | ".join(map(str, df.columns)) + " |",
                        "| " + " | ".join(["---"] * len(df.columns)) + " |"]
                rows.extend("| " + " | ".join(str(value).replace("|", r"\|").replace("\n", " ") for value in record) + " |"
                            for record in df.itertuples(index=False, name=None))
                parts.append("\n".join(rows))
            elif kind == "appendix":
                parts.append("See [the full reviewed response log](llm_evaluation_results.csv).")
    (REPORT / "project_report.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sections = data_sections()
    write_markdown(sections)
    make_pdf("phase_1_report.pdf", "Phase 1 · Parts A–E", sections[:7] + [sections[-1]])
    make_pdf("phase_2_report.pdf", "Phase 2 · Parts F–K", sections[7:])
    make_pdf("project_report.pdf", "Final technical report · Parts A–K", sections)
