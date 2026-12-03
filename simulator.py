"""One episode of the drink-assistance POMDP. Run directly for the worked example."""
from dataclasses import dataclass, replace
from math import isfinite
from random import Random
from typing import Optional


DRINKS = ("black coffee", "milk coffee", "tea")
COMPATIBLE = {
    "brew coffee": ("black coffee", "milk coffee"),
    "brew tea": ("tea",),
    "add milk": ("milk coffee",),
}
RESULT = {"brew coffee": "black coffee", "brew tea": "tea", "add milk": "milk coffee"}


@dataclass(frozen=True)
class State:
    mug: bool = False
    water: bool = False
    contents: str = "empty"
    remaining: int = 8
    outcome: Optional[str] = None


@dataclass(frozen=True)
class Step:
    state: State
    response: str
    reward: float


def legal_actions(state):
    if state.outcome is not None or state.remaining == 0:
        return ()
    actions = []
    if not state.mug:
        actions.append("fetch mug")
    if not state.water:
        actions.append("heat water")
    if state.mug and state.water and state.contents == "empty":
        actions.extend(("brew coffee", "brew tea"))
    if state.contents == "black coffee":
        actions.append("add milk")
    if state.contents != "empty":
        actions.append("discard")
    actions.append("ask")
    if state.contents != "empty":
        actions.append("serve")
    return tuple(actions)


class Episode:
    """The policy sees state and responses. Only the simulator uses the true goal."""

    def __init__(self, goal=None, p_actual=0.9, question_cost=3, horizon=8, seed=None):
        if goal is not None and goal not in DRINKS:
            raise ValueError("Unknown drink")
        if not 0 <= p_actual <= 1:
            raise ValueError("p_actual must be between 0 and 1")
        if not isfinite(question_cost) or question_cost < 0:
            raise ValueError("question_cost must be finite and nonnegative")
        if type(horizon) is not int or horizon < 1:
            raise ValueError("horizon must be a positive integer")
        rng = Random(seed)
        self._goal = goal if goal is not None else rng.choice(DRINKS)
        # Index by time so paired runs use the same draw at the same step.
        self._draws = tuple(rng.random() for _ in range(horizon))
        self._p_actual = p_actual
        self._question_cost = question_cost
        self.state = State(remaining=horizon)

    def step(self, action):
        if action not in legal_actions(self.state):
            raise ValueError(f"Illegal action {action!r} in {self.state}")
        state = replace(self.state, remaining=self.state.remaining - 1)
        response = "neutral"
        reward = -1
        if action == "fetch mug":
            state = replace(state, mug=True)
        elif action == "heat water":
            state = replace(state, water=True)
        elif action in COMPATIBLE:
            draw = self._draws[len(self._draws) - self.state.remaining]
            if self._goal not in COMPATIBLE[action] and draw < self._p_actual:
                response = "veto"
                reward -= 1
            else:
                response = "silence"
                state = replace(state, contents=RESULT[action])
        elif action == "discard":
            state = replace(state, contents="empty")
            reward -= 1
        elif action == "ask":
            response = self._goal
            reward -= self._question_cost
        elif action == "serve":
            outcome = "correct" if state.contents == self._goal else "wrong"
            state = replace(state, outcome=outcome)

        if state.remaining == 0 and state.outcome is None:
            state = replace(state, outcome="timeout")
        if state.outcome is not None:
            reward += 10 if state.outcome == "correct" else -10
        self.state = state
        return Step(state, response, reward)


if __name__ == "__main__":
    episode = Episode(goal="milk coffee", seed=0)
    actions = ("fetch mug", "heat water", "brew tea", "brew coffee", "ask", "add milk", "serve")
    total = 0
    for t, action in enumerate(actions, start=1):
        result = episode.step(action)
        total += result.reward
        print(f"{t}. {action:12} | {result.response:12} | mug: {result.state.contents:12} "
              f"| steps left: {result.state.remaining} | reward: {result.reward:+}")
    print(f"Outcome: {episode.state.outcome}. Total reward: {total}.")
