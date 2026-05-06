# Patient Voice

**A Secure, Role-Based Patient Complaint & Feedback Management System**

Patient Voice is a comprehensive, capstone-level web application designed for modern hospitals. It provides a centralized platform for patients to submit feedback (securely authenticated or anonymously) and a robust internal dashboard for hospital staff to triage, assign, resolve, and analyze cases.

## Key Features
* **Role-Based Access Control (RBAC):** Strict separation between Patient, Staff, Triage, Manager, and Admin roles.
* **State Machine Workflow:** Complaints move through a defined lifecycle (Submitted → Acknowledged → In Review → Resolved → Closed).
* **SLA & Escalation:** Automated SLA deadlines based on category and priority, with visual breach warnings and escalation features.
* **Immutable Audit Trail:** Every action and state transition is permanently logged for compliance.
* **Analytics Dashboard:** Real-time KPIs and breakdown charts for management.

---

## 🚀 Setup & Run Instructions (No Docker required)

### Prerequisites
* **Python 3.10+**
* **Node.js 18+** & npm

### 1. Clone the repository
Ensure you are at the root of the project.

### 2. Backend Setup
1. Open a terminal and navigate to the backend folder:
   ```bash
   cd backend
   ```
2. Create a virtual environment and activate it:
   * **Windows:** `python -m venv venv` then `.\venv\Scripts\activate`
   * **macOS/Linux:** `python3 -m venv venv` then `source venv/bin/activate`
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Seed the database with demo accounts and data:
   ```bash
   python seed.py
   ```
5. Start the FastAPI server:
   ```bash
   uvicorn main:app --reload --port 8000
   ```
   *The API will be available at `http://localhost:8000`. Swagger Docs: `http://localhost:8000/docs`*

### 3. Frontend Setup
1. Open a **new** terminal and navigate to the frontend folder:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
   *The UI will be available at `http://localhost:5173`.*

---

## 🧪 Running Tests
1. Navigate to the backend folder and ensure the virtual environment is active.
2. Run pytest:
   ```bash
   pytest
   ```

---

## 🔑 Demo Accounts
The `seed.py` script automatically creates the following accounts (all use the password: `password123`):

| Role | Email | Use Case |
| :--- | :--- | :--- |
| **Admin** | `admin@hospital.com` | Full system config, user management |
| **Manager** | `manager@hospital.com` | Analytics dashboard, close cases, escalate |
| **Triage** | `triage@hospital.com` | Review inbox, assign cases to departments |
| **Staff** | `staff.billing@hospital.com` | Review assigned cases, respond to patients |
| **Patient** | `john.doe@example.com` | Submit new cases, track status, reply |

## Repository Structure
* `/backend` - FastAPI Python server, SQLAlchemy models, Alembic migrations
* `/frontend` - React/Vite frontend UI, Tailwind/CSS
* `/docs` - Security & privacy documentation
* `/report` - Capstone required design documents (UML, Use Cases, Analysis)
