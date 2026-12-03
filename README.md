# Eurostat Database Q&A (Natural Language to SQL)

A Streamlit app that lets you ask questions about Eurostat regional economic data in plain English. A Google Gemini model, driven by LangChain, translates each question into a MySQL query. The app runs the query and shows the answer, the raw result table and a bar chart.

## Features

- **Natural-language querying.** `SQLDatabaseChain` turns a question into SQL, runs it on MySQL and phrases the result as an answer.
- **Few-shot prompting.** `SemanticSimilarityExampleSelector` picks the 2 most similar examples from `few_shots.py`. It embeds them with `gemini-embedding-001` and stores them in Chroma.
- **Automatic database setup.** On first load, `sqlMaker.py` reads the CSVs in `Data/` and generates `db_creation_eurostat.sql`. `main.py` then runs that file against MySQL.
- **Data cleaning during import.** Split `code: label` columns, drop metadata columns, keep only 2019–2024, and add a `region_type` column (Country / NUTS 1 / NUTS 2 / NUTS 3, derived from the length of the `geo` code).
- **Instant visuals.** Each answer comes with a data table and a bar chart of the first two result columns.

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Streamlit UI. Initializes the database on first load, takes questions, and renders the answer, table and chart. |
| `langchain_helper.py` | Builds the LangChain pipeline: Gemini LLM, MySQL connection, embeddings, vector store, few-shot prompt, `SQLDatabaseChain`. |
| `sqlMaker.py` | Reads CSVs from `Data/` and writes `db_creation_eurostat.sql` (`CREATE TABLE`, `LOAD DATA LOCAL INFILE`, cleanup statements). |
| `few_shots.py` | Example question / SQL / answer pairs used for few-shot prompting. |
| `db_creation_eurostat.sql` | Generated SQL script (overwritten each time the app initializes). |
| `requirements.txt` | Pinned Python dependencies (Python 3.11, macOS ARM). |
| `.env.example` | Template for environment variables. |

## Tables

`sqlMaker.py` maps these source CSVs (in `Data/`) to table names:

| CSV | Table |
|---|---|
| `GDP_at_current_market_prices_by_NUTS_2_region.csv` | `GDP` |
| `GERD_by_sector_of_performance_and_NUTS_2_region.csv` | `GERD` |
| `Employed_persons_by_NUTS_2_region.csv` | `Employed` |
| `Unemployed_persons_by_educational_attainment_level_and_NUTS_2_region.csv` | `Unemployed` |
| `Employed_persons_by_educational_attainment_level_and_NUTS_2_region.csv` | `Employed_by_Education` |
| `Population_in_private_households_by_educational_attainment_level_and_NUTS_2_region.csv` | `Population_by_Education` |

Any other CSV in `Data/` becomes a table named after the file.

### Columns

Every table has these columns:

| Column | Meaning |
|---|---|
| `geo` | Region code, e.g. `DE` (country) or `DE21` (Oberbayern) |
| `Geopolitical entity (reporting)` | Region name |
| `TIME_PERIOD` | Year (only 2019–2024 are kept) |
| `OBS_VALUE` | The measured value |
| `region_type` | `Country`, `NUTS 1`, `NUTS 2` or `NUTS 3`, derived from the length of `geo` (2, 3, 4 or 5 characters) |

The `Employed`, `Unemployed`, `Employed_by_Education` and `Population_by_Education` tables also have `sex` (e.g. `T` = total) and `age`. The two `*_by_Education` tables and `Unemployed` also have `International Standard Classification of Education (ISCED 2011)`.

## Few-shot examples

`few_shots.py` holds example question / SQL / answer pairs. For each question, the two most similar examples are added to the prompt so Gemini follows the same query patterns. The current examples are checked against the real data and cover:

| Example question | Pattern it teaches |
|---|---|
| GDP of Germany in 2022 | Look up one value by `geo` code and `TIME_PERIOD` |
| Top five NUTS 2 regions by GDP in 2022 | Filter by `region_type`, then `ORDER BY ... DESC LIMIT` |
| GDP of Oberbayern from 2019 to 2024 | Time series for one region (works well with the bar chart) |
| Top five German NUTS 2 regions by R&D spending (`GERD`) in 2021 | Filter a country's regions with `geo LIKE 'DE%'` |
| French NUTS 2 regions with the most employed persons in 2022 | Filter with `sex = 'T'` to count both sexes |
| Number of NUTS 2 regions with GDP data in 2022 | `COUNT(DISTINCT geo)` |

To add an example, append a dict with the keys `Question`, `SQLQuery`, `SQLResult` and `Answer` to the `few_shots` list. All values must be strings. `SQLResult` and `Answer` can be placeholders, because only the question and the SQL pattern matter.

## Prerequisites

- Python 3.11
- A running MySQL server with `local_infile` enabled (needed for `LOAD DATA LOCAL INFILE`):
  ```sql
  SET GLOBAL local_infile = 1;
  ```
- A [Google AI Studio](https://aistudio.google.com/) API key for Gemini
- The Eurostat CSV files, placed in a `Data/` folder at the project root. The folder is git-ignored and **not included in the repo**.

## Setup

1. **Create a virtual environment and install dependencies**
   ```bash
   python3.11 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configure environment variables.** Copy the template and fill it in:
   ```bash
   cp .env.example .env
   ```

   | Variable | Description |
   |---|---|
   | `DATABASE_USER` | MySQL user |
   | `DATABASE_PASSWORD` | MySQL password |
   | `DATABASE_HOST` | MySQL host, e.g. `localhost` |
   | `DATABASE_NAME` | Database to query. It must match `database_name` in `sqlMaker.py` (`eurostat_econ`). |
   | `GOOGLE_API_KEY` | Gemini API key |

3. **Add the data.** Create `Data/` and put the Eurostat CSV files in it.

## Running

```bash
streamlit run main.py
```

On first load the app generates the SQL script and imports the CSVs into MySQL, which can take a while. Progress and errors are printed to the terminal. After that, type a question into the text box, for example:

- "What was the GDP of Germany's NUTS 2 regions in 2022?"
- "Which regions had the highest unemployment among people with tertiary education?"

## How it works

```
Question ─► few-shot example selection (Chroma + Gemini embeddings)
         ─► Gemini (gemini-3-flash-preview) writes MySQL
         ─► SQLDatabaseChain runs it on MySQL
         ─► Answer + data table + bar chart in Streamlit
```

## Tech stack

Streamlit · LangChain · Google Gemini (LLM and embeddings) · ChromaDB · MySQL · pandas · SQLAlchemy / PyMySQL
# natural-language-to-SQL
