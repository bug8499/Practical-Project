# streamlit run app.py   # คำสั่ง run app

import streamlit as st
import numpy as np
from agent_v3 import Agent
from pygame_project import GuiProject

def main():
    # if "agent" not in st.session_state:
    #     st.session_state.agent = Agent()
    # if "gui" not in st.session_state:
    #     st.session_state.gui = GuiProject(st.session_state.agent.num_survivor,
    #                                       st.session_state.agent.list_day, 
    #                                       st.session_state.agent.list_survivor_detail,
    #                                       st.session_state.agent.list_reason_survive,
    #                                       st.session_state.agent.list_survivor_action)

    st.header("Machine Survival")
    # A button that displays text when clicked
    if st.button("About"):
        st.text("Welcome to GeeksForGeeks!")

    with st.form("agent_form"):
        num = st.number_input("Number of survivor : 1 - 100", min_value=1, max_value=100, value=1)
        day = st.number_input("Number of max days : 1 - 100", min_value=1, max_value=100, value=1)
        st.form_submit_button("Submit")

    st.write(f"num {num}")
    st.write(f"max days {day}")
    ####################################################################################################################################

    if "agent" not in st.session_state:
        st.session_state.agent = Agent()

    if st.button("Train Agent"):
        st.session_state.agent.train(num)
        st.success("Train Finished")
    ####################################################################################################################################

    # if "gui" not in st.session_state:
    #     st.session_state.
    if st.button("GUI"):
        st.success("On use")
        gui = GuiProject(st.session_state.agent.num_survivor,
                        st.session_state.agent.list_day, 
                        st.session_state.agent.list_survivor_detail,
                        st.session_state.agent.list_reason_survive,
                        st.session_state.agent.list_survivor_action,
                        st.session_state.agent.list_data)
        gui.show()
    ####################################################################################################################################

    dict1 = {
        "no":[],
        "days":[],
        "status":[],
    }    
    for i in range(len(st.session_state.agent.list_day)):
        dict1["no"].append(i + 1)
        dict1["days"].append(st.session_state.agent.list_day[i])
        dict1["status"].append(st.session_state.agent.list_reason_survive[i])
        
    st.bar_chart(st.session_state.agent.list_day, y_label="Days", x_label="Survivors")
    config = {
        "no": st.column_config.NumberColumn("Survivor"),
        "days": st.column_config.NumberColumn("Days"),
        "status": st.column_config.TextColumn("Status"),
    }
    st.dataframe(dict1,column_config=config)
    ####################################################################################################################################
    if 'count' not in st.session_state:
        st.session_state.count = 0
    increment = st.button('Increment')
    if increment:
        st.session_state.count += 1
    st.write('Count = ', st.session_state.count)
    ####################################################################################################################################

def dashboard():
    st.text("Hi")
    dict1 = {
        "no":[],
        "hp":[],
        "act1":[],
        "act2":[],
        "act3":[],
        "act4":[],
        "act5":[],
    }


page_names_to_funcs = {
    "Testing": main,
    "Dashboard": dashboard,
}
demo_name = st.sidebar.selectbox("Choose pages", page_names_to_funcs.keys())
page_names_to_funcs[demo_name]()