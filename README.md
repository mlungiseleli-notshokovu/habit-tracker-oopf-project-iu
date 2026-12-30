# Habit Tracker | Python CLI Application

Habit Tracker is a Python-based command-line application that helps users create, manage, and track daily or weekly habits. It provides insights into habit consistency through streak calculations, completion tracking, and performance analytics.

## Key Features

- **Habit Management:** Create, view, and delete habits.
- **Daily & Weekly Tracking:** Track habits based on their frequency.
- **Habit Check-Off:** Record completed habits with timestamps.
- **Streak Tracking:** Monitor current and longest streaks.
- **Performance Analytics:** Identify missed habits and track completion rates.
- **SQLite Storage:** Save habit data permanently.
- **Predefined Habits:** Load 5 sample habits with 4 weeks of history.
- **Status Dashboard:** View an overview of habit performance.

## System Architecture

The application follows a modular, object-oriented design with four main components:

| Component | Description |
|---|---|
| **Habit** | Manages habit details, completions, and streak calculations. |
| **StorageDB** | Handles SQLite database operations and data persistence. |
| **Analytics** | Analyses habit performance, streaks, and missed periods. |
| **CLI** | Allows users to interact with the application through terminal commands. |

**Technologies:** Python, SQLite, argparse, and datetime.

## Installation

**1. Clone the repository**

Clone the project using its GitHub repository URL.

**2. Open the project folder**

Navigate to the downloaded project directory using your terminal.

**3. Run the application**

Ensure Python 3 is installed, then use the commands below.

## Usage

| Command | Description |
|---|---|
| `python cli.py seed` | Load 5 predefined habits. |
| `python cli.py create Exercise daily` | Create a daily habit. |
| `python cli.py checkoff Exercise` | Mark a habit as completed. |
| `python cli.py list` | Display all habits. |
| `python cli.py list --daily` | Display daily habits. |
| `python cli.py list --weekly` | Display weekly habits. |
| `python cli.py streak Exercise` | View a habit's longest streak. |
| `python cli.py longest` | View the longest overall streak. |
| `python cli.py struggled` | Identify frequently missed habits. |
| `python cli.py status` | Display the analytics overview. |
| `python cli.py delete Exercise` | Delete a habit. |

## Summary

Habit Tracker provides a simple way to build consistency, monitor progress, and understand personal habits through data-driven insights.
