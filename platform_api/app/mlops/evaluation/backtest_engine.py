from __future__ import annotations


def backtest(model, data: list[float], window: int = 24) -> list[dict]:
    results: list[dict] = []

    if len(data) <= window:
        return results

    for index in range(window, len(data)):
        train_window = data[index - window : index]
        actual = float(data[index])
        pred = float(model.predict(train_window))
        results.append(
            {
                "index": index,
                "window": train_window,
                "pred": pred,
                "actual": actual,
            }
        )

    return results
