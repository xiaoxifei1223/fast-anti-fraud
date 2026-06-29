import random
import pandas as pd
from app.layer1.detector import FastDetector

df = pd.read_csv("../data/creditcard/creditcard.csv")
detector = FastDetector(model_path="models")
counts = {"APPROVE": 0, "GREY": 0, "REJECT": 0}
for i in range(100):
    row = df.sample(1).iloc[0]
    txn = {k.lower(): float(v) for k, v in row.items() if k != "Class"}
    txn.update(
        {
            "amount": float(row["Amount"]),
            "velocity_1h": random.randint(0, 20),
        }
    )
    result = detector.detect(txn)
    counts[result["action"]] += 1
    if i < 10:
        print(i, result["action"], result["score"], result["reasoning"])
print("Counts:", counts)
print(f"Grey ratio: {counts['GREY'] / 100:.2%}")
