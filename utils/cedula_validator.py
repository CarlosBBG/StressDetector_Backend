# Validación de cédula ecuatoriana.


def validate_cedula(cedula: str) -> bool:
    # Valida una cédula ecuatoriana usando su dígito verificador.
    # Retorna `True` si tiene formato correcto, provincia válida y el último
    # dígito coincide con el cálculo oficial para personas naturales.
    # Reglas básicas de formato.
    if not cedula or not cedula.isdigit() or len(cedula) != 10:
        return False

    # Provincia válida: 01-24 o 30 para extranjeros.
    province = int(cedula[:2])
    if province < 1 or (province > 24 and province != 30):
        return False

    # El tercer dígito identifica el tipo de persona; 0-5 es persona natural.
    if int(cedula[2]) > 5:
        return False

    # Cálculo del dígito verificador con coeficientes alternados.
    coefficients = [2, 1, 2, 1, 2, 1, 2, 1, 2]
    total = 0
    for i in range(9):
        val = int(cedula[i]) * coefficients[i]
        if val >= 10:
            val -= 9
        total += val

    verifier = 0 if total % 10 == 0 else 10 - (total % 10)
    return verifier == int(cedula[9])
