import json
import sqlite3

from pkg.book_tools import (
    book_exists, create_database, export_books, get_all_books,
    get_recent_books, get_statistics, import_initial_books, insert_book,
    search_books, show_books, toggle_borrowed,
)


def input_text(prompt: str) -> str:
    """讀取非空白文字；prompt 為提示文字，回傳去除前後空白的內容。"""
    while True:
        text = input(prompt).strip()
        if text:
            return text
        print('不可空白，請重新輸入。')


def add_book(conn: sqlite3.Connection) -> None:
    """讀取書籍資料並新增至 conn 的資料庫；無回傳值。"""
    while True:
        book_id = input_text('請輸入書籍編號：')
        # 書籍編號不可重複；重複時只重新輸入編號。
        if book_exists(conn, book_id):
            print('書籍編號已存在，請重新輸入。')
        else:
            break

    title = input_text('請輸入書名：')
    author = input_text('請輸入作者：')
    # 無法轉成整數時，提示使用者重新輸入價格。
    while True:
        try:
            price = int(input('請輸入價格：').strip())
            if price > 0:
                break
        except ValueError:
            pass
        print('價格須為大於 0 的整數，請重新輸入。')

    # 資料確認無誤後才新增，預設為可借閱。
    insert_book(conn, book_id, title, author, price)
    print('新增成功。')


def change_status(conn: sqlite3.Connection) -> None:
    """讀取書籍編號並切換 conn 中的借閱狀態。"""
    book_id = input('請輸入書籍編號：').strip()
    toggle_borrowed(conn, book_id)


def show_statistics(conn: sqlite3.Connection) -> None:
    """顯示 conn 中最後三筆書籍及全部資料的統計。"""
    stats = get_statistics(conn)
    count = stats['count']
    if count == 0:
        print('目前沒有書籍資料。')
        return

    print('\n--- 最後 3 筆書籍 ---')
    show_books(get_recent_books(conn))
    borrowed_count = stats['borrowed_count']
    print('\n--- 書籍統計 ---')
    print(f'書籍總數：{count}')
    print(f'可借閱：{count - borrowed_count}')
    print(f'已借出：{borrowed_count}')
    print(f'價格合計：{stats["total_price"]:,} 元')
    print(f'平均價格：{stats["average_price"]:,.2f} 元')


def main() -> None:
    """讀取書籍資料並顯示主選單；無參數及回傳值。"""
    conn = None
    initialized = False
    try:
        conn = create_database('books.db')
        import_initial_books(conn, 'books.json')
        initialized = True
    except FileNotFoundError:
        print('找不到 books.json，程式結束。')
        return
    except json.JSONDecodeError:
        print('books.json 格式錯誤，程式結束。')
        return
    except (ValueError, TypeError, KeyError, OverflowError):
        print('初始書籍資料格式錯誤，程式結束。')
        return
    except sqlite3.IntegrityError as error:
        print(f'初始資料違反欄位限制：{error}')
        return
    except sqlite3.Error as error:
        print(f'資料庫初始化失敗：{error}')
        return
    except OSError as error:
        print(f'無法讀取初始資料：{error}')
        return
    finally:
        if conn is not None and not initialized:
            conn.close()

    try:
        while True:
            print('\n--- 簡易書籍管理系統 ---')
            print('1. 顯示全部書籍')
            print('2. 新增書籍')
            print('3. 查詢書籍')
            print('4. 變更借閱狀態')
            print('5. 顯示最後 3 筆書籍與統計')
            print('6. 匯出書籍資料')
            print('7. 離開系統')
            print('------------------------')
            choice = input('請選擇功能：').strip()

            if choice == '1':
                print('\n--- 全部書籍 ---')
                try:
                    show_books(get_all_books(conn))
                except sqlite3.Error as error:
                    print(f'查詢書籍失敗：{error}')
            elif choice == '2':
                try:
                    add_book(conn)
                except sqlite3.IntegrityError as error:
                    print(f'新增資料違反欄位限制：{error}')
                except OverflowError:
                    print('價格超出資料庫整數範圍。')
                except sqlite3.Error as error:
                    print(f'新增書籍失敗：{error}')
            elif choice == '3':
                keyword = input_text('請輸入書名關鍵字：')
                try:
                    results = search_books(conn, keyword)
                    if results:
                        print('\n--- 查詢結果 ---')
                        show_books(results)
                    else:
                        print('查無符合的書籍。')
                except sqlite3.Error as error:
                    print(f'查詢書籍失敗：{error}')
            elif choice == '4':
                try:
                    change_status(conn)
                except sqlite3.Error as error:
                    print(f'變更借閱狀態失敗：{error}')
            elif choice == '5':
                try:
                    show_statistics(conn)
                except sqlite3.Error as error:
                    print(f'查詢統計失敗：{error}')
            elif choice == '6':
                # 寫入成功後才顯示匯出的筆數。
                try:
                    count = export_books(conn, 'output.json')
                except (OSError, sqlite3.Error):
                    print('無法匯出書籍資料。')
                else:
                    print(f'已匯出 {count} 筆書籍資料至 output.json。')
            elif choice == '7':
                print('系統已退出。')
                break
            else:
                print('選項錯誤，請重新選擇。')
    finally:
        conn.close()


main()
