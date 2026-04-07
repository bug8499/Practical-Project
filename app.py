# streamlit run app.py   # คำสั่ง run app

import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import pointbiserialr
from sklearn import linear_model
import os
from openpyxl import Workbook
from agent_v4 import Agent
from pygame_project import GuiProject

def main():
    st.header("ยินดีต้อนรับสู่ Machine Survival")

    st.subheader("เนื้อเรื่อง", divider=True)
    st.text("ผู้รอดชีวิตจะต้องหาทางเอาชีวิตรอดจากป่าที่หลงอยู่ให้ได้ ผู้รอดชีวิตจะต้องเอาชีวิตรอดให้ครบวัน โดยที่ทีมกู้ภัยจะมาพบตัวคุณในวันสุดท้าย รู้ไว้เสมอว่ากิจกรรมที่ทำ" \
    "อาหารและน้ำที่กิน จะมีผลต่อการเอาชีวิตรอด ซ้ำร้ายคือผู้รอดชีวิตสามารถป่วยได้ ทรัพยากรในป่าที่มี มีจำนวนจำกัด การตัดสินใจที่ถูกต้อง จะนำพาสู่การมีชีวิตรอดไปได้เท่านั้น")

    st.subheader("เกี่ยวกับ", divider=True)
    st.text("Machine Survival เป็นเกมจำลองเอาชีวิตรอดจากสถานการณ์ติดอยู่ในป่า โดยมีทรัพยากรแต่ละอย่างให้ใช้อย่างจำกัด มีกิจกรรมในแต่ละวันให้ทำ" \
    "เพื่อเพิ่มโอกาสการมีชีวิตรอดให้ได้นานที่สุด หรือจนกว่าจะครบวันและมีชีวิตรอดครบตามวันที่กำหนด")

    st.text("Machine Survival ทำงานโดย Machine Learning ในรูปแบบ Reinforcement Learning ที่มีรูปแบบการเรียนรู้โดย Deep Q-Network(DQN) มามีส่วนช่วย" \
    "ในการตัดสินใจในการเอาชีวิต โดยจะตัดสินใจเลือกกิจกรรมที่จะทำ และลักษณะการกินในแต่ละวัน เพื่อให้มีชีวิตรอดอยู่ไปได้จนกว่าจะครบวัน")

    st.subheader("หลักการทำงาน", divider=True)
    st.text("""
    1. ผู้ใช้กรอกข้อมูลสภาพแวดล้อมและสถานะของผู้รอดชีวิตตามต้องการ
    2. โมเดลจะทำการเรียนรู็ตามข้อมูลที่ผู้ใช้ให้มา
    3. บันทึกเป็นชุดข้อมูลและแสดงผลออกมา
    """)

    st.subheader("คำอธิบายแต่ละหน้า", divider=True)
    st.text("""
    1. ทดสอบ - เป็นหน้าที่ใช้สำหรับทดสอบสภาพแวดล้อม และโมเดล ด้วยตัวของคุณเอง
    2. แดชบอร์ด - เป็นแสดงผลของชุดข้อที่ได้จากหน้า ทดสอบ และยังมีตัวอย่างชุดข้อมูลให้ดู 3 ตัวอย่าง
    """)

