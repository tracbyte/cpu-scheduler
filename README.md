# 🖥️ Wesa: Web-Based CPU Scheduler & Performance Analyzer

A sleek, autonomous system utility that bridges operating system theory with live system kernels. It captures real-time running process data from the host machine to simulate, analyze, and compare core CPU scheduling algorithms within a responsive, high-fidelity dashboard.

---

## 📸 System Overview

<p align="center">
  <img src="images/Fig.2.WESA.png" alt="Wesa Product Mockup Layout" width="850">
</p>

---

## 🚀 Key Features

* **Live Data Ingestion:** Hooks directly into your host machine's kernel system metrics to extract live running processes, active threads, and diagnostic telemetry updating every 2 seconds.
* **Full Multi-Algorithm Simulator:** Compares standard execution behaviors side-by-side across five standalone scheduling frameworks: **FCFS**, **SJF**, **SRTF**, **Round Robin (RR)**, and **Priority** indices.
* **Modern Glassmorphic UI/UX:** Built cleanly using high-fidelity fluid visual layers, responsive styling grids, and crisp dashboard cards for active data outputs.

---

## 🏗️ System Architecture Topology

<p align="center">
  <img src="images/Fig.3.WESA System Architecture - Three-Tier Client-Server Model.png" alt="Three-Tier System Architecture Design" width="750">
</p>

---

## 📊 Analytical Walkthrough & Feature Panels

### 🔹 Initial Environment & Performance Diagnostics
<p align="center">
  <img src="images/Fig.1.WESA Application - Initial View (Performance Monitor Page).png" alt="Application Diagnostics Initial View" width="480">
  <img src="images/Fig.6.WESA Performance Monitor - CPU Utilisation Section.png" alt="CPU Performance Monitors" width="480">
</p>

### 🔹 Real-Time Process State Tracking
<p align="center">
  <img src="images/Fig.7.1.WESA Performance Monitor - Running Process List 1.png" alt="Process Lists Monitor Panel 1" width="480">
  <img src="images/Fig.7.2.WESA Performance Monitor - Running Process List 2.png" alt="Process Lists Monitor Panel 2" width="480">
</p>

### 🔹 Simulating Scheduling Parameters
<p align="center">
  <img src="images/Fig.4.WESA Scheduler Page - Algorithm Selection and Process Input.png" alt="Algorithmic Workflows Configuration Interface" width="480">
  <img src="images/Fig.5.Gantt Chart - SRTF Scheduling Output.png" alt="SRTF Algorithm Gantt Graph Chart Output" width="480">
</p>

---

## 🧪 Deep-Dive Matrix: Evaluation Breakdown

<details>
<summary>📂 View First-Come-First-Served (FCFS) Realizations</summary>

### First-Come-First-Served (FCFS) Simulations
<p align="center">
  <img src="images/Fig.8.FCFS - Results Table and Gantt Chart.png" alt="FCFS Processing Tables Graph Output Layout" width="850">
</p>
</details>

<details>
<summary>📂 View Shortest Job First (SJF) Realizations</summary>

### Shortest Job First (SJF) Simulations
<p align="center">
  <img src="images/Fig.9.SJF - Results Table and Gantt Chart.png" alt="SJF Computed Benchmarks Matrices Output Layout" width="850">
</p>
</details>

<details>
<summary>📂 View Shortest Remaining Time First (SRTF) Realizations</summary>

### Shortest Remaining Time First (SRTF) Simulations
<p align="center">
  <img src="images/Fig.10.SRTF - Results Table and Gantt Chart.png" alt="SRTF Computed Process Analytics Matrices View" width="850">
</p>
</details>

<details>
<summary>📂 View Round Robin (RR) Realizations & Time Quotas</summary>

### Round Robin (RR) Simulations
<p align="center">
  <img src="images/Fig.11.1Round Robin - Results Table and Gantt Chart; Time Quantum = 2.png" alt="Round Robin Processing Logs Data Metric Layout 1" width="480">
  <img src="images/Fig.11.2.Round Robin - Results Table and Gantt Chart; Time Quantum = 4.png" alt="Round Robin Processing Logs Data Metric Layout 2" width="480">
</p>
</details>

<details>
<summary>📂 View Priority Matrix Realizations</summary>

### Priority Matrix Simulations
<p align="center">
  <img src="images/Fig.12.Priority - Results Table and Gantt Chart.png" alt="Priority Schedulers Processing Evaluation Matrix Layout" width="850">
</p>
</details>

---

## 🛠️ Technology Stack Essentials

* **Presentation Layer:** Vanilla HTML5, CSS3 Grid layouts (Custom Glassmorphism design system), Native JavaScript DOM controllers.
* **Application Framework Middleware:** Python 3.8+, Flask routing layer.
* **Hardware Diagnostic Ingest Engine:** `psutil` kernel core tracking package hooks.

---

## ⚙️ Local Configuration & Deployment Steps

1. **Clone the code repository structures:**
   ```bash
   git clone https://github.com
   cd cpu-scheduler
   ```

2. **Initialize local virtual environments:**
   ```bash
   python -m venv venv
   # On Windows environments activation use:
   venv\Scripts\activate
   # On macOS or Linux environments activation use:
   source venv/bin/activate
   ```

3. **Install active software dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Boot up local application routes:**
   ```bash
   python app.py
   ```
   *Navigate to your local sandbox web environment url:* `http://127.0.0.1:5000`

---

## 📜 License

Distributed under the MIT License terms. See `LICENSE` inside root for comprehensive coverage clauses.
