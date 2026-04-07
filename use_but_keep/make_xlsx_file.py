from openpyxl import Workbook
import pandas as pd
from scipy.stats import pointbiserialr

def do_make_xlsx(name1,name2):
    df = pd.read_excel(name1)

    list_mean_data = []
    header = ["no", "hp", "act1", "act2", "act3", "act4", "act5", "act6", "act7",
            "eat0", "eat1", "eat2", "eat3", "wood", "food", "water", "herb", "days", "status"]
    list_mean_data.append(header)

    all_list = []
    all_list.append(df["no"].tolist())      # 0
    all_list.append(df["hp"].tolist())      # 1 x
    all_list.append(df["act1"].tolist())    # 2
    all_list.append(df["act2"].tolist())    # 3
    all_list.append(df["act3"].tolist())    # 4
    all_list.append(df["act4"].tolist())    # 5
    all_list.append(df["act5"].tolist())    # 6 ตัดทิ้งเลย
    all_list.append(df["act6"].tolist())    # 7
    all_list.append(df["act7"].tolist())    # 8
    all_list.append(df["act8"].tolist())    # 9
    all_list.append(df["eat0"].tolist())    # 10
    all_list.append(df["eat1"].tolist())    # 11
    all_list.append(df["eat2"].tolist())    # 12
    all_list.append(df["eat3"].tolist())    # 13
    all_list.append(df["wood"].tolist())    # 14
    all_list.append(df["food"].tolist())    # 15
    all_list.append(df["water"].tolist())   # 16
    all_list.append(df["herb"].tolist())    # 17
    all_list.append(df["days"].tolist())    # 18 x
    all_list.append(df["status"].tolist())  # 19

    for i in range(len(all_list[0])):   # column จำนวนค่าใน list
        data = []
        for j in range(len(all_list)):  # row จำนวนตัวแปร
            # if j == 0 or j == 1 or j == 18 or j == 19:
            #     data.append(all_list[j][i])
            if j == 6:
                continue
            elif j == 19:
                data.append(all_list[j][i])
            else:
                # print(all_list[j][i],"      ",all_list[18][i])
                data.append(all_list[j][i] / all_list[18][i])
        list_mean_data.append(data)

    # print(list_mean_data)
    wb = Workbook()
    ws = wb.active
    for i in list_mean_data:
        ws.append(i)
    wb.save(name2)

def do_setting_env_xlsx(name, head, info):
    list = []
    list.append(head)
    list.append(info)
    wb = Workbook()
    ws = wb.active
    for i in list:
        ws.append(i)
    wb.save(name)



# do_make_xlsx("dataset/data2_v4_1000.xlsx","dataset/data2_v4_1000_mean.xlsx")

header = ["hp", "num", "day", "tree", "plant", "animal"]
info = [100, 1000, 100, 100, 100, 100]
name = "dataset/data_setting_1000.xlsx"
do_setting_env_xlsx(name, header, info)