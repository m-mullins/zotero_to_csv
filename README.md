# zotero_to_csv

Exports items from a Zotero collection (optionally including subcollections) to csv.


## Requirements

- Python 3.8+
- pip packages:
  - pyzotero
  - pandas

Install dependencies:
```bash
pip install pyzotero pandas
```

## Configuration: key.txt

Create a `key.txt` file next to the script (or anywhere and pass its path with `--key-file`). The file must contain only simple Python assignments:

```python
api_key = 'YOUR_ZOTERO_API_KEY'
user_id = 'YOUR_ZOTERO_USER_ID'
csv_folder_link = 'C:\\Users\\...'  # optional
```

The script uses `exec()` to load these values, so keep the file minimal and trusted.

## Script overview

File: `zotero_to_csv.py`

Main function: `export_collection_to_csv(key_file=None, collection_key=None, output=None)`

Behavior:
- If `--collection-key` is provided, the script finds that collection (by key or exact name), gathers all descendant collections, fetches items only from those collections and deduplicates items by Zotero item key.
- If no collection key is provided, the whole library is exported.
- Output is a CSV with columns: `Title, Author, URL, Date, Collection`.

## Command-line usage

Run from a terminal:

```powershell
"C:\Path\To\python.exe" "C:\path\to\zotero_to_csv.py" --collection-key "ABC123" --key-file "C:\path\to\key.txt" --output "C:\path\to\zotero_data.csv"
```

Arguments:
- `--collection-key`, `-c`: collection key or exact collection name (optional)
- `--key-file`, `-k`: path to `key.txt` (optional, defaults to `key.txt` next to the script)
- `--output`, `-o`: output CSV path (optional; if omitted, `csv_folder_link` from `key.txt` or script folder is used)

Notes:
- Using the collection *key* is more robust than a name (keys avoid ambiguity).
- If the script still returns the entire library, verify you're calling the correct script file (e.g. `zotero_to_csv.py`) and that `--collection-key` is being passed correctly.