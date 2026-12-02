"""Level progression based on accumulated progress."""

from bisect import bisect_right
from collections.abc import Sequence


def calculate_level(progress: int, thresholds: Sequence[int]) -> int:
    """Return level 1 plus the number of thresholds reached by progress.

    Thresholds must be sorted in ascending order and count as reached when
    equal to progress. An empty sequence leaves the player at level 1.
    Raise ValueError if progress or any threshold is negative.
    """
    if progress < 0:
        raise ValueError("Progress must be non-negative.")
    if len(thresholds) > 0 and thresholds[0] < 0:
        raise ValueError("Thresholds must be non-negative.")

    return 1 + bisect_right(thresholds, progress)
