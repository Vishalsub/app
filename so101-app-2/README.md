<!--
 README.md

 This repository contains a proof‑of‑concept control suite for the SO‑101
 robotic arms.  It is designed to run on Windows and provides a
 glass‑morphism user interface built with PySide6.  The backend relies on
 worker threads to handle long‑running tasks and uses message queues to
 communicate between the UI and services without blocking the main thread.

 See the LeRobot documentation for detailed instructions on training
 and using the SO‑101 robot【365695125289074†L92-L146】.  The installation page
 explains how to set up a Python environment and install the `lerobot`
 package【734179264411606†L93-L156】.
-->

# SO‑101 Control Suite

Welcome to the **SO‑101 Control Suite**, a Windows‑first application for
working with the SO‑101 robot arm using the [LeRobot](https://huggingface.co/docs/lerobot/en/getting_started_real_world_robot)
framework.  This project focuses on ease of use: plug your robot in,
click **Start Automation**, and the app will detect devices, record a
dataset, train a model, and take control without ever freezing the UI.

## Features

* **Glassmorphism UI** – A modern interface with semi‑transparent panels,
  soft shadows and a prominently placed CEVA logo.  The UI is built
  with PySide6 and never blocks the main thread.
* **One‑Button Automation** – Detect devices, calibrate if necessary,
  record a dataset, train a policy and launch the controller in a
  single flow.  Failures are handled gracefully with retries and clear
  error messages.
* **Concurrent Services** – All heavy tasks run in dedicated worker
  threads or subprocesses.  A `Dispatcher` mediates commands from the UI
  to services and relays status events back via thread‑safe queues.
* **Robustness** – A watchdog monitors worker heartbeats and restarts
  them automatically.  Structured logs are written to the `data/runs`
  directory for auditability.

## Getting Started

### Prerequisites

* Windows 10 or 11
* [Anaconda/Miniconda](https://docs.anaconda.com/anaconda/install/windows/)
* A supported GPU for training (optional but recommended)

### Installation

1. **Create a Python environment**: LeRobot currently recommends Python 3.10
   and a conda environment.  Create and activate an environment named
   `so101` (feel free to change the name)【734179264411606†L94-L107】:

   ```bash
   conda create -n so101 python=3.12 -y
   conda activate so101
   ```

2. **Install PyTorch**:  Choose a CUDA build that matches your GPU and
   driver.  See the [PyTorch installation guide](https://pytorch.org/get-started/locally/) for the exact command.

3. **Install dependencies**:  Install the packages listed in
   `requirements.txt`:

   ```bash
   pip install -r requirements.txt
   ```

4. **Install LeRobot**:  Follow the LeRobot installation instructions.
   You can install the core library from PyPI with `pip install lerobot`,
   or clone the repo and use the editable install【734179264411606†L130-L154】.

5. **Run the App**:

   ```bash
   python -m app.main
   ```

## Repository Layout

```
so101-app/
├─ assets/
│  ├─ CEVA_Logo_Blue_HR.jpg  # company logo used in the UI
│  └─ icons/                 # placeholder for additional icons
├─ data/
│  ├─ users.json             # user accounts and preferences (future work)
│  └─ runs/                  # logs, model checkpoints and artifacts
├─ app/
│  ├─ ui/
│  │  ├─ main_window.py      # high‑level UI composition and event loop
│  │  ├─ glass_card.py       # reusable glass panel widget
│  │  └─ styles.qss          # QSS stylesheet for the application
│  ├─ services/
│  │  ├─ dispatcher.py       # command/event queues and dataclasses
│  │  ├─ device_service.py   # detect COM ports and cameras
│  │  ├─ dataset_service.py  # record/replay datasets via LeRobot
│  │  ├─ training_service.py # start model training jobs
│  │  ├─ control_service.py  # teleop/follower control of the robot
│  │  └─ base_worker.py      # shared threading logic for services
│  ├─ config.py              # configuration constants and helpers
│  └─ main.py                # application entry point
├─ requirements.txt
├─ README.md (this file)
└─ build_win.ps1             # helper script to build a Windows executable
```

## Concurrency and Architecture

Heavy operations like device scanning, dataset recording, model
training and robot control run in background threads.  The UI polls
events on a timer and remains responsive.  The `Dispatcher` module
provides thread‑safe queues and simple `Command` and `Event`
dataclasses.  Each service inherits from `BaseWorker`, which defines
a common loop, heartbeat and error handling.  See the `services/`
modules for details.

## Future Work

This prototype lays the groundwork for a production control suite, but
there are many enhancements to explore: better live blur for Windows
11, a model zoo picker, multi‑robot orchestration and remote
monitoring.  Contributions are welcome!