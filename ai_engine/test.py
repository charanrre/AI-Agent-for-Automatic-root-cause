import pandas as pd
import random

data = []

for i in range(50):
    cpu = random.randint(10, 90)
    latency = random.randint(100, 500)

    data.append([cpu, latency])

df = pd.DataFrame(data, columns=["cpu", "latency"])

print("Sample Data:")
print(df.head())