def testing():
    st.header("ทดสอบด้วยตัวเอง")

    if st.button("ลบข้อมูล"):
        try:
            os.remove("dataset/Dataset.xlsx")
            st.success("ลบข้อมูลสำเร็จ")
        except:
            st.warning("ไม่มีข้อมูลให้ลบ")

    list_setting = []

    with st.form("agent_form"):
        hp = st.number_input("ค่าสุขภาพ(HP) ผู้รอดชีวิต : 1 - 100",min_value=1, max_value=200, value=100, key="hp_input")
        num = st.number_input("จำนวนผู้รอดชีวิต : 1 - 100", min_value=1, max_value=100, value=1, key="num_input")
        day = st.number_input("จำนวนวันเอาชีวิตรอด : 1 - 100", min_value=1, max_value=100, value=100, key="day_input")
        tree = st.number_input("จำนวนต้นไม้ : 1 - 200", min_value=1, max_value=200, value=100, key="tree_input")
        plant = st.number_input("จำนวนพืช(สมุนไพร) : 1 - 200", min_value=1, max_value=200, value=100, key="herb_input")
        animal = st.number_input("จำนวนสัตว์(อาหาร) : 1 - 200", min_value=1, max_value=200, value=100, key="animal_input")
        submitted = st.form_submit_button("ส่งข้อมูล")   
        list_setting.clear()

    if submitted:
        st.success("บันทึกสภาพแวดล้อม")

    list_setting.append(hp)
    list_setting.append(num)
    list_setting.append(day)
    list_setting.append(tree)
    list_setting.append(plant)
    list_setting.append(animal)

    st.info(f"""
        ค่าสุขภาพ(HP) : {hp}\n
        จำนวนผู้รอดชีวิต : {num}\n
        จำนวนวันเอาชีวิตรอด : {day}\n
        จำนวนต้นไม้ : {tree}\n
        จำนวนพืช(สมุนไพร) : {plant}\n
        จำนวนสัตว์(อาหาร) : {animal}
    """)
    # st.write(f"ค่าสุขภาพ(HP) : {hp}")
    # st.write(f"จำนวนผู้รอดชีวิต : {num}")
    # st.write(f"จำนวนวันเอาชีวิตรอด : {day}")
    # st.write(f"จำนวนต้นไม้ : {tree}")
    # st.write(f"จำนวนพืช(สมุนไพร) : {plant}")
    # st.write(f"จำนวนสัตว์(อาหาร) : {animal}")

    if "agent" not in st.session_state:
        st.session_state.agent = None

    if st.button("ฝึกโมเดล"):
        st.session_state.agent = Agent()
        st.session_state.agent.train(hp, num, day, tree, plant, animal)
        st.session_state.show_gui = False

        # Dataset
        wb1 = Workbook()
        ws1 = wb1.active
        for i in st.session_state.agent.list_data:
            ws1.append(i)
        wb1.save("dataset/Dataset.xlsx")

        # Setting Data
        header = ["hp", "num", "day", "tree", "plant", "animal"]
        wb2 = Workbook()
        ws2 = wb2.active
        ws2.append(header)
        ws2.append(list_setting)
        wb2.save("dataset/DataSetting.xlsx")

        # Action Data
        action = st.session_state.agent.list_survivor_action
        header2 = ["no", "act1", "act2", "act3", "eat"]
        list_action = []
        for i in range(len(action)):
            for j in range(len(action[i])):
                list = []
                list.append(i + 1)
                for k in range(len(action[i][j])):
                    list.append(action[i][j][k])
                list_action.append(list)
        
        wb3 = Workbook()
        ws3 = wb3.active
        ws3.append(header2)
        for i in range(len(list_action)):
            ws3.append(list_action[i])
        wb3.save("dataset/DataAction.xlsx")

        # Detail Data
        detail = st.session_state.agent.list_survivor_detail
        header3 = ["no", "hp", "axe", "wood", "food", "water", "herb", "tree", "river",
                   "plant", "animal", "sick", "shelter", "campfire"]
        list_detail = []
        for i in range(len(detail)):
            for j in range(len(detail[i])):
                list = []
                list.append(i + 1)
                for k in range(len(detail[i][j]) - 1):
                    list.append(detail[i][j][k])
                list_detail.append(list)
        
        wb3 = Workbook()
        ws3 = wb3.active
        ws3.append(header3)
        for i in range(len(list_detail)):
            ws3.append(list_detail[i])
        wb3.save("dataset/DataDetail.xlsx")


        st.success("Train Finished")

