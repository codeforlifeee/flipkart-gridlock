# TrafficVision AI 

## Prerequisites
Before running the application, please ensure you have the following installed on your system:
- **Python 3.8+** (for the backend)
- **Node.js** (v18+ recommended) and **npm** (for the frontend)

---

## 1. Running the Backend

The backend is built with Python and FastAPI.

1. **Open a terminal** and navigate to the root directory of the project (`flipkart-gridlock`).
2. **(Optional but recommended)** Create and activate a virtual environment:
   ```bash
   # On Windows:
   python -m venv venv
   venv\Scripts\activate
   
   # On macOS/Linux:
   python3 -m venv venv
   source venv/bin/activate
   ```
3. **Install the dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Start the backend server**:
   From the project root directory, run:
   ```bash
   python backend/main.py
   ```
   *Alternatively, you can run it via Uvicorn directly:*
   ```bash
   uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
   ```

The backend server will start running on `http://localhost:8000`. You can access the Swagger API documentation at `http://localhost:8000/docs`.

---

## 2. Running the Frontend

The frontend is a React application built with Vite.

1. **Open a new terminal window** and navigate to the `frontend` directory inside the project:
   ```bash
   cd frontend
   ```
2. **Install the dependencies**:
   ```bash
   npm install
   ```
3. **Start the frontend development server**:
   ```bash
   npm run dev
   ```

The frontend will start and typically run on `http://localhost:5173`. Open this URL in your browser to view the application.

***

### Summary of how to test
1. Keep the backend terminal running.
2. Keep the frontend terminal running.
3. Access the web interface at the link provided by Vite (`http://localhost:5173`) and you're good to go!
