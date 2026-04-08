# Block Hunter

Block Hunter is a Django-based web application for cyber threat detection in IIoT network traffic, with optional blockchain logging of prediction events.

The project includes:
- **Remote User module** for registration, profile access, single-sample prediction, and dataset upload prediction.
- **Service Provider module** for admin login, model training analytics, prediction reports, and export.
- **Blockchain integration** (Solidity + Web3 + Ganache) to store prediction records (`pid`, `prediction`, source and destination IP).

---

## 1) Project Structure

```text
Block_Hunter/
├─ Datastructure.txt
├─ block_hunter/
│  ├─ manage.py
│  ├─ db.sqlite3
│  ├─ IIoT_Network_Datasets.csv
│  ├─ Labled_data.csv
│  ├─ testData.csv
│  ├─ block_hunter/              # Django project (settings, urls, wsgi)
│  ├─ Remote_User/               # End-user app
│  ├─ Service_Provider/          # Admin/provider app
│  ├─ blockchain/                # Web3 integration + Solidity contract
│  ├─ artifacts/                 # Contract artifacts
│  └─ Template/htmls/            # HTML templates and static assets
└─ README.md
```

---

## 2) Tech Stack

- **Backend:** Django 3.x (project generated with Django 3.0 style settings)
- **ML / Data:** pandas, scikit-learn
- **Blockchain:** Solidity contract + Web3.py + Ganache local chain
- **Database:** SQLite (`db.sqlite3`)
- **Frontend:** Django templates (HTML/CSS)

---

## 3) Core Features

### Remote User
- User registration and login
- View profile
- Predict cyber threat type from form inputs
- Upload CSV dataset and get row-wise predictions
- Store each prediction in DB and blockchain

### Service Provider (Admin)
- Admin login
- View all remote users
- Train model and compare algorithm accuracies
- View prediction records
- View cyber threat ratio charts
- Download predicted dataset report (`.xls`)

### Prediction Labels
- `Packet Drop`
- `Packet Hijacking`

---

## 4) Data Models

Defined in `block_hunter/Remote_User/models.py`:

- **ClientRegister_Model**
  - username, email, password, phone, country, state, city
- **detect_cyber_threat**
  - pid, ptime, src_ip_address, dst_ip_address, frame_protos, src_port, dst_port, bytes_trans, protocol, Date1, Prediction
- **detection_accuracy**
  - model name and accuracy ratio
- **detection_ratio**
  - threat name and percentage ratio

---

## 5) URL Endpoints

Configured in `block_hunter/block_hunter/urls.py`.

### Public / Remote User
- `/` → login
- `/Register1/` → register
- `/ViewYourProfile/` → view profile
- `/Predict_Cyber_Threat_Type/` → single prediction form
- `/upload-dataset/` → upload CSV and detect threats

### Service Provider
- `/serviceproviderlogin/` → admin login
- `/View_Remote_Users/` → list users
- `/train_model/` → train and store model accuracies
- `/View_Prediction_Of_Cyber_Threat_Type/` → view prediction history
- `/View_Cyber_Threat_Type_Ratio/` → ratio table
- `/Download_Predicted_DataSets/` → download XLS report
- `/charts/<chart_type>` and `/charts1/<chart_type>` → chart views

---

## 6) Machine Learning Workflow

The current implementation trains models at runtime using `IIoT_Network_Datasets.csv`:

1. Reads dataset
2. Maps `attack` values into binary classes (`0` / `1`)
3. Uses `pid` text feature with `CountVectorizer`
4. Trains:
   - Multinomial Naive Bayes
   - Linear SVM
   - Logistic Regression
5. Combines models with `VotingClassifier`
6. Predicts threat class and stores results

> Note: Training is triggered inside view handlers, so prediction requests may be slower depending on dataset size.

---

## 7) Blockchain Integration

Files:
- `block_hunter/blockchain/CyberThreat.sol`
- `block_hunter/blockchain/connect_blockchain.py`
- `block_hunter/blockchain/contract_abi.json`

### Current behavior
- Connects to Ganache RPC: `http://127.0.0.1:7545`
- Uses first Ganache account as default
- Interacts with deployed contract via hardcoded contract address in `connect_blockchain.py`
- Calls `addThreat(pid, prediction, src_ip, dst_ip)` for each prediction

### Prerequisites
- Ganache must be running locally
- Contract must be deployed on same Ganache network
- `deployed_contract_address` and ABI must match deployed contract

---

## 8) Local Setup

### Prerequisites
- Python 3.8+ (recommended)
- pip
- Ganache (optional but required for blockchain writes)

### Install Steps (Windows)

```bash
cd block_hunter
python -m venv .venv
.venv\Scripts\activate
pip install django pandas scikit-learn web3 openpyxl xlwt tabulate
```

### Database migration

```bash
python manage.py makemigrations
python manage.py migrate
```

### Run server

```bash
python manage.py runserver
```

Open: `http://127.0.0.1:8000/`

---

## 9) Default Access

Service Provider login is currently hardcoded in `Service_Provider/views.py`:
- **Username:** `Admin`
- **Password:** `Admin`

---

## 10) Input Data Expectations

### For single prediction form
Provide values for:
- `pid`, `ptime`, `src_ip_address`, `dst_ip_address`, `frame_protos`, `src_port`, `dst_port`, `bytes_trans`, `protocol`, `Date1`

### For dataset upload (`/upload-dataset/`)
- Upload a CSV file
- The first CSV column is used as `pid` input automatically
- Output shows each `pid` with predicted label

---

## 11) Important Notes / Limitations

- `SECRET_KEY` and `DEBUG=True` are in settings and suitable only for development.
- Passwords are stored as plain text in the current registration model.
- Admin authentication is hardcoded and does not use Django auth.
- Model training happens in request flow, which is not optimized for production.
- Blockchain write failures are caught and printed; app continues execution.

---

## 12) Recommended Improvements

- Move sensitive values (secret key, RPC URL, contract address, admin creds) to environment variables.
- Use Django’s built-in authentication and hashed passwords.
- Pre-train and persist models instead of training in request handlers.
- Add requirements file (`requirements.txt`) and pin package versions.
- Add unit/integration tests for views and prediction pipeline.
- Add role-based access controls and production settings split.

---

## 13) Reference

Project context in `Datastructure.txt`:
- “Block Hunter Federated Learning for Cyber Threat Hunting in Blockchain-based IIoT Networks”
- Mentions keywords and target data fields used in this implementation.
