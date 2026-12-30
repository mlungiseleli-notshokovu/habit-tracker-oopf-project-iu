#Important packages
import argparse
import sys

#imported the Classes to be called when the user interacts with the application
from habit import Habit
from storage import StorageDB
from analytics import Analytics
from sample_data import seed_database


# Habit Tracker CLI
def cmd_seed(args):
    """ loads the 5 predefined sample habits with 4 weeks of history """
    
    db = StorageDB()
    seed_database(db)
    db.close()
    
    print("Database seeded with 5 predefined habits and 4 weeks of history.")
    
    
def cmd_create(args):
    """ defines a new habit and saves it to the database """
    
    db = StorageDB()
    
    if db.get_habit_by_name(args.name) is not None:
        print(f"A habit named {args.name!r} already exists.")
        db.close()
        return
    
    habit = Habit(name = args.name, frequency = args.frequency)
    db.create_habit(habit)
    db.close()
    
    print(f"Created habit {args.name!r} ({args.frequency}).")
    
    
def cmd_checkoff(args):
    """ checks off a habit right now """
    
    db = StorageDB()
    habit = db.get_habit_by_name(args.name)
    
    if habit is None:
        print(f"No such habit: {args.name!r}")
        db.close()
        return
    
    habit.check_off()
    db.update_habit(habit)
    db.close()
    
    print(f"Checked off {args.name!r}.")
    
    
def cmd_delete(args):
    """ deletes a habit from the database """
    
    db = StorageDB()
    db.delete_habit(args.name)
    db.close()
    
    print(f"Deleted habit {args.name!r}.")
    
    
def cmd_list(args):
    """ lists habits, optionally filtered by frequency """
    
    db = StorageDB()
    habits = db.get_all_habits()
    db.close()
    
    analytics = Analytics(habits)
    
    if args.daily:
        names = analytics.list_habits_by_frequency("daily")
    elif args.weekly:
        names = analytics.list_habits_by_frequency("weekly")
    else:
        names = analytics.list_all_habits()
        
    if not names:
        print("No habits found.")
        return
    
    for name in names:
        print(f"  - {name}")
        
        
def cmd_streak(args):
    """ prints the longest streak for one habit """
    
    db = StorageDB()
    habits = db.get_all_habits()
    db.close()
    
    analytics = Analytics(habits)
    length = analytics.get_longest_streak_for_habit(args.name)
    
    print(f"Longest streak for {args.name!r}: {length} period(s).")
    
    
def cmd_longest(args):
    """ prints the longest streak across all habits """
    
    db = StorageDB()
    habits = db.get_all_habits()
    db.close()
    
    analytics = Analytics(habits)
    length = analytics.get_longest_streak_overall()
    holder = analytics.get_habit_with_longest_streak()
    
    print(f"Longest streak overall: {length} period(s) ({holder}).")
    
    
def cmd_struggled(args):
    """ prints the habits struggled with most in the last 30 days """
    
    db = StorageDB()
    habits = db.get_all_habits()
    db.close()
    
    analytics = Analytics(habits)
    struggled = analytics.get_struggled_habits_last_month()
    
    if not struggled:
        print("No missed periods in the last 30 days. Great job!")
        return
    
    print("Habits struggled with in the last 30 days (most missed first):")
    
    for name, missed in struggled.items():
        print(f"  - {name}: {missed} missed period(s)")
        
        
def cmd_status(args):
    """ prints a full analytics overview """
    
    db = StorageDB()
    habits = db.get_all_habits()
    db.close()
    
    if not habits:
        print("No habits defined yet. Try `python cli.py seed` to get started.")
        return
    
    analytics = Analytics(habits)
    
    print("=== Habit Tracker Status ===\n")
    print("All habits:", ", ".join(analytics.list_all_habits()) or "-")
    print("Daily habits:", ", ".join(analytics.list_habits_by_frequency("daily")) or "-")
    print("Weekly habits:", ", ".join(analytics.list_habits_by_frequency("weekly")) or "-")
    print()
    print(f"Longest streak overall: {analytics.get_longest_streak_overall()} "
          f"({analytics.get_habit_with_longest_streak()})")
    print("Current streaks:")
    
    for name, streak in analytics.get_current_streaks().items():
        print(f"  - {name}: {streak}")
        
    print("Currently broken (missed last period):",
          ", ".join(analytics.get_currently_broken_habits()) or "none")
    print()
    
    struggled = analytics.get_struggled_habits_last_month()
    print("Struggled most in the last 30 days:",
          ", ".join(f"{name} ({missed} missed)" for name, missed in struggled.items()) or "none")
    
    
def build_parser():
    #sets up the argparse subcommands
    """ builds the CLI argument parser """
    
    parser = argparse.ArgumentParser(description = "Habit Tracker CLI")
    sub = parser.add_subparsers(dest = "command", required = True)
    
    sub.add_parser("seed", help = "Load 5 sample habits with 4 weeks of history").set_defaults(func = cmd_seed)
    
    p = sub.add_parser("create", help = "Define a new habit")
    p.add_argument("name")
    p.add_argument("frequency", choices = ["daily", "weekly"])
    p.set_defaults(func = cmd_create)
    
    p = sub.add_parser("checkoff", help = "Check off a habit right now")
    p.add_argument("name")
    p.set_defaults(func = cmd_checkoff)
    
    p = sub.add_parser("delete", help = "Delete a habit")
    p.add_argument("name")
    p.set_defaults(func = cmd_delete)
    
    p = sub.add_parser("list", help = "List habits")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--daily", action = "store_true")
    group.add_argument("--weekly", action = "store_true")
    p.set_defaults(func = cmd_list)
    
    p = sub.add_parser("streak", help = "Longest streak for one habit")
    p.add_argument("name")
    p.set_defaults(func = cmd_streak)
    
    sub.add_parser("longest", help = "Longest streak across all habits").set_defaults(func = cmd_longest)
    sub.add_parser("struggled", help = "Habits struggled with in the last 30 days").set_defaults(func = cmd_struggled)
    sub.add_parser("status", help = "Full analytics overview").set_defaults(func = cmd_status)
    
    return parser
    
    
def main(argv = None):
    """ entry point for the CLI """
    
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)
    
    
if __name__ == "__main__":
    main(sys.argv[1:])
