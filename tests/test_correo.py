from email.message import EmailMessage

from churnalismo.config import Fuente
from datetime import date

from churnalismo.correo import criterio, nota_de_correo

EMISORES = [
    Fuente(id="hacienda", nombre="Hacienda", clase="nota", grupo="gobierno", dominio="hacienda.gob.es"),
    Fuente(id="iberdrola", nombre="Iberdrola", clase="nota", grupo="empresa", dominio="iberdrola.com",
           remitentes=["iberdrola.es"]),
]
CUERPO = " ".join(f"palabra{i}" for i in range(120))


def correo(de, asunto, texto=None, html=None, msgid="<abc@x>"):
    m = EmailMessage()
    m["From"] = de
    m["Subject"] = asunto
    m["Date"] = "Fri, 30 Oct 2026 10:15:00 +0100"
    m["Message-ID"] = msgid
    if texto is not None:
        m.set_content(texto)
    if html is not None:
        if texto is None:
            m.set_content(html, subtype="html")
        else:
            m.add_alternative(html, subtype="html")
    return m


def test_una_nota_en_texto_plano_de_un_emisor_conocido():
    p = nota_de_correo(correo("Prensa Hacienda <prensa@hacienda.gob.es>", "El déficit baja", CUERPO), EMISORES)
    assert p["fuente"] == "hacienda" and p["grupo"] == "gobierno" and p["clase"] == "nota"
    assert p["titulo"] == "El déficit baja"
    assert p["fecha_pub"] == "2026-10-30"
    assert p["texto"].split() == CUERPO.split() and p["error"] is None
    assert p["url"] == "correo:abc@x"


def test_un_remitente_de_subdominio_o_de_la_lista_cuenta_como_el_emisor():
    assert nota_de_correo(correo("a@comunicacion.hacienda.gob.es", "x", CUERPO), EMISORES)["fuente"] == "hacienda"
    assert nota_de_correo(correo("a@iberdrola.es", "x", CUERPO), EMISORES)["fuente"] == "iberdrola"


def test_un_remitente_desconocido_queda_solo_su_dominio_y_no_es_nota():
    # #7: la publicidad del buzón entraba como nota de prensa.
    p = nota_de_correo(correo("Tienda <news@mail.otraempresa.com>", "Ofertas para Ana", CUERPO), EMISORES)
    assert p["fuente"] == "correo:mail.otraempresa.com" and p["grupo"] == "correo"
    assert p["texto"] is None and p["error"] == "remitente desconocido"
    assert p["titulo"] is None and p["autor"] is None


def test_un_correo_solo_html_se_guarda_sin_etiquetas():
    html = f"<html><body><table><tr><td><h1>Titular</h1><p>{CUERPO}</p></td></tr></table></body></html>"
    p = nota_de_correo(correo("prensa@hacienda.gob.es", "x", html=html), EMISORES)
    assert "<" not in p["texto"] and "palabra119" in p["texto"]


def test_con_texto_y_html_manda_el_texto():
    p = nota_de_correo(correo("prensa@hacienda.gob.es", "x", CUERPO, html="<p>otra cosa</p>"), EMISORES)
    assert "palabra0" in p["texto"] and "otra cosa" not in p["texto"]


def test_la_confirmacion_de_suscripcion_no_es_una_nota():
    texto = "Para confirmar su suscripción pulse aquí: https://hacienda.gob.es/alta?t=123 " + CUERPO
    p = nota_de_correo(correo("prensa@hacienda.gob.es", "Confirme su suscripción", texto), EMISORES)
    assert p["texto"] is None
    assert p["error"].startswith("confirmación") and "https://hacienda.gob.es/alta?t=123" in p["error"]


def test_una_nota_que_habla_de_verificar_sigue_siendo_nota():
    p = nota_de_correo(correo("prensa@hacienda.gob.es", "Hacienda verifica las cuentas de 2025", CUERPO), EMISORES)
    assert p["texto"] is not None


def test_un_correo_corto_no_es_una_nota():
    p = nota_de_correo(correo("prensa@hacienda.gob.es", "Convocatoria", "Rueda de prensa a las 12."), EMISORES)
    assert p["texto"] is None and p["error"] == "texto corto"


def test_solo_se_buscan_los_correos_sin_leer_recientes():
    # Un buzón antiguo con miles de correos sin leer frenaba el bucle entero (#6).
    assert criterio(date(2026, 10, 31)) == "(UNSEEN SINCE 29-Oct-2026)"
