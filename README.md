# COMP 6908 - GUI Workshop

Three basic [Streamlit](https://streamlit.io) templates for building a GUI for a database in Python.
All three do the same steps (show, filter, add, chart), so you can compare them. Only Cypher has a fifth step for finding the shortest path using an integrated BFS algorithm.

| App | Database |
|---|---|
| `sql_app.py` | SQLite (SQL) |
| `cypher_app.py` | Neo4j (Cypher) |
| `mongo_app.py` | MongoDB |

The sample data is in `sample_data.py` and loads automatically the first time an app runs.

## Run

From this folder (Python 3.10+):

```bash
pip install -r requirements.txt
streamlit run sql_app.py        # or cypher_app.py / mongo_app.py
```

In case your computer doesn't recognize streamlit as a valid command, you can try to run:

```bash
python -m streamlit run sql_app.py    # or cypher_app.py / mongo_app.py
```

## Credentials (Neo4j and MongoDB only)

Copy `.streamlit/secrets.toml.example` into a new file `.streamlit/secrets.toml` and fill in your values:

- **Neo4j:** create a free instance at <https://console.neo4j.io> and copy the URI, username and
  password from the `.txt` file it downloads.
- **MongoDB:** create a free cluster at <https://www.mongodb.com/atlas>, add your IP in
  **Network Access**, and copy the connection string from **Connect → Drivers**.

Never share `secrets.toml`.

## Adapt it

Change the data in `sample_data.py`, then the queries and widgets in your app.
Always pass widget values as parameters (`:name` in SQL, `$name` in Cypher), never inside the query string.

## Common problems

| Problem | Solution |
|---|---|
| "No secrets found" | The file must be named exactly `.streamlit/secrets.toml`. Restart the app. |
| Neo4j can't connect | Check the instance is **RUNNING** at console.neo4j.io and the credentials match the `.txt` file. |
| MongoDB timeout | Add your IP in Atlas → **Network Access**. |
