from __future__ import annotations


class RLModel:
    def __init__(self, input_dim: int, output_dim: int) -> None:
        self.input_dim = input_dim
        self.output_dim = output_dim
        self.weights = [[0.0 for _ in range(input_dim)] for _ in range(output_dim)]
        self.bias = [0.0 for _ in range(output_dim)]

    def forward(self, state) -> list[float]:
        vector = self._vectorize(state)
        vector.extend([0.0] * max(0, self.input_dim - len(vector)))
        return [
            round(sum(weight * value for weight, value in zip(row, vector)) + self.bias[idx], 6)
            for idx, row in enumerate(self.weights)
        ]

    def update(self, state, action: int, target: float, lr: float = 0.01) -> None:
        q_values = self.forward(state)
        error = float(target) - float(q_values[action])
        vector = self._vectorize(state)
        vector.extend([0.0] * max(0, self.input_dim - len(vector)))
        for idx, value in enumerate(vector):
            self.weights[action][idx] += lr * error * value
        self.bias[action] += lr * error

    def _vectorize(self, state) -> list[float]:
        if isinstance(state, dict):
            values = []
            for key in sorted(state):
                value = state[key]
                if isinstance(value, (int, float)):
                    values.append(float(value))
            return values[: self.input_dim]
        if isinstance(state, (list, tuple)):
            return [float(value) for value in state][: self.input_dim]
        try:
            return [float(state)]
        except (TypeError, ValueError):
            return [0.0]
