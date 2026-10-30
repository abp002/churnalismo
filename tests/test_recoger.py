import httpx

from churnalismo import recoger
from churnalismo.config import Fuente


def test_una_imagen_se_guarda_con_su_error_y_no_revienta(monkeypatch, tmp_path):
    jpeg = httpx.Response(200, headers={"content-type": "image/jpeg"}, content=b"\xff\xd8\xff\xe0\\x\\q" * 5000)
    monkeypatch.setattr(recoger, "permitido", lambda url: True)
    monkeypatch.setattr(recoger, "_get", lambda url: jpeg)
    f = Fuente(id="ej", nombre="Ej", clase="medio", grupo="G", dominio="ej.es")
    p = recoger.bajar(f, "https://static.ej.es/clip/foto.jpg", tmp_path)
    assert p["texto"] is None and p["error"].startswith("no es html")


def test_guardar_html_desde_varios_hilos_no_tumba_el_proceso(tmp_path):
    # Un ZstdCompressor compartido entre hilos revienta con SIGSEGV (issue #3).
    from concurrent.futures import ThreadPoolExecutor
    import os

    html = os.urandom(50_000) + b"<p>texto</p>" * 20_000

    def guardar(i):
        for j in range(30):
            recoger._guardar_html(tmp_path, f"https://ej.es/{i}/{j}", html)

    with ThreadPoolExecutor(12) as ex:
        list(ex.map(guardar, range(24)))
    assert len(list(tmp_path.rglob("*.zst"))) == 24 * 30
