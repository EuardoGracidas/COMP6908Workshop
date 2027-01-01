"""Document template (MongoDB). Run with: streamlit run mongo_app.py"""

import truststore
truststore.inject_into_ssl()  # use the computer's certificates (must run before importing pymongo)

import pandas as pd
import pymongo
import streamlit as st

from sample_data import PROGRAMS, STUDENTS

st.title("Students · MongoDB")


@st.cache_resource  # connect once, reuse on every rerun
def get_collection():
    client = pymongo.MongoClient(st.secrets["mongo"]["uri"])  # from .streamlit/secrets.toml
    return client["university"]["students"]  # database "university", collection "students"


students = get_collection()

# Load the sample data the first time (copies, because insert_many adds an _id to each dict)
if students.count_documents({}) == 0:
    students.insert_many([dict(s) for s in STUDENTS])

# 1. Show all ({"_id": 0} hides MongoDB's internal id column)
st.subheader("1. All students")
df = pd.DataFrame(list(students.find({}, {"_id": 0})))
st.dataframe(df)

# 2. Filter (the filter is a dictionary: {"field": value}; $gte means >=)
st.subheader("2. Filter")
program = st.selectbox("Program", PROGRAMS)
min_grade = st.slider("Minimum grade", 0, 100, 70)
st.dataframe(list(students.find({"program": program, "grade": {"$gte": min_grade}}, {"_id": 0})))

# 3. Add
st.subheader("3. Add a student")
with st.form("add", clear_on_submit=True):
    new = {
        "name": st.text_input("Name"),
        "program": st.selectbox("Program", PROGRAMS, key="new_program"),
        "year": st.number_input("Year", 1, 6, 1),
        "grade": st.number_input("Grade", 0, 100, 75),
    }
    if st.form_submit_button("Add") and new["name"]:
        students.insert_one(new)  # the document is just the dictionary
        st.rerun()  # reload the page to show the new document

# 4. Chart
st.subheader("4. Average grade by program")
st.bar_chart(df.groupby("program")["grade"].mean())
