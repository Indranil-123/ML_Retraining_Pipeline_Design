# ML_Retraining_Pipeline_Design

# ML Retraining Pipeline

An end-to-end Machine Learning retraining pipeline that automates data ingestion from CSV sources into **SAP HANA Cloud**, model retraining, and deployment — designed for production-grade ML workflows.

---

## 📁 Project Structure

```
ML_Retraining_Pipeline_Design/
├── src/
│   ├── main.py                  # Main entry point — run all functions from here
│   ├── config/
│   │   ├── __init__.py
│   │   └── db_config.py         # SAP HANA connection credentials
│   ├── data_push/
│   │   ├── __init__.py
│   │   ├── datas/
│   │   │   └── airline_ticket_prices_dataset.csv
│   │   ├── hana_upload.py       # SAP HANA uploader class
│   │   └── run_upload.py        # Upload runner script
│   ├── models/                  # Trained model artifacts
│   ├── pipeline/                # Retraining pipeline logic
│   ├── api/                     # API layer for predictions
│   └── reports/                 # Generated reports
├── .env                         # Environment variables (do not commit)
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚙️ Prerequisites

- Python 3.8+
- SAP HANA Cloud instance (Free Tier or paid)
- SAP BTP account with HANA Cloud access

---

## 🚀 Installation

**1. Clone the repository**
```bash
git clone <your-repo-url>
cd ML_Retraining_Pipeline_Design
```

**2. Create and activate a virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

---

## 🔧 Configuration

Open `src/config/db_config.py` and fill in your SAP HANA Cloud credentials:

```python
HANA_HOST     = "your-instance.hanacloud.ondemand.com"
HANA_PORT     = 443
HANA_USER     = "DBADMIN"
HANA_PASSWORD = "YourPassword123!"
HANA_SCHEMA   = "ML_Retrain_Data"
HANA_TABLE    = "AIRLINE_TICKET_PRICES"
```

> ⚠️ **Never commit credentials to Git.** Use a `.env` file and load with `python-dotenv`.

---

## ▶️ How to Run

Always run from the `src/` directory:

```bash
cd src
python main.py
```

This opens the main menu where you can trigger any pipeline function.

---

## 📦 Key Components

### 1. Data Push — `data_push/hana_upload.py`

Handles all SAP HANA data operations:

| Method | Description |
|---|---|
| `connect()` | Connects to SAP HANA Cloud |
| `create_schema_if_not_exists()` | Creates schema if it doesn't exist |
| `create_table(df)` | Creates a column table from a DataFrame |
| `upload_csv(path)` | Reads CSV and uploads all rows to HANA |
| `switch_schema(name)` | Switches active schema mid-session |
| `close()` | Closes cursor and connection |

**Usage example:**
```python
from data_push.hana_upload import HanaUploader

uploader = HanaUploader()
uploader.connect()
uploader.upload_csv("data_push/datas/airline_ticket_prices_dataset.csv")
uploader.close()
```

### 2. Configuration — `config/db_config.py`

Stores all SAP HANA connection constants. Imported across the project using:
```python
from config.db_config import HANA_HOST, HANA_PORT, HANA_USER, HANA_PASSWORD, HANA_SCHEMA, HANA_TABLE
```

### 3. Pipeline — `pipeline/`

Contains the ML retraining logic — data preprocessing, model training, evaluation, and saving updated model artifacts to `models/`.

### 4. API — `api/`

Exposes the trained model for predictions via an API endpoint.

---

## 🗄️ SAP HANA Notes

**Check existing schemas (run in SQL Console):**
```sql
SELECT SCHEMA_NAME, SCHEMA_OWNER
FROM SYS.SCHEMAS
WHERE SCHEMA_OWNER = 'DBADMIN'
ORDER BY SCHEMA_NAME;
```

**Check tables and row counts:**
```sql
SELECT TABLE_NAME, RECORD_COUNT
FROM SYS.M_TABLES
WHERE SCHEMA_NAME = 'ML_Retrain_Data';
```

**Important:** SAP HANA does NOT support `CREATE SCHEMA IF NOT EXISTS` or `CREATE TABLE IF NOT EXISTS`. This project handles that using Python `try/except` blocks with HANA-specific error codes:
- Error `386` — duplicate schema name
- Error `288` — table already exists

---

## 🧪 Testing

**Test the HANA connection and fetch all data:**
```bash
cd src
python test_fetch.py
```

This script will:
- Verify the connection
- List all schemas and tables
- Fetch and display sample data from your project table

---

## 🐛 Common Errors & Fixes

| Error | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'config'` | Running from wrong directory | Run from `src/` not `data_push/` |
| `attempted relative import with no known parent package` | Using `.module` import syntax | Use `from module import X` (no dot) |
| `authentication failed` | Wrong credentials | Check `db_config.py` credentials |
| `invalid schema name` | Schema doesn't exist yet | Code auto-creates it on first run |
| `duplicate schema name (386)` | Schema already exists | Safe to ignore — code handles this |

---

## 📋 Requirements

```
hdbcli
pandas
python-dotenv
```

Install all with:
```bash
pip install -r requirements.txt
```

---

## 🔒 Security

- Never hardcode credentials in source files
- Add `.env` to `.gitignore`
- Rotate your SAP HANA `DBADMIN` password regularly via SAP BTP Cockpit → Manage Configuration

---

## 📄 License

This project is licensed under the MIT License. See `LICENSE` for details.