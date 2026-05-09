from backend.db.sqlite_db import conn

def save_message(chat_id, role, content):

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO chats (chat_id, role, content)
        VALUES (?, ?, ?)
        """,
        (chat_id, role, content)
    )

    conn.commit()


def load_chat(chat_id):

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT role, content
        FROM chats
        WHERE chat_id=?
        """,
        (chat_id,)
    )

    return cursor.fetchall()