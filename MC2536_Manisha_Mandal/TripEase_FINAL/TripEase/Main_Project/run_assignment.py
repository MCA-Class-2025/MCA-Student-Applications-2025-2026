from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(module: str, *args: str) -> None:
    print(f"\n========== {module} ==========")
    subprocess.run([sys.executable, "-m", module, *args], cwd=ROOT, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the TripEase data assignment pipeline.")
    parser.add_argument("--collect-weather", action="store_true", help="Call OpenWeatherMap (requires OPENWEATHER_API_KEY in .env).")
    parser.add_argument("--no-llm", action="store_true", help="Skip Gemini answer generation during RAG evaluation.")
    parser.add_argument("--weather-limit", type=int, default=0, help="Optional small city limit for API testing.")
    args = parser.parse_args()
    run("assignment.prepare_fusion")
    if args.collect_weather:
        extra = ["--limit", str(args.weather_limit)] if args.weather_limit > 0 else []
        run("assignment.collect_weather", *extra)
        run("assignment.prepare_fusion")
    run("assignment.data_quality")
    run("assignment.eda")
    run("assignment.insights")
    rag_args = ("--no-llm",) if args.no_llm else ()
    run("assignment.run_rag_evaluation", *rag_args)
    run("assignment.write_summary")
    print("\nTripEase assignment pipeline complete. Review EDA/Exploratory_Analysis/results/ and Dashboard/.")
    if not args.collect_weather:
        print("Weather collection was skipped. Run with --collect-weather after adding OPENWEATHER_API_KEY to .env.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
