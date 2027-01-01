"""Graph template (Neo4j + Cypher). Run with: streamlit run cypher_app.py"""

import truststore
truststore.inject_into_ssl()  # use the computer's certificates (avoids "certificate verify failed")

import pandas as pd
import streamlit as st
from neo4j import GraphDatabase

from sample_data import FRIENDSHIPS, PROGRAMS, STUDENTS

st.title("Students · Graph (Cypher)")


@st.cache_resource  # connect once, reuse on every rerun
def get_driver():
    cfg = st.secrets["neo4j"]  # from .streamlit/secrets.toml
    return GraphDatabase.driver(cfg["uri"], auth=(cfg["user"], cfg["password"]))


def cypher(query, params=None):
    """Run a Cypher query and return the result as a table."""
    records, _, keys = get_driver().execute_query(query, params or {})
    return pd.DataFrame([r.values() for r in records], columns=keys)


# Load the sample data the first time (UNWIND = one row per item of the list)
if cypher("MATCH (p:Person) RETURN count(p) AS n")["n"][0] == 0:
    cypher("UNWIND $students AS s CREATE (:Person {name: s.name, program: s.program, year: s.year, grade: s.grade})",
           {"students": STUDENTS})
    cypher("""UNWIND $pairs AS pair
              MATCH (a:Person {name: pair[0]}), (b:Person {name: pair[1]})
              CREATE (a)-[:FRIENDS_WITH]->(b)""",
           {"pairs": FRIENDSHIPS})

# 1. Show all
st.subheader("1. All students")
df = cypher("MATCH (p:Person) RETURN p.name AS name, p.program AS program, p.year AS year, p.grade AS grade")
st.dataframe(df)

# 2. Filter (widget values go in as $parameters, never pasted into the Cypher)
st.subheader("2. Filter")
program = st.selectbox("Program", PROGRAMS)
min_grade = st.slider("Minimum grade", 0, 100, 70)
st.dataframe(cypher(
    "MATCH (p:Person {program: $program}) WHERE p.grade >= $min_grade "
    "RETURN p.name AS name, p.year AS year, p.grade AS grade",
    {"program": program, "min_grade": min_grade},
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
        cypher("CREATE (:Person {name: $name, program: $program, year: $year, grade: $grade})", new)
        st.rerun()  # reload the page to show the new node

# 4. Chart
st.subheader("4. Average grade by program")
st.bar_chart(df.groupby("program")["grade"].mean())

# 5. A graph question: the shortest chain of friends between two students
st.subheader("5. Shortest path between two students")
names = sorted(df["name"])
a = st.selectbox("From", names, index=names.index("Jorge"))  # change the defaults if you change the data
b = st.selectbox("To", names, index=names.index("Emil"))
route = []
if a != b:
    path = cypher(
        """MATCH p = shortestPath((a:Person {name: $a})-[:FRIENDS_WITH*]-(b:Person {name: $b}))
           RETURN [n IN nodes(p) | n.name] AS path""",  # list of the names along the path
        {"a": a, "b": b},
    )
    route = path["path"][0] if not path.empty else []

# Draw the whole network with st.graphviz_chart, which takes a graph in DOT language.
# The path is shown with color AND a thicker line, so it doesn't rely on color alone.
edges = cypher("MATCH (x:Person)-[:FRIENDS_WITH]->(y:Person) RETURN x.name AS x, y.name AS y")
steps = set(zip(route, route[1:]))  # consecutive pairs along the path
dot = ['graph { rankdir=LR; node [style=filled, fillcolor="#f1f5f9", fontname=Helvetica];']
dot += [f'"{n}" [fillcolor="#0f766e", fontcolor=white];' for n in route]
for x, y in edges.itertuples(index=False):
    on_path = (x, y) in steps or (y, x) in steps
    dot.append(f'"{x}" -- "{y}" [color="#0f766e", penwidth=3];' if on_path else f'"{x}" -- "{y}" [color="#94a3b8"];')
dot.append("}")
st.graphviz_chart("\n".join(dot))
