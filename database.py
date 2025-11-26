import sqlite3

class TaskDatabase:
    def __init__(self, db_file):
        self.connection = sqlite3.connect(db_file)
        self.create_tables()

    def create_tables(self):
        cursor = self.connection.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                description TEXT NOT NULL,
                status TEXT DEFAULT 'Pending',
                due_date TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.connection.commit()

    def insert_task(self, description):
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO tasks (description) VALUES (?)
        ''', (description,))
        self.connection.commit()

    def get_all_tasks(self):
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT id, description, status, due_date, created_at, updated_at FROM tasks
        ''')
        return cursor.fetchall()

    def get_tasks_by_status(self, status):
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT id, description, status, due_date, created_at, updated_at FROM tasks WHERE status = ?
        ''', (status,))
        return cursor.fetchall()

    def update_task_status(self, task_id, status):
        cursor = self.connection.cursor()
        cursor.execute('''
            UPDATE tasks SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?
        ''', (status, task_id))
        self.connection.commit()

    def update_task_due_date(self, task_id, due_date):
        cursor = self.connection.cursor()
        cursor.execute('''
            UPDATE tasks SET due_date = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?
        ''', (due_date, task_id))
        self.connection.commit()

    def update_task_description(self, task_id, description):
        cursor = self.connection.cursor()
        cursor.execute('''
            UPDATE tasks SET description = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?
        ''', (description, task_id))
        self.connection.commit()

    def delete_task(self, task_id):
        cursor = self.connection.cursor()
        cursor.execute('''
            DELETE FROM tasks WHERE id = ?
        ''', (task_id,))
        self.connection.commit()

    def close(self):
        self.connection.close()
