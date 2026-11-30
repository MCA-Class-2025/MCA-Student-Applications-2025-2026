"""Compatibility entry point for regenerating the normalized TripEase dataset.

The canonical implementation is assignment.prepare_project_data. This wrapper
keeps the original command available while avoiding hardcoded coordinate fixes.
"""
from assignment.prepare_project_data import main

if __name__ == "__main__":
    raise SystemExit(main())
