from dataclasses import dataclass

from passsword.levels import Level

MIN_LENGTH_MEDIUM = 8
MIN_LENGTH_STRONG = 12
ALL_KINDS = ("uppercase", "lowercase", "number", "symbol")
MIN_KINDS_FOR_STRONG = 2


@dataclass(frozen=True)
class Assessment:
    level: Level
    entropy: float
    reasons: tuple[str, ...]


class PasswordEvaluator:
    def evaluate(self, password: str) -> Assessment:
        if len(password) == 0:
            raise ValueError("Password cannot be empty")

        reasons = []
        length = len(password)
        length_level = self._level_by_length(length)
        kinds = self._kinds_present(password)
        variety_level = self._level_by_variety(len(kinds))
        level = min(length_level, variety_level)

        if length_level == Level.WEAK:
            reasons.append(
                f"The password is weak, having {length} characters and the minimum recommended length is {MIN_LENGTH_MEDIUM} characters"
            )
        elif length_level == Level.MEDIUM:
            reasons.append(
                f"The password is medium, having {length} characters and the recommended is {MIN_LENGTH_STRONG} characters for a strong password"
            )

        if variety_level < Level.STRONG:
            missing = []
            for kind in ALL_KINDS:
                if kind not in kinds:
                    missing.append(kind)
            missing_text = ", ".join(missing)
            reasons.append(
                f"Uses only {len(kinds)} kind of character, consider adding: {missing_text}"
            )

        if not reasons:
            reasons.append("The password is strong")

        return Assessment(
            level=level,
            entropy=0.0,  # TODO: calculated in layer 3
            reasons=tuple(reasons),
        )

    def _level_by_length(self, length: int) -> Level:
        if length < MIN_LENGTH_MEDIUM:
            return Level.WEAK
        elif length < MIN_LENGTH_STRONG:
            return Level.MEDIUM
        else:
            return Level.STRONG

    def _kinds_present(self, password: str) -> set[str]:
        kind_set = set()

        for p in password:
            if p.isupper():
                kind_set.add("uppercase")
            elif p.islower():
                kind_set.add("lowercase")
            elif p.isdigit():
                kind_set.add("number")
            else:
                kind_set.add("symbol")

        return kind_set

    def _level_by_variety(self, kinds_count: int) -> Level:
        if kinds_count < MIN_KINDS_FOR_STRONG:
            return Level.MEDIUM
        else:
            return Level.STRONG
