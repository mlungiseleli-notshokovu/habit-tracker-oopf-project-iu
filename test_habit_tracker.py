import os
import datetime
import tempfile
import unittest

from habit import Habit
from storage import StorageDB
from analytics import Analytics
from sample_data import build_sample_habits


# Habit Model Tests
class TestHabit(unittest.TestCase):
    def setUp(self):
        self.start = datetime.datetime(2026, 1, 1, 8, 0, 0)
        
    def test_check_off_adds_completion(self):
        habit = Habit(name = "Test", frequency = "daily", created_at = str(self.start))
        habit.check_off()
        
        self.assertEqual(len(habit.complete_status), 1)
        
    def test_longest_streak_daily_no_gaps(self):
        habit = Habit(name = "Daily", frequency = "daily", created_at = str(self.start))
        
        for day in range(14):
            moment = self.start + datetime.timedelta(days = day)
            habit.complete_status.append(str(moment))
            
        self.assertEqual(habit.get_longest_streak(), 14)
        
    def test_longest_streak_daily_with_gap(self):
        habit = Habit(name = "Daily", frequency = "daily", created_at = str(self.start))
        
        for day in list(range(5)) + list(range(8, 15)):  # gap on days 5, 6, 7
            moment = self.start + datetime.timedelta(days = day)
            habit.complete_status.append(str(moment))
            
        self.assertEqual(habit.get_longest_streak(), 7)
        
    def test_longest_streak_weekly(self):
        habit = Habit(name = "Weekly", frequency = "weekly", created_at = str(self.start))
        
        for week in range(6):
            moment = self.start + datetime.timedelta(weeks = week)
            habit.complete_status.append(str(moment))
            
        self.assertEqual(habit.get_longest_streak(), 6)
        
    def test_longest_streak_empty(self):
        habit = Habit(name = "Empty", frequency = "daily", created_at = str(self.start))
        
        self.assertEqual(habit.get_longest_streak(), 0)
        
    def test_multiple_checkoffs_same_period_count_once(self):
        habit = Habit(name = "Daily", frequency = "daily", created_at = str(self.start))
        
        habit.complete_status.append(str(self.start))
        habit.complete_status.append(str(self.start + datetime.timedelta(hours = 2)))
        habit.complete_status.append(str(self.start + datetime.timedelta(hours = 5)))
        
        self.assertEqual(habit.get_longest_streak(), 1)
        self.assertEqual(len(habit.complete_status), 3)
        
    def test_broken_periods(self):
        habit = Habit(name = "Daily", frequency = "daily", created_at = str(self.start))
        
        for day in [0, 1, 3, 4]:  # day 2 missed
            moment = self.start + datetime.timedelta(days = day)
            habit.complete_status.append(str(moment))
            
        # pretend "now" is day 5, so day 4 is the last fully elapsed period
        habit.created_at = str(self.start)
        broken = [period for period in habit.get_broken_periods() if period <= 4]
        
        self.assertIn(2, broken)


# Storage Tests
class TestStorageDB(unittest.TestCase):
    def setUp(self):
        # StorageDB always opens 'habits.db' in the current directory, so
        # each test runs inside its own throwaway directory to avoid
        # touching (or being polluted by) the real database
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.old_cwd = os.getcwd()
        os.chdir(self.tmp_dir.name)
        
        self.db = StorageDB()
        
    def tearDown(self):
        self.db.close()
        os.chdir(self.old_cwd)
        self.tmp_dir.cleanup()
            
    def test_create_and_retrieve_habit(self):
        habit = Habit(name = "Read", frequency = "daily")
        habit.check_off()
        self.db.create_habit(habit)
        
        fetched = self.db.get_habit_by_name("Read")
        
        self.assertIsNotNone(fetched)
        self.assertEqual(fetched.name, "Read")
        self.assertEqual(len(fetched.complete_status), 1)
        
    def test_update_habit_persists(self):
        habit = Habit(name = "Meditate", frequency = "daily")
        self.db.create_habit(habit)
        
        habit.check_off()
        self.db.update_habit(habit)
        
        fetched = self.db.get_habit_by_name("Meditate")
        self.assertEqual(len(fetched.complete_status), 1)
        
    def test_delete_habit(self):
        habit = Habit(name = "Gym", frequency = "weekly")
        self.db.create_habit(habit)
        self.db.delete_habit("Gym")
        
        self.assertIsNone(self.db.get_habit_by_name("Gym"))
        
    def test_list_habits_returns_all(self):
        for name in ["A", "B", "C"]:
            self.db.create_habit(Habit(name = name, frequency = "daily"))
            
        names = {habit["name"] for habit in self.db.list_habits()}
        self.assertEqual(names, {"A", "B", "C"})


# Analytics Tests, using the 4-week sample data as a fixed-point reference
class TestAnalytics(unittest.TestCase):
    def setUp(self):
        self.habits = build_sample_habits()
        self.analytics = Analytics(self.habits)
        
    def test_list_all_habits(self):
        names = self.analytics.list_all_habits()
        
        self.assertEqual(
            set(names),
            {"Drink water", "Meditate", "Read", "Exercise", "Clean apartment"}
        )
        
    def test_daily_and_weekly_habits(self):
        self.assertEqual(len(self.analytics.list_habits_by_frequency("daily")), 4)
        self.assertEqual(self.analytics.list_habits_by_frequency("weekly"), ["Clean apartment"])
        
    def test_longest_streak_for_perfect_habit(self):
        # "Read" was never missed over the 28 simulated days
        self.assertEqual(self.analytics.get_longest_streak_for_habit("Read"), 28)
        
    def test_longest_streak_overall(self):
        self.assertEqual(self.analytics.get_longest_streak_overall(), 28)
        self.assertEqual(self.analytics.get_habit_with_longest_streak(), "Read")
        
    def test_struggled_habits_last_month(self):
        struggled = self.analytics.get_struggled_habits_last_month()
        
        # "Exercise" missed the most days (7) among the sample habits
        self.assertEqual(self.analytics.get_most_struggled_habit_last_month(), "Exercise")
        self.assertEqual(struggled["Exercise"], 7)
        
    def test_currently_broken_habits(self):
        broken = self.analytics.get_currently_broken_habits()
        
        self.assertIn("Exercise", broken)
        self.assertNotIn("Read", broken)


if __name__ == "__main__":
    unittest.main()
