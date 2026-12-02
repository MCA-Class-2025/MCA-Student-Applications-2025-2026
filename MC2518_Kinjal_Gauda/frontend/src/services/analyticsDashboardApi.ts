import api from './api';

export interface FilterOptionsResponse {
  topics: string[];
  placement_statuses: string[];
}

export interface HistogramBin {
  bin_start: number;
  bin_end: number;
  label: string;
  count: number;
}

export interface AutomaticInsight {
  id: string;
  category: string;
  title: string;
  summary: string;
  metric: string;
}

export interface OverviewResponse {
  filters_applied: {
    topic: string;
    placement_status: string;
  };
  kpis: {
    total_students: number;
    dataset_total_students: number;
    total_attributes: number;
    placed_students: number;
    not_placed_students: number;
    placement_rate_pct: number;
    avg_cgpa: number;
    avg_programming_skill: number;
    avg_employability_score: number;
    avg_starting_salary: number;
    avg_study_hours: number;
    avg_interview_score: number;
  };
  placement_distribution: {
    name: string;
    count: number;
    percentage: number;
  }[];
  topic_distribution: {
    topic: string;
    count: number;
    percentage: number;
    placed: number;
    not_placed: number;
    avg_cgpa: number;
    avg_employability: number;
    avg_salary: number;
  }[];
  skill_distribution: {
    programming_levels: { level: string; count: number }[];
    core_skill_averages: { skill: string; average: number }[];
  };
  employability_distribution: HistogramBin[];
  salary_distribution: HistogramBin[];
  automatic_insights: AutomaticInsight[];
}

export interface ScatterSeries {
  pearson_r: number;
  points: {
    x: number;
    y: number;
    placement: string;
    topic: string;
  }[];
}

export interface StudentAnalyticsResponse {
  total_filtered: number;
  dataset_total: number;
  cgpa_distribution: HistogramBin[];
  programming_skill_distribution: { label: string; count: number }[];
  study_hours_distribution: HistogramBin[];
  projects_completed_distribution: { label: string; count: number }[];
  communication_skills_distribution: { label: string; count: number }[];
  interview_score_distribution: HistogramBin[];
  placement_by_topic: {
    topic: string;
    placed: number;
    not_placed: number;
    total: number;
  }[];
  cgpa_vs_employability: ScatterSeries;
  programming_vs_employability: ScatterSeries;
  salary_vs_employability: ScatterSeries;
}

export interface DatasetSchemaResponse {
  dataset_name: string;
  file_path: string;
  rows: number;
  columns: number;
  total_missing_cells: number;
  duplicate_rows: number;
  columns_with_missing: number;
  schema: {
    column: string;
    dtype: string;
    non_null_count: number;
    missing_count: number;
    missing_pct: number;
    unique_count: number;
    sample_value: string | null;
  }[];
  descriptive_stats: {
    column: string;
    count: number;
    mean: number;
    median: number;
    std: number;
    min: number;
    q25: number;
    q75: number;
    max: number;
  }[];
}

export interface DatasetRowsResponse {
  total: number;
  page: number;
  limit: number;
  total_pages: number;
  columns: string[];
  data: Record<string, string | number | null>[];
}

export interface BoxplotStat {
  variable: string;
  min: number;
  whisker_low: number;
  q1: number;
  median: number;
  q3: number;
  whisker_high: number;
  max: number;
  iqr: number;
  mean: number;
  std: number;
  outlier_count: number;
}

