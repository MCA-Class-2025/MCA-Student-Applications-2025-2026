"""Regression tests using the bundled real CSV; no synthetic observations."""
import io
import unittest
import pandas as pd
from src.data_loader import load_data
from src.preprocessing import prepare
from src.analysis import hourly_volume, metrics, filter_data, correlation, outliers, export_csv
from src.insights import insights
from src.visualizations import charts

PAGES=['Traffic performance','Time and demand','Weather and environment','Statistical analysis']


class DashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=load_data(); cls.df,cls.report=prepare(cls.raw)
        cls.threshold=cls.report['high_volume_threshold']

    def test_original_and_schema(self):
        self.assertEqual(self.raw.shape,(18929,9))
        self.assertEqual(len(self.df),len(self.raw))
        self.assertEqual(self.raw.temp.eq(0).sum(),10)
        self.assertTrue(self.raw.holiday.eq('None').any())
        self.assertEqual(self.raw.isna().sum().sum(),0)

    def test_timestamp_and_duplicates(self):
        self.assertEqual(self.report['invalid_timestamps'],0)
        self.assertEqual(self.report['exact_duplicate_rows'],1)
        self.assertEqual(self.report['repeated_timestamp_excess'],2551)
        self.assertEqual(self.report['conflicting_volume_timestamps'],0)
        self.assertEqual(self.df.timestamp.nunique(),16378)
        self.assertTrue(self.df.hour.eq(self.df.timestamp.dt.hour).all())
        self.assertTrue(self.df.day_of_week.eq(self.df.timestamp.dt.day_name()).all())

    def test_invalid_and_missing(self):
        self.assertEqual(self.df.temp.isna().sum(),10)
        self.assertEqual(self.df.rain_1h.eq(0).sum(),self.raw.rain_1h.eq(0).sum())
        self.assertEqual(self.df.holiday.eq('No named holiday').sum(),18908)
        self.assertNotIn('snow_1h',correlation(self.df).columns)

    def test_kpi_from_independent_calculation(self):
        v=self.raw.drop_duplicates('date_time').traffic_volume
        result=metrics(self.df,self.threshold)
        self.assertEqual(result['Hourly vehicle observations'],v.sum())
        self.assertAlmostEqual(result['Average hourly volume'],v.mean())
        self.assertAlmostEqual(self.threshold,v.quantile(.75))
        self.assertAlmostEqual(result['High-volume hours (%)'],v.ge(self.threshold).mean()*100)

    def test_filter_date_and_category(self):
        f=filter_data(self.df,{'weather_main':['Rain'],'day_type':['Weekend']},('2012-10-01','2013-12-31'),(7,9))
        self.assertGreater(len(f),0)
        self.assertTrue(f.weather_main.eq('Rain').all())
        self.assertTrue(f.day_type.eq('Weekend').all())
        self.assertTrue(f.hour.between(7,9).all())
        self.assertTrue(f.timestamp.lt(pd.Timestamp('2014-01-01')).all())
        self.assertEqual(metrics(f,self.threshold)['Source records'],len(f))
        self.assertEqual(len(pd.read_csv(io.BytesIO(export_csv(f)))),len(f))
        self.assertTrue(insights(f,self.threshold))
        self.assertGreater(len(list(charts(f,'Traffic performance',self.threshold))),0)

    def test_chart_serialization(self):
        figures=[fig for page in PAGES for fig,_ in charts(self.df,page,self.threshold)]
        self.assertEqual(len(figures),22)
        trace_types={trace.type for fig in figures for trace in fig.data}
        self.assertTrue({'bar','scatter','pie','histogram','box','violin','heatmap','treemap','contour','scatterpolar','waterfall','splom','parcoords'}<=trace_types)
        for fig in figures:
            self.assertTrue(fig.layout.title.text)
            self.assertTrue(fig.to_json())

    def test_empty_and_single_record(self):
        empty=filter_data(self.df,{'weather_main':['__not_a_category__']})
        self.assertTrue(empty.empty)
        self.assertEqual(metrics(empty,self.threshold)['Source records'],0)
        self.assertEqual(len(hourly_volume(empty)),0)
        self.assertTrue(insights(empty,self.threshold))
        self.assertEqual(len(outliers(empty)),5)
        for subset in [empty,self.df.iloc[:1],self.df[self.df.weather_main.eq('Snow')]]:
            for page in PAGES:
                for fig,_ in charts(subset,page,self.threshold):
                    self.assertTrue(fig.to_json())


if __name__=='__main__': unittest.main()
