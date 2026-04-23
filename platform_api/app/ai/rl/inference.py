from __future__ import annotations


def select_action(model, state) -> int:
    q_values = model.forward(state)
    if not q_values:
        return 0
    return int(max(range(len(q_values)), key=lambda idx: q_values[idx]))
