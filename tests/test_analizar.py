from churnalismo.analizar import Doc, analizar, decision


def frase(semilla: str, n: int) -> str:
    """n palabras que no se repiten entre semillas distintas."""
    return " ".join(f"{semilla}{i}" for i in range(n))


def pieza(id, fuente, grupo, texto):
    return Doc(id=id, fuente=fuente, grupo=grupo, clase="medio", titulo=None, texto=texto)


def nota(id, texto):
    return Doc(id=id, fuente="moncloa", grupo="gobierno", clase="nota", titulo=None, texto=texto)


NOTA = frase("nota", 200)


def test_una_pieza_que_copia_media_nota_cuenta():
    docs = [nota(1, NOTA), pieza(2, "abc", "Vocento", frase("nota", 110) + " " + frase("propio", 300))]
    r = analizar(docs)
    assert r.implicadas == {2}
    assert r.total == 1 and r.porcentaje == 100.0


def test_menos_de_la_mitad_de_la_nota_no_cuenta():
    docs = [nota(1, NOTA), pieza(2, "abc", "Vocento", frase("nota", 90) + " " + frase("propio", 300))]
    assert analizar(docs).implicadas == set()


def test_hacen_falta_80_palabras_compartidas_aunque_la_nota_sea_corta():
    corta = frase("corta", 60)
    docs = [nota(1, corta), pieza(2, "abc", "Vocento", corta + " " + frase("propio", 300))]
    assert analizar(docs).implicadas == set()


def test_dos_medios_de_distinto_grupo_con_el_mismo_texto_cuentan_los_dos():
    comun = frase("teletipo", 150)
    docs = [
        pieza(1, "abc", "Vocento", comun),
        pieza(2, "lavanguardia", "Godó", comun + " " + frase("propio", 100)),
        pieza(3, "elpais", "Prisa", frase("otra", 300)),
    ]
    r = analizar(docs)
    assert r.implicadas == {1, 2}
    assert round(r.porcentaje, 1) == 66.7


def test_la_sindicacion_dentro_del_grupo_no_cuenta():
    comun = frase("vocento", 300)
    docs = [pieza(1, "elcorreo", "Vocento", comun), pieza(2, "diariovasco", "Vocento", comun)]
    assert analizar(docs).implicadas == set()


def test_las_notas_no_cuentan_en_el_total_ni_entre_ellas():
    docs = [nota(1, NOTA), nota(2, NOTA), pieza(3, "abc", "Vocento", frase("propio", 300))]
    r = analizar(docs)
    assert r.total == 1 and r.implicadas == set()


def test_una_nota_copiada_por_muchos_medios_no_se_pierde():
    docs = [nota(0, NOTA)] + [pieza(i, f"m{i}", f"g{i}", NOTA) for i in range(1, 61)]
    assert len(analizar(docs).implicadas) == 60


def test_el_liston_del_prerregistro():
    assert decision(10.0).startswith("sigue como")
    assert decision(9.9).startswith("sigue, con las notas")
    assert decision(3.0).startswith("sigue, con las notas")
    assert decision(2.9).startswith("se replantea")


# #8: quién copia a quién entre medios.
from datetime import datetime, timedelta, timezone  # noqa: E402

from churnalismo.analizar import firma_agencia, origenes  # noqa: E402

T0 = datetime(2026, 11, 3, 10, 0, tzinfo=timezone.utc)


def con_hora(d, minutos):
    d.publicada = None if minutos is None else T0 + timedelta(minutes=minutos)
    return d


def test_entre_dos_medios_copia_el_que_publica_despues():
    comun = frase("texto", 150)
    docs = [con_hora(pieza(1, "abc", "Vocento", comun), 90), con_hora(pieza(2, "elmundo", "Unidad", comun), 0)]
    o = origenes(analizar(docs))
    assert o.copia == {"abc": 1} and o.copiada == {"elmundo": 1} and not o.sin_direccion


def test_sin_hora_o_con_menos_de_media_hora_no_hay_direccion():
    comun = frase("texto", 150)
    cerca = [con_hora(pieza(1, "abc", "Vocento", comun), 20), con_hora(pieza(2, "elmundo", "Unidad", comun), 0)]
    sin = [con_hora(pieza(1, "abc", "Vocento", comun), None), con_hora(pieza(2, "elmundo", "Unidad", comun), 0)]
    for docs in (cerca, sin):
        o = origenes(analizar(docs))
        assert not o.copia and o.sin_direccion == {"abc": 1, "elmundo": 1}


def test_el_mismo_texto_en_tres_grupos_es_origen_comun():
    comun = frase("texto", 150)
    docs = [con_hora(pieza(i, f"m{i}", f"g{i}", comun), 60 * i) for i in range(3)]
    o = origenes(analizar(docs))
    assert not o.copia and not o.sin_direccion and sum(o.comun.values()) == 3


def test_con_la_agencia_o_su_firma_el_origen_es_la_agencia():
    comun = frase("texto", 150)
    con_ep = [con_hora(pieza(1, "abc", "Vocento", comun), 90), con_hora(pieza(2, "europapress", "Europa Press", comun), 0)]
    o = origenes(analizar(con_ep))
    assert o.agencia == {"abc": 1} and not o.copia
    firmada = [con_hora(pieza(1, "abc", "Vocento", "MADRID, 3 (EFE) " + comun), 90),
               con_hora(pieza(2, "elmundo", "Unidad", comun), 0)]
    o = origenes(analizar(firmada))
    assert o.agencia == {"abc": 1, "elmundo": 1} and not o.copia


def test_una_pieza_cuenta_una_vez_aunque_la_sindique_su_grupo():
    comun = frase("texto", 150)
    docs = [con_hora(pieza(1, "elmundo", "Unidad", comun), 0),
            con_hora(pieza(2, "abc", "Vocento", comun), 90), con_hora(pieza(3, "elcorreo", "Vocento", comun), 95)]
    o = origenes(analizar(docs))
    assert o.copiada == {"elmundo": 1} and o.copia == {"abc": 1, "elcorreo": 1}


def test_la_firma_de_agencia_solo_cuenta_al_principio_o_al_final():
    assert firma_agencia("MADRID, 3 (EFE) " + frase("x", 300))
    assert firma_agencia(frase("x", 300) + " (Europa Press)")
    assert not firma_agencia(frase("x", 100) + " según informó EFE " + frase("y", 200))
