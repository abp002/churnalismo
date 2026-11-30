from datetime import datetime, timezone

from churnalismo import almacen
from churnalismo.analizar import Doc
from churnalismo.config import Fuente
from churnalismo.exportar import exportar

from test_analizar import NOTA, frase, nota, pieza

FUENTES = [
    Fuente(id="abc", nombre="ABC", clase="medio", grupo="Vocento", dominio="abc.es"),
    Fuente(id="elmundo", nombre="El Mundo", clase="medio", grupo="Unidad Editorial", dominio="elmundo.es"),
    Fuente(id="elpais", nombre="El País", clase="medio", grupo="Prisa", dominio="elpais.com"),
    Fuente(id="europapress", nombre="Europa Press", clase="medio", grupo="Europa Press", dominio="europapress.es"),
    Fuente(id="moncloa", nombre="La Moncloa", clase="nota", grupo="gobierno", dominio="lamoncloa.gob.es"),
]
TELETIPO, COMUN = frase("teletipo", 150), frase("comun", 150)


def docs():
    return [
        nota(1, NOTA),
        pieza(2, "abc", "Vocento", NOTA),  # de una nota
        pieza(3, "abc", "Vocento", TELETIPO),  # de agencia
        pieza(4, "europapress", "Europa Press", TELETIPO),
        pieza(5, "abc", "Vocento", COMUN),  # compartido sin origen
        pieza(6, "elmundo", "Unidad Editorial", COMUN),
        pieza(7, "abc", "Vocento", frase("propio", 300)),
        pieza(8, "elmundo", "Unidad Editorial", frase("suyo", 300)),
    ]


def medio(e, id_):
    return next(m for m in e["medios"] if m["id"] == id_)


def test_cada_pieza_implicada_va_a_un_solo_origen_y_el_reparto_suma():
    e = exportar(docs(), FUENTES, "2026-10-30", "2026-11-06")
    assert (e["total"], e["implicadas"], e["porcentaje"]) == (7, 5, 71.4)
    assert e["origen"] == {"nota": 1, "agencia": 2, "sin_identificar": 2}
    abc = medio(e, "abc")
    assert (abc["total"], abc["implicadas"]) == (4, 3)
    assert (abc["nota"], abc["agencia"], abc["sin_identificar"]) == (1, 1, 1)
    todas = e["medios"] + e["agencias"]
    assert sum(m["implicadas"] for m in todas) == e["implicadas"]
    assert sum(m["total"] for m in todas) == e["total"]


def test_la_pieza_que_sale_de_una_nota_y_ademas_esta_en_otro_medio_cuenta_como_nota():
    ds = [nota(1, NOTA), pieza(2, "abc", "Vocento", NOTA), pieza(3, "elmundo", "Unidad Editorial", NOTA)]
    e = exportar(ds, FUENTES, "2026-10-30", "2026-11-06")
    assert e["origen"] == {"nota": 2, "agencia": 0, "sin_identificar": 0}


def test_la_agencia_va_aparte_y_sus_piezas_son_de_agencia():
    e = exportar(docs(), FUENTES, "2026-10-30", "2026-11-06")
    assert [m["id"] for m in e["agencias"]] == ["europapress"]
    assert "europapress" not in [m["id"] for m in e["medios"]]
    assert e["agencias"][0]["agencia"] == 1


def test_con_quien_comparte_y_de_que_emisor_sin_direccion():
    e = exportar(docs(), FUENTES, "2026-10-30", "2026-11-06")
    assert medio(e, "abc")["comparte_con"] == [
        {"id": "elmundo", "nombre": "El Mundo", "piezas": 1},
        {"id": "europapress", "nombre": "Europa Press", "piezas": 1},
    ]
    assert medio(e, "elmundo")["comparte_con"] == [{"id": "abc", "nombre": "ABC", "piezas": 1}]
    assert medio(e, "abc")["emisores"] == [{"id": "moncloa", "nombre": "La Moncloa", "piezas": 1}]


def test_un_medio_sin_piezas_sale_con_cero_y_no_se_exporta_ningun_texto():
    e = exportar(docs(), FUENTES, "2026-10-30", "2026-11-06", datetime(2026, 11, 14, tzinfo=timezone.utc))
    assert medio(e, "elpais")["total"] == 0
    assert e["generado"] == "2026-11-14T00:00:00+00:00"
    assert "nota0 nota1" not in str(e) and "teletipo0" not in str(e)


def test_los_ejemplos_llevan_titular_y_enlace_de_cada_medio_y_nunca_texto():
    ds = docs()
    for d in ds:
        d.titulo, d.url = f"Titular {d.id}", f"https://ej.es/{d.id}"
    e = exportar(ds, FUENTES, "2026-10-30", "2026-11-06")["ejemplos"]
    assert e["nota"] == [{"emisor": "La Moncloa", "titulo": "Titular 1", "url": "https://ej.es/1", "grupos": 1,
                          "piezas": [{"medio": "abc", "nombre": "ABC", "titulo": "Titular 2", "url": "https://ej.es/2", "literal": 100}]}]
    assert [p["medio"] for p in e["agencia"][0]["piezas"]] == ["abc", "europapress"]
    assert [p["medio"] for p in e["sin_identificar"][0]["piezas"]] == ["abc", "elmundo"]
    assert e["sin_identificar"][0]["grupos"] == 2
    assert "teletipo0" not in str(e) and "comun0" not in str(e)


