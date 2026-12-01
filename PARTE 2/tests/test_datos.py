import json
import unittest
import pandas as pd
from src.comun import ROOT,FEATURES


class DataTests(unittest.TestCase):
    def test_partitions_and_no_identical_overlap(self):
        manifest=json.loads((ROOT/"datos/particiones/manifiesto.json").read_text(encoding="utf-8"))
        pools=[set(v["ids"]) for v in manifest["partitions"].values()]
        self.assertEqual(sum(map(len,pools)),1372)
        self.assertEqual(len(set.union(*pools)),1372)
        raw=pd.read_csv(ROOT/"datos/procesados/datos_con_ids.csv").set_index("record_id")
        signatures=[set(map(tuple,raw.loc[list(p),FEATURES+["clase"]].to_numpy())) for p in pools]
        for i in range(3):
            for j in range(i): self.assertFalse(signatures[i]&signatures[j])

    def test_scaler_fitted_only_on_training(self):
        m=json.loads((ROOT/"datos/particiones/manifiesto.json").read_text(encoding="utf-8"))
        raw=pd.read_csv(ROOT/"datos/procesados/datos_con_ids.csv").set_index("record_id")
        means=raw.loc[m["partitions"]["train"]["ids"],FEATURES].mean().tolist()
        for expected,actual in zip(means,m["mean_train"]):self.assertAlmostEqual(expected,actual,places=10)





if __name__=="__main__":unittest.main()
