import json
import os
from dataclasses import dataclass
from typing import Dict, List
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class APIError(Exception):
    """Raised when API calls fail or return invalid data."""


@dataclass
class MatchRecord:
    date: str
    home_team: str
    away_team: str
    home_goals: int
    away_goals: int


class APIFootballFetcher:
    def __init__(self, api_key: str | None = None, timeout: int = 15):
        self.api_key = api_key or os.getenv("API_FOOTBALL_KEY")
        self.base_url = "https://v3.football.api-sports.io"
        self.timeout = timeout
        if not self.api_key:
            raise APIError(
                "Missing API key. Set API_FOOTBALL_KEY or pass --api-key. "
                "If you only want to test flow, use --demo mode."
            )

    def _request(self, endpoint: str, params: Dict) -> Dict:
        query = urlencode(params)
        url = f"{self.base_url}{endpoint}?{query}"
        req = Request(url, headers={"x-apisports-key": self.api_key})

        try:
            with urlopen(req, timeout=self.timeout) as response:
                raw = response.read().decode("utf-8")
                data = json.loads(raw)
        except HTTPError as exc:
            raise APIError(f"API HTTP error ({endpoint}): {exc.code} {exc.reason}") from exc
        except URLError as exc:
            raise APIError(f"API network error ({endpoint}): {exc.reason}") from exc
        except TimeoutError as exc:
            raise APIError(f"API timeout ({endpoint})") from exc
        except json.JSONDecodeError as exc:
            raise APIError(f"Invalid JSON response from API ({endpoint}).") from exc

        if not isinstance(data, dict) or "response" not in data:
            raise APIError(f"Unexpected API format from {endpoint}: {data}")
        return data

    def get_team_id(self, team_name: str) -> int:
        data = self._request("/teams", {"search": team_name})
        teams = data.get("response", [])
        if not teams:
            raise APIError(f"Team not found: {team_name}")
        return teams[0]["team"]["id"]

    def get_last_venue_matches(self, team_id: int, venue: str, limit: int = 5) -> List[MatchRecord]:
        if venue not in {"home", "away"}:
            raise ValueError("venue must be 'home' or 'away'")

        data = self._request("/fixtures", {"team": team_id, "last": 25, "status": "FT"})
        fixtures = data.get("response", [])
        records: List[MatchRecord] = []

        for item in fixtures:
            teams = item.get("teams", {})
            goals = item.get("goals", {})
            fixture = item.get("fixture", {})
            home = teams.get("home", {})
            away = teams.get("away", {})

            if not home or not away:
                continue

            is_home = home.get("id") == team_id
            if venue == "home" and not is_home:
                continue
            if venue == "away" and is_home:
                continue

            home_goals = goals.get("home")
            away_goals = goals.get("away")
            if home_goals is None or away_goals is None:
                continue

            records.append(
                MatchRecord(
                    date=fixture.get("date", ""),
                    home_team=home.get("name", "Unknown"),
                    away_team=away.get("name", "Unknown"),
                    home_goals=int(home_goals),
                    away_goals=int(away_goals),
                )
            )
            if len(records) == limit:
                break

        if len(records) < limit:
            raise APIError(
                f"Not enough {venue} matches found for team_id={team_id}. "
                f"Expected {limit}, got {len(records)}"
            )
        return records


class DemoFetcher:
    """Offline demo data to allow running without API key."""

    def __init__(self):
        self._team_map = {"Team A": 1, "Team B": 2}

    def get_team_id(self, team_name: str) -> int:
        if team_name not in self._team_map:
            raise APIError("Demo mode supports only: Team A, Team B")
        return self._team_map[team_name]

    def get_last_venue_matches(self, team_id: int, venue: str, limit: int = 5) -> List[MatchRecord]:
        dataset = {
            (1, "home"): [
                MatchRecord("2025-01-01", "Team A", "X", 2, 1),
                MatchRecord("2025-01-08", "Team A", "Y", 1, 0),
                MatchRecord("2025-01-15", "Team A", "Z", 3, 2),
                MatchRecord("2025-01-22", "Team A", "W", 2, 2),
                MatchRecord("2025-01-29", "Team A", "Q", 1, 1),
            ],
            (2, "away"): [
                MatchRecord("2025-01-02", "M", "Team B", 1, 1),
                MatchRecord("2025-01-09", "N", "Team B", 0, 2),
                MatchRecord("2025-01-16", "P", "Team B", 2, 1),
                MatchRecord("2025-01-23", "R", "Team B", 1, 0),
                MatchRecord("2025-01-30", "S", "Team B", 3, 2),
            ],
        }
        records = dataset.get((team_id, venue), [])
        if len(records) < limit:
            raise APIError("Demo data unavailable for this team/venue")
        return records[:limit]
