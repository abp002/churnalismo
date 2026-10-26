from churnalismo.comparar import contencion, contencion_menor, shingles

NOTA = (
    "Telefónica España ha adquirido una participación del 10 % en la compañía sevillana OGA "
    "para impulsar soluciones avanzadas de inteligencia artificial en empresas y administraciones públicas. "
    "La operación refuerza su posición en el sector de la defensa."
)


def test_copia_literal_con_texto_propio_añadido_sigue_contenida_entera():
    pieza = "Según ha informado la compañía este lunes. " + NOTA + " Fuentes del sector valoran la compra."
    assert contencion(shingles(NOTA), shingles(pieza)) == 1.0


def test_la_contencion_no_es_simetrica():
    propio = " ".join(f"contexto{i} propio del periodista" for i in range(30))
    pieza = NOTA + " " + propio
    a, b = shingles(NOTA), shingles(pieza)
    assert contencion(a, b) == 1.0
    assert contencion(b, a) < 0.5


def test_mayusculas_y_puntuacion_no_cuentan():
    variante = NOTA.upper().replace(",", "").replace(".", " ")
    assert contencion(shingles(NOTA), shingles(variante)) == 1.0


def test_una_reescritura_con_otras_palabras_no_es_copia_literal():
    reescrita = (
        "La operadora ha comprado un diez por ciento de OGA, empresa de Sevilla, con el objetivo de "
        "desarrollar herramientas de IA para el sector público y privado y ganar peso en defensa."
    )
    assert contencion(shingles(NOTA), shingles(reescrita)) < 0.1


def test_quitar_citas_elimina_lo_que_va_entre_comillas():
    cita = "«Esta operación es estratégica para nuestro futuro en defensa y seguridad», ha dicho el consejero delegado."
    pieza = "El consejero delegado habló ante la prensa. " + cita
    con, sin = shingles(cita), shingles(cita, sin_citas=True)
    assert contencion(con, shingles(pieza)) == 1.0
    assert len(sin) < len(con) / 3


def test_textos_vacios_no_dividen_por_cero():
    assert contencion(set(), shingles(NOTA)) == 0.0
    assert contencion_menor(set(), shingles(NOTA)) == 0.0
