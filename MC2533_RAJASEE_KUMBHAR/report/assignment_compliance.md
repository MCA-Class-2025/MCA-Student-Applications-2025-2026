# Assignment compliance

The professor's 11-page PDF was reread for the implementation. Statuses describe the current local submission. Academic submission dates and remote publication are recorded separately.

| PDF part | Requirements reviewed | Current evidence | Status |
|---|---|---|---|
| **A** | Name, purpose, source, dimensions and important fields of the original dataset. Identify model and original question types. Original application screenshot, original EDA and explanation. | Phase 1 §§1–2, original CSV, 35 PDF sources, reviewed manifest, charts 06 and 19, original upload Q&A screenshot 14. | COMPLETE |
| **B** | API names and providers, purposes, fields, GET/JSON/authentication, record and attribute counts, sample response, screenshot, request-to-row steps and Python. | Phase 1 §3, 19 × 26 API CSV, four providers with status counts, raw archives, successful real Pune GET in JSON and screenshot 15. | COMPLETE |
| **C** | Common attribute and rationale, join method and rationale, compare rows/attributes/IDs/nulls/duplicates, verify matching, unmatched, duplicate keys, loss, addition, conflicts and missing API responses. | Phase 1 §§4–5, many-to-one left join, raw and normalized key checks, 19 matched, 16 unmatched, no loss or inflation, status and conflict files. | COMPLETE |
| **D** | Dimensions, types, uniqueness, duplicate records/IDs, missing counts and percentages, treatment, inconsistent spelling/format/category/numeric/date/values, outliers and interpretations. | Phase 1 §6, profiles, consistency table, source-review evidence, IQR/Z-score flags, record-level outlier notes and missingness chart. | COMPLETE |
| **E** | EDA on API-derived variables, univariate mean/median/std/min/max/quartiles/distributions, two relationships, multivariate analysis. Minimum distribution, boxplot, two relationships, heatmap and fusion insight. | Phase 1 §7, charts 07–12, app screenshots 19–20 and executed notebook. API-only calculations use unique campus-dates. | COMPLETE |
| **F** | New attributes, populated new information, newly possible analyses, new data quality issues, new patterns and variables made more useful, with evidence. | Phase 2 §8 and computed six-row table in the notebook and app. | COMPLETE |
| **G** | At least five meaningful fused findings with evidence and interpretation. | Phase 2 §9, computed findings file, notebook and Streamlit app. | COMPLETE |
| **H** | Fused CSV, preparation, document creation, chunking where needed, embeddings, vector database, retriever, LLM and explanation of how API fields are available. | Phase 2 §10, 35 documents in each Chroma collection, equivalent retrieval, MiniLM/Groq, successful enhanced query and source citation in screenshot 16. | COMPLETE |
| **I** | Five original and five API-dependent questions. Record question, response, expected answer, supporting record and correctness. | Twenty observed Groq responses, verified sources, transcript digests and per-answer review, technical report appendix. | COMPLETE |
| **J** | Compare questions tested, correct/incorrect, completeness, relevance, hallucinations and measured time. Discuss usefulness with evidence. | Reviewed Part J table, reasons and comparison figure. The fused index answered five API-dependent questions where the original-only index appropriately abstained. | COMPLETE |
| **K** | Source, original/API/fused datasets, EDA notebook/scripts, RAG, screenshots, README, API references, results, required report headings and organized GitHub repository. | Local ZIP and reports cover all parts with the required 13 final report headings. Remote still serves the historical project until the user approves publication. | PARTIAL for GitHub publication |

## Historical course deadlines

The PDF specifies Phase 1 (A–E) by 31 August 2026 and Phase 2 (F–K) by 25 September 2026. Historical submission receipts were unavailable. These dates are excluded from technical implementation scoring.

## Detailed checklist