export interface EdaExplorerResponse {
  dataset_profile: {
    filename: string;
    rows: number;
    columns: number;
    total_missing: number;
    duplicate_count: number;
  };
  histograms: {
    cgpa: HistogramBin[];
    employability_score: HistogramBin[];
    starting_salary: HistogramBin[];
  };
  topic_distribution: {
    topic: string;
    count: number;
    percentage: number;
    avg_cgpa: number;
    avg_employability: number;
    avg_salary: number;
    placement_rate_pct: number;
    youtube_matched: number;
    books_matched: number;
  }[];
  boxplots: BoxplotStat[];
  correlation_matrix: {
    labels: string[];
    values: number[][];
  };
  top_correlations: {
    var_a: string;
    var_b: string;
    correlation: number;
  }[];
  descriptive_stats: {
    variable: string;
    count: number;
    mean: number;
    median: number;
    std: number;
    min: number;
    q25: number;
    q75: number;
    max: number;
  }[];
  fusion_resource_availability: {
    total_students: number;
    youtube_available: number;
    youtube_missing: number;
    books_available: number;
    books_missing: number;
  };
  previous_vs_new_eda: {
    dimension: string;
    previous_eda: string;
    new_eda: string;
  }[];
  plot_images: {
    id: string;
    title: string;
    filename: string;
    url: string;
  }[];
}

export interface DataFusionResponse {
  original_overview: {
    student_records: number;
    student_columns: number;
    books_catalog: number;
    youtube_catalog: number;
    arxiv_indexed_catalog: number;
    cities_catalog: number;
  };
  fused_overview: {
    filename: string;
    student_records: number;
    total_columns: number;
    topics_count: number;
    unique_cities_assigned: number;
    arxiv_stored_in_csv: boolean;
    arxiv_note: string;
  };
  resource_availability: {
    books: {
      matched: number;
      missing: number;
      coverage_pct: number;
      origin: string;
    };
    youtube: {
      matched: number;
      missing: number;
      coverage_pct: number;
      origin: string;
    };
    arxiv: {
      topics_with_candidates: number;
      total_topics: number;
      students_covered_dynamically: number;
      indexed_papers: number;
      origin: string;
    };
  };
  topic_wise_matching: {
    topic: string;
    students: number;
    youtube_matched: number;
    youtube_missing: number;
    books_matched: number;
    books_missing: number;
    arxiv_candidates_available: number;
    arxiv_dynamic_coverage_pct: number;
  }[];
  source_contributions: {
    source: string;
    columns_in_fused_csv: number;
    classification: string;
    records: number;
    description: string;
  }[];
  missing_coverage_analysis: {
    topic: string;
    students_affected: number;
    pct_of_dataset: number;
    youtube_status: string;
    book_status: string;
    arxiv_backend_status: string;
  }[];
  provenance_breakdown: {
    fusion_record_type: string;
    location_mapping_type: string;
    location_source: string;
    topic_source: string;
    student_core_source: string;
  };
}

export interface ClassificationModelResult {
  Model: string;
  Type: string;
  Accuracy: number;
  Precision: number;
  Recall: number;
  'F1 Score': number;
}

export interface RegressionModelResult {
  Model: string;
  Type: string;
  MAE: number;
  RMSE: number;
  R2: number;
}

export interface ConfusionMatrixItem {
  labels: string[];
  matrix: number[][];
  tn: number;
  fp: number;
  fn: number;
  tp: number;
  test_samples: number;
}

export interface MlResultsResponse {
  source_files: {
    classification_csv: string;
    regression_csv: string;
    comparison_csv: string;
  };
  split_info: {
    train_size: number;
    test_size: number;
    split_ratio: string;
    classification_target: string;
    regression_target: string;
  };
  classification: {
    models: ClassificationModelResult[];
    confusion_matrices: Record<string, ConfusionMatrixItem>;
    winners: {
      accuracy: string | null;
      precision: string | null;
      recall: string | null;
      f1_score: string | null;
    };
  };
  regression: {
    models: RegressionModelResult[];
    actual_vs_predicted: Record<string, { actual: number; predicted: number }[]>;
    winners: {
      r2: string | null;
      mae: string | null;
      rmse: string | null;
    };
  };
  raw_comparison_table: Record<string, string | number>[];
  plot_images: {
    id: string;
    title: string;
    url: string;
  }[];
}

