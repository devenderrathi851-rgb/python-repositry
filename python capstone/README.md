# Integrated Python-Based Productivity Management System

A beginner-friendly desktop capstone application for managing tasks and analyzing productivity.

## Features
- Add, view, search, update, delete tasks
- Categories, priority, deadlines and status
- CSV file storage (persists after closing the app)
- Dashboard counters and completion percentage
- Pandas-powered summary
- Matplotlib charts (task status and completed tasks by category)
- CSV report export
- Input validation and exception handling

## Requirements
- Python 3.9+
- pandas
- matplotlib
- Tkinter (included with most standard Python installations)

## Setup and Run
1. Install Python from https://www.python.org/downloads/ (ensure Python is added to PATH).
2. Open terminal/Command Prompt in this folder.
3. Install libraries:
   `python -m pip install -r requirements.txt`
4. Run:
   `python main.py`

## How to use
- Fill task name, category, priority, deadline and status, then click **Add Task**.
- Select a row to edit, mark complete or delete.
- Search tasks by title, category or status.
- Click **Productivity Analysis & Charts** for metrics and charts.
- Click **Export Task Report** to create a CSV summary in `reports/`.

## Data
The application creates `tasks.csv` automatically in its working folder. Keep this file to preserve records.

## Project Phases
1. Planning: fields, categories, priorities, CSV storage and workflow.
2. Implementation: CRUD, search and CSV persistence.
3. Analysis: Pandas metrics and Matplotlib charts.
4. Testing: invalid dates, empty title, missing task selection, no-data case.
5. Final report: screenshots, demonstration and documentation.

## Limitations / Future Scope
- No user login or cloud synchronization.
- Future features could include reminders, calendar integration, weekly trend analysis and PDF report export.
