import argparse
from pathlib import Path
import sys

import pandas as pd
from pyzotero import zotero


def load_keys(key_path: Path):
    """Load api_key, user_id, (optional) csv_folder_link from a simple key.txt with assignments."""
    if not key_path.exists():
        raise FileNotFoundError(f"Key file not found: {key_path}")
    ctx = {}
    text = key_path.read_text(encoding="utf-8")
    exec(text, {}, ctx)
    return ctx.get("api_key"), ctx.get("user_id"), ctx.get("csv_folder_link")


def _get_items(zot: zotero.Zotero, target_collection_key: str | None):
    """Return a list of Zotero items for a collection (including descendants) or the whole library."""
    if not target_collection_key:
        return zot.everything(zot.items())

    collections = zot.everything(zot.collections())
    root = next(
        (c for c in collections if c["data"].get("key") == target_collection_key or c["data"].get("name") == target_collection_key),
        None,
    )
    if not root:
        raise ValueError(f"Collection '{target_collection_key}' not found.")

    # collect descendants
    descendants = set()
    stack = [root["data"]["key"]]
    while stack:
        cid = stack.pop()
        if cid in descendants:
            continue
        descendants.add(cid)
        children = [c["data"]["key"] for c in collections if c["data"].get("parentCollection") == cid]
        stack.extend(children)

    key_to_name = {c['data']['key']: c['data'].get('name', '') for c in collections}
    pairs = [f"{k}:{key_to_name.get(k, '')}" for k in sorted(descendants)]
    print(f"Root collection key={root['data']['key']} name={root['data'].get('name')}")
    print(f"Descendant collections ({len(descendants)}): " + ", ".join(pairs))

    # fetch items for each collection and dedupe by key
    items = []
    seen = set()

    for cid in descendants:
        for it in zot.everything(zot.collection_items(cid)):
            k = it.get("data", {}).get("key")
            if k:
                if k in seen:
                    continue
                seen.add(k)
            items.append(it)
    return items


def export_collection_to_csv(key_file: str = None, collection_key: str | None = None, output: str | None = None) -> Path:
    """
    Main export function.
    - key_file: path to key.txt (defaults to script folder/key.txt)
    - collection_key: collection key or name to limit export (None = whole library)
    - output: path to CSV file (optional)
    Returns Path to written CSV.
    """
    key_path = Path(key_file) if key_file else Path(__file__).parent / "key.txt"
    api_key, user_id, csv_folder_link = load_keys(key_path)
    if not api_key or not user_id:
        raise SystemExit("api_key and user_id must be set in the key file.")

    zot = zotero.Zotero(user_id, "user", api_key)
    items = _get_items(zot, collection_key)

    rows = []
    for item in items:
        data = item.get("data", {})
        itype = data.get("itemType", "")
        if itype in ("attachment", "note", "annotation"):
            continue

        title = data.get("shortTitle") if itype == "statute" else data.get("title", "")
        creators = data.get("creators") or []
        names = []
        for c in creators:
            names.append(c.get("lastName") or c.get("name") or "")
        author = ""
        if len(names) > 2:
            author = f"{names[0]} et al."
        elif len(names) == 2:
            author = f"{names[0]} and {names[1]}"
        elif len(names) == 1:
            author = names[0]

        url = data.get("url", "")
        date = data.get("date", "")
        coll_list = data.get("collections") or []
        coll = coll_list[0] if coll_list else ""

        rows.append([title, author, url, date, coll])

    df = pd.DataFrame(rows, columns=["Title", "Author", "URL", "Date", "Collection"])

    if output:
        out_path = Path(output)
    else:
        base = Path(csv_folder_link) if csv_folder_link else Path(__file__).parent
        out_path = base / "zotero_data.csv"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)
    return out_path


def main(argv=None):
    p = argparse.ArgumentParser(description="Export Zotero collection to CSV")
    p.add_argument("-k", "--key-file", help="Path to key.txt", default=None)
    p.add_argument("-c", "--collection-key", help="Collection key or name (optional)", default=None)
    p.add_argument("-o", "--output", help="Output CSV path (optional)", default=None)
    args = p.parse_args(argv)

    try:
        out = export_collection_to_csv(args.key_file, args.collection_key, args.output)
        print(out)
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())