# 📧 Gmail Cleanup Tool

Bulk-delete promotional and unwanted emails from Gmail. Two approaches:

- **`generate_queries.py`** — No setup needed. Generates Gmail search queries you copy/paste manually.
- **`gmail_cleanup.py`** — Uses the Gmail API to delete emails automatically in the background.

---

## Option 1 — No Setup (Recommended to start)

Run the query generator and paste results directly into Gmail's search bar.

```bash
python generate_queries.py
```

This creates a `gmail_search_queries.txt` file with one search per sender. In Gmail:

1. Paste a query into the search bar
2. Tick the top-left checkbox to select all results
3. Click the trash icon
4. Repeat for each sender
5. Go to **Trash → Empty trash now** when done

No API keys, no OAuth, no credentials required.

---

## Option 2 — Automated API Deletion

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Get Google API credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or use an existing one)
3. Enable the **Gmail API** under *APIs & Services → Library*
4. Go to *APIs & Services → Credentials → Create Credentials → OAuth client ID*
5. Choose **Desktop app**, give it any name
6. Download the JSON file and rename it to `credentials.json`
7. Place `credentials.json` in this project folder

> ⚠️ **Never commit `credentials.json` to Git.** It's already in `.gitignore`.

### 3. Run a dry-run first (safe preview)

```bash
python gmail_cleanup.py
```

This shows how many emails would be deleted — nothing is touched.

### 4. Run live to actually delete

```bash
python gmail_cleanup.py --live
```

Emails are moved to **Trash** (not permanently deleted). You can recover them within 30 days.

### 5. Optional: verify protected senders

```bash
python gmail_cleanup.py --verify
```

Checks that your `EMAILS_TO_KEEP` senders are found and not caught by deletion queries.

---

## Customizing your lists

Open either script and edit the `EMAILS_TO_DELETE` and `EMAILS_TO_KEEP` dictionaries near the top:

```python
EMAILS_TO_DELETE = {
    "Shopping": {
        "Shein": "shein",           # matches any from:*shein*
        "My Store": "mystoreapp",   # add your own
    },
    "Delivery": {
        # Use OR for multiple addresses from the same sender
        "Canada Post": "from:intelcom OR from:canadapost",
    },
}
```

The value is a Gmail search keyword. The script wraps it in `from:` automatically, unless it already contains a space (so OR queries work as-is).

---

## Security notes

- `credentials.json` and `token.pickle` are in `.gitignore` — **keep them out of version control**
- The script uses the `gmail.modify` scope (move to trash), not `gmail.readonly` or permanent delete
- Emails go to Trash and stay there for 30 days before permanent deletion
- If you ever accidentally commit credentials, revoke them immediately in [Google Cloud Console](https://console.cloud.google.com/apis/credentials)

---

## File overview

| File | Description |
|------|-------------|
| `gmail_cleanup.py` | API-based automated cleanup |
| `generate_queries.py` | No-API query generator |
| `requirements.txt` | Python dependencies |
| `.gitignore` | Keeps credentials out of Git |
| `credentials.json` | **You provide this** — never committed |
| `token.pickle` | **Auto-generated** — never committed |
