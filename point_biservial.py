import pandas as pd
from scipy.stats import pointbiserialr

# results = {}
df = pd.read_excel('data.xlsx')
# for col in df.columns:
#     if col != "status":
#         r, p = pointbiserialr(df[col], df["status"])
#         results[col] = (r, p)

# for k, v in results.items():
#     print(k, "correlation:", v[0], "p-value:", v[1])