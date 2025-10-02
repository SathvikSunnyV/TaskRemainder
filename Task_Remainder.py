import json
import time
from datetime import datetime, timedelta
import schedule
import tkinter as tk
from tkinter import simpledialog
import threading

# Tasks storing file
TASKS_FILE = "tasks.json"

# Load tasks from JSON file
def load_tasks():
    try:
        with open(TASKS_FILE, 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        return []

# Save tasks to JSON file
def save_tasks(tasks):
    with open(TASKS_FILE, 'w') as file:
        json.dump(tasks, file, indent=4)

# Add a new task
def add_task(task_name, task_time):
    try:
        # Validate time format (HH:MM)
        datetime.strptime(task_time, '%H:%M')
        tasks = load_tasks()
        tasks.append({"name": task_name, "time": task_time})
        save_tasks(tasks)
        schedule_task(task_name, task_time)
        print(f"Task '{task_name}' scheduled for {task_time}")
    except ValueError:
        print("Invalid time format. Please use HH:MM (24-hour format)")

# Show pop-up notification with buttons
def notify_task(task_name):
    def mark_as_read():
        root.grab_release()  # Release the grab before closing
        root.destroy()

    def snooze_task():
        minutes = simpledialog.askinteger("Snooze", "Snooze for how many minutes?", parent=root, minvalue=1)
        if minutes:
            root.grab_release()  # Release the grab before closing
            root.destroy()
            # Schedule a one-time notification for the snoozed time
            snooze_seconds = minutes * 60
            threading.Timer(snooze_seconds, notify_task, args=(task_name,)).start()
            new_time = datetime.now() + timedelta(minutes=minutes)
            new_time_str = new_time.strftime("%H:%M")
            print(f"Task '{task_name}' snoozed for {minutes} minutes until {new_time_str}")

    root = tk.Tk()
    root.title("Task Reminder")
    root.attributes("-fullscreen", True)  # Make the window fullscreen
    root.attributes("-topmost", True)  # Keep window on top
    root.grab_set()  # Capture all input, blocking other windows
    root.configure(bg="black")  # Dark background to emphasize the notification

    # Center the content
    container = tk.Frame(root, bg="black")
    container.place(relx=0.5, rely=0.5, anchor="center")

    label = tk.Label(container, text=f"It's time to: {task_name}", wraplength=500, font=("Arial", 16), fg="white", bg="black")
    label.pack(pady=20)

    button_frame = tk.Frame(container, bg="black")
    button_frame.pack(pady=20)

    read_button = tk.Button(button_frame, text="Mark as Read", command=mark_as_read, font=("Arial", 12), width=15)
    read_button.pack(side=tk.LEFT, padx=20)

    snooze_button = tk.Button(button_frame, text="Snooze For", command=snooze_task, font=("Arial", 12), width=15)
    snooze_button.pack(side=tk.LEFT, padx=20)

    root.mainloop()

# Schedule a task
def schedule_task(task_name, task_time):
    schedule.every().day.at(task_time).do(notify_task, task_name=task_name)

# Run the scheduler in a separate thread
def run_scheduler():
    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute

# Load and schedule existing tasks
def initialize_tasks():
    tasks = load_tasks()
    for task in tasks:
        schedule_task(task["name"], task["time"])

# Main program
def main():
    # Start scheduler in a separate thread
    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()

    # Initialize existing tasks
    initialize_tasks()

    while True:
        print("\nTask Manager")
        print("1. Add Task")
        print("2. View Tasks")
        print("3. Exit")
        choice = input("Enter your choice: ")

        if choice == "1":
            task_name = input("Enter task name: ")
            task_time = input("Enter task time (HH:MM, 24-hour format): ")
            add_task(task_name, task_time)
        elif choice == "2":
            tasks = load_tasks()
            if tasks:
                print("\nScheduled Tasks:")
                for task in tasks:
                    print(f"- {task['name']} at {task['time']}")
            else:
                print("\nNo tasks scheduled.")
        elif choice == "3":
            print("Exiting Task Manager.")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()