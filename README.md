# CPU Scheduler Simulator

A web-based Operating System (OS) simulation tool built with Python that fetches live process data from your system to simulate, analyze, and compare various CPU scheduling algorithms. The application features a modern, interactive Glassmorphic User Interface and provides automated HTML report generation for scheduling analysis.

## 🚀 Features

- **Live Data Fetching:** Captures actual running process data from the host system to use as simulation inputs.
- **Algorithm Simulations:** Implements and compares three core CPU scheduling algorithms:
  - First-Come-First-Served (FCFS)
  - Shortest Job First (SJF)
  - Round Robin (RR)
- **Glassmorphic UI:** Built with a modern, sleek, and highly responsive user interface.
- **Automated Reports:** Generates exportable HTML reports containing performance metrics like Turnaround Time, Waiting Time, and comparative charts.

## 📂 Project Structure

```text
├── templates/          # HTML templates for the web interface and reports
├── app.py              # Main Flask application logic and scheduling algorithms
├── Procfile            # Deployment configuration file (e.g., for Heroku)
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation
```

## 🛠️ Prerequisites

Before running the project, ensure you have the following installed:
- Python 3.8 or higher
- pip (Python package installer)

## 💻 Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd cpu-scheduler
   ```

2. **Create a virtual environment (optional but recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```

3. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## 🎯 How to Run

1. **Start the Flask server:**
   ```bash
   python app.py
   ```

2. **Access the application:**
   Open your preferred web browser and navigate to:
   ```text
   http://127.0.0.1:5000
   ```

3. **Using the app:**
   - Click the "Fetch Live Processes" button to load current system metrics, or input custom process parameters manually.
   - Choose the scheduling algorithms you want to evaluate.
   - Run the simulation to view a comparative breakdown and download your generated HTML report.

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
