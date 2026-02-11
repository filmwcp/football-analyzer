import argparse
import sys

from analyzer import calculate_team_venue_stats
from data_fetcher import APIError, APIFootballFetcher, DemoFetcher
from model import OverUnderResult, calculate_over_under_probs


def pct(value: float) -> str:
    return f"{value * 100:.2f}%"


def print_edge(name: str, edge_obj) -> None:
    if edge_obj is None:
        return
    print(
        f"{name}: model={pct(edge_obj.model_prob)} | implied={pct(edge_obj.implied_prob)} | "
        f"edge={pct(edge_obj.edge)}"
    )


def print_result(result: OverUnderResult) -> None:
    print("\n=== Poisson Probability (Total Goals 0-6) ===")
    for goals, prob in result.goal_probabilities.items():
        print(f"Total {goals} goals: {pct(prob)}")

    print("\n=== Over/Under Probabilities ===")
    print(f"Over 2.5 : {pct(result.over_2_5)}")
    print(f"Under 2.5: {pct(result.under_2_5)}")
    print(f"Over 3.5 : {pct(result.over_3_5)}")
    print(f"Under 3.5: {pct(result.under_3_5)}")

    print("\n=== Recommendation ===")
    print(f"Line 2.5 -> {result.recommendation_2_5}")
    print(f"Line 3.5 -> {result.recommendation_3_5}")

    print("\n=== Market Edge (if odds provided) ===")
    print_edge("Over 2.5", result.edge_over_2_5)
    print_edge("Under 2.5", result.edge_under_2_5)
    print_edge("Over 3.5", result.edge_over_3_5)
    print_edge("Under 3.5", result.edge_under_3_5)


def parse_args():
    parser = argparse.ArgumentParser(description="Football Over/Under 2.5 & 3.5 Analyzer")
    parser.add_argument("home_team", help="Home team name")
    parser.add_argument("away_team", help="Away team name")
    parser.add_argument("--api-key", help="API-Football key (or use API_FOOTBALL_KEY env)")
    parser.add_argument("--demo", action="store_true", help="Use offline demo data")

    parser.add_argument("--market-over25", type=float, default=None, help="Market decimal odds for Over 2.5")
    parser.add_argument("--market-under25", type=float, default=None, help="Market decimal odds for Under 2.5")
    parser.add_argument("--market-over35", type=float, default=None, help="Market decimal odds for Over 3.5")
    parser.add_argument("--market-under35", type=float, default=None, help="Market decimal odds for Under 3.5")
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    try:
        fetcher = DemoFetcher() if args.demo else APIFootballFetcher(api_key=args.api_key)

        home_id = fetcher.get_team_id(args.home_team)
        away_id = fetcher.get_team_id(args.away_team)

        home_matches = fetcher.get_last_venue_matches(home_id, venue="home", limit=5)
        away_matches = fetcher.get_last_venue_matches(away_id, venue="away", limit=5)

        home_stats = calculate_team_venue_stats(home_matches, team_is_home=True)
        away_stats = calculate_team_venue_stats(away_matches, team_is_home=False)

        print("=== Team Form Analysis (Last 5 Matches) ===")
        print(
            f"{args.home_team} HOME -> Avg Scored: {home_stats.avg_scored:.2f}, "
            f"Avg Conceded: {home_stats.avg_conceded:.2f}, Avg Total Goals: {home_stats.avg_total_goals:.2f}"
        )
        print(
            f"{args.away_team} AWAY -> Avg Scored: {away_stats.avg_scored:.2f}, "
            f"Avg Conceded: {away_stats.avg_conceded:.2f}, Avg Total Goals: {away_stats.avg_total_goals:.2f}"
        )

        lambda_home = home_stats.avg_scored + away_stats.avg_conceded
        lambda_away = away_stats.avg_scored + home_stats.avg_conceded

        print("\n=== Lambda (λ) ===")
        print(f"λ_home = home_attack + away_defense = {lambda_home:.3f}")
        print(f"λ_away = away_attack + home_defense = {lambda_away:.3f}")

        result = calculate_over_under_probs(
            lambda_home=lambda_home,
            lambda_away=lambda_away,
            market_over_2_5=args.market_over25,
            market_under_2_5=args.market_under25,
            market_over_3_5=args.market_over35,
            market_under_3_5=args.market_under35,
        )
        print_result(result)
        return 0

    except APIError as exc:
        print(f"[API ERROR] {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"[INPUT ERROR] {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"[UNEXPECTED ERROR] {exc}", file=sys.stderr)
        return 99


if __name__ == "__main__":
    raise SystemExit(main())
