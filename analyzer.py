from dataclasses import dataclass
from typing import List

from data_fetcher import MatchRecord


@dataclass
class TeamVenueStats:
    avg_scored: float
    avg_conceded: float
    avg_total_goals: float


def calculate_team_venue_stats(matches: List[MatchRecord], team_is_home: bool) -> TeamVenueStats:
    if not matches:
        raise ValueError("Matches list is empty")

    scored = 0
    conceded = 0

    for match in matches:
        if team_is_home:
            scored += match.home_goals
            conceded += match.away_goals
        else:
            scored += match.away_goals
            conceded += match.home_goals

    n = len(matches)
    avg_scored = scored / n
    avg_conceded = conceded / n
    return TeamVenueStats(
        avg_scored=avg_scored,
        avg_conceded=avg_conceded,
        avg_total_goals=(scored + conceded) / n,
    )
