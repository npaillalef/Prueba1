import unittest
import numpy as np
import pandas as pd
from proyecto_botilleria.pronostico import make_features, split_temporal, replenishment, validate_daily


class ForecastTests(unittest.TestCase):
    def setUp(self):
        self.daily=pd.DataFrame({'fecha':pd.date_range('2025-01-01',periods=180),'codigo':'P001','cantidad':np.arange(180,dtype=float)})

    def test_horizon_is_next_seven_days(self):
        f=make_features(self.daily)
        row=f.iloc[0]
        self.assertEqual(row.fecha,pd.Timestamp('2025-01-28'))
        self.assertEqual(row.suma7,sum(range(21,28)))
        self.assertEqual(row.objetivo7,sum(range(28,35)))

    def test_future_does_not_change_past_features(self):
        before=make_features(self.daily)
        changed=self.daily.copy()
        changed.loc[changed.fecha>'2025-03-01','cantidad']*=100
        after=make_features(changed)
        cols=['suma7','media28','std28','semana_anterior']
        np.testing.assert_allclose(before.loc[before.fecha<='2025-03-01',cols],after.loc[after.fecha<='2025-03-01',cols])

    def test_no_target_crosses_temporal_boundary(self):
        train,val,test=split_temporal(make_features(self.daily))
        self.assertLess(train.fin_objetivo.max(),val.fecha.min())
        self.assertLess(val.fin_objetivo.max(),test.fecha.min())

    def test_reject_missing_duplicate_and_negative_data(self):
        for bad in [self.daily.drop(index=50),pd.concat([self.daily,self.daily.iloc[:1]]),self.daily.assign(cantidad=-1)]:
            with self.assertRaises(ValueError):make_features(bad)

    def test_missing_product_codes_are_rejected_before_string_conversion(self):
        for missing in [None, np.nan, pd.NA, '', '   ']:
            with self.subTest(missing=repr(missing)):
                bad = self.daily.astype({'codigo': object})
                bad.at[0, 'codigo'] = missing
                with self.assertRaises(ValueError):
                    validate_daily(bad)

    def test_daily_serialization_is_canonical(self):
        original = validate_daily(self.daily)
        reordered = validate_daily(self.daily[['cantidad', 'codigo', 'fecha']].iloc[::-1])
        self.assertEqual(original.columns.tolist(), ['fecha', 'codigo', 'cantidad'])
        self.assertEqual(original.to_csv(index=False), reordered.to_csv(index=False))

    def test_replenishment_respects_stock_pending_and_parameters(self):
        self.assertEqual(replenishment(10,21,safety=5,pending=2),14)
        self.assertEqual(replenishment(100,21),0)
        with self.assertRaises(ValueError):replenishment(-1,21)


if __name__=='__main__':unittest.main()