| PDF part | Requirement | Current evidence | Status |
|---|---|---|---|
| A1 | Dataset name and description | Report §2 | COMPLETE |
| A2 | Dataset source | Source manifest and 35 PDFs | COMPLETE |
| A3 | Record count | Original CSV, 35 | COMPLETE |
| A4 | Attribute count | Original CSV, 31 | COMPLETE |
| A5 | Important attributes | Report §2 and source review | COMPLETE |
| A6 | LLM used | Report §§2 and 10 | COMPLETE |
| A7 | Existing app purpose | Report §2 | COMPLETE |
| A8 | Original question types | Report §2 and demonstration | COMPLETE |
| A9 | Existing LLM screenshot | Screenshot 14 | COMPLETE |
| A10 | Original EDA results | Notebook A, verified counts | COMPLETE |
| A11 | EDA screenshot and explanation | Charts 06 and 19, Report §2 | COMPLETE |
| B1 | API names | Report §3 provider table | COMPLETE |
| B2 | API providers | Report §3 and references | COMPLETE |
| B3 | Purpose of each provider | Report §3 provider table | COMPLETE |
| B4 | Type of data obtained | Report §3 provider table | COMPLETE |
| B5 | Request method | GET in real request trace and source | COMPLETE |
| B6 | Response format | JSON in request trace | COMPLETE |
| B7 | Authentication | Report §3 and client User-Agent | COMPLETE |
| B8 | Record count | API CSV, 19 keys | COMPLETE |
| B9 | Attribute count | API CSV, 26 | COMPLETE |
| B10 | Sample API response | report/api_request_response.json | COMPLETE |
| B11 | API request/response screenshot | Screenshot 15 | COMPLETE |
| B12 | Important API fields | Report §3 with units and granularity | COMPLETE |
| B13 | Request through cleaned CSV row | Pune trace in Report §3 | COMPLETE |
| B14 | Relevant Python code | src/api_collection.py and src/data_cleaning.py | COMPLETE |
| B15 | Usable external data | Four contributing APIs with provider statuses and raw archives | COMPLETE |
| C1 | Common attributes | Campus, Analysis_Date matched to Campus, Date | COMPLETE |
| C2 | Rationale for the common attributes | Report §4 and analysis-date role | COMPLETE |
| C3 | Fusion method | Validated many-to-one left join | COMPLETE |
| C4 | Rationale for method | Preserves all notice records | COMPLETE |
| C5 | Compare records | Fusion comparison CSV | COMPLETE |
| C6 | Compare attributes | Fusion comparison CSV | COMPLETE |
| C7 | Compare unique identifiers | Fusion comparison CSV | COMPLETE |
| C8 | Compare missing values | Fusion comparison CSV | COMPLETE |
| C9 | Compare duplicate records | Fusion comparison CSV | COMPLETE |
| C10 | Verify matching records | 19 structural matches | COMPLETE |
| C11 | Verify unmatched records | 16 notices, all with incomplete keys | COMPLETE |
| C12 | Verify duplicate keys | Zero duplicate API keys and IDs, originals counted before cleaning | COMPLETE |
| C13 | Verify records lost | Zero | COMPLETE |
| C14 | Verify added records | Zero | COMPLETE |
| C15 | Verify conflicting values | Five source flags with explanations | COMPLETE |
| C16 | Verify missing API responses | Per-provider validation status counts | COMPLETE |
| C17 | Explain discrepancies | Report §5 and source review | COMPLETE |
| D1 | Fused dimensions | 35 × 56 | COMPLETE |
| D2 | Data types | Column quality profile | COMPLETE |
| D3 | Unique values | Column profile and category counts | COMPLETE |
| D4 | Duplicate records | Zero | COMPLETE |
| D5 | Duplicate identifiers | Zero | COMPLETE |
| D6 | Missing counts | 765 / 1,960 | COMPLETE |
| D7 | Missing percentages | 39.03% overall, per-column profile | COMPLETE |
| D8 | Worst missing attributes | Chart 13 and column profile | COMPLETE |
| D9 | Missing-value treatment | Report §6 and explicit nulls | COMPLETE |
| D10 | Inconsistent spelling | Institution variants and source conflict checks | COMPLETE |
| D11 | Different formats | ID, dates, and URL consistency checks | COMPLETE |
| D12 | Categorical consistency | Allowed notice categories test | COMPLETE |
| D13 | Numerical validity | Fee, environmental range and coordinate checks | COMPLETE |
| D14 | Date/time inconsistencies | Verified opening/deadline/event order and reported source conflict | COMPLETE |
| D15 | Original/API conflicts | Fusion conflict CSV | COMPLETE |
| D16 | Outlier detection | IQR and Z-score with unique API keys | COMPLETE |
| D17 | Valid observation versus error | Record-level notes, qualified fees and provider extremes | COMPLETE |
| E1 | Use new API fields | Fused weather and air-quality EDA | COMPLETE |
| E2 | Show analysis outputs | Executed notebook, report and screenshots | COMPLETE |
| E3 | Univariate mean | eda_statistics.csv | COMPLETE |
| E4 | Univariate median | eda_statistics.csv | COMPLETE |
| E5 | Univariate standard deviation | eda_statistics.csv | COMPLETE |
| E6 | Univariate minimum | eda_statistics.csv | COMPLETE |
| E7 | Univariate maximum | eda_statistics.csv | COMPLETE |
| E8 | Quartiles | eda_statistics.csv | COMPLETE |
| E9 | Distribution visualization | Chart 07 | COMPLETE |
| E10 | Boxplot | Chart 08 | COMPLETE |
| E11 | Relationship visualization 1 | Chart 09, unique campus-date rainfall vs temperature | COMPLETE |
| E12 | Relationship visualization 2 | Chart 10, rainfall by original category | COMPLETE |
| E13 | Multivariate EDA and correlation heatmap | Chart 11 with pairwise n | COMPLETE |
| E14 | Dedicated fusion result visualization | Chart 12, original category and API AQI | COMPLETE |
| F1 | New attributes | Report §8 and list by provider field | COMPLETE |
| F2 | New usable information | Populated values and denominators in coverage table | COMPLETE |
| F3 | Newly possible analysis | Report §8 and comparisons using model estimates | COMPLETE |
| F4 | New quality problems | Missing geocodes, incomplete Hipo, excluded REST Countries | COMPLETE |
| F5 | New relationships and patterns | Computed correlations and original-category comparisons | COMPLETE |
| F6 | Variables that became more useful | Role of campus, dates, and categories in Report §8 | COMPLETE |
| F7 | Support with examples/tables/visuals | Notebook and report §§7–8 | COMPLETE |
| G1 | At least five meaningful fused insights | Five computed findings in Report §9 | COMPLETE |
| G2 | Finding → Evidence → Interpretation | Each finding uses the required structure | COMPLETE |
| G3 | Interpretation beyond chart description | Interpretations restricted to linked sample and valid date roles | COMPLETE |
| H1 | Update knowledge base with fused data | 35 reviewed and provider-enriched records in active fused Chroma collection | COMPLETE |
| H2 | Fused CSV input | Report §10 and src/llm_rag.py | COMPLETE |
| H3 | Preparation | Provenance and null labels | COMPLETE |
| H4 | Record document creation | One text document per notice | COMPLETE |
| H5 | Chunking if applicable | Uploaded PDFs chunked, fused rows indexed whole | COMPLETE |
| H6 | Embeddings | MiniLM verified in local environment | COMPLETE |
| H7 | Vector DB | Content-versioned ChromaDB collections | COMPLETE |
| H8 | Retriever | Shared ID, date, institution and dense retrieval | COMPLETE |
| H9 | LLM | Same Groq model and instructions | COMPLETE |
| H10 | Availability of API facts | API fields, archive names and record IDs in fused context | COMPLETE |
| H11 | Working enhanced app | Live Pune answer and citation via UI and API | COMPLETE |
| I1 | Five answerable original questions | Q01–Q05, source PDF and page reference | COMPLETE |
| I2 | Five API-dependent questions | Q06–Q10 and archived provider evidence | COMPLETE |
| I3 | Question text | Paired transcript | COMPLETE |
| I4 | Actual model response | 20 observed responses verified by digest | COMPLETE |
| I5 | Expected answers | Source-based keys in transcript | COMPLETE |
| I6 | Supporting records | PDF page or raw archive and retrieved sources | COMPLETE |
| I7 | Correctness per answer | Manual review validates requested facts and unsupported claims | COMPLETE |
| J1 | Questions tested | 10 per system | COMPLETE |
| J2 | Correct answers | 4 original-only, 10 fused | COMPLETE |
| J3 | Incorrect answers | No wholly incorrect answers, one original-only partial and five appropriate abstentions | COMPLETE |
| J4 | Completeness | Fact completeness 50% and 100% | COMPLETE |
| J5 | Relevant information | Ten relevant responses per system including appropriate abstentions | COMPLETE |
| J6 | Hallucinated information | One unsupported original-only API identifier, none in this fused sample | COMPLETE |
| J7 | Response time if measured | Paired latency means in Part J | COMPLETE |
| J8 | Usefulness discussion | 5/5 API-dependent answers versus five correct abstentions on unavailable data | COMPLETE |
| J9 | Evidence-based conclusion | Reviewed transcript and fixed-corpus methodology | COMPLETE |
| K1 | Required source | Current source included in local ZIP | COMPLETE |
| K2 | Original dataset | Original CSV included | COMPLETE |
| K3 | API dataset | API CSV and evidence archives included | COMPLETE |
| K4 | Final fused CSV | Fused CSV included | COMPLETE |
| K5 | EDA notebook/script | Executed notebook and plotting scripts included | COMPLETE |
| K6 | LLM/RAG implementation | Both application modes and benchmark sources | COMPLETE |
| K7 | Screenshots | Current original, API trace, EDA, fused answer and comparison | COMPLETE |
| K8 | README | Run and regeneration commands | COMPLETE |
| K9 | API references | Report §13 and README | COMPLETE |
| K10 | Results and observations | Both phase reports and final report | COMPLETE |
| K11 | API collection source | src/api_collection.py | COMPLETE |
| K12 | Cleaning source | src/data_cleaning.py | COMPLETE |
| K13 | Fusion source | src/data_fusion.py | COMPLETE |
| K14 | EDA source | src/generate_visualizations.py and notebook | COMPLETE |
| K15 | Report introduction | §1 | COMPLETE |
| K16 | Report original dataset and LLM | §2 | COMPLETE |
| K17 | Report API collection | §3 | COMPLETE |
| K18 | Report fusion methodology | §4 | COMPLETE |
| K19 | Report validation | §5 | COMPLETE |
| K20 | Report quality | §6 | COMPLETE |
| K21 | Report EDA | §7 | COMPLETE |
| K22 | Report before and after fusion | §8 | COMPLETE |
| K23 | Report insights | §9 | COMPLETE |
| K24 | Report RAG integration | §10 | COMPLETE |
| K25 | Report LLM evaluation | §11 and paired appendix | COMPLETE |
| K26 | Report conclusion | §12 | COMPLETE |
| K27 | Report references | §13 | COMPLETE |
| K28 | Organized GitHub repository | Local tree and ZIP comply. Live remote update awaits authorization. | PARTIAL |
| K29 | Phase 1 report A–E | report/phase_1_report.pdf | COMPLETE |
| K30 | Phase 2 report F–K | report/phase_2_report.pdf | COMPLETE |
| K31 | Phase 1 historical due date | 31 August 2026. No receipt in scope. | UNVERIFIED |
| K32 | Phase 2 historical due date | 25 September 2026. No receipt in scope. | UNVERIFIED |
