"""Reglas de validacion de los datos personales del paciente.

Viven en el dominio para que la presentacion (API) y la persistencia validen el
nombre y el apellido con el mismo criterio, sin que una capa dependa de la otra.
"""


def is_person_name(value: str) -> bool:
    """True si el texto sirve como nombre o apellido de una persona.

    Admite solo letras (con tildes y ñ) y espacios entre palabras, porque son
    nombres de personas: ni simbolos, ni digitos, ni signos de puntuacion. Se
    evalua ya recortado, asi que un texto vacio o con espacios al borde no pasa.
    """
    stripped = value.strip()
    if not stripped:
        return False
    return all(character.isalpha() or character == " " for character in stripped)
