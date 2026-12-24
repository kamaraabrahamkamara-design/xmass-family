import csv
import json
import os
from datetime import datetime

DATA_FILE = "xmas_party_records.json"
CSV_FILE = "family_xmas_party_2026_records.csv"

INITIAL_CONTRIBUTIONS = [
    {"name": "Lincoln Brown", "pledged": 150.0, "paid": 150.0, "method": "Recorded", "date": "2026-12-24", "status": "Paid"},
    {"name": "Greden Neal", "pledged": 50.0, "paid": 50.0, "method": "Recorded", "date": "2026-12-24", "status": "Paid"},
    {"name": "Rhoda Kamara", "pledged": 10.0, "paid": 10.0, "method": "Recorded", "date": "2026-12-24", "status": "Paid"},
    {"name": "J.C. Hayes", "pledged": 100.0, "paid": 100.0, "method": "Recorded", "date": "2026-12-24", "status": "Paid"},
    {"name": "Trokon Wayne", "pledged": 100.0, "paid": 100.0, "method": "Recorded", "date": "2026-12-24", "status": "Paid"},
    {"name": "Uconjay Wayne", "pledged": 0.0, "paid": 0.0, "method": "—", "date": "—", "status": "Pending"},
    {"name": "Papoo Wayne", "pledged": 0.0, "paid": 0.0, "method": "—", "date": "—", "status": "Pending"},
    {"name": "Frances", "pledged": 10.0, "paid": 10.0, "method": "Recorded", "date": "2026-12-24", "status": "Paid"},
    {"name": "Mame Wayne", "pledged": 0.0, "paid": 0.0, "method": "—", "date": "—", "status": "Pending"},
    {"name": "Love Hayes", "pledged": 0.0, "paid": 0.0, "method": "—", "date": "—", "status": "Pending"},
    {"name": "Children", "pledged": 0.0, "paid": 0.0, "method": "—", "date": "—", "status": "Cover Up"},
    {"name": "Ruth Jimmy", "pledged": 0.0, "paid": 0.0, "method": "—", "date": "—", "status": "Pending"},
]

DEFAULT_DATA = {
    "event_name": "Family Live Christmas Party 2026",
    "location": "Neal's Compound, Dixville, Montserrado County, Liberia",
    "event_date": "December 26, 2026",
    "event_time": "To be shortlisted",
    "momo_number": "0772747012",
    "currency": "USD",
    "contributions": INITIAL_CONTRIBUTIONS,
    "expenses": [],
}


def load_data():
    data = DEFAULT_DATA.copy()
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
                data.update(saved)
        except (json.JSONDecodeError, OSError):
            print("[!] Warning: Existing save file was corrupted. Starting fresh.\n")
    else:
        save_data(data)
    return data


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
    export_csv(data, silent=True)


def export_csv(data, silent=False):
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Event", data["event_name"]])
        writer.writerow(["Venue", data["location"]])
        writer.writerow(["Date", data["event_date"]])
        writer.writerow(["Time", data["event_time"]])
        writer.writerow(["Mobile Money", data["momo_number"]])
        writer.writerow(["Currency", data["currency"]])
        writer.writerow([])
        writer.writerow(["FAMILY CONTRIBUTIONS"])
        writer.writerow(["Name", "Pledged", "Paid", "Method", "Date Paid", "Status"])
        for c in data["contributions"]:
            writer.writerow([c["name"], f"{c['pledged']:.2f}", f"{c['paid']:.2f}", c["method"], c["date"], c["status"]])
        writer.writerow([])
        writer.writerow(["PARTY EXPENSES"])
        writer.writerow(["Item", "Category", "Cost", "Date"])
        for e in data["expenses"]:
            writer.writerow([e["item"], e["category"], f"{e['cost']:.2f}", e["date"]])
        total_collected = sum(c["paid"] for c in data["contributions"])
        total_spent = sum(e["cost"] for e in data["expenses"])
        writer.writerow([])
        writer.writerow(["Total Collected", f"{total_collected:.2f}"])
        writer.writerow(["Total Spent", f"{total_spent:.2f}"])
        writer.writerow(["Remaining Balance", f"{(total_collected - total_spent):.2f}"])
    if not silent:
        print(f"\n[✓] CSV exported to {CSV_FILE}\n")


