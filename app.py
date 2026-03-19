# streamlit run app.py   # คำสั่ง run app

import streamlit as st
import numpy as np
from agent_v3 import Agent
from pygameProject import GuiProject

if "agent" not in st.session_state:
    st.session_state.agent = Agent()
if "gui" not in st.session_state:
    st.session_state.gui = GuiProject(st.session_state.agent.num_survivor,
                                      st.session_state.agent.list_day, 
                                      st.session_state.agent.list_survivor_detail,
                                      st.session_state.agent.list_reason_survive,
                                      st.session_state.agent.list_survivor_action)

st.header("Machine Survival")
# A button that displays text when clicked
if st.button("About"):
    st.text("Welcome to GeeksForGeeks!")
if st.button("Click for train"):
    st.session_state.agent.train()
    st.success("Success")
# if st.button("Graph"):
if st.button("GUI"):
    st.success("On use")
    st.session_state.gui.show()
    
st.bar_chart(st.session_state.agent.list_day,x_label="Days",y_label="Survivors")
st.dataframe(st.session_state.agent.list_day,width="stretch")
st.text("work")