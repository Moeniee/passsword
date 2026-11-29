from dataclasses import dataclass

from passsword.levels import Level

MIN_LENGTH_MEDIUM = 8
MIN_LENGTH_STRONG = 12

@dataclass(frozen=True)
class Assessment:
    level: Level
    entropy: float
    reasons: tuple[str, ...]

class PasswordEvaluator:
    def evaluate(self, password: str) -> Assessment:
        if len(password) == 0:
            raise ValueError("Password cannot be empty")

        length = len(password)

        if length < MIN_LENGTH_MEDIUM:
            level = Level.WEAK
            reasons = (f"The password is weak, having {length} characters and the minimum recommended length is {MIN_LENGTH_MEDIUM} characters",)
        elif length < MIN_LENGTH_STRONG:
            level = Level.MEDIUM
            reasons = (f"The password is medium, having {length} characters and the recommended is {MIN_LENGTH_STRONG} characters for a strong password",)
        else:
            level = Level.STRONG
            reasons = ("The password is strong",)

        return Assessment(level=level, entropy=0.0# TODO: calculated in layer 3
            , reasons=reasons)
