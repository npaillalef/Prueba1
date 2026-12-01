"""HTTP real en localhost con una base temporal; no toca datos de la demo."""
import csv
import io
import json
import re
import sys
import tempfile
import threading
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import build_opener, ProxyHandler, Request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from proyecto_botilleria.app import make_server


def run():
    # Evita proxies corporativos para solicitudes de bucle local.
    opener = build_opener(ProxyHandler({}))
    with tempfile.TemporaryDirectory(prefix="botilleria_http_") as temp:
        with make_server(port=0, db=Path(temp) / "prueba.sqlite", quiet=True) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            url = f"http://127.0.0.1:{server.server_port}"
            try:
                def get(path):
                    with opener.open(url + path, timeout=5) as response:
                        return response.read().decode("utf-8")
                page = get("/")
                assert "DEMOSTRACIÓN" in page and "30 productos" in page
                token = re.search("name='csrf' value='([^']+)'", page).group(1)
                def exported():
                    return list(csv.DictReader(io.StringIO(get("/exportar"))))
                def post(quantity, kind="venta", csrf=token, expected=200):
                    request = Request(url + "/movimiento", data=urlencode({"csrf": csrf, "codigo": "P001", "tipo": kind, "cantidad": quantity}).encode())
                    try:
                        with opener.open(request, timeout=5) as response:
                            status, body = response.status, response.read().decode("utf-8")
                    except HTTPError as error:
                        status, body = error.code, error.read().decode("utf-8")
                    assert status == expected, (status, body)
                    return body
                before = exported()
                stock = int(before[0]["stock"])
                assert "Movimiento registrado" in post(1)
                assert int(exported()[0]["stock"]) == stock - 1
                post(10000, expected=400)
                post(-1, expected=400)
                post(1, csrf="incorrecto", expected=403)
                assert int(exported()[0]["stock"]) == stock - 1
                post(2, kind="compra")
                assert int(exported()[0]["stock"]) == stock + 1
            finally:
                server.shutdown()
                thread.join(timeout=5)
                assert not thread.is_alive()
    result = {"localhost_get": True, "products_exported": len(before),
              "sale_decrements_stock": True, "purchase_increments_stock": True,
              "insufficient_stock_rejected": True, "negative_quantity_rejected": True,
              "invalid_csrf_rejected": True, "temporary_database": True,
              "server_stopped_after_test": True,
              "scope": "Prueba HTTP automática; no se afirma inspección manual en navegador"}
    (ROOT / "evidencias").mkdir(exist_ok=True)
    (ROOT / "evidencias/prueba_http.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return result


if __name__ == "__main__":
    run()
