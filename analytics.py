import datetime


# Habits Analytics
class Analytics:
    def __init__(self, habits):
        """ initialises the analytics object with a list of Habit objects """
        
        self.habits = habits
        
        
    def list_all_habits(self):
        """ returns the names of every currently tracked habit """
        
        return [habit.name for habit in self.habits]
        
        
    def list_habits_by_frequency(self, frequency):
        """ returns the names of every habit that has the frequency provided """
        
        return [habit.name for habit in self.habits if habit.frequency == frequency]
        
        
    def get_longest_streak_overall(self):
        """ returns the longest streak achieved across all habits """
        
        if not self.habits:
            return 0
        
        return max(habit.get_longest_streak() for habit in self.habits)
        
        
    def get_longest_streak_for_habit(self, name):
        """ returns the longest streak for the habit matching the name provided """
        
        for habit in self.habits:
            if habit.name == name:
                return habit.get_longest_streak()
            
        return 0
        
        
    def get_habit_with_longest_streak(self):
        """ returns the name of the habit that currently holds the longest streak record """
        
        if not self.habits:
            return None
        
        best_habit = max(self.habits, key = lambda habit: habit.get_longest_streak())
        
        if best_habit.get_longest_streak() == 0:
            return None
        
        return best_habit.name
        
        
    def get_current_streaks(self):
        """ returns a dictionary mapping each habit name to its currently active streak """
        
        streaks = {}
        
        for habit in self.habits:
            streaks[habit.name] = habit.get_current_streak()
            
        return streaks
        
        
    def get_struggled_habits_last_month(self):
        #works out for each habit how many periods were missed in the last 30 days
        """ returns a dictionary of habit name -> periods missed in the last 30 days, worst habit first """
        
        window_start = datetime.datetime.now() - datetime.timedelta(days = 30)
        struggled = {}
        
        for habit in self.habits:
            missed = 0
            created = habit.parse_timestamp(habit.created_at)
            
            for period in habit.get_broken_periods():
                period_start = created + habit.get_period_length() * period
                
                if period_start >= window_start:
                    missed += 1
                    
            if missed > 0:
                struggled[habit.name] = missed
                
        # sort so the most struggled habit comes first
        struggled = dict(sorted(struggled.items(), key = lambda item: item[1], reverse = True))
        
        return struggled
        
        
    def get_most_struggled_habit_last_month(self):
        """ returns the name of the single habit that was missed most often in the last 30 days """
        
        struggled = self.get_struggled_habits_last_month()
        
        if not struggled:
            return None
        
        return next(iter(struggled))
        
        
    def get_currently_broken_habits(self):
        """ returns the names of habits whose most recently elapsed period was missed """
        
        return [habit.name for habit in self.habits if habit.is_broken()]
        
        
    def get_completion_rate(self):
        """ returns a dictionary of habit name -> fraction of elapsed periods that were completed """
        
        rates = {}
        
        for habit in self.habits:
            elapsed = habit.get_period_index(datetime.datetime.now())
            
            if elapsed <= 0:
                rates[habit.name] = 1.0
                continue
            
            completed = len([period for period in habit.get_periods_completed() if period < elapsed])
            rates[habit.name] = completed / elapsed
            
        return rates
