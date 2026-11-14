from datetime import datetime, timezone

from churnalismo.fechas import parsear, plausible, publicada

UTC = timezone.utc


def test_formatos_que_ponen_los_medios():
    esperado = datetime(2026, 11, 13, 17, 5, 49, tzinfo=UTC)
    assert parsear("2026-11-13T18:05:49+01:00") == esperado
    assert parsear("2026-11-13T18:05:49+0100") == esperado
    assert parsear("2026-11-13T17:05:49Z") == esperado
    assert parsear("2026-11-13T17:05:49.000Z") == esperado


def test_sin_hora_o_sin_zona_no_sirve_para_ordenar():
    assert parsear("2026-11-13") is None
    assert parsear("2026-11-13T18:05:49") is None
    assert parsear("ayer") is None


def test_el_json_ld_manda_sobre_la_meta():
    # Público: la meta lleva la hora local marcada como UTC; el JSON-LD la zona buena.
    html = ('<meta property="article:published_time" content="2026-11-12T17:07:12Z">'
            '<script type="application/ld+json">{"datePublished": "2026-11-12T17:07:12+0100"}</script>')
    assert publicada(html) == datetime(2026, 11, 12, 16, 7, 12, tzinfo=UTC)


def test_sin_json_ld_vale_la_meta_y_si_no_el_time():
    meta = '<meta content="2026-11-12T18:22:40+01:00" property="article:published_time" />'
    assert publicada(meta) == datetime(2026, 11, 12, 17, 22, 40, tzinfo=UTC)
    assert publicada('<time datetime="2026-11-12T17:22:40Z">hoy</time>') == datetime(2026, 11, 12, 17, 22, 40, tzinfo=UTC)
    assert publicada("<p>sin fecha</p>") is None


def test_una_hora_posterior_a_la_recogida_esta_mal_puesta():
    recogida = datetime(2026, 11, 12, 18, 0, tzinfo=UTC)
    assert plausible(datetime(2026, 11, 12, 17, 0, tzinfo=UTC), recogida) is not None
    assert plausible(datetime(2026, 11, 12, 18, 5, tzinfo=UTC), recogida) is not None
    assert plausible(datetime(2026, 11, 12, 19, 0, tzinfo=UTC), recogida) is None
    assert plausible(None, recogida) is None
