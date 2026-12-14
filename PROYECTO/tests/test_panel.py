import re
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import build_opener,ProxyHandler,Request
import pandas as pd
from proyecto_botilleria.app import make_server
from proyecto_botilleria import panel


class PanelTests(unittest.TestCase):
    def test_views_product_creation_and_import_validation(self):
        opener=build_opener(ProxyHandler({}))
        with tempfile.TemporaryDirectory() as tmp,patch.object(panel,'ROOT',Path(tmp)):
            with make_server(0,Path(tmp)/'db.sqlite',quiet=True) as server:
                thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
                base=f'http://127.0.0.1:{server.server_port}'
                try:
                    def get(path):
                        with opener.open(base+path,timeout=10) as response:return response.read().decode()
                    token=re.search("name='csrf' value='([^']+)'",get('/')).group(1)
                    for view in ['inventario','movimientos','pronostico','evaluacion','uci','datos']:
                        self.assertIn('<title>Botillería',get('/?vista='+view))
                    def post(path,data,expected=200):
                        request=Request(base+path,data=urlencode({'csrf':token,**data}).encode())
                        try:
                            with opener.open(request,timeout=10) as response:status,body=response.status,response.read().decode()
                        except HTTPError as error:
                            status,body=error.code,error.read().decode()
                            error.close()
                        self.assertEqual(status,expected,body)
                        return body
                    data={'codigo':'N001','nombre':'Producto <nuevo>','categoria':'Prueba','precio':'1000','stock':'10','minimo':'5'}
                    self.assertIn('Producto &lt;nuevo&gt;',post('/producto',data))
                    post('/producto',data,400)
                    rejected=post('/movimiento',{'codigo':'P001','tipo':'venta','cantidad':'10000'},400)
                    self.assertIn('role="alert"',rejected)
                    daily=pd.DataFrame({'fecha':pd.date_range('2026-01-01',periods=180),'codigo':'P001','cantidad':3})
                    post('/importar',{'csv':daily.to_csv(index=False)})
                    saved=Path(tmp)/'datos/privados/ventas_diarias.csv';original=saved.read_bytes()
                    post('/importar',{'csv':daily.iloc[:-10].assign(cantidad=-1).to_csv(index=False)},400)
                    self.assertEqual(saved.read_bytes(),original)
                    post('/producto',{**data,'codigo':'001','nombre':'Código con ceros'})
                    post('/importar',{'csv':daily.assign(codigo='001').to_csv(index=False)})
                    self.assertEqual(pd.read_csv(saved,dtype={'codigo':str}).codigo.unique().tolist(),['001'])
                    post('/movimiento',{'csrf':'incorrecto','codigo':'P001','tipo':'venta','cantidad':'1'},403)
                    self.assertIn('precio_clp',get('/exportar_movimientos'))
                finally:server.shutdown();thread.join(timeout=5)


if __name__=='__main__':unittest.main()
