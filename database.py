
import sqlite3

DATABASE_NAME = "study_assistant.db"


def create_database():
    connection = sqlite3.connect(DATABASE_NAME)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def save_chat(question, answer):
    connection = sqlite3.connect(DATABASE_NAME)

    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO chat_history (question, answer) VALUES (?, ?)",
        (question, answer)
    )

    connection.commit()
    connection.close()


def get_chat_history():
    connection = sqlite3.connect(DATABASE_NAME)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT question, answer, created_at
        FROM chat_history
        ORDER BY id DESC
    """)

    records = cursor.fetchall()

    connection.close()

    return records
def delete_chat_history():
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()
    cursor.execute("DELETE FROM chat_history")
    connection.commit()
    connection.close()
