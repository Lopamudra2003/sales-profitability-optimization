import unittest
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from analyze import clean_and_merge,calculate_metrics,summarize

class AnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sales,cls.audit=clean_and_merge()
        cls.data=calculate_metrics(cls.sales)

    def test_cleaning_and_reconciliation(self):
        a=self.audit
        self.assertEqual(a["raw_sales_rows"],60112)
        self.assertEqual(len(self.data),60000)
        self.assertEqual(a["duplicate_line_ids_removed"],100)
        self.assertEqual(a["invalid_sales_rows_removed"],8)
        self.assertEqual(a["unmatched_lookup_rows_removed"],4)
        self.assertTrue(self.data.line_id.is_unique)
        self.assertFalse(self.data.isna().any().any())
        self.assertEqual(self.data.region.nunique(),4)
        self.assertTrue(self.data.discount_rate.between(0,1).all())
        self.assertTrue(self.data.quantity.gt(0).all())

    def test_metrics_and_discount_policy(self):
        d=self.data
        np.testing.assert_allclose(d.gross_profit_usd,d.net_revenue_usd-d.cost_usd,atol=.011)
        np.testing.assert_allclose(d.revenue_leakage_usd,d.policy_revenue_usd-d.net_revenue_usd,atol=.011)
        self.assertTrue(d.revenue_leakage_usd.ge(0).all())
        self.assertTrue(d.loc[d.over_discount_flag.eq(0),"revenue_leakage_usd"].eq(0).all())
        s=summarize(d).iloc[0]
        self.assertAlmostEqual(s.revenue_leakage_pct,12.0,places=2)
        self.assertAlmostEqual(s.profit_margin_pct,12.7271,places=3)

    def test_aggregates_reconcile(self):
        s=summarize(self.data).iloc[0]
        for dim in ["region","category","month"]:
            v=summarize(self.data,[dim])
            self.assertAlmostEqual(v.net_revenue_usd.sum(),s.net_revenue_usd,places=2)
            self.assertAlmostEqual(v.revenue_leakage_usd.sum(),s.revenue_leakage_usd,places=2)
            self.assertEqual(v.sales_lines.sum(),s.sales_lines)

if __name__=="__main__":
    unittest.main()