export interface ResourceAnalyticsResponse {
  summary: {
    total_students: number;
    books_catalog_total: number;
    books_avg_rating: number;
    youtube_catalog_total: number;
    youtube_edu_sci_count: number;
    arxiv_indexed_total: number;
    csv_matched_students: number;
    csv_unmatched_students: number;
  };
  category_distributions: {
    books: { category: string; count: number }[];
    youtube: { category: string; count: number }[];
    arxiv: { category: string; count: number }[];
  };
  fused_top_matches: {
    channels: { name: string; count: number }[];
    books: { title: string; count: number }[];
  };
  topic_availability: {
    topic_id: string;
    topic_name: string;
    subject_area: string;
    student_count: number;
    csv_books_matched: number;
    csv_youtube_matched: number;
    backend_books_candidates: number;
    backend_youtube_candidates: number;
    backend_arxiv_candidates: number;
    sample_books: { title: string; authors: string | null; rating: number | null }[];
    sample_youtube: { title: string; channel: string; views: number }[];
    sample_arxiv: { id: string; title: string; category_code: string }[];
  }[];
}

export interface BubblePoint {
  student_id: string;
  x: number;
  y: number;
  size: number;
  placement: string;
  cgpa: number;
  salary: number;
  topic: string;
  major: string;
}

export interface ScatterTrendLine {
  slope: number;
  intercept: number;
  x_min: number;
  x_max: number;
  y_start: number;
  y_end: number;
}

export interface AdvancedScatterSeries {
  pearson_r: number;
  sample_size: number;
  total_records: number;
  trend_line: ScatterTrendLine | null;
  points: {
    student_id: string;
    x: number;
    y: number;
    placement: string;
    topic: string;
  }[];
}

export interface RadarSeriesItem {
  name: string;
  count: number;
  raw_values: Record<string, number>;
  normalized_values: Record<string, number>;
}

export interface TreemapItem {
  topic: string;
  subject_area: string;
  count: number;
  percentage: number;
  placed: number;
  not_placed: number;
  placement_rate_pct: number;
  avg_cgpa: number;
  avg_employability: number;
  avg_salary: number;
}

export interface ViolinGroupData {
  group: string;
  count: number;
  min: number;
  q1: number;
  median: number;
  mean: number;
  q3: number;
  max: number;
  std: number;
  is_point_mass: boolean;
  density_curve: { value: number; density: number }[];
}

export interface ViolinPlotVariable {
  variable: string;
  label: string;
  unit: string;
  domain_min: number;
  domain_max: number;
  groups: ViolinGroupData[];
}

export interface ParallelCoordinatesRecord {
  student_id: string;
  placement: string;
  topic: string;
  values: Record<string, number>;
  normalized: Record<string, number>;
}

export interface AdvancedVisualizationsResponse {
  filters_applied: {
    topic: string;
    placement_status: string;
  };
  total_filtered: number;
  dataset_total: number;
  bubble_chart: {
    sample_size: number;
    total_records: number;
    points: BubblePoint[];
  };
  scatter_plots: {
    cgpa_vs_salary: AdvancedScatterSeries;
    study_hours_vs_cgpa: AdvancedScatterSeries;
    programming_vs_interview: AdvancedScatterSeries;
  };
  radar_chart: {
    total_records: number;
    axes: { key: string; label: string; max_scale: number }[];
    series: RadarSeriesItem[];
  };
  treemap: {
    total_records: number;
    items: TreemapItem[];
  };
  violin_plots: {
    total_records: number;
    plots: ViolinPlotVariable[];
  };
  parallel_coordinates: {
    sample_size: number;
    total_records: number;
    axes: { key: string; label: string; min: number; max: number }[];
    records: ParallelCoordinatesRecord[];
  };
  advanced_heatmap: {
    total_records: number;
    variables: { key: string; label: string; category: string }[];
    matrix: number[][];
    top_pairs: { var_a: string; var_b: string; correlation: number }[];
  };
}

