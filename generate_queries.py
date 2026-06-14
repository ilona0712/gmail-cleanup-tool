#!/usr/bin/env python3
"""
Gmail Cleanup - No API Version
Generates Gmail search queries you can copy/paste directly into Gmail.
No OAuth setup, no credentials, no API — works instantly.

Usage:
    python generate_queries.py
"""

# ==================== CUSTOMIZE YOUR LISTS HERE ====================
EMAILS_TO_DELETE = {
    "Shopping": {
        "Shein": "from:shein",
        "Etsy": "from:etsy",
        "eBay": "from:ebay",
        # Add more: "Sender Name": "from:keyword",
    },
    "Travel": {
        "CheapOair": "from:cheapoair",
        "Expedia": "from:expedia",
    },
    "Gaming/Entertainment": {
        "UFC": "from:ufc",
        "Ubisoft": "from:ubisoft",
        "PlayStation": "from:playstation",
        "Cineplex": "from:cineplex",
        "Twitch": "from:twitch",
    },
    "Brands/Retail": {
        "Best Buy": "from:bestbuy",
    },
    "Financial": {
        "Coinbase": "from:coinbase",
    },
    "Delivery/Logistics": {
        "Canada Post": "from:intelcom OR from:canadapost",
    },
    "Other": {
        "LinkedIn": "from:linkedin",
        "UberEats": "from:ubereats",
    }
}

EMAILS_TO_KEEP = {
    "Indeed": "from:indeed",
    "American Express": "from:amex OR from:americanexpress",
    "Google Security": "from:security-alert@google",
}
# ====================================================================


def main():
    print("=" * 70)
    print("📧 GMAIL CLEANUP — SEARCH QUERY GENERATOR")
    print("=" * 70)
    print("""
HOW TO USE:
  1. Go to https://mail.google.com
  2. Click the search bar at the top
  3. Paste ONE query from the list below
  4. Press Enter
  5. Tick the checkbox top-left to select all matching emails
  6. Click the trash icon to delete
  7. Repeat for the next query
  8. When done, go to Trash → 'Empty trash now'
""")

    all_queries = []

    # --- Deletion queries ---
    print("=" * 70)
    print("🗑️  EMAILS TO DELETE")
    print("=" * 70)

    for category, senders in EMAILS_TO_DELETE.items():
        print(f"\n📂 {category}")
        print("-" * 70)
        for name, query in senders.items():
            print(f"\n  {name}:")
            print(f"  {query}")
            all_queries.append((category, name, query))

    # --- Keep queries ---
    print("\n\n" + "=" * 70)
    print("✅ EMAILS TO KEEP — verify these before deleting anything")
    print("=" * 70)
    print("Search for each of these first to make sure they won't be caught above.\n")
    for name, query in EMAILS_TO_KEEP.items():
        print(f"  {name}:\n  {query}\n")

    # --- Bulk query ---
    print("=" * 70)
    print("⚡ BULK QUERY — delete everything in one search (advanced)")
    print("=" * 70)
    mega = " OR ".join(q for _, _, q in all_queries)
    print("\nCopy this into Gmail's search bar to target all senders at once:")
    print("-" * 70)
    print(mega)
    print("-" * 70)
    print("⚠️  Only use this if you're confident with your list above.\n")

    # --- Save to file ---
    output_file = "gmail_search_queries.txt"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("GMAIL CLEANUP — SEARCH QUERIES\n")
        f.write("=" * 70 + "\n\n")
        f.write("Instructions:\n")
        f.write("  1. Go to https://mail.google.com\n")
        f.write("  2. Paste one query at a time into the search bar\n")
        f.write("  3. Select all results and delete\n")
        f.write("  4. Repeat, then empty trash when done\n\n")
        f.write("=" * 70 + "\n\n")

        for category, name, query in all_queries:
            f.write(f"[{category}] {name}\n{query}\n\n")

        f.write("=" * 70 + "\n")
        f.write("BULK QUERY (all senders at once)\n")
        f.write("=" * 70 + "\n\n")
        f.write(mega + "\n")

    print(f"✅ Queries saved to: {output_file}")
    print(f"   Total senders to delete: {len(all_queries)}")
    print(f"   Total senders to keep:   {len(EMAILS_TO_KEEP)}\n")


if __name__ == "__main__":
    main()
