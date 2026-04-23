from __future__ import annotations

from app.ai.rl.model import RLModel


def train(env, episodes: int = 1000, gamma: float = 0.9, lr: float = 0.01) -> dict:
    model = RLModel(input_dim=10, output_dim=4)
    history = []

    for _episode in range(episodes):
        state = env.reset()
        done = False
        total_reward = 0.0
        steps = 0

        while not done:
            q_values = model.forward(state)
            action = int(max(range(len(q_values)), key=lambda idx: q_values[idx]))
            next_state, reward, done, _metrics = env.step(action)
            target = reward if done else reward + gamma * max(model.forward(next_state))
            model.update(state, action, target, lr=lr)
            state = next_state
            total_reward += float(reward)
            steps += 1

        history.append({"episode": len(history) + 1, "reward": round(total_reward, 4), "steps": steps})

    return {"model": model, "episodes": episodes, "history": history}
