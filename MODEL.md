# Drink assistance POMDP

## Formal POMDP

Let $M(p)=(\mathcal S,\mathcal A,\mathcal O,\mathcal T_p,\mathcal Z,\mathcal R,\gamma)$ with horizon $H=8$ and initial distribution specified below. The simulator uses $M(p_{actual})$ and the planner uses $M(p_{assumed})$.

- $\mathcal S$ contains reachable tuples $(g,m,w,c,h)$ of intended drink, mug-ready flag, water-ready flag, contents, and remaining actions, together with terminal states recording the final tuple and outcome (correct, wrong, or timeout).
- $\mathcal A$ contains the eight actions in the table below, restricted by their physical preconditions.
- $\mathcal O$ contains the visible next physical state and a response label (neutral, veto, silence, or one of the three drink answers). Serving produces a neutral response and ends decision-making.
- $\mathcal T_p(s'\mid s,a)$ keeps the goal fixed and decrements the remaining horizon. For an ingredient proposal incompatible with $g$, contents stay unchanged with probability $p$ and update with probability $1-p$. Compatible proposals execute with probability one. All other transitions and terminal rules are deterministic as specified below.
- $\mathcal Z(o\mid s',a)$ reports the visible state and response deterministically. After an ingredient proposal, the response is silence if the contents equal that proposal’s intended result, and veto otherwise. Each legal proposal would change the contents, so these cases are distinguishable. Asking returns the goal label. Other actions return neutral. Terminal states retain the final tuple for this convention.
- $\mathcal R(s,a,s')=-1-q\mathbf{1}_{ask}-\mathbf{1}_{veto}-\mathbf{1}_{discard}+10\mathbf{1}_{correct}-10\mathbf{1}_{wrong\ or\ timeout}$ on each active step. Terminal continuation value is zero.
- $\gamma=1$ gives equal weight to rewards across the finite episode.

## State and initial belief

One episode is one order. The hidden goal g is black coffee, milk coffee, or tea, sampled uniformly and fixed until termination. The robot observes x = (mug ready, hot water ready, contents, steps remaining). Contents are empty, black coffee, milk coffee, or tea. Initially both readiness flags are false, contents are empty, and 8 steps remain. Belief b(g) is the robot’s probability for each goal. The simulator alone has access to the sampled goal.

## Actions and transitions

Every legal action consumes one step. First the robot chooses its action. For an ingredient proposal the person may veto before execution. The robot then observes the response and resulting physical state, updates its belief, and chooses again.

| Action | Legal when | Effect |
|---|---|---|
| Fetch mug / heat water | Corresponding flag is false | Set that flag. |
| Brew coffee / brew tea | Both flags are true and mug is empty | Unless vetoed, contents become black coffee / tea. |
| Add milk | Contents are black coffee | Unless vetoed, contents become milk coffee. |
| Discard | Mug contains a drink | Empty mug. Both readiness flags persist, assuming a supply of hot water. |
| Ask which drink | Any active state | Receive the truthful goal label. Physical state stays fixed. |
| Serve | Mug contains a drink | End episode and score contents against the goal. |

A veto leaves contents unchanged. Only ingredient proposals receive a veto or silence. Shared preparation and discard produce a neutral observation. Serving is final. If the last action is not serve, the episode times out. There are no passive cues or changes of goal.

## Human response model and belief update

Each entry is P(veto | proposed action, goal). Probability of silence is one minus the entry. The human draws a fresh response each time.

| Proposal | Black coffee | Milk coffee | Tea |
|---|---:|---:|---:|
| Brew coffee | 0 | 0 | p |
| Brew tea | p | p | 0 |
| Add milk | p | 0 | p |

Use p_actual to sample the human response and p_assumed to predict it inside the planner. For response o to proposal a, multiply each b(g) by its likelihood P(o | a,g,p_assumed), then divide by the sum across goals. Asking concentrates belief on the named goal. Neutral observations preserve belief. Contents and response come from the same event and supply only one likelihood factor.

Example in goal order (black coffee, milk coffee, tea). With a uniform prior and p_assumed = 0.9, proposing tea and observing a veto gives (1/2, 1/2, 0). Silence gives likelihoods (0.1, 0.1, 1) and posterior (1/12, 1/12, 5/6). If p_actual = 0.3, the robot still computes 5/6, although the correctly calibrated probability of tea given silence on this first proposal is only 1/2.4, about 42%.

## Objective and planning

Maximize expected undiscounted episode reward. Proposed pilot settings are −1 per action, an extra cost q for asking, −1 extra per veto or discard, +10 for serving correctly, and −10 for serving incorrectly or timing out. Apply one terminal outcome only. Pilot q in {1, 3, 6} and freeze settings before evaluation.

For each legal action, sum over possible outcomes their probabilities times immediate reward plus the best future value at the resulting physical state and belief. Terminal future value is zero. Full-horizon search continues to serve or timeout. Two-step search uses the same recursion for two actions, then evaluates a feasible fallback: ask if uncertain, then follow the shortest legal recipe for the known goal, discarding incompatible contents if necessary. Charge all costs and enforce the remaining deadline in the fallback. Use the same fixed action ordering for ties across planners (table order, coffee before tea).

## Controlled comparisons

All policies see identical types of observations, obey vetoes, use truthful answers, and can ask. React-only preserves its goal belief after either ingredient response. Veto-aware updates after a veto only. Full inference updates after veto and silence. In both planning and execution apply the corresponding update rule at each branch. Predict branch probabilities from the current policy belief and assumed likelihood in all three cases. The first two policies deliberately ignore some evidence. Full-horizon optimality under the assumed POMDP applies to full inference.

Compare the three policies at the same search depth. Fix p_assumed = 0.9 and evaluate p_actual in {0.9, 0.6, 0.3}. Separately compare two-step and full-horizon planning for full inference. Pair orders and random draws across policies. Record correct drinks per order, questions, steps through termination (including timeouts), vetoes, discards, timeout rate, reward, and decision time. Report paired uncertainty intervals for performance differences.
