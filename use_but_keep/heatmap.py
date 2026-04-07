import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from scipy.stats import pointbiserialr

# โหลดข้อมูล
df = pd.read_excel("dataset/data2_v4_1000_mean2.xlsx")  # หรือ read_csv

# features = df.columns.tolist()

# # ฟังก์ชันตรวจว่าเป็น binary หรือไม่
# def is_binary(series):
#     return set(series.dropna().unique()) <= {0, 1}

# # ฟังก์ชันคำนวณ correlation ที่ถูกชนิด
# # def compute_corr(x, y):
# #     if is_binary(df[x]) or is_binary(df[y]):
# #         r, _ = pointbiserialr(df[x], df[y])
# #     else:
# #         r = df[[x, y]].corr().iloc[0, 1]
# #     return r

# # สร้าง matrix
# corr_matrix = pd.DataFrame(
#     np.zeros((len(features), len(features))),
#     index=features,
#     columns=features
# )

# def compute_corr(x, y):
#     r, _ = pointbiserialr(df[x], df[y])
#     return r

# # คำนวณทุกคู่ feature
# for i in features:
#     for j in features:
#         if i == j:
#             corr_matrix.loc[i, j] = 1
#         else:
#             corr_matrix.loc[i, j] = compute_corr(i, j)

# # plot heatmap
# plt.figure(figsize=(12, 10))
# sns.heatmap(corr_matrix, annot=True, cmap="coolwarm", center=0)
# plt.title("Feature vs Feature Correlation (Point-Biserial + Pearson)")
# plt.show()


# # แยก binary target
# binary_cols = ["status"]
# continuous_cols = [c for c in df.columns if c not in binary_cols]

# # สร้าง matrix
# pb_matrix = pd.DataFrame(index=binary_cols, columns=continuous_cols)

# for b in binary_cols:
#     for c in continuous_cols:
#         r, _ = pointbiserialr(df[b], df[c])
#         pb_matrix.loc[b, c] = r

# pb_matrix = pb_matrix.astype(float)

# # plot heatmap
# plt.figure(figsize=(12,4))
# sns.heatmap(pb_matrix, annot=True, cmap="coolwarm", center=0)
# plt.title("Point-Biserial Correlation (Binary vs Continuous)")
# plt.show()

features = df.columns.tolist()
corr = pd.DataFrame(index=features, columns=features)

for i in features:
    for j in features:
        if i == j:
            corr.loc[i, j] = 1
        elif df[i].nunique() == 2:
            r, _ = pointbiserialr(df[i], df[j])
            corr.loc[i, j] = r
        elif df[j].nunique() == 2:
            r, _ = pointbiserialr(df[j], df[i])
            corr.loc[i, j] = r
        else:
            corr.loc[i, j] = None

corr = corr.astype(float)

sns.heatmap(corr, cmap="coolwarm", center=0)
plt.show()