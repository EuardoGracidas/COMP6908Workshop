"""SQL template (SQLite). Run with: streamlit run sql_app.py"""

import streamlit as st
from sqlalchemy import text

from sample_data import PROGRAMS, STUDENTS

st.title("Students · SQL")

# Connect (Streamlit caches the connection). SQLite creates the file if it does not exist.
# For MySQL or PostgreSQL, only the URL changes.
conn = st.connection("university", type="sql", url="sqlite:///university.db")

# Create the table and load the sample data the first time
with conn.session as s:
    s.execute(text("CREATE TABLE IF NOT EXISTS students (name TEXT, program TEXT, year INTEGER, grade INTEGER)"))
    if s.execute(text("SELECT COUNT(*) FROM students")).scalar() == 0:
        s.execute(text("INSERT INTO students VALUES (:name, :program, :year, :grade)"), STUDENTS)
    s.commit()  # nothing is saved without commit

# 1. Show all
st.subheader("1. All students")
df = conn.query("SELECT * FROM students", ttl=0)  # ttl=0: always fresh data
st.dataframe(df)

# 2. Filter (widget values go in as :parameters, never pasted into the SQL)
st.subheader("2. Filter")
program = st.selectbox("Program", PROGRAMS)
min_grade = st.slider("Minimum grade", 0, 100, 70)
st.dataframe(conn.query(
    "SELECT * FROM students WHERE program = :program AND grade >= :min_grade",
    params={"program": program, "min_grade": min_grade}, ttl=0,
))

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
        with conn.session as s:
            s.execute(text("INSERT INTO students VALUES (:name, :program, :year, :grade)"), new)
            s.commit()
        st.rerun()  # reload the page to show the new row

# 4. Chart
st.subheader("4. Average grade by program")
st.bar_chart(df.groupby("program")["grade"].mean())

st.subheader("5. Frequency of grades")