import datetime


# Habit Object
class Habit:
    def __init__(self, name = "", frequency = "", complete_status = None, created_at = None, habit_id = None):
        """ initialises a habit object """
        
        self.name = name
        self.frequency = frequency
        self.complete_status = complete_status if complete_status is not None else []
        self.created_at = created_at if created_at is not None else str(datetime.datetime.now())
        self.habit_id = habit_id
        
        
    def check_off(self):
        """ marks the habit as complete right now by adding a timestamp to complete_status """
        
        self.complete_status.append(str(datetime.datetime.now()))
        
        
    def get_period_length(self):
        #returns how many days are in one period, based on the frequency
        """ returns the length of one period as a timedelta """
        
        if self.frequency == "daily":
            return datetime.timedelta(days = 1)
        elif self.frequency == "weekly":
            return datetime.timedelta(weeks = 1)
        else:
            raise ValueError("frequency must be 'daily' or 'weekly'")
        
        
    def parse_timestamp(self, timestamp):
        #str(datetime) drops the microseconds part when it's zero, so try both formats
        """ parses a timestamp string produced by str(datetime.datetime) back into a datetime """
        
        try:
            return datetime.datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S.%f")
        except ValueError:
            return datetime.datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
        
        
    def get_period_index(self, moment):
        """ maps a timestamp to a period index, counted from created_at """
        
        created = self.parse_timestamp(self.created_at)
        delta = moment - created
        
        return delta.days // self.get_period_length().days
        
        
    def get_periods_completed(self):
        """ returns the sorted list of period indices in which the habit was completed at least once """
        
        periods = set()
        
        for timestamp in self.complete_status:
            moment = self.parse_timestamp(timestamp)
            periods.add(self.get_period_index(moment))
            
        return sorted(periods)
        
        
    def get_longest_streak(self):
        """ returns the longest run of consecutive periods in which the habit was completed """
        
        periods = self.get_periods_completed()
        
        if not periods:
            return 0
        
        longest = 1
        current = 1
        
        for i in range(1, len(periods)):
            if periods[i] == periods[i - 1] + 1:
                current += 1
                longest = max(longest, current)
            else:
                current = 1
                
        return longest
        
        
    def get_current_streak(self):
        """ returns the length of the streak that is still active as of now """
        
        periods = set(self.get_periods_completed())
        
        if not periods:
            return 0
        
        now_period = self.get_period_index(datetime.datetime.now())
        
        # the current, still open period doesn't have to be completed yet for the streak to be alive
        start = now_period if now_period in periods else now_period - 1
        
        streak = 0
        period = start
        
        while period in periods:
            streak += 1
            period -= 1
            
        return streak
        
        
    def get_broken_periods(self):
        """ returns a list of past, fully elapsed periods in which the habit was not completed """
        
        last_full_period = self.get_period_index(datetime.datetime.now()) - 1
        completed = set(self.get_periods_completed())
        
        return [period for period in range(0, last_full_period + 1) if period not in completed]
        
        
    def is_broken(self):
        """ returns True if the most recently elapsed period was missed """
        
        last_full_period = self.get_period_index(datetime.datetime.now()) - 1
        
        if last_full_period < 0:
            return False
        
        return last_full_period not in set(self.get_periods_completed())