def test_exportar_desde_la_base_solo_cuenta_la_ventana(con):
    def guardar(url, fuente, clase, grupo, texto, dia):
        almacen.guardar(con, {"url": url, "fuente": fuente, "clase": clase, "grupo": grupo, "titulo": "t",
                              "autor": None, "fecha_pub": dia, "publicada": None, "http": 200,
                              "palabras": len((texto or "").split()), "texto": texto, "html": None, "error": None})

    guardar("https://lamoncloa.gob.es/1", "moncloa", "nota", "gobierno", NOTA, "2026-10-29")  # la víspera vale
    guardar("https://abc.es/1", "abc", "medio", "Vocento", NOTA, "2026-10-30")
    guardar("https://abc.es/2", "abc", "medio", "Vocento", COMUN, "2026-11-06")
    guardar("https://elmundo.es/1", "elmundo", "medio", "Unidad Editorial", COMUN, "2026-11-06")
    guardar("https://elmundo.es/2", "elmundo", "medio", "Unidad Editorial", COMUN, "2026-11-07")  # fuera
    guardar("https://elpais.com/1", "elpais", "medio", "Prisa", None, "2026-11-01")  # sin texto: no cuenta

    ds = [Doc(*f) for f in almacen.muestra(con, "2026-10-30", "2026-11-06")]
    e = exportar(ds, FUENTES, "2026-10-30", "2026-11-06")
    assert (e["total"], e["implicadas"]) == (3, 3)
    assert e["origen"] == {"nota": 1, "agencia": 0, "sin_identificar": 2}
    assert (e["notas_recogidas"], e["emisores_con_notas"]) == (1, 1)
    assert medio(e, "elpais")["total"] == 0


def _con_titulares(ds):
    for d in ds:
        d.titulo, d.url = f"Titular {d.id}", f"https://ej.es/{d.id}"
    return ds


def test_parejas_sin_direccion_sin_agencia_y_con_su_origen():
    from churnalismo.analizar import analizar
    from churnalismo.exportar import origen_por_pieza, parejas
    otro = frase("otro", 150)
    ds = _con_titulares(docs() + [pieza(9, "elmundo", "Unidad Editorial", TELETIPO),
                                  pieza(10, "abc", "Vocento", otro), pieza(11, "elmundo", "Unidad Editorial", otro),
                                  pieza(12, "abc", "Vocento", otro)])  # la misma noticia dos veces en ABC
    r = analizar(ds)
    p = parejas(r, origen_por_pieza(r), {f.id: f for f in FUENTES}, minimo=1)
    assert len(p) == 1  # con Europa Press no hay pareja: es agencia
    abc_mundo = p[0]
    assert (abc_mundo["a"], abc_mundo["b"]) == ("abc", "elmundo")
    # COMUN, TELETIPO y «otro» (dos piezas en ABC, una en El Mundo): tres noticias, no cuatro
    assert abc_mundo["piezas"] == 3
    assert (abc_mundo["agencia"], abc_mundo["sin_identificar"], abc_mundo["nota"]) == (1, 2, 0)
    assert {abc_mundo["ejemplo"]["a"]["medio"], abc_mundo["ejemplo"]["b"]["medio"]} == {"abc", "elmundo"}
    assert "comun0" not in str(p) and "otro0" not in str(p)
    assert parejas(r, origen_por_pieza(r), {f.id: f for f in FUENTES}, minimo=4) == []


def test_comunicados_por_emisor_y_lo_literal_de_cada_noticia():
    media_nota = frase("nota", 110) + " " + frase("propio", 300)  # 106 de los 196 shingles de la nota
    ds = _con_titulares([nota(1, NOTA), pieza(2, "abc", "Vocento", NOTA),
                         pieza(3, "elmundo", "Unidad Editorial", media_nota)])
    e = exportar(ds, FUENTES, "2026-10-30", "2026-11-06")
    assert e["comunicados"] == [{"id": "moncloa", "nombre": "La Moncloa", "comunicados": 1, "piezas": 2, "medios": [
        {"id": "abc", "nombre": "ABC", "piezas": 1}, {"id": "elmundo", "nombre": "El Mundo", "piezas": 1}]}]
    literal = {p["medio"]: p["literal"] for p in e["ejemplos"]["nota"][0]["piezas"]}
    assert literal["abc"] == 100
    assert 50 <= literal["elmundo"] < 60


def test_el_ejemplo_de_una_pareja_es_una_noticia_y_no_un_suplemento_sindicado():
    """2026-11-30: la pareja de cabeza enseñaba un reportaje de XLSemanal, el suplemento que
    Vocento reparte entre sus diarios y La Voz de Galicia, con el titular acabado en «| Hoy»."""
    from churnalismo.analizar import analizar
    from churnalismo.exportar import origen_por_pieza, parejas
    reportaje, noticia = frase("reportaje", 300), frase("noticia", 150) + " " + frase("abc", 20)
    ds = _con_titulares([pieza(1, "abc", "Vocento", reportaje), pieza(2, "elmundo", "Unidad Editorial", reportaje),
                         pieza(3, "abc", "Vocento", noticia), pieza(4, "elmundo", "Unidad Editorial", frase("noticia", 150))])
    ds[0].url, ds[1].url = "https://abc.es/xlsemanal/judi", "https://elmundo.es/xlsemanal/judi"
    ds[2].titulo, ds[3].titulo = "Jódar se desinfla en París | ABC", "Jódar se desinfla en París | Hoy"
    r = analizar(ds)
    ej = parejas(r, origen_por_pieza(r), {f.id: f for f in FUENTES}, minimo=1)[0]["ejemplo"]
    assert "xlsemanal" not in ej["a"]["url"] + ej["b"]["url"]
    assert (ej["a"]["titulo"], ej["b"]["titulo"]) == ("Jódar se desinfla en París", "Jódar se desinfla en París")
