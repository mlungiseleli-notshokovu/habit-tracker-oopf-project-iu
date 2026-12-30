import sqlite3 as sql
import ast

from habit import Habit


# Habits Storage
class StorageDB:
    def __init__(self, name = "", frequency = "", complete_status = []):
        """ initialises a database connection """
        #initialise database connection
        self.conn = sql.connect('habits.db')
        self.conn.row_factory = sql.Row  # Enables dict conversion
        self.cursor = self.conn.cursor()
        self.create_table()
        
    def create_table(self):
        #creates a table in the db to store habits
        """ creates a table called habits from the database """
        
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS habits
                            (habit_id INTEGER PRIMARY KEY AUTOINCREMENT,
                             name TEXT,
                             frequency TEXT,
                             created_at TEXT,
                             complete_status TEXT)''')
        
        
    def create_habit(self, habit):
        """ saves a new habit into the database """
        
        # Storing the records that will be added to the database
        record = (habit.name, habit.frequency, habit.created_at, str(habit.complete_status))
        
        with self.conn:
            self.cursor.execute("INSERT INTO habits (name, frequency, created_at, complete_status) VALUES (?, ?, ?, ?)", record)
            
        habit.habit_id = self.cursor.lastrowid
        
        return habit
            
            
    def delete_habit(self, name):
        """ deletes an existing habit from the database """
        
        self.cursor.execute("DELETE FROM habits WHERE name = ?", (name,))
        self.conn.commit()
        
    def delete_all_habits(self):
        """Deletes all habits from the database."""
        self.cursor.execute("DELETE FROM habits")
        self.conn.commit()
    
    def update_habit(self, habit):
        """ updates an existing habit from the database"""
        
        self.cursor.execute("UPDATE habits SET complete_status = ? WHERE name = ?", (str(habit.complete_status), habit.name))
        self.conn.commit()
        
    def list_habits(self):
        """ list all habits stored in the database """
        
        self.cursor.execute("SELECT * FROM habits")
        
        #return list(self.cursor.fetchall())
        return [dict(row) for row in self.cursor.fetchall()]
        
    def list_habits_by_frequency(self, frequency):
        """ list all habits from the database based on the frequency provided """
        
        self.cursor.execute("SELECT * FROM habits WHERE frequency = ?", (frequency,))
        
        habits_list = [dict(row) for row in self.cursor.fetchall()]
        
        return habits_list
        
    def get_habit_by_name(self, name):
        """ retrieves a single habit from the database by name, as a Habit object """
        
        self.cursor.execute("SELECT * FROM habits WHERE name = ?", (name,))
        row = self.cursor.fetchone()
        
        if row is None:
            return None
        
        return self.row_to_habit(dict(row))
        
    def get_all_habits(self):
        """ returns every habit stored in the database, as a list of Habit objects """
        
        return [self.row_to_habit(row) for row in self.list_habits()]
        
    def row_to_habit(self, row):
        #converts a dict row coming back from the database into a Habit object
        """ turns a database row into a Habit object """
        
        habit = Habit(name = row["name"],
                       frequency = row["frequency"],
                       complete_status = ast.literal_eval(row["complete_status"]),
                       created_at = row["created_at"],
                       habit_id = row["habit_id"])
        
        return habit
        
    def close(self):
        """ closes the database connection """
        
        self.conn.close()
