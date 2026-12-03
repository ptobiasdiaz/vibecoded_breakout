"""Cálculo de puntos por jugada."""


def calculate_points(base_points: int, streak_length: int) -> int:
    """Devuelve los puntos base más un punto por cada tres jugadas de la racha.

    El primer punto extra se obtiene con una racha de longitud tres.
    Lanza ValueError si los puntos base o la longitud de la racha son negativos.
    """
    if base_points < 0:
        raise ValueError("base_points must be non-negative")
    if streak_length < 0:
        raise ValueError("streak_length must be non-negative")

    return base_points + streak_length // 3
