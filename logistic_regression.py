import numpy as np
from sklearn import linear_model
import pandas as pd

def do_logistic_regression(name):
    df = pd.read_excel(name)
    y = np.array(df["status"].tolist())
    header = ["act1", "act2", "act3", "act4", "act5", "act6", "act7",
              "eat0", "eat1", "eat2", "eat3", "wood", "food", "water", "herb"]
    for i in range(len(header)):
        X = np.array(df[header[i]].tolist()).reshape(-1,1)
        logr = linear_model.LogisticRegression()
        logr.fit(X,y)
        log_odds = logr.coef_
        odds = np.exp(log_odds)
        print(header[i],":",odds)

    X = df.drop(columns=["status"])
    y = df["status"]
    logr = linear_model.LogisticRegression()
    logr.fit(X, y)
    coef = pd.DataFrame(
        logr.coef_,
        columns=X.columns,
        index=["status"]
    )
    print(coef)
        

# print("Dataset 100")
# do_logistic_regression("dataset/data2_v4_100_mean.xlsx")

# print("Dataset 500")
# do_logistic_regression("dataset/data2_v4_500_mean.xlsx")

print("Dataset 1000")
do_logistic_regression("dataset/data2_v4_1000_mean3.xlsx")