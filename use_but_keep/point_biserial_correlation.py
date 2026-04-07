import pandas as pd
from scipy.stats import pointbiserialr

def do_point_biserial_correlation(name):
    df = pd.read_excel(name)
    # print(df)
    # a = []
    # แปลงเป็น list
    all_list = []
    all_list.append(df["act1"].tolist())    # 0
    all_list.append(df["act2"].tolist())    # 1
    all_list.append(df["act3"].tolist())    # 2
    all_list.append(df["act4"].tolist())    # 3
    all_list.append(df["act5"].tolist())    # 4 ตัดทิ้งเลย
    all_list.append(df["act6"].tolist())    # 5
    all_list.append(df["act7"].tolist())    # 6
    all_list.append(df["act8"].tolist())    # 7
    all_list.append(df["eat0"].tolist())    # 8
    all_list.append(df["eat1"].tolist())    # 9
    all_list.append(df["eat2"].tolist())    # 10
    all_list.append(df["eat3"].tolist())    # 11
    all_list.append(df["wood"].tolist())    # 12
    all_list.append(df["food"].tolist())    # 13
    all_list.append(df["water"].tolist())   # 14
    all_list.append(df["herb"].tolist())    # 15

    # list_hp = df["hp"].tolist()
    # list_act1 = df["act1"].tolist()
    # list_act2 = df["act2"].tolist()
    # list_act3 = df["act3"].tolist()
    # list_act4 = df["act4"].tolist()
    # list_act5 = df["act5"].tolist()
    # list_act6 = df["act6"].tolist()
    # list_act7 = df["act7"].tolist()
    # list_act8 = df["act8"].tolist()
    # list_eat0 = df["eat0"].tolist()
    # list_eat1 = df["eat1"].tolist()
    # list_eat2 = df["eat2"].tolist()
    # list_eat3 = df["eat3"].tolist()
    # list_wood = df["wood"].tolist()
    # list_food = df["food"].tolist()
    # list_water = df["water"].tolist()
    # list_days = df["days"].tolist()

    list_status = df["status"].tolist()

    header = ["act1", "act2", "act3", "act4", "act5", "act6", "act7", "act8",
          "eat0", "eat1", "eat2", "eat3", "wood", "food", "water", "herb"]
    
    for i in range(len(all_list)):
        if i == 4:
            continue
        corr,pvalue = pointbiserialr(list_status, all_list[i])
        # print(header[i],":",pointbiserialr(list_status, all_list[i]))
        print(f"{header[i]} : Correlation = {corr} , P-Value = {pvalue}")

# print("Dataset 100")
# do_point_biserial_correlation("dataset/data2_v4_100_mean.xlsx")

# print("Dataset 500")
# do_point_biserial_correlation("dataset/data2_v4_500_mean.xlsx")

print("Dataset 1000")
do_point_biserial_correlation("dataset/data2_v4_1000_mean.xlsx")
