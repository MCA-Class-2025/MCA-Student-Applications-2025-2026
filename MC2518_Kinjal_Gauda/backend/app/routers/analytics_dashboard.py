from typing import Optional
from fastapi import APIRouter, Query, Response, status
from fastapi.responses import FileResponse

from app.services.analytics_dashboard_service import analytics_dashboard_service
from app.utils.exceptions import PrepGeniusException

router = APIRouter(prefix="/analytics-dashboard", tags=["Data Analytics Dashboard"])


@router.get("/filters")
async def get_filter_options():
    return analytics_dashboard_service.get_filter_options()


@router.get("/overview")
async def get_overview_analytics(
    topic: Optional[str] = Query(None, description="Filter by topic_name or topic_id"),
    placement_status: Optional[str] = Query(None, description="Filter by Placement_Status"),
):
    return analytics_dashboard_service.get_overview(
        topic=topic,
        placement_status=placement_status,
    )


@router.get("/student-analytics")
async def get_student_analytics(
    topic: Optional[str] = Query(None, description="Filter by topic_name or topic_id"),
    placement_status: Optional[str] = Query(None, description="Filter by Placement_Status"),
):
    return analytics_dashboard_service.get_student_analytics(
        topic=topic,
        placement_status=placement_status,
    )


@router.get("/advanced-visualizations")
async def get_advanced_visualizations(
    topic: Optional[str] = Query(None, description="Filter by topic_name or topic_id"),
    placement_status: Optional[str] = Query(None, description="Filter by Placement_Status"),
):
    return analytics_dashboard_service.get_advanced_visualizations(
        topic=topic,
        placement_status=placement_status,
    )


@router.get("/dataset/schema")
async def get_dataset_schema():
    return analytics_dashboard_service.get_dataset_schema_and_stats()


@router.get("/dataset/rows")
async def get_dataset_rows(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    q: Optional[str] = Query(None, description="Keyword search across key student/resource columns"),
    topic: Optional[str] = Query(None, description="Filter by topic_name or topic_id"),
    placement_status: Optional[str] = Query(None, description="Filter by Placement_Status"),
):
    return analytics_dashboard_service.get_dataset_rows(
        page=page,
        limit=limit,
        q=q,
        topic=topic,
        placement_status=placement_status,
    )


@router.get("/dataset/export")
async def export_filtered_dataset_csv(
    q: Optional[str] = Query(None),
    topic: Optional[str] = Query(None),
    placement_status: Optional[str] = Query(None),
    max_rows: int = Query(10000, ge=1, le=50000),
):
    csv_text = analytics_dashboard_service.export_filtered_csv(
        q=q,
        topic=topic,
        placement_status=placement_status,
        max_rows=max_rows,
    )
    return Response(
        content=csv_text,
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": "attachment; filename=prepgenius_filtered_analytics.csv"
        },
    )


@router.get("/eda")
async def get_eda_explorer():
    return analytics_dashboard_service.get_eda_explorer()


@router.get("/fusion")
async def get_data_fusion_analytics():
    return analytics_dashboard_service.get_data_fusion_analytics()


@router.get("/ml")
async def get_ml_results():
    return analytics_dashboard_service.get_ml_results()


@router.get("/resources")
async def get_resource_analytics():
    return analytics_dashboard_service.get_resource_analytics()


@router.get("/plots/{category}/{filename}")
async def get_generated_plot(category: str, filename: str):
    file_path = analytics_dashboard_service.resolve_plot_path(category, filename)
    if not file_path:
        raise PrepGeniusException(
            message=f"Plot '{category}/{filename}' not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return FileResponse(file_path, media_type="image/png")