export const analyticsDashboardApi = {
  getFilterOptions: async (): Promise<FilterOptionsResponse> => {
    const res = await api.get<FilterOptionsResponse>('/analytics-dashboard/filters');
    return res.data;
  },

  getOverview: async (topic?: string, placementStatus?: string): Promise<OverviewResponse> => {
    const res = await api.get<OverviewResponse>('/analytics-dashboard/overview', {
      params: {
        topic: topic && topic !== 'All' ? topic : undefined,
        placement_status: placementStatus && placementStatus !== 'All' ? placementStatus : undefined,
      },
    });
    return res.data;
  },

  getStudentAnalytics: async (topic?: string, placementStatus?: string): Promise<StudentAnalyticsResponse> => {
    const res = await api.get<StudentAnalyticsResponse>('/analytics-dashboard/student-analytics', {
      params: {
        topic: topic && topic !== 'All' ? topic : undefined,
        placement_status: placementStatus && placementStatus !== 'All' ? placementStatus : undefined,
      },
    });
    return res.data;
  },

  getAdvancedVisualizations: async (
    topic?: string,
    placementStatus?: string
  ): Promise<AdvancedVisualizationsResponse> => {
    const res = await api.get<AdvancedVisualizationsResponse>('/analytics-dashboard/advanced-visualizations', {
      params: {
        topic: topic && topic !== 'All' ? topic : undefined,
        placement_status: placementStatus && placementStatus !== 'All' ? placementStatus : undefined,
      },
    });
    return res.data;
  },

  getDatasetSchema: async (): Promise<DatasetSchemaResponse> => {
    const res = await api.get<DatasetSchemaResponse>('/analytics-dashboard/dataset/schema');
    return res.data;
  },

  getDatasetRows: async (params: {
    page?: number;
    limit?: number;
    q?: string;
    topic?: string;
    placementStatus?: string;
  }): Promise<DatasetRowsResponse> => {
    const res = await api.get<DatasetRowsResponse>('/analytics-dashboard/dataset/rows', {
      params: {
        page: params.page ?? 1,
        limit: params.limit ?? 20,
        q: params.q?.trim() || undefined,
        topic: params.topic && params.topic !== 'All' ? params.topic : undefined,
        placement_status:
          params.placementStatus && params.placementStatus !== 'All' ? params.placementStatus : undefined,
      },
    });
    return res.data;
  },

  exportFilteredCsv: async (params: { q?: string; topic?: string; placementStatus?: string }) => {
    const res = await api.get('/analytics-dashboard/dataset/export', {
      params: {
        q: params.q?.trim() || undefined,
        topic: params.topic && params.topic !== 'All' ? params.topic : undefined,
        placement_status:
          params.placementStatus && params.placementStatus !== 'All' ? params.placementStatus : undefined,
      },
      responseType: 'blob',
    });
    const blob = new Blob([res.data], { type: 'text/csv;charset=utf-8;' });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', 'prepgenius_filtered_analytics.csv');
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  },

  getEdaExplorer: async (): Promise<EdaExplorerResponse> => {
    const res = await api.get<EdaExplorerResponse>('/analytics-dashboard/eda');
    return res.data;
  },

  getDataFusion: async (): Promise<DataFusionResponse> => {
    const res = await api.get<DataFusionResponse>('/analytics-dashboard/fusion');
    return res.data;
  },

  getMlResults: async (): Promise<MlResultsResponse> => {
    const res = await api.get<MlResultsResponse>('/analytics-dashboard/ml');
    return res.data;
  },

  getResourceAnalytics: async (): Promise<ResourceAnalyticsResponse> => {
    const res = await api.get<ResourceAnalyticsResponse>('/analytics-dashboard/resources');
    return res.data;
  },
};
