import json
import sqlite3


def read_books(file_name: str) -> list:
    """讀取 file_name 指定的 JSON 檔案，回傳書籍資料串列。"""
    # JSON 陣列會轉為 list，陣列中的物件會轉為 dict。
    with open(file_name, 'r', encoding='utf-8') as file:
        return json.load(file)


def write_books(books: list, file_name: str) -> None:
    """將書籍資料 books 寫入 file_name 指定的 JSON 檔案；無回傳值。"""
    # 保留中文並縮排，讓匯出的 JSON 容易閱讀。
    with open(file_name, 'w', encoding='utf-8') as file:
        json.dump(books, file, ensure_ascii=False, indent=4)


def search_books(conn: sqlite3.Connection, keyword: str) -> list:
    """查詢 conn 中書名符合 keyword 的書籍，依新增順序回傳。"""
    return conn.execute(
        'SELECT id, title, author, price, borrowed FROM books '
        'WHERE title LIKE ? ORDER BY seq', (f'%{keyword}%',)
    ).fetchall()


def show_books(books: list) -> None:
    """顯示書籍資料 books；books 為空時顯示提示，無回傳值。"""
    if not books:
        print('目前沒有書籍資料。')
        return

    print('編號  書籍編號  書名  作者  價格  狀態')
    # 從 1 開始編號，並用條件表達式決定借閱狀態。
    for number, book in enumerate(books, 1):
        status = '已借出' if book['borrowed'] else '可借閱'
        print(f'{number:>4}  {book["id"]}  {book["title"]}  '
              f'{book["author"]}  {book["price"]:>7,}  {status}')


def create_database(file_name: str) -> sqlite3.Connection:
    """連接 file_name 指定的資料庫並建立書籍表，回傳連線。"""
    conn = sqlite3.connect(file_name)
    try:
        conn.row_factory = sqlite3.Row
        conn.execute('''
            CREATE TABLE IF NOT EXISTS books (
                seq INTEGER PRIMARY KEY AUTOINCREMENT,
                id TEXT NOT NULL UNIQUE,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                price INTEGER NOT NULL CHECK (price > 0),
                borrowed INTEGER NOT NULL DEFAULT 0
                    CHECK (borrowed IN (0, 1))
            )
        ''')
        conn.commit()
    except sqlite3.Error:
        conn.close()
        raise
    return conn


def import_initial_books(conn: sqlite3.Connection, file_name: str) -> None:
    """若 conn 的書籍表為空，匯入 file_name 的 JSON 資料。"""
    count = conn.execute('SELECT COUNT(*) FROM books').fetchone()[0]
    if count != 0:
        return
    try:
        books = read_books(file_name)
        if not isinstance(books, list):
            raise ValueError('初始資料必須為串列')
        for book in books:
            if not isinstance(book, dict):
                raise ValueError('書籍資料必須為字典')
            for key in ('id', 'title', 'author'):
                if not isinstance(book[key], str) or not book[key].strip():
                    raise ValueError('文字欄位不可空白')
            if type(book['price']) is not int or book['price'] <= 0:
                raise ValueError('價格須為正整數')
            if not isinstance(book['borrowed'], bool):
                raise ValueError('借閱狀態須為布林值')
            conn.execute(
                'INSERT INTO books (id, title, author, price, borrowed) '
                'VALUES (?, ?, ?, ?, ?)',
                (book['id'], book['title'], book['author'],
                 book['price'], int(book['borrowed'])),
            )
        conn.commit()
    except (sqlite3.Error, OSError, ValueError, TypeError, KeyError,
            OverflowError):
        conn.rollback()
        raise
    print(f'已匯入 {len(books)} 筆初始書籍資料。')


def get_all_books(conn: sqlite3.Connection) -> list:
    """查詢 conn 中全部書籍，依新增順序回傳資料串列。"""
    return conn.execute(
        'SELECT id, title, author, price, borrowed FROM books ORDER BY seq'
    ).fetchall()


def book_exists(conn: sqlite3.Connection, book_id: str) -> bool:
    """查詢 conn 中是否已有 book_id，回傳布林值。"""
    return conn.execute(
        'SELECT id FROM books WHERE id = ?', (book_id,)
    ).fetchone() is not None


def insert_book(conn: sqlite3.Connection, book_id: str, title: str,
                author: str, price: int) -> None:
    """將指定編號、書名、作者及價格新增至 conn，無回傳值。"""
    try:
        conn.execute(
            'INSERT INTO books (id, title, author, price) VALUES (?, ?, ?, ?)',
            (book_id, title, author, price),
        )
        conn.commit()
    except (sqlite3.Error, OverflowError):
        conn.rollback()
        raise


def toggle_borrowed(conn: sqlite3.Connection, book_id: str) -> None:
    """依 book_id 切換 conn 中的借閱狀態，無回傳值。"""
    try:
        book = conn.execute(
            'SELECT title, borrowed FROM books WHERE id = ?', (book_id,)
        ).fetchone()
        if book is None:
            print('查無此書籍編號。')
            return
        borrowed = 0 if book['borrowed'] else 1
        conn.execute(
            'UPDATE books SET borrowed = ? WHERE id = ?',
            (borrowed, book_id),
        )
        conn.commit()
    except sqlite3.Error:
        conn.rollback()
        raise
    status = '已借出' if borrowed else '可借閱'
    print(f'「{book["title"]}」的狀態已變更為：{status}')


def get_recent_books(conn: sqlite3.Connection) -> list:
    """取得 conn 中最後三筆書籍，依新增順序回傳。"""
    books = conn.execute(
        'SELECT id, title, author, price, borrowed FROM books '
        'ORDER BY seq DESC LIMIT 3'
    ).fetchall()
    books.reverse()
    return books


def get_statistics(conn: sqlite3.Connection) -> sqlite3.Row:
    """查詢 conn 中的書籍數量、借閱數量及價格統計。"""
    return conn.execute(
        'SELECT COUNT(*) AS count, SUM(borrowed) AS borrowed_count, '
        'SUM(price) AS total_price, AVG(price) AS average_price FROM books'
    ).fetchone()


def export_books(conn: sqlite3.Connection, file_name: str) -> int:
    """將 conn 中的書籍匯出至 file_name，回傳匯出筆數。"""
    books = [dict(row) for row in get_all_books(conn)]
    for book in books:
        book['borrowed'] = bool(book['borrowed'])
    write_books(books, file_name)
    return len(books)
