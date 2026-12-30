import datetime

from habit import Habit
from storage import StorageDB

Test_Days = 28  # exactly 4 weeks


# Sample Data
def build_sample_habits():
    """ builds 5 predefined habits with 4 weeks of pre-filled tracking data """
    
    now = datetime.datetime.now()
    start = now - datetime.timedelta(days = Test_Days)
    
    # name, frequency, list of missed period indices
    habits_spec = [
        ("Drink water", "daily", {5, 13}),
        ("Meditate", "daily", {2, 9, 10, 21}),
        ("Read", "daily", set()),
        ("Exercise", "daily", {0, 1, 6, 7, 14, 20, 27}),
        ("Clean apartment", "weekly", {1}),
    ]
    
    habits = []
    
    for name, frequency, missed_periods in habits_spec:
        habit = Habit(name = name, frequency = frequency, created_at = str(start))
        
        if frequency == "daily":
            n_periods = Test_Days
            step = datetime.timedelta(days = 1)
        else:
            n_periods = Test_Days // 7
            step = datetime.timedelta(weeks = 1)
            
        for period in range(n_periods):
            if period not in missed_periods:
                moment = start + step * period + datetime.timedelta(hours = 8)
                habit.complete_status.append(str(moment))
                
        habits.append(habit)
        
    return habits
    
    
def seed_database(db):
    """ inserts the 5 sample habits into the database, skipping any that already exist """
    
    for habit in build_sample_habits():
        if db.get_habit_by_name(habit.name) is None:
            db.create_habit(habit)
            
            
if __name__ == "__main__":
    db = StorageDB()
    seed_database(db)
    
    print("Seeded database with 5 sample habits and 28 days of history:")
    
    for habit in db.get_all_habits():
        print(f"  - {habit.name} ({habit.frequency}): "
              f"{len(habit.complete_status)} check-offs, "
              f"longest streak = {habit.get_longest_streak()}")
        
    db.close()
