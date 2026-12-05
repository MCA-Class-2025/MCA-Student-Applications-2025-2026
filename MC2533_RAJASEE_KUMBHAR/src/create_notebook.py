"""Create the Parts A–G notebook using the same calculations as the app and report."""
from pathlib import Path

import nbformat as nbf


def build_fusion_eda_notebook():
    md, py = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
    cells = [
        md("# NoticeSenseAI · Data fusion and EDA\n\nParts A–G. Run from the repository or notebooks directory."),
        py("""from pathlib import Path
import os, sys, json
root = Path.cwd() if Path('data/original_dataset.csv').is_file() else Path.cwd().parent
os.chdir(root)
sys.path.insert(0, str(root))
import pandas as pd
from src.generate_visualizations import load_data, make_chart, descriptive_statistics, build_analysis, correlation_tables
original, api, fused = load_data()
quality = Path('report/data_quality')
validation = json.loads((quality / 'fusion_validation.json').read_text(encoding='utf-8'))
analysis = build_analysis(original, api, fused)"""),
        md("## A · Original dataset and existing LLM\nReviewed circulars from SNDT, VJTI, and IIT Bombay. The uploaded-PDF assistant retrieves passages using MiniLM and ChromaDB before answering with Groq. Reviewed date roles and campus are documented in the source manifest."),
        py("""print(original.shape)
display(original['Institution_Name'].value_counts())
display(original['Category'].value_counts())
fig = make_chart('original', original, fused)"""),
        md("## B · API data collection\nPublic HTTP GET / JSON. Nominatim provides coordinates, Open-Meteo supplies weather and modeled air quality, and Hipo supplies selected registry fields. One row per requested campus-date. REST Countries did not contribute usable fields."),
        py("""print(api.shape)
display(api[['API_Record_ID', 'Date', 'Temperature_Max_C', 'Air_Quality_Index_US_AQI']])
display(pd.DataFrame({c:api[c].value_counts() for c in api if c.endswith('_Status')}).fillna(0).astype(int))
request_evidence = Path('report/api_request_response.json')
if request_evidence.exists():
    print(request_evidence.read_text(encoding='utf-8'))"""),
        md("## C · Data fusion\nA validated many-to-one left join preserves every notice. Campus identifies the provider location. The reviewed analysis date is issue, specified publication, or the first verified in-person event date when issue is unavailable."),
        py("""display(pd.read_csv(quality / 'fusion_comparison.csv'))
print(json.dumps(validation, indent=2))
display(pd.read_csv(quality / 'fusion_conflicts.csv'))"""),
        md("## D · Data quality\nCompare types, unique values, and missingness. Preserve unresolved fields as null. View source conflicts and the IQR and Z-score evidence. An API outlier is a modeled estimate, and the raw archive identifies its source."),
        py("""display(pd.read_csv(quality / 'column_quality_profile.csv').head(20))
display(pd.read_csv(quality / 'consistency_checks.csv'))
display(pd.read_csv(quality / 'outlier_summary.csv'))
display(pd.read_csv(quality / 'outlier_records.csv'))
fig = make_chart('missing', original, fused)"""),
        md("## E · Fused EDA\nOriginal variables are analyzed per notice. API-only analyses use unique campus-date keys. Cross-source charts use matched notices and show sample sizes. Conditions are provider estimates on selected dates."),
        py("display(descriptive_statistics(fused))\nfig = make_chart('distribution', original, fused)"),
        py("fig = make_chart('boxplot', original, fused)"),
        py("fig = make_chart('weather', original, fused)"),
        py("fig = make_chart('category', original, fused)"),
        py("correlation, paired_counts = correlation_tables(fused)\ndisplay(paired_counts)\nfig = make_chart('correlation', original, fused)"),
        py("fig = make_chart('fusion', original, fused)"),
        md("## F · Before versus after fusion"),
        py("display(pd.DataFrame(analysis['before_after']))"),
        md("## G · Five evidence-based insights"),
        py("""for item in analysis['findings']:
    for label, value in item.items():
        print(f'{label}: {value}')
    print()"""),
    ]
    notebook = nbf.v4.new_notebook(cells=cells, metadata={
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}
    })
    nbf.write(notebook, "notebooks/fusion_eda.ipynb")


if __name__ == "__main__":
    build_fusion_eda_notebook()
