import unittest
import numpy as np
import pandas as pd
from src.data_loader import load_data
from src.preprocessing import prepare,haversine
from src.analysis import kpis,filter_data,grid_summary,correlation,moran_knn,outliers
from src.visualizations import chart_catalog
from src.insights import insights

class TestGeoMobility(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=load_data(); cls.df,cls.quality,cls.meta=prepare(cls.raw)
    def test_source(self):
        self.assertEqual(self.raw.shape,(249,4)); self.assertEqual(self.raw.isna().sum().sum(),0); self.assertEqual(self.raw.duplicated().sum(),0)
    def test_preprocess(self):
        self.assertEqual(len(self.df),249); self.assertTrue(self.df.valid_location.all()); self.assertEqual(self.df.grid_cell.nunique(),50); self.assertTrue(self.df.peak_hour.between(0,23).all()); self.assertAlmostEqual(haversine(0.,0.,0.,1.),111.195,places=2)
    def test_kpis(self):
        k=kpis(self.df); self.assertEqual(k['Unique mapped locations'],249); self.assertAlmostEqual(k['Total recorded car-hours'],self.raw.car_hours.sum()); self.assertAlmostEqual(k['High availability share (%)'],(self.raw.car_hours>=self.raw.car_hours.quantile(.75)).mean()*100)
    def test_filters_export(self):
        f=filter_data(self.df,{'quadrant':['North-East']},{'peak_hour':(0,5)}); self.assertGreater(len(f),0); self.assertTrue(f.peak_hour.between(0,5).all()); self.assertTrue(f.quadrant.eq('North-East').all()); self.assertEqual(len(f.to_csv(index=False).splitlines()),len(f)+1); self.assertEqual(grid_summary(f).zones.sum(),len(f)); self.assertTrue(insights(f))
    def test_statistics(self):
        self.assertEqual(correlation(self.df).shape,(4,4)); self.assertEqual(len(outliers(self.df)),2); i,k,n=moran_knn(self.df); self.assertEqual((k,n),(5,249)); self.assertTrue(np.isfinite(i))
    def test_all_charts(self):
        charts=list(chart_catalog(self.df)); self.assertEqual(len(charts),21); self.assertEqual(len({m for _,m,_,_ in charts}),21)
        for _,m,fig,_ in charts:
            with self.subTest(chart=m): self.assertGreater(len(fig.data),0); self.assertTrue(fig.to_json())
    def test_small_and_empty(self):
        e=filter_data(self.df,{'quadrant':['unknown']}); self.assertTrue(e.empty); self.assertEqual(list(chart_catalog(e)),[]); self.assertTrue(insights(e)); self.assertEqual(len(list(chart_catalog(self.df.head(1)))),21)
    def test_invalid_and_duplicate(self):
        raw=self.raw.head(4).copy(); raw.loc[0,'centroid_lat']=999; raw.loc[1,'car_hours']=-2; raw.loc[2,'peak_hour']=24; raw=pd.concat([raw,raw.iloc[[3]]],ignore_index=True)
        f,q,m=prepare(raw); self.assertEqual(len(f),4); self.assertEqual(m['exact_duplicates'],1); self.assertTrue(pd.isna(f.iloc[0].centroid_lat)); self.assertTrue(pd.isna(f.iloc[1].car_hours)); self.assertTrue(pd.isna(f.iloc[2].peak_hour)); self.assertEqual(len(list(chart_catalog(f))),21)

if __name__=='__main__': unittest.main()
