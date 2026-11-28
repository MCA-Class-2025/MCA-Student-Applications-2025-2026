
from pathlib import Path

file = Path("dashboard/app.py")
code = file.read_text(encoding="utf-8")

start = code.index(
    "        cols = st.columns(5)",
    code.index('elif page == "ML Studio":')
)

html_end_marker = '""", unsafe_allow_html=True)'
html_end = code.index(html_end_marker, start) + len(html_end_marker)

end = code.index("        st.markdown(", html_end)

replacement = '''        cols = st.columns(5)

        for col, (_, result) in zip(cols, predictions.iterrows()):

            direction = result["Direction"]

            with col:
                with st.container(border=True):

                    st.caption(f"STOCK · {result['Ticker']}")

                    if direction == "UP":
                        st.success("UP ↑")
                    else:
                        st.error("DOWN ↓")

                    st.caption("Random Forest Prediction")

                    st.metric(
                        "XGBoost Return",
                        f"{result['XGBoost Return (%)']:+.3f}%"
                    )

                    st.metric(
                        "Linear Regression",
                        f"{result['Linear Regression Return (%)']:+.3f}%"
                    )

                    st.caption(
                        f"K-Means Cluster {result['Market Cluster']}"
                    )

'''

backup = Path("dashboard/app_before_card_fix.py")
backup.write_text(code, encoding="utf-8")

updated = code[:start] + replacement + code[end:]
file.write_text(updated, encoding="utf-8")

print("SUCCESS: Prediction cards updated!")
print("Backup saved as:", backup)
