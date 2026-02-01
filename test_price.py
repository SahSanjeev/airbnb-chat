import pandas as pd
import json

# Load data and test price calculation
data = []
with open('airbnb_data/airbnb_embeddings.json', 'r', encoding='utf-8') as f:
    for line in f:
        if line.strip():
            data.append(json.loads(line))
df = pd.DataFrame(data)

print('Price column info:')
print(f'Data type: {df["price"].dtype}')
print(f'Non-null prices: {df["price"].notna().sum()}')
print(f'Mean price: {df["price"].mean()}')
print(f'Mean price formatted: ${df["price"].mean():.2f}')
