import math
from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class MarketEdge:
    model_prob: float
    implied_prob: float
    edge: float


@dataclass
class OverUnderResult:
    goal_probabilities: Dict[int, float]
    over_2_5: float
    under_2_5: float
    over_3_5: float
    under_3_5: float
    recommendation_2_5: str
    recommendation_3_5: str
    edge_over_2_5: Optional[MarketEdge]
    edge_under_2_5: Optional[MarketEdge]
    edge_over_3_5: Optional[MarketEdge]
    edge_under_3_5: Optional[MarketEdge]


def poisson_probability(lmbda: float, k: int) -> float:
    return math.exp(-lmbda) * (lmbda**k) / math.factorial(k)


def calculate_market_edge(model_prob: float, decimal_odds: Optional[float]) -> Optional[MarketEdge]:
    if decimal_odds is None:
        return None
    if decimal_odds <= 1:
        raise ValueError("Decimal odds must be greater than 1")
    implied = 1.0 / decimal_odds
    return MarketEdge(model_prob=model_prob, implied_prob=implied, edge=model_prob - implied)


def calculate_over_under_probs(
    lambda_home: float,
    lambda_away: float,
    market_over_2_5: Optional[float] = None,
    market_under_2_5: Optional[float] = None,
    market_over_3_5: Optional[float] = None,
    market_under_3_5: Optional[float] = None,
) -> OverUnderResult:
    lambda_total = max(lambda_home + lambda_away, 0.01)

    goal_probs = {k: poisson_probability(lambda_total, k) for k in range(7)}
    p_0_2 = sum(goal_probs[k] for k in range(3))
    p_0_3 = p_0_2 + goal_probs[3]

    under_2_5 = p_0_2
    over_2_5 = 1 - under_2_5
    under_3_5 = p_0_3
    over_3_5 = 1 - under_3_5

    return OverUnderResult(
        goal_probabilities=goal_probs,
        over_2_5=over_2_5,
        under_2_5=under_2_5,
        over_3_5=over_3_5,
        under_3_5=under_3_5,
        recommendation_2_5="Over 2.5" if over_2_5 > under_2_5 else "Under 2.5",
        recommendation_3_5="Over 3.5" if over_3_5 > under_3_5 else "Under 3.5",
        edge_over_2_5=calculate_market_edge(over_2_5, market_over_2_5),
        edge_under_2_5=calculate_market_edge(under_2_5, market_under_2_5),
        edge_over_3_5=calculate_market_edge(over_3_5, market_over_3_5),
        edge_under_3_5=calculate_market_edge(under_3_5, market_under_3_5),
    )