def get_valid_float(prompt, allow_zero=True):
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
            if value < 0 or (not allow_zero and value == 0):
                print("[!] Please enter a positive amount.")
                continue
            return value
        except ValueError:
            print("[!] Invalid number. Please enter digits only (e.g., 25 or 10.50).")


def get_non_empty_text(prompt):
    while True:
        text = input(prompt).strip()
        if text:
            return text
        print("[!] This field cannot be empty.")


def get_status(pledged, paid, current_status="Pending"):
    if current_status == "Cover Up" and paid == 0:
        return "Cover Up"
    if pledged > 0 and paid >= pledged:
        return "Paid"
    elif paid > 0:
        return "Paid" if pledged == 0 else "Partial"
    return "Pending"


def truncate(text, max_len):
    return text if len(text) <= max_len else text[: max_len - 3] + "..."


def add_contribution(data):
    name = get_non_empty_text("Family / Member Name: ")
    pledged = get_valid_float(f"Pledged Amount ({data['currency']}): ", allow_zero=True)
    paid = get_valid_float(f"Amount Paid ({data['currency']}): ", allow_zero=True)

    if paid > 0:
        method = get_non_empty_text("Payment Method (Orange Money / MoMo / Cash / Bank): ")
        date_paid = datetime.now().strftime("%Y-%m-%d")
    else:
        method = "—"
        date_paid = "—"

    status = get_status(pledged, paid)
    data["contributions"].append({
        "name": name,
        "pledged": pledged,
        "paid": paid,
        "method": method,
        "date": date_paid,
        "status": status,
    })
    save_data(data)
    print(f"\n[✓] Added record for {name} ({status}).\n")


def update_contribution(data):
    if not data["contributions"]:
        print("\n[!] No family records found yet.\n")
        return

    print("\n--- SELECT FAMILY MEMBER TO UPDATE ---")
    for idx, c in enumerate(data["contributions"], 1):
        print(f"{idx}. {c['name']} (Paid: {c['paid']:.2f} / {c['pledged']:.2f} - {c['status']})")

    raw_choice = input("Enter number (or press Enter to cancel): ").strip()
    if not raw_choice:
        return

    try:
        choice = int(raw_choice) - 1
        if 0 <= choice < len(data["contributions"]):
            record = data["contributions"][choice]
            extra = get_valid_float(f"Amount Paid ({data['currency']}): ", allow_zero=False)
            method = get_non_empty_text("Payment Method (Orange Money / MoMo / Cash / Bank): ")

            record["paid"] += extra
            if record["pledged"] == 0:
                record["pledged"] = record["paid"]
            record["method"] = method
            record["date"] = datetime.now().strftime("%Y-%m-%d")
            record["status"] = get_status(record["pledged"], record["paid"], record["status"])

            save_data(data)
            print(f"\n[✓] Updated {record['name']}: Total Paid is now {data['currency']} {record['paid']:.2f} ({record['status']}).\n")
        else:
            print("\n[!] Invalid selection.\n")
    except ValueError:
        print("\n[!] Please enter a valid number.\n")


def add_expense(data):
    item = get_non_empty_text("Expense Item (e.g., Catering, Data Bundle, Generator Fuel): ")
    category = get_non_empty_text("Category (Food & Drinks / Setup / Live Stream / Transport): ")
    cost = get_valid_float(f"Cost ({data['currency']}): ", allow_zero=False)

    data["expenses"].append({
        "item": item,
        "category": category,
        "cost": cost,
        "date": datetime.now().strftime("%Y-%m-%d"),
    })
    save_data(data)
    print(f"\n[✓] Logged expense: {item}.\n")


def update_event_time(data):
    new_time = input(f"Current Time ({data['event_time']}). Enter new time (or press Enter to keep): ").strip()
    if new_time:
        data["event_time"] = new_time
        save_data(data)
        print(f"\n[✓] Event time updated to: {data['event_time']}\n")


