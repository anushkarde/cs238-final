# CS238 project scope

Keep these two research questions fixed unless the user explicitly revises them.

1. Does using a person's intervention to infer their intended drink help the robot make better subsequent choices than simply honoring the correction?
2. How does the robot's performance change when the person intervenes less often than the robot expects?

An intervention occurs when the person stops a proposed robot action, such as adding milk. Learning means updating the robot's belief about the person's intended drink within the current episode. Both comparison policies honor the correction.

Evaluate choices using correct drinks served, clarification questions, and completion time. For the second question, hold the robot's assumed probability of intervention on an incorrect action fixed and vary the simulated person's actual probability. Silence is one possible observation within this experiment.
