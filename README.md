# 簡易書籍管理系統（SQLite 版）

1151 Scripting 程式語言 — 第 3 次小考

以 Python 標準函式庫 sqlite3 管理書籍資料，提供瀏覽、新增、查詢、借閱狀態切換、統計及 JSON 匯出功能。

## 執行方式

在專案根目錄執行 `python app.py`。不需要安裝第三方套件。

## 程式功能

1. 顯示全部書籍：依新增順序列出書籍。
2. 新增書籍：檢查編號是否重複、文字是否空白及價格是否為正整數，預設為可借閱。
3. 查詢書籍：依書名關鍵字進行 LIKE 查詢。
4. 變更借閱狀態：依書籍編號切換可借閱與已借出。
5. 顯示最後 3 筆書籍與統計：顯示書籍總數、借閱數量、價格合計及平均價格。
6. 匯出書籍資料：將資料庫中的全部書籍寫入 output.json。
7. 離開系統：關閉資料庫連線並結束程式。

## 資料保存與匯出

程式啟動時建立或連接 `books.db`，若 books 資料表為空，從 UTF-8 編碼的 `books.json` 匯入初始資料；已有資料時不重複匯入。新增及借閱狀態變更成功提交後，資料保留至下次執行。

選擇選單第 6 項，依新增順序匯出全部書籍至 `output.json`，使用 UTF-8 編碼、保留中文及四個空格縮排。匯出不包含 seq 欄位，borrowed 使用 JSON 布林值。重新匯出會覆寫 output.json，不修改 books.json。

## 專案檔案

- app.py：主選單及使用者輸入。
- pkg/book_tools.py：資料庫操作、書籍顯示及 JSON 讀寫。
- pkg/__init__.py：套件初始化檔案。
- books.json：初始書籍資料。
- .gitignore：排除執行時產生的檔案及快取。
- LICENSE：MIT 授權。

## 參考資料

- 老師提供的[期中考範例](https://github.com/peterju/1151midexam)。
- 課堂講義：[SQL 語法簡介](https://hackmd.io/@peterju/B1LJp5WOh)、[sqlite3 模組](https://hackmd.io/@peterju/rJx869-O2)、[例外處理](https://hackmd.io/@peterju/SksZKc-_n)、[檔案與 JSON](https://hackmd.io/@peterju/Byj2O5Wdn)。
- 開發過程使用 ChatGPT 協助修改程式及文件。

## 授權

本專案採用 MIT License，請參閱 LICENSE。
