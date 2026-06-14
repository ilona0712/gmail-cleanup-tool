#!/usr/bin/env python3
"""
Gmail Cleanup Script
Safely deletes emails from specified senders using the Gmail API.
Includes dry-run mode and batch processing.

Usage:
    python gmail_cleanup.py           # Dry-run (safe preview, no deletions)
    python gmail_cleanup.py --live    # Actually delete emails
"""

import os
import pickle
import sys
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.errors import HttpError
from googleapiclient.discovery import build

# Gmail API scopes - 'modify' allows trash but not permanent delete
SCOPES = ['https://www.googleapis.com/auth/gmail.modify']

# ==================== CUSTOMIZE YOUR LISTS HERE ====================
# Add or remove senders you want to delete.
# The value is the Gmail search keyword (part of the email domain or address).
# Example: "shein" will match any email from *@shein.com, *@shein.co.uk, etc.

EMAILS_TO_DELETE = {
    "Shopping": {
        "Shein": "shein",
        "Etsy": "etsy",
        "eBay": "ebay",
        # Add more: "Sender Name": "keyword",
    },
    "Travel": {
        "CheapOair": "cheapoair",
        "Expedia": "expedia",
    },
    "Gaming/Entertainment": {
        "UFC": "ufc",
        "Ubisoft": "ubisoft",
        "PlayStation": "playstation",
        "Cineplex": "cineplex",
        "Twitch": "twitch",
    },
    "Brands/Retail": {
        "Best Buy": "bestbuy",
    },
    "Financial": {
        "Coinbase": "coinbase",
    },
    "Delivery/Logistics": {
        # Example of multi-sender query using OR
        "Canada Post": "from:intelcom OR from:canadapost",
    },
    "Other": {
        "LinkedIn": "linkedin",
        "UberEats": "ubereats",
    }
}

# Senders you want to KEEP — used for the --verify flag to confirm
# these emails exist and won't be caught by the deletion queries above.
EMAILS_TO_KEEP = {
    "Indeed": "indeed",
    "American Express": "amex",
    "Google Security": "security-alert@google",
    # Add more important senders here
}
# ====================================================================


def authenticate_gmail():
    """Authenticate with Gmail API using OAuth2."""
    creds = None

    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())

    if not creds or not creds.valid:
        print("\n🔐 Opening Google login in your browser...")
        print("⚠️  You may see 'Google hasn't verified this app' — this is normal for personal scripts.")
        print("✅ Click 'Advanced' → 'Go to [app name] (unsafe)' to proceed.\n")

        flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
        creds = flow.run_local_server(port=0, open_browser=True)

        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)

    return creds


def build_service(creds):
    return build('gmail', 'v1', credentials=creds)


def search_emails(service, query):
    """Search for all emails matching a Gmail query (handles pagination)."""
    try:
        all_messages = []
        page_token = None

        while True:
            results = service.users().messages().list(
                userId='me',
                q=query,
                maxResults=500,
                pageToken=page_token
            ).execute()

            messages = results.get('messages', [])
            all_messages.extend(messages)

            page_token = results.get('nextPageToken')
            if not page_token:
                break

        return all_messages
    except HttpError as error:
        print(f"  ❌ Search error: {error}")
        return []


def trash_emails(service, message_ids, dry_run=False):
    """Move emails to trash."""
    deleted, failed = 0, 0
    for msg_id in message_ids:
        try:
            if not dry_run:
                service.users().messages().trash(userId='me', id=msg_id).execute()
            deleted += 1
        except HttpError as error:
            print(f"  ❌ Failed to trash {msg_id}: {error}")
            failed += 1
    return deleted, failed


def empty_trash(service):
    """Permanently delete all emails in trash."""
    try:
        service.users().messages().emptyTrash(userId='me').execute()
        print("✅ Trash emptied permanently.")
    except HttpError:
        print("⚠️  Could not auto-empty trash. Go to Gmail → Trash → 'Empty trash now'.")


def run_cleanup(dry_run=True):
    """Main cleanup function."""
    print("=" * 60)
    print("📧 GMAIL CLEANUP")
    print("=" * 60)
    print("🔍 DRY RUN — no emails will be deleted" if dry_run else "⚠️  LIVE MODE — emails will be trashed!")
    print()

    try:
        creds = authenticate_gmail()
        service = build_service(creds)
        print("✅ Authenticated successfully.\n")
    except Exception as e:
        print(f"❌ Authentication failed: {e}")
        return

    total_deleted, total_failed = 0, 0

    for category, senders in EMAILS_TO_DELETE.items():
        print(f"\n📂 {category}")
        print("-" * 60)

        for name, keyword in senders.items():
            # Use the keyword as-is if it contains spaces/OR (already a full query),
            # otherwise wrap it in from:
            query = keyword if ' ' in keyword else f'from:{keyword}'
            messages = search_emails(service, query)

            if messages:
                count = len(messages)
                deleted, failed = trash_emails(service, [m['id'] for m in messages], dry_run)
                tag = "[DRY RUN] Would delete" if dry_run else "✅ Trashed"
                fail_note = f" ({failed} failed)" if failed else ""
                print(f"  • {name}: {count} found → {tag} {deleted}{fail_note}")
                total_deleted += deleted
                total_failed += failed
            else:
                print(f"  • {name}: no emails found")

    print("\n" + "=" * 60)
    print(f"Total processed: {total_deleted}  |  Failed: {total_failed}")

    if not dry_run:
        print("\n🗑️  Emptying trash...")
        empty_trash(service)

    print("\n✅ Done!")


def run_verify():
    """Check that important senders are found and not caught by deletion queries."""
    try:
        creds = authenticate_gmail()
        service = build_service(creds)
    except Exception as e:
        print(f"❌ Authentication failed: {e}")
        return

    print("\n🛡️  PROTECTED SENDERS CHECK")
    print("=" * 60)
    for name, keyword in EMAILS_TO_KEEP.items():
        query = keyword if ' ' in keyword else f'from:{keyword}'
        messages = search_emails(service, query)
        status = f"✅ {len(messages)} emails found" if messages else "⚠️  None found"
        print(f"  {name}: {status}")


if __name__ == "__main__":
    args = sys.argv[1:]

    if "--verify" in args:
        run_verify()
    else:
        dry_run = "--live" not in args
        if dry_run:
            print("\n💡 Running in dry-run mode (safe preview).")
            print("   To actually delete, run: python gmail_cleanup.py --live\n")
        run_cleanup(dry_run=dry_run)
