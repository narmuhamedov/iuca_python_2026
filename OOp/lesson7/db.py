import sqlite3

with sqlite3.connect("app.db") as conn:
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(""" 
        CREATE TABLE IF NOT EXISTS task (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            done INTEGER DEFAULT 0
        )
""")

    # cursor.execute("INSERT INTO task (title, done) VALUES (?, ?)",('Учить Питон', 0),)

    # tasks_list = [
    #     ('Написать код', 0),
    #     ('Поступить в универ', 1),
    # ]

    # cursor.executemany("INSERT INTO task (title, done) VALUES (?, ?)", tasks_list)


    cursor.execute("SELECT id, title, done FROM task WHERE done = ?", (1,))
    rows = cursor.fetchall()

    for row in rows:
        print(f'{row['id']} {row['title']} {row['done']}')


    cursor.execute("UPDATE task SET title = ? WHERE id = ?", ('Учить C++', '4'))


    cursor.execute(
        "DELETE FROM task WHERE id = ?", (5,),
    )