def view_report(data):
    curr = data["currency"]
    print("\n" + "=" * 72)
    print(f"{data['event_name'].upper()} - PAYMENT RECORD")
    print(f"Venue:        {data['location']}")
    print(f"Date & Time:  {data['event_date']} | {data['event_time']}")
    print(f"Mobile Money: {data['momo_number']}")
    print("=" * 72)

    print("\n--- FAMILY CONTRIBUTIONS ---")
    print(f"{'Name':<20} {'Pledged':<10} {'Paid':<10} {'Method':<14} {'Status':<10}")
    print("-" * 72)

    total_pledged = 0.0
    total_collected = 0.0

    for c in data["contributions"]:
        print(
            f"{truncate(c['name'], 19):<20} {c['pledged']:<10.2f} {c['paid']:<10.2f} "
            f"{truncate(c['method'], 13):<14} {c['status']:<10}"
        )
        total_pledged += c["pledged"]
        total_collected += c["paid"]

    print("\n--- PARTY EXPENSES ---")
    print(f"{'Item':<25} {'Category':<20} {'Cost':<10} {'Date':<12}")
    print("-" * 72)

    total_spent = 0.0
    if not data["expenses"]:
        print("No expenses recorded yet.")
    else:
        for e in data["expenses"]:
            print(
                f"{truncate(e['item'], 24):<25} {truncate(e['category'], 19):<20} "
                f"{e['cost']:<10.2f} {e['date']:<12}"
            )
            total_spent += e["cost"]

    balance = total_collected - total_spent
    outstanding = max(0.0, total_pledged - total_collected)

    print("\n--- FINANCIAL SUMMARY ---")
    print(f"Total Pledged:      {curr} {total_pledged:,.2f}")
    print(f"Total Collected:    {curr} {total_collected:,.2f}")
    print(f"Pending Pledges:    {curr} {outstanding:,.2f}")
    print(f"Total Spent:        {curr} {total_spent:,.2f}")
    print(f"Remaining Balance:  {curr} {balance:,.2f}")
    print("=" * 72 + "\n")


def export_whatsapp_summary(data):
    curr = data["currency"]
    total_collected = sum(c["paid"] for c in data["contributions"])
    total_spent = sum(e["cost"] for e in data["expenses"])
    balance = total_collected - total_spent

    lines = [
        f"🎄🌺 *{data['event_name']}* 🌺🎄",
        f"📍 *Venue:* {data['location']}",
        f"📅 *Date:* {data['event_date']}",
        f"⏰ *Time:* {data['event_time']}",
        f"📲 *Mobile Money:* {data['momo_number']}",
        "",
        "*FAMILY CONTRIBUTIONS:*",
    ]
    for c in data["contributions"]:
        if c["status"] == "Paid":
            lines.append(f"✅ {c['name']}: {curr} {c['paid']:,.2f} (Paid)")
        elif c["status"] == "Cover Up":
            lines.append(f"👶 {c['name']}: Cover Up")
        elif c["status"] == "Partial":
            lines.append(f"⏳ {c['name']}: {curr} {c['paid']:,.2f} / {c['pledged']:,.2f} (Partial)")
        else:
            lines.append(f"❌ {c['name']}: NA (Pending)")

    lines.extend([
        "",
        "*SUMMARY:*",
        f"💰 Total Collected: {curr} {total_collected:,.2f}",
        f"🧾 Total Spent: {curr} {total_spent:,.2f}",
        f"💵 Cash on Hand: {curr} {balance:,.2f}",
    ])

    summary_text = "\n".join(lines)
    with open("whatsapp_summary.txt", "w", encoding="utf-8") as f:
        f.write(summary_text)

    print("\n--- WHATSAPP SUMMARY (Saved to whatsapp_summary.txt) ---")
    print(summary_text)
    print("-" * 55 + "\n")


def main():
    data = load_data()
    while True:
        print("1. Add Family Contribution")
        print("2. Update Existing Family Payment")
        print("3. Add Party Expense")
        print("4. Update Event Time")
        print("5. View Full Payment Record & Summary")
        print("6. Generate WhatsApp Group Summary")
        print("7. Export CSV Spreadsheet")
        print("8. Exit")
        choice = input("Select an option (1-8): ").strip()

        if choice == "1":
            add_contribution(data)
        elif choice == "2":
            update_contribution(data)
        elif choice == "3":
            add_expense(data)
        elif choice == "4":
            update_event_time(data)
        elif choice == "5":
            view_report(data)
        elif choice == "6":
            export_whatsapp_summary(data)
        elif choice == "7":
            export_csv(data)
        elif choice == "8":
            print("Merry Christmas at Neal's Compound! Goodbye!")
            break
        else:
            print("Invalid option. Please try again.\n")


if __name__ == "__main__":
    main()