def dashboard():
    st.header("แดชบอร์ด")

    # Select box for dataset
    data_use = st.selectbox("เลือกชุดข้อมูลที่อยากจะดู",
                           ("ข้อมูลของคุณ", "ข้อมูลตัวอย่าง 100 คน", "ข้อมูลตัวอย่าง 500 คน", "ข้อมูลตัวอย่าง 1000 คน"),
                           index=None,
                           placeholder="เลือกชุดข้อมูล ...",)
        
    file1 = ""
    file2 = ""
    file_setting = ""
    if data_use == "ข้อมูลของคุณ":
        st.write(f"คุณเลือก : {data_use}")
        file1 = "dataset/Dataset.xlsx"
        file2 = "dataset/DatasetMean.xlsx"
        file_setting = "dataset/DataSetting.xlsx"
    elif data_use == "ข้อมูลตัวอย่าง 100 คน":
        st.write(f"คุณเลือก : {data_use}")
        file1 = "dataset/data2_v4_100.xlsx"
        file2 = "dataset/data2_v4_100_mean.xlsx"
        file_setting = "dataset/data_setting_100.xlsx"
    elif data_use == "ข้อมูลตัวอย่าง 500 คน":
        st.write(f"คุณเลือก : {data_use}")
        file1 = "dataset/data2_v4_500.xlsx"
        file2 = "dataset/data2_v4_500_mean.xlsx"
        file_setting = "dataset/data_setting_500.xlsx"
    elif data_use == "ข้อมูลตัวอย่าง 1000 คน":
        st.write(f"คุณเลือก : {data_use}")
        file1 = "dataset/data2_v4_1000.xlsx"
        file2 = "dataset/data2_v4_1000_mean.xlsx"
        file_setting = "dataset/data_setting_1000.xlsx"

    all_list = []

    try:
        df = pd.read_excel(file1)
        # df = pd.read_excel("dataset/data2_v4_1000_mean3.xlsx")
        all_list.append(df["no"].tolist())      # 0
        all_list.append(df["hp"].tolist())      # 1
        all_list.append(df["act1"].tolist())    # 2
        all_list.append(df["act2"].tolist())    # 3
        all_list.append(df["act3"].tolist())    # 4
        all_list.append(df["act4"].tolist())    # 5
        all_list.append(df["act5"].tolist())    # 6
        all_list.append(df["act6"].tolist())    # 7
        all_list.append(df["act7"].tolist())    # 8
        all_list.append(df["eat0"].tolist())    # 9
        all_list.append(df["eat1"].tolist())    # 10
        all_list.append(df["eat2"].tolist())    # 11
        all_list.append(df["eat3"].tolist())    # 12
        all_list.append(df["wood"].tolist())    # 13
        all_list.append(df["food"].tolist())    # 14
        all_list.append(df["water"].tolist())   # 15
        all_list.append(df["herb"].tolist())    # 16
        all_list.append(df["days"].tolist())    # 17
        all_list.append(df["status"].tolist())  # 18
        dict1 = {
            "no":[],
            "hp":[],
            "act1":[],
            "act2":[],
            "act3":[],
            "act4":[],
            "act5":[],
            "act6":[],
            "act7":[],
            "eat0":[],
            "eat1":[],
            "eat2":[],
            "eat3":[],
            "wood":[],
            "food":[],
            "water":[],
            "herb":[],
            "days":[],
            "status":[],
        }

        header = ["no", "hp", "act1", "act2", "act3", "act4", "act5", "act6", "act7",
                "eat0", "eat1", "eat2", "eat3", "wood", "food", "water", "herb", "days", "status"]
        
        # Dataset Mean
        list_mean = []
        list_mean.append(header)
        for i in range(len(all_list[0])):   # column จำนวนค่าใน list
            mean = []
            for j in range(len(all_list)):  # row จำนวนตัวแปร
                if j == 18 or j == 17:
                    mean.append(all_list[j][i])
                else:
                    mean.append(all_list[j][i] / all_list[17][i])
            list_mean.append(mean)
        
        wb1 = Workbook()
        ws1 = wb1.active
        for i in list_mean:
            ws1.append(i)
        wb1.save("dataset/DatasetMean.xlsx")
        
        dfSetting = pd.read_excel(file_setting)
        list_setting = []
        header2 = ["hp", "num", "day", "tree", "plant", "animal"]
        for i in range(len(header2)):
            list_setting.append(dfSetting[header2[i]])
        
        list_survived = []
        for i in range(len(all_list[18])):
            if all_list[18][i] == 1:
                list_survived.append(i + 1)

        # st.header("แดชบอร์ด")

        #  # Select box for dataset
        # data_use = st.selectbox("เลือกชุดข้อมูลที่อยากจะดู",
        #                         ("ข้อมูลของคุณ", "ข้อมูลตัวอย่าง 100 คน", "ข้อมูลตัวอย่าง 500 คน", "ข้อมูลตัวอย่าง 1000 คน"))
        
        # if data_use == "ข้อมูลของคุณ":
        #     print("")
        # elif data_use == "ข้อมูลตัวอย่าง 100 คน":
        # elif data_use == "ข้อมูลตัวอย่าง 500 คน":
        # elif data_use == "ข้อมูลตัวอย่าง 1000 คน":

        st.subheader("ข้อมูล", divider=True)

        # Setting environment
        if "show_setting" not in st.session_state:
            st.session_state.show_setting = False

        if st.button("สภาพแวดล้อมที่กำหนด"):
            st.session_state.show_setting = not st.session_state.show_setting
            
        if st.session_state.show_setting:
            st.info(f"""
                สภาพแวดล้อมที่กำหนด\n
                ค่าสุขภาพ(HP) : {list_setting[0][0]}\n
                จำนวนผู้รอดชีวิต : {list_setting[1][0]}\n
                จำนวนวันเอาชีวิตรอด : {list_setting[2][0]}\n
                จำนวนต้นไม้ : {list_setting[3][0]}\n
                จำนวนพืช(สมุนไพร) : {list_setting[4][0]}\n
                จำนวนสัตว์(อาหาร) : {list_setting[5][0]}
            """)

        # Show feature
        if "show_feature" not in st.session_state:
            st.session_state.show_feature = False

        if st.button("ข้อมูลคุณลักษณะ (Feature)"):
            st.session_state.show_feature = not st.session_state.show_feature

        if st.session_state.show_feature:
            st.info(f"""
                คุณลักษณะ(Feature) หรือตัวแปรที่ใช้ในชุดข้อมูล(Dataset)\n
                1. no (int) คือ ลำดับของผู้รอดชีวิต\n
                2. hp (int) คือ ค่าสุขภาพของผู้รอดชีวิตที่เหลือในวันสุดท้าย\n
                3. act1 (int) คือ จำนวนครั้งที่ไม่ทำกิจกรรม\n
                4. act2 (int) คือ จำนวนครั้งที่หาอาหาร\n
                5. act3 (int) คือ จำนวนครั้งที่หาน้ำ\n
                6. act4 (int) คือ จำนวนครั้งที่หาสมุนไพร\n
                7. act5 (int) คือ จำนวนครั้งที่ตัดต้นไม้\n
                8. act6 (int) คือ การสร้างที่อยู่อาศัย (0 = ไม่สร้าง, 1 = สร้าง)\n
                9. act7 (int) คือ จำนวนครั้งที่ก่อกองไฟ\n
                10. eat0 (int) คือ จำนวนครั้งที่ไม่กินอาหาร\n
                11. eat1 (int) คือ จำนวนครั้งที่กินอาหาร 1 มื้อ\n
                12. eat2 (int) คือ จำนวนครั้งที่กินอาหาร 2 มื้อ\n
                13. eat3 (int) คือ จำนวนครั้งที่กินอาหาร 3 มื้อ\n
                14. wood (int) คือ จำนวนไม้ทั้งหมดที่ใช้\n
                15. food (int) คือ จำนวนอาหารทั้งหมดที่ใช้\n
                16. water (int) คือ จำนวนน้ำทั้งหมดที่ใช้\n
                17. herb (int) คือ จำนวนสมุนไพรทั้งหมดที่ใช้\n
                18. days (int) คือ จำนวนวันที่มีชีวิตรอด\n
                19. status (int) คือ สถานะของผู้รอดชีวิต (0 = Dead, 1 = Survived)\n
            """)



        # GUI
        # list_reason = []
        # for i in range(len(all_list[18])):
        #     if all_list[18][i] == 1:
        #         list_reason.append("Survived")
        #     elif all_list[18][i] == 0:
        #         list_reason.append("Dead")

        # dfAction = pd.read_excel("dataset/DataAction.xlsx")     # Action
        # action = []
        # for _, group in dfAction.groupby("no"):
        #     group_no = group.drop(columns=["no"])
        #     action.append(group_no.values.tolist())

        # dfDetail = pd.read_excel("dataset/DataDetail.xlsx")     # Detail
        # detail = []
        # for _, group in dfDetail.groupby("no"):
        #     group_no = group.drop(columns=["no"])
        #     detail.append(group_no.values.tolist())

        # if st.button("รายละเอียด (GUI)"):
        #     print(len(detail))
        #     print(len(list_reason))
        #     print(len(action))
        #     gui = GuiProject(len(all_list[17]), all_list[17], detail, list_reason, action)
        #     st.success("แสดงแล้ว")
        #     gui.show()

        # Data
        st.write(f"รอดนานสุด : {df['days'].max()} วัน")
        survived = df['status'].value_counts().get(1, 0)
        dead = df['status'].value_counts().get(0, 0)
        st.write(f"จำนวนผู้รอดชีวิตทั้งหมด : {survived + dead} คน")
        st.write(f"ไม่มีชีวิตรอก (Dead) : {dead} คน")
        st.write(f"คนมีชีวิตรอด (Survived) : {survived} คน")
        if len(list_survived) > 0:
            st.write(f"ลำดับคนที่รอด : {list_survived}")

        # Dataframe
        if len(all_list) > 0:
            for i in range(len(header)):
                for j in range(len(all_list[i])):
                    if i == len(header) - 1:
                        if all_list[i][j] == 0:
                            dict1[header[i]].append("Dead")
                        elif all_list[i][j] == 1:
                            dict1[header[i]].append("Survived")
                    else:
                        dict1[header[i]].append(all_list[i][j])
        st.dataframe(dict1, row_height=40)
        
        # Chart bar
        data = pd.Series(dict1["days"])
        data.index = data.index + 1
        st.bar_chart(data, y_label="Days", x_label="Survivors")

        # Histogram
        st.subheader("Histogram", divider=True)
        st.text("ใช้แสดงถึงการกระจายตัวของของจำนวนวันที่อยู่รอดว่า ผู้รอดชีวิตมีชีวิตรอดนานสุดในแต่ละช่วงของวันประมาณกี่คน")
        fig, ax = plt.subplots()
        plt.title("Histogram days survived")
        plt.xlabel("Days survived")
        plt.ylabel("Number of survivors")
        ax.hist(dict1["days"], bins=20)
        st.pyplot(fig)

        # Point-Biserial Correlation
        # df1 = pd.read_excel("dataset/DatasetMean.xlsx")
        # df1 = pd.read_excel("dataset/data2_v4_1000_mean3.xlsx")
        df1 = pd.read_excel(file2)
        st.subheader("Point-Biserial Correlation Heatmap", divider=True)
        st.text("ใข้แสดงค่าความสัมพันธ์ของตุณสมบัติ(Feature) หรือตัวแปร ที่มาเปรียบเทียบว่ามีความสัมพันธ์ต่อกันมากน้อยแค่ไหน")
        st.text("- ค่าที่เข้าใกล้ 1 (สีเข้ม) แสดงว่าค่านั้นมีความสัมพันธ์กันมาก ไปด้วยกัน")
        st.text("- ค่าที่เข้าใกล้ 0 แสดงว่าไม่มีความสัมพันธ์กัน")
        st.text("- ค่าที่เข้าใกล้ -1 (สีอ่อน หรือ เทา) แสดงว่าค่านั้นมีความสัมพันธ์ที่สวนทางกัน")
        df2 = df1.drop(["no","hp","days"],axis=1)
        features = df2.columns.tolist()
        corr_matrix = pd.DataFrame(
            np.zeros((len(features), len(features))),
            index=features,
            columns=features
        )
        for i in features:
            for j in features:
                if i == j:
                    corr_matrix.loc[i, j] = 1
                else:
                    corr, pvalue = pointbiserialr(df2[i], df2[j])
                    corr = round(corr, 3)
                    corr_matrix.loc[i, j] = corr
        fig1, ax1 = plt.subplots(figsize=(12, 10))
        sns.heatmap(corr_matrix, annot=True, cmap="Greens", center=0, ax=ax1)
        plt.title("Heatmap Point-Biserial Correlation")
        st.pyplot(fig1)

        # Logistic Regression
        st.subheader("Logistic Regression", divider=True)
        st.text("ค่าสัมประสิทธิ์ ที่ได้จากการเทียบคุณสมบัติ(Feature) ของตัว act1-act7 eat0-eat3 wood food water herb" \
        "กับ status เพื่อใช้บอกโอกาสความเป็นไปได้ว่าปัจจัยไหนบ้างที่มีผลต่อการเกิด 1 (Survived)")
        st.text("- ค่าสัมประสิทธิ์ > 0 คือ มีโอกาสเกิด 1 (Survived) มาก(เพิ่มโอกาส)")
        st.text("- ค่าสัมประสิทธิ์ < 0 คือ มีโอกาสเกิด 1 (Survived) น้อย(ลดโอกาส)")
        if df2["status"].nunique() > 1:
            X = df2.drop(columns=["status"])
            y = df2["status"]
            logr = linear_model.LogisticRegression()
            logr.fit(X, y)
            coef = pd.DataFrame(
                logr.coef_,
                columns=X.columns,
                index=["status"]
            )
            coef = coef.round(3)
            st.table(coef)
        else:
            st.warning("status มีแค่ค่าเดียว ไม่สามารถเทียบได้")
    # except:
    #     st.warning("ไม่มีข้อมูลใน Dataset")
    except Exception as e:
        print(type(e).__name__, ":", e)
        st.warning("ไม่มีข้อมูลใน Dataset")


page_names_to_funcs = {
    "หน้าหลัก": main,
    "ทดสอบ": testing,
    "แดชบอร์ด": dashboard,
}

demo_name = st.sidebar.selectbox("เปลี่ยนหน้า", page_names_to_funcs.keys())
page_names_to_funcs[demo_name]()
