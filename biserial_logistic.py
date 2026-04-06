import pandas as pd
from scipy.stats import pointbiserialr
import numpy as np
from sklearn import linear_model
import seaborn as sns
import matplotlib.pyplot as plt

class PointBiserial_LogisticRegression:
    
    def __init__(self, name):
        self.name = name
        self.list_point_biserial = []
        self.list_logistic_regression = []

    def do_point_biserial_correlation(self):
        df = pd.read_excel(self.name)
        all_list = []
        all_list.append(df["act1"].tolist())    # 0
        all_list.append(df["act2"].tolist())    # 1
        all_list.append(df["act3"].tolist())    # 2
        all_list.append(df["act4"].tolist())    # 3
        all_list.append(df["act5"].tolist())    # 4 ตัดทิ้งเลย
        all_list.append(df["act6"].tolist())    # 5
        all_list.append(df["act7"].tolist())    # 6
        all_list.append(df["eat0"].tolist())    # 8
        all_list.append(df["eat1"].tolist())    # 9
        all_list.append(df["eat2"].tolist())    # 10
        all_list.append(df["eat3"].tolist())    # 11
        all_list.append(df["wood"].tolist())    # 12
        all_list.append(df["food"].tolist())    # 13
        all_list.append(df["water"].tolist())   # 14
        all_list.append(df["herb"].tolist())    # 15
        list_status = df["status"].tolist()
        header = ["act1", "act2", "act3", "act4", "act5", "act6", "act7",
            "eat0", "eat1", "eat2", "eat3", "wood", "food", "water", "herb"]
        list_ans = []
        for i in range(len(all_list)):
            corr,pvalue = pointbiserialr(list_status, all_list[i])
            corr = round(corr, 3)
            print(f"{header[i]} : Correlation = {corr} , P-Value = {pvalue}")
            list_ans.append(corr)

        self.list_point_biserial.append(list_ans)

    def do_logistic_regression(self):
        df = pd.read_excel(self.name)
        y = np.array(df["status"].tolist())
        header = ["act1", "act2", "act3", "act4", "act5", "act6", "act7",
                "eat0", "eat1", "eat2", "eat3", "wood", "food", "water", "herb"]
        list_ans = []
        for i in range(len(header)):
            X = np.array(df[header[i]].tolist()).reshape(-1,1)
            logr = linear_model.LogisticRegression()
            logr.fit(X,y)
            # log_odds = logr.coef_
            log_odds = logr.coef_[0][0]
            odds = np.exp(log_odds)
            odds = round(odds, 3)
            # print(header[i],":",odds)
            list_ans.append(odds)
        self.list_logistic_regression.append(list_ans)
        print(self.list_logistic_regression)

    def plot_heatmap_mix(self):
        features = ["act1", "act2", "act3", "act4", "act5", "act6", "act7",
                    "eat0", "eat1", "eat2", "eat3","wood", "food", "water", "herb"]



    def plot_heatmap_point_biserial_correlation(self):
        df = pd.read_excel(self.name)  # หรือ read_csv
        features = df.columns.tolist()
        corr_matrix = pd.DataFrame(
            np.zeros((len(features), len(features))),
            index=features,
            columns=features
        )
            # คำนวณทุกคู่ feature
        for i in features:
            for j in features:
                if i == j:
                    corr_matrix.loc[i, j] = 1
                else:
                    corr, pvalue = pointbiserialr(df[i], df[j])
                    corr_matrix.loc[i, j] = corr

        # plot heatmap
        plt.figure(figsize=(12, 10))
        sns.heatmap(corr_matrix, annot=True, cmap="winter", center=0)
        # plt.title("Feature vs Feature Correlation (Point-Biserial + Pearson)")
        plt.title("Heatmap Point-Biserial Correlation")
        plt.show()

    def plot_heatmap_logistic_regression(self):        
        # โหลดข้อมูล
        df = pd.read_excel(self.name)

        # แยก target และ features
        X = df.drop(columns=["status"])
        y = df["status"]

        # train logistic regression
        model = linear_model.LogisticRegression()
        model.fit(X, y)

        # ดึง coefficient
        coef = pd.DataFrame(
            model.coef_,
            columns=X.columns,
            index=["status"]
        )

        # plot heatmap
        plt.figure(figsize=(12,2))
        sns.heatmap(coef, annot=True, cmap="coolwarm", center=0)
        plt.title("Logistic Regression Coefficients")
        plt.show()
    
pNl = PointBiserial_LogisticRegression("dataset/data2_v4_1000_mean2.xlsx")
# pNl.do_point_biserial_correlation()
pNl.do_logistic_regression()
# pNl.plot_heatmap_point_biserial_correlation()
pNl.plot_heatmap_logistic_regression()
# pNl.show_data()