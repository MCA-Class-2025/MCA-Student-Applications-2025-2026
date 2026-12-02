import csv
import math
import os
import threading
from typing import Any, Dict, List, Optional, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split

from app.config import settings
from app.services.fusion_service import fusion_service
from app.utils.logger import logger


class AnalyticsDashboardService:
    """Read-only analytics service backed by PrepGenius_FUSED_DATASET_50000.csv,
    ml_results/ artifacts, and existing FusionService resource catalogs."""

    _instance: Optional["AnalyticsDashboardService"] = None

    def __init__(self) -> None:
        self._project_root = self._resolve_project_root()
        self._fused_csv_path = os.path.join(
            self._project_root, "data", "fused", "PrepGenius_FUSED_DATASET_50000.csv"
        )
        self._ml_results_dir = os.path.join(self._project_root, "ml_results")
        self._eda_dir = os.path.join(self._ml_results_dir, "task1_eda")
        self._models_dir = os.path.join(self._ml_results_dir, "models")

        self._df: Optional[pd.DataFrame] = None
        self._df_lock = threading.Lock()
        self._ml_diagnostics_lock = threading.Lock()
        self._confusion_matrices_cache: Optional[Dict[str, Any]] = None
        self._regression_points_cache: Optional[Dict[str, Any]] = None
        self._raw_catalog_stats_cache: Optional[Dict[str, Any]] = None
        self._resource_analytics_cache: Optional[Dict[str, Any]] = None

    @classmethod
    def get_instance(cls) -> "AnalyticsDashboardService":
        if cls._instance is None:
            cls._instance = AnalyticsDashboardService()
        return cls._instance

    def _resolve_project_root(self) -> str:
        # backend/app/services/analytics_dashboard_service.py -> project root
        here = os.path.dirname(os.path.abspath(__file__))
        candidate = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(here))))
        if os.path.exists(os.path.join(candidate, "data", "fused", "PrepGenius_FUSED_DATASET_50000.csv")):
            return candidate
        if os.path.exists(os.path.join(os.getcwd(), "data", "fused", "PrepGenius_FUSED_DATASET_50000.csv")):
            return os.getcwd()
        return os.path.dirname(settings.DATA_DIR)

    def _get_df(self) -> pd.DataFrame:
        if self._df is not None:
            return self._df
        with self._df_lock:
            if self._df is None:
                if not os.path.exists(self._fused_csv_path):
                    raise FileNotFoundError(f"Fused dataset not found: {self._fused_csv_path}")
                logger.info(f"Loading fused dataset for analytics dashboard: {self._fused_csv_path}")
                self._df = pd.read_csv(self._fused_csv_path)
                logger.info(f"Loaded fused dataset shape={self._df.shape}")
        return self._df

    def warm_up_async(self) -> None:
        """Warm up dataset and ML diagnostics in background so UI loads fast."""
        def _run() -> None:
            try:
                self._get_df()
                self._get_confusion_matrices()
                self._get_regression_points()
                self.get_resource_analytics()
            except Exception as exc:
                logger.warning(f"Analytics background warm-up warning: {exc}")

        thread = threading.Thread(target=_run, daemon=True, name="analytics-warmup")
        thread.start()

    def _filter_df(
        self,
        topic: Optional[str] = None,
        placement_status: Optional[str] = None,
    ) -> pd.DataFrame:
        df = self._get_df()
        filtered = df
        if topic and topic.strip().lower() not in ("all", ""):
            t_val = topic.strip()
            filtered = filtered[
                (filtered["topic_name"] == t_val) | (filtered["topic_id"] == t_val)
            ]
        if placement_status and placement_status.strip().lower() not in ("all", ""):
            p_val = placement_status.strip()
            filtered = filtered[filtered["Placement_Status"] == p_val]
        return filtered

    @staticmethod
    def _histogram(series: pd.Series, bins: int = 20, decimals: int = 2) -> List[Dict[str, Any]]:
        clean = pd.to_numeric(series, errors="coerce").dropna()
        if clean.empty:
            return []
        counts, edges = np.histogram(clean.to_numpy(), bins=bins)
        result = []
        for idx, count in enumerate(counts):
            start = round(float(edges[idx]), decimals)
            end = round(float(edges[idx + 1]), decimals)
            result.append({
                "bin_start": start,
                "bin_end": end,
                "label": f"{start}–{end}" if decimals > 0 else f"{int(start):,}–{int(end):,}",
                "count": int(count),
            })
        return result

    @staticmethod
    def _safe_float(val: Any, decimals: int = 4) -> Optional[float]:
        if val is None or (isinstance(val, float) and (math.isnan(val) or math.isinf(val))):
            return None
        return round(float(val), decimals)

    def get_filter_options(self) -> Dict[str, Any]:
        df = self._get_df()
        topics = sorted(df["topic_name"].dropna().unique().tolist())
        placements = sorted(df["Placement_Status"].dropna().unique().tolist())
        return {"topics": topics, "placement_statuses": placements}

    def get_overview(
        self,
        topic: Optional[str] = None,
        placement_status: Optional[str] = None,
    ) -> Dict[str, Any]:
        full_df = self._get_df()
        df = self._filter_df(topic=topic, placement_status=placement_status)
        n_rows = int(len(df))
        n_cols = int(full_df.shape[1])

        placed_cnt = int((df["Placement_Status"] == "Placed").sum()) if n_rows else 0
        not_placed_cnt = int((df["Placement_Status"] == "Not Placed").sum()) if n_rows else 0
        placement_rate = round((placed_cnt / n_rows) * 100, 2) if n_rows else 0.0

        avg_cgpa = self._safe_float(df["CGPA"].mean(), 4) if n_rows else 0.0
        avg_prog = self._safe_float(df["Programming_Skill"].mean(), 4) if n_rows else 0.0
        avg_emp = self._safe_float(df["Employability_Score"].mean(), 2) if n_rows else 0.0
        avg_salary = self._safe_float(df["Starting_Salary_USD"].mean(), 2) if n_rows else 0.0
        avg_hours = self._safe_float(df["Study_Hours_Per_Week"].mean(), 2) if n_rows else 0.0
        avg_interview = self._safe_float(df["Interview_Score"].mean(), 2) if n_rows else 0.0

        placement_dist = [
            {
                "name": "Placed",
                "count": placed_cnt,
                "percentage": round((placed_cnt / n_rows) * 100, 2) if n_rows else 0.0,
            },
            {
                "name": "Not Placed",
                "count": not_placed_cnt,
                "percentage": round((not_placed_cnt / n_rows) * 100, 2) if n_rows else 0.0,
            },
        ]

        topic_rows = []
        if n_rows:
            grouped = df.groupby("topic_name", dropna=False)
            for t_name, grp in grouped:
                t_cnt = int(len(grp))
                t_placed = int((grp["Placement_Status"] == "Placed").sum())
                topic_rows.append({
                    "topic": str(t_name),
                    "count": t_cnt,
                    "percentage": round((t_cnt / n_rows) * 100, 2),
                    "placed": t_placed,
                    "not_placed": t_cnt - t_placed,
                    "avg_cgpa": self._safe_float(grp["CGPA"].mean(), 3),
                    "avg_employability": self._safe_float(grp["Employability_Score"].mean(), 2),
                    "avg_salary": self._safe_float(grp["Starting_Salary_USD"].mean(), 2),
                })
            topic_rows.sort(key=lambda x: x["count"], reverse=True)

        # Student skill distribution (Programming_Skill 1..10 + mean of core skills)
        prog_counts = (
            df["Programming_Skill"].value_counts().sort_index() if n_rows else pd.Series(dtype=int)
        )
        programming_levels = [
            {"level": str(int(k)), "count": int(v)} for k, v in prog_counts.items()
        ]
        core_skill_averages = (
            [
                {"skill": "Programming Skill", "average": self._safe_float(df["Programming_Skill"].mean(), 2)},
                {"skill": "Communication", "average": self._safe_float(df["Communication_Skills"].mean(), 2)},
                {"skill": "Teamwork", "average": self._safe_float(df["Teamwork"].mean(), 2)},
                {"skill": "Problem Solving", "average": self._safe_float(df["Problem_Solving"].mean(), 2)},
            ]
            if n_rows
            else []
        )

        employability_hist = self._histogram(df["Employability_Score"], bins=18, decimals=1)
        salary_hist = self._histogram(df["Starting_Salary_USD"], bins=18, decimals=0)

        insights = self._generate_automatic_insights(df, full_df)

        return {
            "filters_applied": {
                "topic": topic or "All",
                "placement_status": placement_status or "All",
            },
            "kpis": {
                "total_students": n_rows,
                "dataset_total_students": int(len(full_df)),
                "total_attributes": n_cols,
                "placed_students": placed_cnt,
                "not_placed_students": not_placed_cnt,
                "placement_rate_pct": placement_rate,
                "avg_cgpa": avg_cgpa,
                "avg_programming_skill": avg_prog,
                "avg_employability_score": avg_emp,
                "avg_starting_salary": avg_salary,
                "avg_study_hours": avg_hours,
                "avg_interview_score": avg_interview,
            },
            "placement_distribution": placement_dist,
            "topic_distribution": topic_rows,
            "skill_distribution": {
                "programming_levels": programming_levels,
                "core_skill_averages": core_skill_averages,
            },
            "employability_distribution": employability_hist,
            "salary_distribution": salary_hist,
            "automatic_insights": insights,
        }

    def _generate_automatic_insights(self, df: pd.DataFrame, full_df: pd.DataFrame) -> List[Dict[str, Any]]:
        insights: List[Dict[str, Any]] = []
        n_rows = len(df)
        if n_rows == 0:
            return [{
                "id": "empty_filter",
                "category": "Filter",
                "title": "No Matching Student Records",
                "summary": "The current Topic and Placement Status combination returned 0 rows. Reset filters to inspect all 50,000 students.",
                "metric": "0 rows",
            }]

        # 1. Highest student count topic
        top_topic_counts = df["topic_name"].value_counts()
        top_topic = str(top_topic_counts.index[0])
        top_topic_cnt = int(top_topic_counts.iloc[0])
        insights.append({
            "id": "top_topic",
            "category": "Topic Distribution",
            "title": "Dominant Academic Topic",
            "summary": f"{top_topic} accounts for the largest cohort with {top_topic_cnt:,} students ({(top_topic_cnt / n_rows) * 100:.2f}% of selection).",
            "metric": f"{(top_topic_cnt / n_rows) * 100:.1f}%",
        })

        # 2. Strongest correlation with Employability_Score
        skill_cols = [
            "CGPA",
            "Programming_Skill",
            "Projects_Completed",
            "Study_Hours_Per_Week",
            "Interview_Score",
            "Communication_Skills",
            "Teamwork",
            "Problem_Solving",
        ]
        corrs = {}
        for col in skill_cols:
            if df[col].nunique() > 1 and df["Employability_Score"].nunique() > 1:
                c_val = float(df[col].corr(df["Employability_Score"]))
                if not math.isnan(c_val):
                    corrs[col] = c_val
        if corrs:
            best_col = max(corrs, key=lambda k: abs(corrs[k]))
            best_r = corrs[best_col]
            second_sorted = sorted(corrs.items(), key=lambda x: abs(x[1]), reverse=True)
            runner_up = f" Followed by {second_sorted[1][0].replace('_', ' ')} (r = {second_sorted[1][1]:.3f})." if len(second_sorted) > 1 else ""
            insights.append({
                "id": "employability_corr",
                "category": "Correlation",
                "title": "Strongest Driver of Employability",
                "summary": f"{best_col.replace('_', ' ')} exhibits the strongest linear correlation with Employability Score (r = {best_r:.4f}).{runner_up}",
                "metric": f"r = {best_r:.3f}",
            })

        # 3. Placement percentage
        placed_cnt = int((df["Placement_Status"] == "Placed").sum())
        placed_pct = (placed_cnt / n_rows) * 100
        insights.append({
            "id": "placement_rate",
            "category": "Placement",
            "title": "Overall Placement Rate",
            "summary": f"{placed_cnt:,} out of {n_rows:,} students ({placed_pct:.2f}%) achieved placement; {n_rows - placed_cnt:,} ({100 - placed_pct:.2f}%) remain unplaced.",
            "metric": f"{placed_pct:.2f}%",
        })

        # 4. Best Classification & Regression models from actual CSVs
        cls_rows = self._read_classification_csv()
        if cls_rows:
            best_cls = max(cls_rows, key=lambda r: r["Accuracy"])
            insights.append({
                "id": "best_classifier",
                "category": "Classification ML",
                "title": "Top Placement Classifier",
                "summary": f"{best_cls['Model']} achieved the highest classification accuracy at {best_cls['Accuracy'] * 100:.2f}% (F1 = {best_cls['F1 Score']:.4f}).",
                "metric": f"{best_cls['Accuracy'] * 100:.2f}%",
            })

        reg_rows = self._read_regression_csv()
        if reg_rows:
            best_mae = min(reg_rows, key=lambda r: r["MAE"])
            insights.append({
                "id": "best_regressor",
                "category": "Regression ML",
                "title": "Lowest Salary Prediction Error",
                "summary": f"{best_mae['Model']} delivered the lowest MAE at ${best_mae['MAE']:,.2f} and highest R² ({best_mae['R2']:.4f}).",
                "metric": f"${best_mae['MAE']:,.0f} MAE",
            })

        # 5. Missing dynamic resource topics (from full fused dataset)
        missing_mask = full_df["youtube_resource_available"] == "No"
        if missing_mask.any():
            missing_by_topic = full_df.loc[missing_mask, "topic_name"].value_counts()
            topic_str = ", ".join([f"{t} ({c:,})" for t, c in missing_by_topic.items()])
            total_missing_rows = int(missing_mask.sum())
            insights.append({
                "id": "missing_resources",
                "category": "Data Fusion",
                "title": "Topics Without Dynamic API Matches",
                "summary": f"{total_missing_rows:,} records ({(total_missing_rows / len(full_df)) * 100:.2f}%) lack dynamic Book/YouTube matches in the fused CSV: {topic_str}.",
                "metric": f"{total_missing_rows:,} rows",
            })

        return insights

    def get_student_analytics(
        self,
        topic: Optional[str] = None,
        placement_status: Optional[str] = None,
    ) -> Dict[str, Any]:
        df = self._filter_df(topic=topic, placement_status=placement_status)
        full_df = self._get_df()
        n_rows = len(df)

        # Placement status by topic (always helpful across filtered set)
        placement_by_topic = []
        if n_rows:
            for t_name, grp in df.groupby("topic_name"):
                placed = int((grp["Placement_Status"] == "Placed").sum())
                not_placed = int((grp["Placement_Status"] == "Not Placed").sum())
                placement_by_topic.append({
                    "topic": str(t_name),
                    "placed": placed,
                    "not_placed": not_placed,
                    "total": int(len(grp)),
                })
            placement_by_topic.sort(key=lambda x: x["total"], reverse=True)

        # Discrete distributions
        def value_dist(col: str) -> List[Dict[str, Any]]:
            if not n_rows:
                return []
            vc = df[col].value_counts().sort_index()
            return [{"label": str(k), "count": int(v)} for k, v in vc.items()]

        # Sampled scatter points (deterministic seed 42, up to 350 points)
        def scatter_data(x_col: str, y_col: str) -> Dict[str, Any]:
            if n_rows == 0:
                return {"pearson_r": 0.0, "points": []}
            r_val = float(df[x_col].corr(df[y_col])) if (df[x_col].nunique() > 1 and df[y_col].nunique() > 1) else 0.0
            if math.isnan(r_val):
                r_val = 0.0
            sample_n = min(350, n_rows)
            sample_df = df.sample(n=sample_n, random_state=42)
            points = [
                {
                    "x": round(float(row[x_col]), 3),
                    "y": round(float(row[y_col]), 2),
                    "placement": str(row["Placement_Status"]),
                    "topic": str(row["topic_name"]),
                }
                for _, row in sample_df.iterrows()
            ]
            return {"pearson_r": round(r_val, 4), "points": points}

        return {
            "total_filtered": int(n_rows),
            "dataset_total": int(len(full_df)),
            "cgpa_distribution": self._histogram(df["CGPA"], bins=20, decimals=2),
            "programming_skill_distribution": value_dist("Programming_Skill"),
            "study_hours_distribution": self._histogram(df["Study_Hours_Per_Week"], bins=15, decimals=0),
            "projects_completed_distribution": value_dist("Projects_Completed"),
            "communication_skills_distribution": value_dist("Communication_Skills"),
            "interview_score_distribution": self._histogram(df["Interview_Score"], bins=18, decimals=0),
            "placement_by_topic": placement_by_topic,
            "cgpa_vs_employability": scatter_data("CGPA", "Employability_Score"),
            "programming_vs_employability": scatter_data("Programming_Skill", "Employability_Score"),
            "salary_vs_employability": scatter_data("Employability_Score", "Starting_Salary_USD"),
        }

    def _stratified_sample(self, df: pd.DataFrame, max_n: int) -> pd.DataFrame:
        n_rows = len(df)
        if n_rows <= max_n:
            return df
        if "Placement_Status" in df.columns and df["Placement_Status"].nunique() > 1:
            parts = []
            for _, grp in df.groupby("Placement_Status"):
                take_n = max(1, int(round((len(grp) / n_rows) * max_n)))
                parts.append(grp.sample(n=min(take_n, len(grp)), random_state=42))
            sampled = pd.concat(parts, ignore_index=False)
            if len(sampled) > max_n:
                sampled = sampled.sample(n=max_n, random_state=42)
            return sampled
        return df.sample(n=max_n, random_state=42)

    @staticmethod
    def _build_scatter_with_trend(
        full_df: pd.DataFrame,
        sample_df: pd.DataFrame,
        x_col: str,
        y_col: str,
    ) -> Dict[str, Any]:
        if full_df.empty:
            return {
                "pearson_r": 0.0,
                "sample_size": 0,
                "total_records": 0,
                "trend_line": None,
                "points": [],
            }

        x_all = pd.to_numeric(full_df[x_col], errors="coerce")
        y_all = pd.to_numeric(full_df[y_col], errors="coerce")
        valid = x_all.notna() & y_all.notna()
        x_vals = x_all[valid].to_numpy(dtype=float)
        y_vals = y_all[valid].to_numpy(dtype=float)

        r_val = 0.0
        trend_line = None
        if len(x_vals) > 1 and np.std(x_vals) > 0:
            if np.std(y_vals) > 0:
                corr = float(np.corrcoef(x_vals, y_vals)[0, 1])
                r_val = 0.0 if math.isnan(corr) else round(corr, 4)
            slope, intercept = np.polyfit(x_vals, y_vals, 1)
            x_min = float(np.min(x_vals))
            x_max = float(np.max(x_vals))
            trend_line = {
                "slope": round(float(slope), 4),
                "intercept": round(float(intercept), 4),
                "x_min": round(x_min, 3),
                "x_max": round(x_max, 3),
                "y_start": round(float(slope * x_min + intercept), 3),
                "y_end": round(float(slope * x_max + intercept), 3),
            }

        points = [
            {
                "student_id": str(row["Student_ID"]),
                "x": round(float(row[x_col]), 3),
                "y": round(float(row[y_col]), 2),
                "placement": str(row["Placement_Status"]),
                "topic": str(row["topic_name"]),
            }
            for _, row in sample_df.iterrows()
        ]
        return {
            "pearson_r": r_val,
            "sample_size": len(points),
            "total_records": int(len(full_df)),
            "trend_line": trend_line,
            "points": points,
        }

    @staticmethod
    def _build_violin_group(series: pd.Series, group_name: str, grid_points: int = 41) -> Dict[str, Any]:
        clean = pd.to_numeric(series, errors="coerce").dropna()
        cnt = int(len(clean))
        if cnt == 0:
            return {
                "group": group_name,
                "count": 0,
                "min": 0.0,
                "q1": 0.0,
                "median": 0.0,
                "mean": 0.0,
                "q3": 0.0,
                "max": 0.0,
                "std": 0.0,
                "is_point_mass": True,
                "density_curve": [],
            }

        arr = clean.to_numpy(dtype=float)
        std_val = float(np.std(arr, ddof=1)) if cnt > 1 else 0.0
        min_v = float(np.min(arr))
        max_v = float(np.max(arr))
        q1_v = float(np.quantile(arr, 0.25))
        med_v = float(np.quantile(arr, 0.50))
        q3_v = float(np.quantile(arr, 0.75))
        mean_v = float(np.mean(arr))

        if std_val <= 1e-9 or max_v - min_v <= 1e-9:
            return {
                "group": group_name,
                "count": cnt,
                "min": round(min_v, 3),
                "q1": round(q1_v, 3),
                "median": round(med_v, 3),
                "mean": round(mean_v, 3),
                "q3": round(q3_v, 3),
                "max": round(max_v, 3),
                "std": 0.0,
                "is_point_mass": True,
                "density_curve": [{"value": round(min_v, 3), "density": 1.0}],
            }

        # Deterministic subsample up to 5,000 points for fast Gaussian KDE
        if cnt > 5000:
            kde_arr = clean.sample(n=5000, random_state=42).to_numpy(dtype=float)
        else:
            kde_arr = arr

        n_kde = len(kde_arr)
        iqr_v = q3_v - q1_v
        scale = min(std_val, iqr_v / 1.34) if iqr_v > 0 else std_val
        bw = max(0.9 * scale * (n_kde ** (-0.2)), (max_v - min_v) * 0.025)

        grid = np.linspace(min_v, max_v, grid_points)
        diffs = (grid[:, None] - kde_arr[None, :]) / bw
        densities = np.mean(np.exp(-0.5 * (diffs ** 2)), axis=1) / (bw * math.sqrt(2 * math.pi))
        max_d = float(np.max(densities)) or 1.0
        norm_densities = densities / max_d

        curve = [
            {"value": round(float(v), 3), "density": round(float(d), 4)}
            for v, d in zip(grid, norm_densities)
        ]
        return {
            "group": group_name,
            "count": cnt,
            "min": round(min_v, 3),
            "q1": round(q1_v, 3),
            "median": round(med_v, 3),
            "mean": round(mean_v, 3),
            "q3": round(q3_v, 3),
            "max": round(max_v, 3),
            "std": round(std_val, 3),
            "is_point_mass": False,
            "density_curve": curve,
        }

    def get_advanced_visualizations(
        self,
        topic: Optional[str] = None,
        placement_status: Optional[str] = None,
    ) -> Dict[str, Any]:
        df = self._filter_df(topic=topic, placement_status=placement_status)
        full_df = self._get_df()
        n_rows = int(len(df))

        # 1. Bubble Chart (250 stratified sample)
        bubble_sample = self._stratified_sample(df, 250)
        bubble_points = [
            {
                "student_id": str(row["Student_ID"]),
                "x": round(float(row["Programming_Skill"]), 2),
                "y": round(float(row["Employability_Score"]), 2),
                "size": int(row["Projects_Completed"]),
                "placement": str(row["Placement_Status"]),
                "cgpa": round(float(row["CGPA"]), 2),
                "salary": int(row["Starting_Salary_USD"]),
                "topic": str(row["topic_name"]),
                "major": str(row["Major"]),
            }
            for _, row in bubble_sample.iterrows()
        ]

        # 2. Three Scatter Plots with OLS Trend Lines (350 stratified sample)
        scatter_sample = self._stratified_sample(df, 350)
        scatter_plots = {
            "cgpa_vs_salary": self._build_scatter_with_trend(
                df, scatter_sample, "CGPA", "Starting_Salary_USD"
            ),
            "study_hours_vs_cgpa": self._build_scatter_with_trend(
                df, scatter_sample, "Study_Hours_Per_Week", "CGPA"
            ),
            "programming_vs_interview": self._build_scatter_with_trend(
                df, scatter_sample, "Programming_Skill", "Interview_Score"
            ),
        }

        # 3. Radar Chart (Placed vs Not Placed average skill profiles across full filtered cohort)
        radar_axes = [
            {"key": "Programming_Skill", "label": "Programming Skill", "max_scale": 10},
            {"key": "Communication_Skills", "label": "Communication Skills", "max_scale": 10},
            {"key": "Teamwork", "label": "Teamwork", "max_scale": 10},
            {"key": "Problem_Solving", "label": "Problem Solving", "max_scale": 10},
            {"key": "Interview_Score", "label": "Interview Score", "max_scale": 100},
        ]
        radar_series = []
        for status_val in ["Placed", "Not Placed"]:
            grp = df[df["Placement_Status"] == status_val]
            if grp.empty:
                continue
            raw_vals = {}
            norm_vals = {}
            for ax in radar_axes:
                avg_val = float(grp[ax["key"]].mean())
                raw_vals[ax["key"]] = round(avg_val, 2)
                norm_vals[ax["key"]] = round((avg_val / ax["max_scale"]) * 100.0, 2)
            radar_series.append({
                "name": status_val,
                "count": int(len(grp)),
                "raw_values": raw_vals,
                "normalized_values": norm_vals,
            })

        # 4. Treemap across the 6 subject/topic areas
        treemap_items = []
        if n_rows:
            for t_name, grp in df.groupby("topic_name", dropna=False):
                cnt = int(len(grp))
                placed_cnt = int((grp["Placement_Status"] == "Placed").sum())
                subj_area = str(grp["subject_area"].iloc[0]) if "subject_area" in grp.columns else ""
                treemap_items.append({
                    "topic": str(t_name),
                    "subject_area": subj_area,
                    "count": cnt,
                    "percentage": round((cnt / n_rows) * 100.0, 2),
                    "placed": placed_cnt,
                    "not_placed": cnt - placed_cnt,
                    "placement_rate_pct": round((placed_cnt / cnt) * 100.0, 2),
                    "avg_cgpa": round(float(grp["CGPA"].mean()), 3),
                    "avg_employability": round(float(grp["Employability_Score"].mean()), 2),
                    "avg_salary": round(float(grp["Starting_Salary_USD"].mean()), 2),
                })
            treemap_items.sort(key=lambda x: x["count"], reverse=True)

        # 5. Violin Plots (CGPA and Starting_Salary_USD by Placement_Status)
        violin_vars = [
            {"key": "CGPA", "label": "CGPA (2.00 – 4.00)", "unit": ""},
            {"key": "Starting_Salary_USD", "label": "Starting Salary (USD)", "unit": "$"},
        ]
        violin_plots = []
        for var in violin_vars:
            groups_data = []
            for status_val in ["Placed", "Not Placed"]:
                grp = df[df["Placement_Status"] == status_val]
                if not grp.empty:
                    groups_data.append(self._build_violin_group(grp[var["key"]], status_val))
            all_series = pd.to_numeric(df[var["key"]], errors="coerce").dropna() if n_rows else pd.Series(dtype=float)
            violin_plots.append({
                "variable": var["key"],
                "label": var["label"],
                "unit": var["unit"],
                "domain_min": round(float(all_series.min()), 2) if not all_series.empty else 0.0,
                "domain_max": round(float(all_series.max()), 2) if not all_series.empty else 1.0,
                "groups": groups_data,
            })

        # 6. Parallel Coordinates (120 stratified sample, normalized 0..1)
        pc_axes_spec = [
            {"key": "CGPA", "label": "CGPA"},
            {"key": "Study_Hours_Per_Week", "label": "Study Hrs"},
            {"key": "Programming_Skill", "label": "Programming"},
            {"key": "Communication_Skills", "label": "Comm. Skills"},
            {"key": "Interview_Score", "label": "Interview"},
            {"key": "Employability_Score", "label": "Employability"},
        ]
        pc_axes = []
        for ax in pc_axes_spec:
            col_s = pd.to_numeric(df[ax["key"]], errors="coerce").dropna() if n_rows else pd.Series(dtype=float)
            ax_min = float(col_s.min()) if not col_s.empty else 0.0
            ax_max = float(col_s.max()) if not col_s.empty else 1.0
            pc_axes.append({
                "key": ax["key"],
                "label": ax["label"],
                "min": round(ax_min, 2),
                "max": round(ax_max, 2),
            })

        pc_sample = self._stratified_sample(df, 120)
        pc_records = []
        for _, row in pc_sample.iterrows():
            raw_map: Dict[str, float] = {}
            norm_map: Dict[str, float] = {}
            for ax in pc_axes:
                val = float(row[ax["key"]])
                raw_map[ax["key"]] = round(val, 2)
                span = ax["max"] - ax["min"]
                norm_map[ax["key"]] = round((val - ax["min"]) / span, 4) if span > 0 else 0.5
            pc_records.append({
                "student_id": str(row["Student_ID"]),
                "placement": str(row["Placement_Status"]),
                "topic": str(row["topic_name"]),
                "values": raw_map,
                "normalized": norm_map,
            })

        # 7. Advanced Correlation Heatmap (12 academic, skill, employability & salary variables)
        heatmap_specs = [
            {"key": "CGPA", "label": "CGPA", "category": "Academic"},
            {"key": "Study_Hours_Per_Week", "label": "Study Hours", "category": "Academic"},
            {"key": "Attendance_Percentage", "label": "Attendance %", "category": "Academic"},
            {"key": "Programming_Skill", "label": "Programming", "category": "Skill"},
            {"key": "Projects_Completed", "label": "Projects", "category": "Skill"},
            {"key": "Internships", "label": "Internships", "category": "Skill"},
            {"key": "Communication_Skills", "label": "Communication", "category": "Skill"},
            {"key": "Teamwork", "label": "Teamwork", "category": "Skill"},
            {"key": "Problem_Solving", "label": "Problem Solving", "category": "Skill"},
            {"key": "Interview_Score", "label": "Interview Score", "category": "Employability"},
            {"key": "Employability_Score", "label": "Employability", "category": "Employability"},
            {"key": "Starting_Salary_USD", "label": "Starting Salary", "category": "Salary"},
        ]
        hm_keys = [h["key"] for h in heatmap_specs if h["key"] in df.columns]
        hm_meta = [h for h in heatmap_specs if h["key"] in df.columns]
        hm_values: List[List[float]] = []
        hm_top_pairs: List[Dict[str, Any]] = []

        if n_rows > 1 and hm_keys:
            corr_df = df[hm_keys].corr().fillna(0.0).round(4)
            hm_values = corr_df.values.tolist()
            for i in range(len(hm_keys)):
                for j in range(i + 1, len(hm_keys)):
                    r_v = float(corr_df.iloc[i, j])
                    hm_top_pairs.append({
                        "var_a": hm_meta[i]["label"],
                        "var_b": hm_meta[j]["label"],
                        "correlation": round(r_v, 4),
                    })
            hm_top_pairs.sort(key=lambda x: abs(x["correlation"]), reverse=True)

        return {
            "filters_applied": {
                "topic": topic or "All",
                "placement_status": placement_status or "All",
            },
            "total_filtered": n_rows,
            "dataset_total": int(len(full_df)),
            "bubble_chart": {
                "sample_size": len(bubble_points),
                "total_records": n_rows,
                "points": bubble_points,
            },
            "scatter_plots": scatter_plots,
            "radar_chart": {
                "total_records": n_rows,
                "axes": radar_axes,
                "series": radar_series,
            },
            "treemap": {
                "total_records": n_rows,
                "items": treemap_items,
            },
            "violin_plots": {
                "total_records": n_rows,
                "plots": violin_plots,
            },
            "parallel_coordinates": {
                "sample_size": len(pc_records),
                "total_records": n_rows,
                "axes": pc_axes,
                "records": pc_records,
            },
            "advanced_heatmap": {
                "total_records": n_rows,
                "variables": hm_meta,
                "matrix": hm_values,
                "top_pairs": hm_top_pairs[:8],
            },
        }

    def get_dataset_schema_and_stats(self) -> Dict[str, Any]:
        df = self._get_df()
        n_rows, n_cols = df.shape
        missing_series = df.isnull().sum()
        total_missing = int(missing_series.sum())
        duplicate_count = int(df.duplicated().sum())

        columns_info = []
        for col in df.columns:
            miss = int(missing_series[col])
            non_null_series = df[col].dropna()
            sample_val = str(non_null_series.iloc[0]) if not non_null_series.empty else None
            if sample_val and len(sample_val) > 60:
                sample_val = sample_val[:57] + "..."
            columns_info.append({
                "column": col,
                "dtype": str(df[col].dtype),
                "non_null_count": int(n_rows - miss),
                "missing_count": miss,
                "missing_pct": round((miss / n_rows) * 100, 2),
                "unique_count": int(df[col].nunique(dropna=True)),
                "sample_value": sample_val,
            })

        numeric_cols = [
            "Age",
            "Attendance_Percentage",
            "Study_Hours_Per_Week",
            "CGPA",
            "Programming_Skill",
            "Projects_Completed",
            "Certifications",
            "Hackathons",
            "Internships",
            "Resume_Score",
            "Communication_Skills",
            "Teamwork",
            "Problem_Solving",
            "Interview_Score",
            "Employability_Score",
            "Starting_Salary_USD",
        ]
        descriptive_stats = []
        for col in numeric_cols:
            if col in df.columns:
                s = df[col].dropna()
                descriptive_stats.append({
                    "column": col,
                    "count": int(s.count()),
                    "mean": round(float(s.mean()), 4),
                    "median": round(float(s.median()), 4),
                    "std": round(float(s.std()), 4),
                    "min": round(float(s.min()), 4),
                    "q25": round(float(s.quantile(0.25)), 4),
                    "q75": round(float(s.quantile(0.75)), 4),
                    "max": round(float(s.max()), 4),
                })

        return {
            "dataset_name": "PrepGenius_FUSED_DATASET_50000.csv",
            "file_path": "data/fused/PrepGenius_FUSED_DATASET_50000.csv",
            "rows": int(n_rows),
            "columns": int(n_cols),
            "total_missing_cells": total_missing,
            "duplicate_rows": duplicate_count,
            "columns_with_missing": int((missing_series > 0).sum()),
            "schema": columns_info,
            "descriptive_stats": descriptive_stats,
        }

    def get_dataset_rows(
        self,
        page: int = 1,
        limit: int = 20,
        q: Optional[str] = None,
        topic: Optional[str] = None,
        placement_status: Optional[str] = None,
    ) -> Dict[str, Any]:
        df = self._filter_df(topic=topic, placement_status=placement_status)
        if q and q.strip():
            needle = q.strip().lower()
            search_cols = [
                "Student_ID",
                "Major",
                "Career_Field",
                "topic_name",
                "city",
                "Placement_Status",
                "Company_Tier",
                "dynamic_book_title",
                "dynamic_video_title",
            ]
            mask = pd.Series(False, index=df.index)
            for col in search_cols:
                if col in df.columns:
                    mask = mask | df[col].astype(str).str.lower().str.contains(needle, regex=False, na=False)
            df = df[mask]

        total = int(len(df))
        page = max(1, page)
        limit = max(1, min(100, limit))
        total_pages = math.ceil(total / limit) if total > 0 else 1
        start = (page - 1) * limit
        end = start + limit

        display_cols = [
            "Student_ID",
            "Gender",
            "University_Year",
            "Major",
            "Career_Field",
            "CGPA",
            "Programming_Skill",
            "Study_Hours_Per_Week",
            "Projects_Completed",
            "Interview_Score",
            "Employability_Score",
            "Placement_Status",
            "Company_Tier",
            "Starting_Salary_USD",
            "topic_name",
            "city",
            "youtube_resource_available",
            "book_resource_available",
            "dynamic_book_title",
            "dynamic_video_title",
        ]
        cols_present = [c for c in display_cols if c in df.columns]
        page_df = df.iloc[start:end][cols_present].copy()
        records = page_df.where(pd.notnull(page_df), None).to_dict(orient="records")

        # Ensure NaN doesn't leak in dict values
        cleaned_records = []
        for rec in records:
            cleaned_records.append({
                k: (None if isinstance(v, float) and math.isnan(v) else v)
                for k, v in rec.items()
            })

        return {
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": total_pages,
            "columns": cols_present,
            "data": cleaned_records,
        }

    def export_filtered_csv(
        self,
        q: Optional[str] = None,
        topic: Optional[str] = None,
        placement_status: Optional[str] = None,
        max_rows: int = 10000,
    ) -> str:
        df = self._filter_df(topic=topic, placement_status=placement_status)
        if q and q.strip():
            needle = q.strip().lower()
            search_cols = ["Student_ID", "Major", "Career_Field", "topic_name", "city", "Placement_Status"]
            mask = pd.Series(False, index=df.index)
            for col in search_cols:
                if col in df.columns:
                    mask = mask | df[col].astype(str).str.lower().str.contains(needle, regex=False, na=False)
            df = df[mask]
        return df.head(max_rows).to_csv(index=False)

    def get_eda_explorer(self) -> Dict[str, Any]:
        df = self._get_df()
        num_rows, num_cols = df.shape

        eda_cols = [
            "CGPA",
            "Programming_Skill",
            "Projects_Completed",
            "Study_Hours_Per_Week",
            "Interview_Score",
            "Employability_Score",
            "Starting_Salary_USD",
        ]
        desc_stats = []
        for col in eda_cols:
            s = df[col].dropna()
            desc_stats.append({
                "variable": col,
                "count": int(s.count()),
                "mean": round(float(s.mean()), 4),
                "median": round(float(s.median()), 4),
                "std": round(float(s.std()), 4),
                "min": round(float(s.min()), 4),
                "q25": round(float(s.quantile(0.25)), 4),
                "q75": round(float(s.quantile(0.75)), 4),
                "max": round(float(s.max()), 4),
            })

        # Correlation matrix matching task1_eda.py
        corr_df = df[eda_cols].corr().round(4)
        correlation_matrix = {
            "labels": eda_cols,
            "values": corr_df.values.tolist(),
        }

        # Top positive/strongest off-diagonal correlations
        corr_pairs = []
        for i in range(len(eda_cols)):
            for j in range(i + 1, len(eda_cols)):
                r = float(corr_df.iloc[i, j])
                corr_pairs.append({
                    "var_a": eda_cols[i],
                    "var_b": eda_cols[j],
                    "correlation": round(r, 4),
                })
        corr_pairs.sort(key=lambda x: abs(x["correlation"]), reverse=True)

        # Boxplots matching task1_eda.py box_vars
        box_vars = [
            "CGPA",
            "Employability_Score",
            "Starting_Salary_USD",
            "Interview_Score",
            "Programming_Skill",
            "Study_Hours_Per_Week",
        ]
        boxplots = []
        for col in box_vars:
            s = df[col].dropna()
            q1 = float(s.quantile(0.25))
            med = float(s.median())
            q3 = float(s.quantile(0.75))
            iqr = q3 - q1
            lower_fence = q1 - 1.5 * iqr
            upper_fence = q3 + 1.5 * iqr
            non_outliers = s[(s >= lower_fence) & (s <= upper_fence)]
            whisker_low = float(non_outliers.min()) if not non_outliers.empty else float(s.min())
            whisker_high = float(non_outliers.max()) if not non_outliers.empty else float(s.max())
            outliers = int(((s < lower_fence) | (s > upper_fence)).sum())
            boxplots.append({
                "variable": col,
                "min": round(float(s.min()), 2),
                "whisker_low": round(whisker_low, 2),
                "q1": round(q1, 2),
                "median": round(med, 2),
                "q3": round(q3, 2),
                "whisker_high": round(whisker_high, 2),
                "max": round(float(s.max()), 2),
                "iqr": round(iqr, 2),
                "mean": round(float(s.mean()), 2),
                "std": round(float(s.std()), 2),
                "outlier_count": outliers,
            })

        # Topic distribution & topic-wise stats
        topic_obs = []
        for t_name, grp in df.groupby("topic_name"):
            cnt = int(len(grp))
            yt_avail = int((grp["youtube_resource_available"] == "Yes").sum())
            bk_avail = int((grp["book_resource_available"] == "Yes").sum())
            topic_obs.append({
                "topic": str(t_name),
                "count": cnt,
                "percentage": round((cnt / num_rows) * 100, 2),
                "avg_cgpa": round(float(grp["CGPA"].mean()), 3),
                "avg_employability": round(float(grp["Employability_Score"].mean()), 2),
                "avg_salary": round(float(grp["Starting_Salary_USD"].mean()), 2),
                "placement_rate_pct": round((int((grp["Placement_Status"] == "Placed").sum()) / cnt) * 100, 2),
                "youtube_matched": yt_avail,
                "books_matched": bk_avail,
            })
        topic_obs.sort(key=lambda x: x["count"], reverse=True)

        # Fusion resource availability summary
        yt_yes = int((df["youtube_resource_available"] == "Yes").sum())
        bk_yes = int((df["book_resource_available"] == "Yes").sum())

        # Verified comparison between eda/eda.py and eda/task1_eda.py
        previous_vs_new_eda = [
            {
                "dimension": "Script Scope",
                "previous_eda": "eda/eda.py (10-line GaussianNB classification snippet only)",
                "new_eda": "eda/task1_eda.py (177-line full EDA profiling & plotting pipeline)",
            },
            {
                "dimension": "Dataset Audited",
                "previous_eda": "Assumed pre-split X_train / y_train variables (no CSV loader or shape log)",
                "new_eda": f"data/fused/PrepGenius_FUSED_DATASET_50000.csv ({num_rows:,} rows × {num_cols} cols)",
            },
            {
                "dimension": "Missing & Duplicate Audit",
                "previous_eda": "Not implemented in eda/eda.py",
                "new_eda": f"{int(df.isnull().sum().sum()):,} missing cells across 24 dynamic resource cols; {int(df.duplicated().sum())} duplicate rows",
            },
            {
                "dimension": "Statistical Profiling",
                "previous_eda": "Not implemented (no descriptive stats or correlation table saved)",
                "new_eda": "Full 7-variable mean, std, quartiles, and 7×7 Pearson correlation matrix",
            },
            {
                "dimension": "Visualizations Generated",
                "previous_eda": "0 plots generated or saved",
                "new_eda": "6 high-DPI plots saved in ml_results/task1_eda/",
            },
            {
                "dimension": "Historical Prototype Metrics",
                "previous_eda": "Not persisted to disk by eda/eda.py (cannot verify numerical score)",
                "new_eda": "Task 2 Naive Bayes accuracy verified at 77.59% in ml_results/classification_results.csv",
            },
        ]

        plot_files = [
            {"id": "cgpa_histogram", "title": "CGPA Distribution Histogram", "filename": "cgpa_histogram.png", "url": "/api/v1/analytics-dashboard/plots/task1_eda/cgpa_histogram.png"},
            {"id": "employability_score_histogram", "title": "Employability Score Histogram", "filename": "employability_score_histogram.png", "url": "/api/v1/analytics-dashboard/plots/task1_eda/employability_score_histogram.png"},
            {"id": "starting_salary_histogram", "title": "Starting Salary Histogram", "filename": "starting_salary_histogram.png", "url": "/api/v1/analytics-dashboard/plots/task1_eda/starting_salary_histogram.png"},
            {"id": "topic_distribution", "title": "Topic Distribution Bar Chart", "filename": "topic_distribution.png", "url": "/api/v1/analytics-dashboard/plots/task1_eda/topic_distribution.png"},
            {"id": "numerical_boxplots", "title": "Numerical Variable Boxplots", "filename": "numerical_boxplots.png", "url": "/api/v1/analytics-dashboard/plots/task1_eda/numerical_boxplots.png"},
            {"id": "correlation_heatmap", "title": "Correlation Heatmap", "filename": "correlation_heatmap.png", "url": "/api/v1/analytics-dashboard/plots/task1_eda/correlation_heatmap.png"},
        ]

        return {
            "dataset_profile": {
                "filename": "PrepGenius_FUSED_DATASET_50000.csv",
                "rows": int(num_rows),
                "columns": int(num_cols),
                "total_missing": int(df.isnull().sum().sum()),
                "duplicate_count": int(df.duplicated().sum()),
            },
            "histograms": {
                "cgpa": self._histogram(df["CGPA"], bins=30, decimals=2),
                "employability_score": self._histogram(df["Employability_Score"], bins=30, decimals=1),
                "starting_salary": self._histogram(df["Starting_Salary_USD"], bins=30, decimals=0),
            },
            "topic_distribution": topic_obs,
            "boxplots": boxplots,
            "correlation_matrix": correlation_matrix,
            "top_correlations": corr_pairs[:10],
            "descriptive_stats": desc_stats,
            "fusion_resource_availability": {
                "total_students": int(num_rows),
                "youtube_available": yt_yes,
                "youtube_missing": int(num_rows - yt_yes),
                "books_available": bk_yes,
                "books_missing": int(num_rows - bk_yes),
            },
            "previous_vs_new_eda": previous_vs_new_eda,
            "plot_images": [p for p in plot_files if os.path.exists(os.path.join(self._eda_dir, p["filename"]))],
        }

    def _get_raw_catalog_stats(self) -> Dict[str, Any]:
        if self._raw_catalog_stats_cache is not None:
            return self._raw_catalog_stats_cache

        data_dir = os.path.join(self._project_root, "data")
        books_count = len(fusion_service._books_list)
        yt_count = len(fusion_service._youtube_list)
        arxiv_indexed = len(fusion_service._arxiv_list)
        cities_count = len(fusion_service._cities_list)

        # Count raw student rows
        student_raw_path = os.path.join(data_dir, "student_career_success_dataset.csv")
        student_raw_rows = 50000
        if os.path.exists(student_raw_path):
            with open(student_raw_path, "r", encoding="utf-8", errors="replace") as f:
                student_raw_rows = max(0, sum(1 for _ in f) - 1)

        self._raw_catalog_stats_cache = {
            "students_raw_rows": student_raw_rows,
            "books_catalog_rows": books_count,
            "youtube_catalog_rows": yt_count,
            "arxiv_indexed_rows": arxiv_indexed,
            "cities_catalog_rows": cities_count,
        }
        return self._raw_catalog_stats_cache

    def _get_arxiv_topic_counts(self) -> Dict[str, int]:
        code_filters = {
            "Artificial Intelligence & Machine Learning": {"cs.AI", "cs.LG", "stat.ML", "cs.CV", "cs.CL"},
            "Software Engineering & Backend Systems": {"cs.SE", "cs.PL", "cs.DC", "cs.DB", "cs.OS"},
            "Cybersecurity & Information Security": {"cs.CR"},
            "Data Science & Big Data Analytics": {"cs.DB", "stat.ML", "cs.IR", "cs.LG"},
            "Business Analytics & Decision Science": {"cs.CE", "cs.GT", "math.OC"},
            "Embedded Systems & Hardware": {"eess.SP", "cs.AR", "cs.SY"},
        }
        counts = {k: 0 for k in code_filters}
        for paper in fusion_service._arxiv_list:
            code = paper.get("category_code", "")
            cat = (paper.get("category") or "").lower()
            for t_name, codes in code_filters.items():
                if code in codes or any(c.lower() in cat for c in codes):
                    counts[t_name] += 1
        return counts

    def get_data_fusion_analytics(self) -> Dict[str, Any]:
        df = self._get_df()
        n_rows, n_cols = df.shape
        raw_stats = self._get_raw_catalog_stats()
        arxiv_topic_counts = self._get_arxiv_topic_counts()

        yt_matched = int((df["youtube_resource_available"] == "Yes").sum())
        yt_missing = int(n_rows - yt_matched)
        bk_matched = int((df["book_resource_available"] == "Yes").sum())
        bk_missing = int(n_rows - bk_matched)

        # arXiv is dynamically matched in FusionService per topic (all 6 topics have indexed arXiv candidates)
        arxiv_covered_students = 0
        topic_wise = []
        for t_name, grp in df.groupby("topic_name"):
            t_str = str(t_name)
            cnt = int(len(grp))
            y_m = int((grp["youtube_resource_available"] == "Yes").sum())
            b_m = int((grp["book_resource_available"] == "Yes").sum())
            a_candidates = arxiv_topic_counts.get(t_str, 0)
            if a_candidates > 0:
                arxiv_covered_students += cnt
            topic_wise.append({
                "topic": t_str,
                "students": cnt,
                "youtube_matched": y_m,
                "youtube_missing": cnt - y_m,
                "books_matched": b_m,
                "books_missing": cnt - b_m,
                "arxiv_candidates_available": a_candidates,
                "arxiv_dynamic_coverage_pct": 100.0 if a_candidates > 0 else 0.0,
            })
        topic_wise.sort(key=lambda x: x["students"], reverse=True)

        source_contributions = [
            {
                "source": "student_career_success_dataset.csv",
                "columns_in_fused_csv": 29,
                "classification": "ORIGINAL",
                "records": raw_stats["students_raw_rows"],
                "description": "Core student demographics, academic scores, skills, and placement outcomes.",
            },
            {
                "source": "Derived Topic Mapping (Major + Career_Field)",
                "columns_in_fused_csv": 4,
                "classification": "DERIVED",
                "records": n_rows,
                "description": "Rule-based mapping into 6 normalized technical/academic topics.",
            },
            {
                "source": "cities.xlsx (SHA-256 Hash Assignment)",
                "columns_in_fused_csv": 6,
                "classification": "SYNTHETIC DEMO MAPPING",
                "records": raw_stats["cities_catalog_rows"],
                "description": "Deterministic SHA-256(Student_ID) demographic city, latitude, and longitude assignment.",
            },
            {
                "source": "YouTube Data (youtube_api_data.csv / yt data.csv)",
                "columns_in_fused_csv": 15,
                "classification": "FUSED RESOURCE (STATIC SNAPSHOT IN CSV)",
                "records": raw_stats["youtube_catalog_rows"],
                "description": "Topic-matched YouTube video metadata & match-status fields in the 50k CSV.",
            },
            {
                "source": "Books Data (books_api_data.csv / books.csv)",
                "columns_in_fused_csv": 15,
                "classification": "FUSED RESOURCE (STATIC SNAPSHOT IN CSV)",
                "records": raw_stats["books_catalog_rows"],
                "description": "Topic-matched book metadata & match-status fields in the 50k CSV.",
            },
            {
                "source": "arXiv Dataset (arXiv_scientific_dataset.csv)",
                "columns_in_fused_csv": 0,
                "classification": "DYNAMIC BACKEND MATCH (RUNTIME ONLY)",
                "records": raw_stats["arxiv_indexed_rows"],
                "description": "Not stored in PrepGenius_FUSED_DATASET_50000.csv; retrieved dynamically via FusionService category matching.",
            },
            {
                "source": "Fusion Provenance Metadata",
                "columns_in_fused_csv": 4,
                "classification": "DERIVED",
                "records": n_rows,
                "description": "Lineage tags (fusion_record_type, student_core_source, topic_source, dynamic sources).",
            },
        ]

        missing_coverage = [
            {
                "topic": row["topic"],
                "students_affected": row["books_missing"],
                "pct_of_dataset": round((row["books_missing"] / n_rows) * 100, 2),
                "youtube_status": "NO_CURRENT_DYNAMIC_MATCH",
                "book_status": "NO_CURRENT_DYNAMIC_MATCH",
                "arxiv_backend_status": f"{row['arxiv_candidates_available']:,} indexed papers available via FusionService",
            }
            for row in topic_wise
            if row["books_missing"] > 0 or row["youtube_missing"] > 0
        ]

        return {
            "original_overview": {
                "student_records": raw_stats["students_raw_rows"],
                "student_columns": 29,
                "books_catalog": raw_stats["books_catalog_rows"],
                "youtube_catalog": raw_stats["youtube_catalog_rows"],
                "arxiv_indexed_catalog": raw_stats["arxiv_indexed_rows"],
                "cities_catalog": raw_stats["cities_catalog_rows"],
            },
            "fused_overview": {
                "filename": "PrepGenius_FUSED_DATASET_50000.csv",
                "student_records": int(n_rows),
                "total_columns": int(n_cols),
                "topics_count": int(df["topic_name"].nunique()),
                "unique_cities_assigned": int(df["city"].nunique()),
                "arxiv_stored_in_csv": False,
                "arxiv_note": "arXiv papers are NOT stored in PrepGenius_FUSED_DATASET_50000.csv; they are matched dynamically at runtime by the FastAPI FusionService.",
            },
            "resource_availability": {
                "books": {
                    "matched": bk_matched,
                    "missing": bk_missing,
                    "coverage_pct": round((bk_matched / n_rows) * 100, 2),
                    "origin": "Stored in fused CSV (book_resource_available)",
                },
                "youtube": {
                    "matched": yt_matched,
                    "missing": yt_missing,
                    "coverage_pct": round((yt_matched / n_rows) * 100, 2),
                    "origin": "Stored in fused CSV (youtube_resource_available)",
                },
                "arxiv": {
                    "topics_with_candidates": sum(1 for v in arxiv_topic_counts.values() if v > 0),
                    "total_topics": len(arxiv_topic_counts),
                    "students_covered_dynamically": arxiv_covered_students,
                    "indexed_papers": raw_stats["arxiv_indexed_rows"],
                    "origin": "Dynamic runtime matching via FusionService (data/arXiv_scientific_dataset.csv)",
                },
            },
            "topic_wise_matching": topic_wise,
            "source_contributions": source_contributions,
            "missing_coverage_analysis": missing_coverage,
            "provenance_breakdown": {
                "fusion_record_type": str(df["fusion_record_type"].iloc[0]),
                "location_mapping_type": str(df["location_mapping_type"].iloc[0]),
                "location_source": str(df["location_source"].iloc[0]),
                "topic_source": str(df["topic_source"].iloc[0]),
                "student_core_source": str(df["student_core_source"].iloc[0]),
            },
        }

    def _read_classification_csv(self) -> List[Dict[str, Any]]:
        path = os.path.join(self._ml_results_dir, "classification_results.csv")
        if not os.path.exists(path):
            return []
        df_cls = pd.read_csv(path)
        rows = []
        for _, r in df_cls.iterrows():
            rows.append({
                "Model": str(r["Model"]),
                "Type": str(r["Type"]),
                "Accuracy": float(r["Accuracy"]),
                "Precision": float(r["Precision"]),
                "Recall": float(r["Recall"]),
                "F1 Score": float(r["F1 Score"]),
            })
        return rows

    def _read_regression_csv(self) -> List[Dict[str, Any]]:
        path = os.path.join(self._ml_results_dir, "regression_results.csv")
        if not os.path.exists(path):
            return []
        df_reg = pd.read_csv(path)
        rows = []
        for _, r in df_reg.iterrows():
            rows.append({
                "Model": str(r["Model"]),
                "Type": str(r["Type"]),
                "MAE": float(r["MAE"]),
                "RMSE": float(r["RMSE"]),
                "R2": float(r["R2"]),
            })
        return rows

    def _read_model_comparison_csv(self) -> List[Dict[str, Any]]:
        path = os.path.join(self._ml_results_dir, "model_comparison.csv")
        if not os.path.exists(path):
            return []
        df_comp = pd.read_csv(path)
        return df_comp.where(pd.notnull(df_comp), "--").to_dict(orient="records")

    def _get_ml_feature_split(self) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.DataFrame, pd.Series, List[str]]:
        df = self._get_df()
        num_features = [
            "Age", "Attendance_Percentage", "Study_Hours_Per_Week", "CGPA",
            "Programming_Skill", "Projects_Completed", "Certifications",
            "Hackathons", "Internships", "Resume_Score", "Communication_Skills",
            "Teamwork", "Problem_Solving", "Interview_Score", "Employability_Score",
        ]
        cat_features = [
            "Gender", "University_Year", "Major", "Academic_Performance",
            "Leadership_Experience", "English_Proficiency",
        ]
        df_clean = df.copy()
        for col in num_features:
            if df_clean[col].isnull().sum() > 0:
                df_clean[col] = df_clean[col].fillna(df_clean[col].median())
        for col in cat_features:
            if df_clean[col].isnull().sum() > 0:
                df_clean[col] = df_clean[col].fillna(df_clean[col].mode()[0])

        X_encoded = pd.get_dummies(df_clean[num_features + cat_features], columns=cat_features, drop_first=True)
        _, X_test_c, _, y_test_c = train_test_split(
            X_encoded, df_clean["Placement_Status"], test_size=0.20, random_state=42, stratify=df_clean["Placement_Status"]
        )
        _, X_test_r, _, y_test_r = train_test_split(
            X_encoded, df_clean["Starting_Salary_USD"], test_size=0.20, random_state=42
        )
        return X_test_c, X_test_r, y_test_c, X_test_r, y_test_r, num_features

    def _get_confusion_matrices(self) -> Dict[str, Any]:
        if self._confusion_matrices_cache is not None:
            return self._confusion_matrices_cache
        with self._ml_diagnostics_lock:
            if self._confusion_matrices_cache is not None:
                return self._confusion_matrices_cache
            X_test_c, _, y_test_c, _, _, _ = self._get_ml_feature_split()
            scaler_path = os.path.join(self._models_dir, "scaler_cls.joblib")
            scaler = joblib.load(scaler_path)
            X_test_c_scaled = scaler.transform(X_test_c)

            model_specs = [
                ("Naive Bayes", "naive_bayes.joblib", False),
                ("SVM", "svm.joblib", True),
                ("Decision Tree", "decision_tree.joblib", False),
                ("Random Forest", "random_forest.joblib", False),
                ("Logistic Regression", "logistic_regression.joblib", True),
            ]
            labels = ["Not Placed", "Placed"]
            cms: Dict[str, Any] = {}
            for name, filename, needs_scale in model_specs:
                m_path = os.path.join(self._models_dir, filename)
                if os.path.exists(m_path):
                    model = joblib.load(m_path)
                    preds = model.predict(X_test_c_scaled if needs_scale else X_test_c)
                    cm = confusion_matrix(y_test_c, preds, labels=labels)
                    cms[name] = {
                        "labels": labels,
                        "matrix": cm.tolist(),
                        "tn": int(cm[0][0]),
                        "fp": int(cm[0][1]),
                        "fn": int(cm[1][0]),
                        "tp": int(cm[1][1]),
                        "test_samples": int(len(y_test_c)),
                    }
            self._confusion_matrices_cache = cms
        return self._confusion_matrices_cache

    def _get_regression_points(self) -> Dict[str, Any]:
        if self._regression_points_cache is not None:
            return self._regression_points_cache
        with self._ml_diagnostics_lock:
            if self._regression_points_cache is not None:
                return self._regression_points_cache
            _, X_test_r, _, _, y_test_r, num_features = self._get_ml_feature_split()
            rng = np.random.default_rng(42)
            sample_idx = rng.choice(len(y_test_r), size=min(350, len(y_test_r)), replace=False)

            models_output: Dict[str, Any] = {}

            slr_path = os.path.join(self._models_dir, "simple_linear_regression.joblib")
            mlr_path = os.path.join(self._models_dir, "multiple_linear_regression.joblib")
            poly_m_path = os.path.join(self._models_dir, "polynomial_regression.joblib")
            poly_f_path = os.path.join(self._models_dir, "polynomial_features.joblib")

            def _to_points(preds: np.ndarray) -> List[Dict[str, float]]:
                return [
                    {
                        "actual": round(float(y_test_r.iloc[i]), 2),
                        "predicted": round(float(preds[i]), 2),
                    }
                    for i in sample_idx
                ]

            if os.path.exists(slr_path):
                slr = joblib.load(slr_path)
                models_output["Simple Linear Regression"] = _to_points(slr.predict(X_test_r[["Employability_Score"]]))
            if os.path.exists(mlr_path):
                mlr = joblib.load(mlr_path)
                models_output["Multiple Linear Regression"] = _to_points(mlr.predict(X_test_r))
            if os.path.exists(poly_m_path) and os.path.exists(poly_f_path):
                poly_m = joblib.load(poly_m_path)
                poly_f = joblib.load(poly_f_path)
                models_output["Polynomial Regression"] = _to_points(
                    poly_m.predict(poly_f.transform(X_test_r[num_features]))
                )

            self._regression_points_cache = models_output
        return self._regression_points_cache

    def get_ml_results(self) -> Dict[str, Any]:
        cls_rows = self._read_classification_csv()
        reg_rows = self._read_regression_csv()
        comp_rows = self._read_model_comparison_csv()
        cms = self._get_confusion_matrices()
        reg_points = self._get_regression_points()

        best_cls_acc = max(cls_rows, key=lambda x: x["Accuracy"])["Model"] if cls_rows else None
        best_cls_prec = max(cls_rows, key=lambda x: x["Precision"])["Model"] if cls_rows else None
        best_cls_rec = max(cls_rows, key=lambda x: x["Recall"])["Model"] if cls_rows else None
        best_cls_f1 = max(cls_rows, key=lambda x: x["F1 Score"])["Model"] if cls_rows else None

        best_reg_r2 = max(reg_rows, key=lambda x: x["R2"])["Model"] if reg_rows else None
        best_reg_mae = min(reg_rows, key=lambda x: x["MAE"])["Model"] if reg_rows else None
        best_reg_rmse = min(reg_rows, key=lambda x: x["RMSE"])["Model"] if reg_rows else None

        ml_plots = [
            {"id": "confusion_matrices", "title": "Confusion Matrices (5 Classifiers)", "url": "/api/v1/analytics-dashboard/plots/ml/confusion_matrices.png"},
            {"id": "regression_actual_vs_predicted", "title": "Actual vs Predicted Starting Salary", "url": "/api/v1/analytics-dashboard/plots/ml/regression_actual_vs_predicted.png"},
            {"id": "model_comparison", "title": "Task 2 Model Comparison Plot", "url": "/api/v1/analytics-dashboard/plots/ml/model_comparison.png"},
            {"id": "target_distribution", "title": "Classification & Regression Target Distributions", "url": "/api/v1/analytics-dashboard/plots/ml/target_distribution.png"},
        ]

        return {
            "source_files": {
                "classification_csv": "ml_results/classification_results.csv",
                "regression_csv": "ml_results/regression_results.csv",
                "comparison_csv": "ml_results/model_comparison.csv",
            },
            "split_info": {
                "train_size": 40000,
                "test_size": 10000,
                "split_ratio": "80% Train / 20% Test (random_state=42)",
                "classification_target": "Placement_Status (Placed vs Not Placed)",
                "regression_target": "Starting_Salary_USD",
            },
            "classification": {
                "models": cls_rows,
                "confusion_matrices": cms,
                "winners": {
                    "accuracy": best_cls_acc,
                    "precision": best_cls_prec,
                    "recall": best_cls_rec,
                    "f1_score": best_cls_f1,
                },
            },
            "regression": {
                "models": reg_rows,
                "actual_vs_predicted": reg_points,
                "winners": {
                    "r2": best_reg_r2,
                    "mae": best_reg_mae,
                    "rmse": best_reg_rmse,
                },
            },
            "raw_comparison_table": comp_rows,
            "plot_images": [
                p for p in ml_plots if os.path.exists(os.path.join(self._ml_results_dir, os.path.basename(p["url"])))
            ],
        }

    def get_resource_analytics(self) -> Dict[str, Any]:
        if self._resource_analytics_cache is not None:
            return self._resource_analytics_cache

        df = self._get_df()
        n_rows = len(df)

        # Books catalog stats from FusionService
        books = fusion_service._books_list
        book_cat_counts: Dict[str, int] = {}
        book_ratings: List[float] = []
        for b in books:
            cat = b.get("categories") or "Uncategorized"
            # take primary category if comma separated
            primary_cat = cat.split(",")[0].strip() if cat else "Uncategorized"
            book_cat_counts[primary_cat] = book_cat_counts.get(primary_cat, 0) + 1
            if b.get("average_rating") is not None:
                book_ratings.append(float(b["average_rating"]))
        top_book_categories = [
            {"category": k, "count": v}
            for k, v in sorted(book_cat_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        ]

        # YouTube catalog stats from FusionService
        yt_videos = fusion_service._youtube_list
        yt_cat_counts: Dict[str, int] = {}
        for v in yt_videos:
            cid = str(v.get("category_id", "Unknown"))
            label = "Education (27)" if cid == "27" else ("Science & Tech (28)" if cid == "28" else f"Category {cid}")
            yt_cat_counts[label] = yt_cat_counts.get(label, 0) + 1
        top_yt_categories = [
            {"category": k, "count": v}
            for k, v in sorted(yt_cat_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        ]

        # arXiv catalog stats from FusionService
        arxiv_papers = fusion_service._arxiv_list
        arxiv_code_counts: Dict[str, int] = {}
        for p in arxiv_papers:
            code = p.get("category_code") or "Other"
            arxiv_code_counts[code] = arxiv_code_counts.get(code, 0) + 1
        top_arxiv_categories = [
            {"category": k, "count": v}
            for k, v in sorted(arxiv_code_counts.items(), key=lambda x: x[1], reverse=True)[:12]
        ]

        # Fused dataset matched book & video breakdown
        matched_df = df[df["youtube_resource_available"] == "Yes"]
        top_matched_channels = [
            {"name": str(k), "count": int(v)}
            for k, v in matched_df["dynamic_video_channel"].dropna().value_counts().head(8).items()
        ]
        top_matched_books = [
            {"title": str(k), "count": int(v)}
            for k, v in matched_df["dynamic_book_title"].dropna().value_counts().head(8).items()
        ]

        # Topic-wise availability & live FusionService recommendations per topic
        arxiv_topic_counts = self._get_arxiv_topic_counts()
        topics_catalog = fusion_service.get_all_topics()
        topic_availability = []

        # Create a representative dummy student per topic to inspect live FusionService top recommendations
        from app.schemas.student import StudentSchema
        sample_student_row = df.iloc[0]
        for t in topics_catalog:
            grp = df[df["topic_id"] == t.topic_id]
            cnt = int(len(grp))
            csv_t_name = str(grp["topic_name"].iloc[0]) if not grp.empty else t.topic_name
            bk_m = int((grp["book_resource_available"] == "Yes").sum()) if cnt else 0
            yt_m = int((grp["youtube_resource_available"] == "Yes").sum()) if cnt else 0

            dummy_student = StudentSchema(
                Student_ID=str(sample_student_row["Student_ID"]),
                Age=int(sample_student_row["Age"]),
                Gender=str(sample_student_row["Gender"]),
                University_Year=str(sample_student_row["University_Year"]),
                Major=str(sample_student_row["Major"]),
                Attendance_Percentage=int(sample_student_row["Attendance_Percentage"]),
                Study_Hours_Per_Week=int(sample_student_row["Study_Hours_Per_Week"]),
                CGPA=float(sample_student_row["CGPA"]),
                Academic_Performance=str(sample_student_row["Academic_Performance"]),
                Programming_Skill=int(sample_student_row["Programming_Skill"]),
                Projects_Completed=int(sample_student_row["Projects_Completed"]),
                Certifications=int(sample_student_row["Certifications"]),
                Hackathons=int(sample_student_row["Hackathons"]),
                GitHub_Profile=str(sample_student_row["GitHub_Profile"]),
                Internships=int(sample_student_row["Internships"]),
                Leadership_Experience=str(sample_student_row["Leadership_Experience"]),
                LinkedIn_Profile=str(sample_student_row["LinkedIn_Profile"]),
                Resume_Score=int(sample_student_row["Resume_Score"]),
                Communication_Skills=int(sample_student_row["Communication_Skills"]),
                Teamwork=int(sample_student_row["Teamwork"]),
                Problem_Solving=int(sample_student_row["Problem_Solving"]),
                English_Proficiency=str(sample_student_row["English_Proficiency"]),
                Interview_Score=int(sample_student_row["Interview_Score"]),
                Employability_Score=float(sample_student_row["Employability_Score"]),
                Placement_Status=str(sample_student_row["Placement_Status"]),
                Company_Tier=str(sample_student_row["Company_Tier"]),
                Career_Field=str(sample_student_row["Career_Field"]),
                Placement_Mode=str(sample_student_row["Placement_Mode"]),
                Starting_Salary_USD=int(sample_student_row["Starting_Salary_USD"]),
            )
            all_live_books = fusion_service.get_recommended_books(t.topic_id, dummy_student, limit=1000)
            all_live_yt = fusion_service.get_recommended_youtube(t.topic_id, dummy_student, limit=1000)
            live_arxiv = fusion_service.get_recommended_arxiv(t.topic_id, dummy_student, limit=2)

            topic_availability.append({
                "topic_id": t.topic_id,
                "topic_name": csv_t_name,
                "subject_area": t.subject_area,
                "student_count": cnt,
                "csv_books_matched": bk_m,
                "csv_youtube_matched": yt_m,
                "backend_books_candidates": len(all_live_books),
                "backend_youtube_candidates": len(all_live_yt),
                "backend_arxiv_candidates": arxiv_topic_counts.get(csv_t_name, 0),
                "sample_books": [{"title": b.title, "authors": b.authors, "rating": b.average_rating} for b in all_live_books[:2]],
                "sample_youtube": [{"title": v.title, "channel": v.channel_name, "views": v.views} for v in all_live_yt[:2]],
                "sample_arxiv": [{"id": p.id, "title": p.title, "category_code": p.category_code} for p in live_arxiv],
            })

        topic_availability.sort(key=lambda x: x["student_count"], reverse=True)

        self._resource_analytics_cache = {
            "summary": {
                "total_students": int(n_rows),
                "books_catalog_total": len(books),
                "books_avg_rating": round(float(np.mean(book_ratings)), 2) if book_ratings else 0.0,
                "youtube_catalog_total": len(yt_videos),
                "youtube_edu_sci_count": sum(1 for v in yt_videos if v.get("category_id") in (27, 28)),
                "arxiv_indexed_total": len(arxiv_papers),
                "csv_matched_students": int(len(matched_df)),
                "csv_unmatched_students": int(n_rows - len(matched_df)),
            },
            "category_distributions": {
                "books": top_book_categories,
                "youtube": top_yt_categories,
                "arxiv": top_arxiv_categories,
            },
            "fused_top_matches": {
                "channels": top_matched_channels,
                "books": top_matched_books,
            },
            "topic_availability": topic_availability,
        }
        return self._resource_analytics_cache

    def resolve_plot_path(self, category: str, filename: str) -> Optional[str]:
        safe_name = os.path.basename(filename)
        if safe_name != filename or not safe_name.lower().endswith(".png"):
            return None
        if category == "task1_eda":
            target = os.path.join(self._eda_dir, safe_name)
        elif category == "ml":
            target = os.path.join(self._ml_results_dir, safe_name)
        else:
            return None
        if os.path.exists(target):
            return target
        return None


analytics_dashboard_service = AnalyticsDashboardService.get_instance()
