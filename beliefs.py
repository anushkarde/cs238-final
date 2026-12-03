"""Goal probabilities in DRINKS order. Run directly to compare the three rules."""
from math import isclose, isfinite

from simulator import COMPATIBLE, DRINKS, Episode


RULES = ("react-only", "veto-aware", "full-inference")
PRIOR = (1 / 3, 1 / 3, 1 / 3)


def update_belief(belief, action, response, rule, p_assumed=0.9):
    """Return the goal distribution after one observed action and response."""
    if rule not in RULES or not 0 <= p_assumed <= 1:
        raise ValueError("Unknown rule or invalid assumed intervention probability")
    belief = tuple(belief)
    if (len(belief) != len(DRINKS) or any(not isfinite(p) or p < 0 for p in belief)
            or not isclose(sum(belief), 1)):
        raise ValueError("Expected one normalized probability per drink")

    if action == "ask" and response in DRINKS:
        return tuple(float(goal == response) for goal in DRINKS)
    if action in ("fetch mug", "heat water", "discard", "serve") and response == "neutral":
        return belief
    if action not in COMPATIBLE or response not in ("veto", "silence"):
        raise ValueError(f"Unexpected response {response!r} to {action!r}")

    if rule == "react-only" or (rule == "veto-aware" and response == "silence"):
        return belief

    weights = []
    for goal, prior in zip(DRINKS, belief):
        veto_probability = 0 if goal in COMPATIBLE[action] else p_assumed
        likelihood = veto_probability if response == "veto" else 1 - veto_probability
        weights.append(prior * likelihood)
    total = sum(weights)
    if total == 0:
        raise ValueError("Observed response has zero probability under this belief and model")
    return tuple(weight / total for weight in weights)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Compare the three belief updates on one scripted order.")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--matched", action="store_true",
                        help="Fetch mug, heat water, propose tea, then ask and end the trace.")
    args = parser.parse_args()
    if args.seed != 0 and not args.matched:
        parser.error("Use --matched to select a different seed for the trace.")
    episode = Episode(goal="milk coffee", seed=args.seed)
    beliefs = dict.fromkeys(RULES, PRIOR)
    print(f"Drink order: {DRINKS}")
    print(f"{'action':12} {'response':12} " + "  ".join(f"{rule:20}" for rule in RULES))
    actions = ["fetch mug", "heat water", "brew tea"]
    if args.matched:
        actions.append("ask")
    else:
        actions.extend(["brew coffee", "ask", "add milk", "serve"])
    for action in actions:
        response = episode.step(action).response
        for rule in RULES:
            beliefs[rule] = update_belief(beliefs[rule], action, response, rule)
        columns = [" ".join(f"{p:6.1%}" for p in beliefs[rule]) for rule in RULES]
        print(f"{action:12} {response:12} " + "  ".join(columns))
