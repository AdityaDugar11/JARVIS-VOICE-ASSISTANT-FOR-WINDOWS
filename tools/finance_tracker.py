"""
JARVIS GOAT — Phase 6: Financial Assistant
Expense tracking, bill reminders, income logging,
and financial summaries. All data stored locally in JSON.
"""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict

from utils.logger import logger

DATA_DIR = Path(__file__).parent.parent / "data"
FINANCE_FILE = DATA_DIR / "finance_data.json"


class FinanceTracker:
    """
    Personal finance assistant — track expenses, income,
    bill reminders, and get spending analysis.
    """

    def __init__(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self._data = self._load_data()
        logger.info("Finance Tracker initialized")

    def _load_data(self) -> dict:
        if FINANCE_FILE.exists():
            try:
                with open(FINANCE_FILE, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        return {
            "expenses": [],
            "income": [],
            "bill_reminders": [],
            "categories": {
                "food": "🍕", "transport": "🚗", "shopping": "🛍️",
                "entertainment": "🎬", "bills": "📄", "health": "💊",
                "education": "📚", "chai": "☕", "groceries": "🛒",
                "recharge": "📱", "subscription": "📺", "other": "📦",
            },
            "monthly_budget": 0,
        }

    def _save_data(self):
        try:
            with open(FINANCE_FILE, 'w') as f:
                json.dump(self._data, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Finance data save error: {e}")

    def _today(self) -> str:
        return datetime.now().strftime("%Y-%m-%d")

    def _this_month(self) -> str:
        return datetime.now().strftime("%Y-%m")

    # ══════════════════════════════════════════════════════════
    # ── EXPENSE TRACKING ──
    # ══════════════════════════════════════════════════════════
    def add_expense(self, amount: float, description: str,
                    category: str = "other") -> str:
        """Add an expense entry."""
        category = category.lower().strip()
        emoji = self._data.get("categories", {}).get(category, "📦")

        entry = {
            "id": len(self._data["expenses"]) + 1,
            "amount": amount,
            "description": description,
            "category": category,
            "date": self._today(),
            "time": datetime.now().strftime("%H:%M"),
        }
        self._data["expenses"].append(entry)
        self._save_data()

        # Today's total
        today_total = sum(
            e["amount"] for e in self._data["expenses"]
            if e["date"] == self._today()
        )

        return (
            f"{emoji} ₹{amount} added: {description}\n"
            f"Category: {category}\n"
            f"💰 Aaj ka total kharcha: ₹{today_total:.0f}"
        )

    def add_income(self, amount: float, source: str) -> str:
        """Add an income entry."""
        entry = {
            "amount": amount,
            "source": source,
            "date": self._today(),
        }
        self._data["income"].append(entry)
        self._save_data()
        return f"💵 ₹{amount} income added: {source}"

    def get_today_expenses(self) -> str:
        """Get today's expense breakdown."""
        today = self._today()
        expenses = [e for e in self._data["expenses"] if e["date"] == today]

        if not expenses:
            return "Aaj koi kharcha nahi hua! 🎉"

        total = sum(e["amount"] for e in expenses)
        categories = self._data.get("categories", {})

        lines = [f"📊 Today's Expenses ({today}):"]
        for e in expenses:
            emoji = categories.get(e["category"], "📦")
            lines.append(f"  {emoji} ₹{e['amount']:.0f} — {e['description']}")
        lines.append(f"\n💰 Total: ₹{total:.0f}")

        return "\n".join(lines)

    def get_weekly_summary(self) -> str:
        """Get this week's expense summary."""
        today = datetime.now()
        week_start = today - timedelta(days=today.weekday())

        expenses = [
            e for e in self._data["expenses"]
            if e["date"] >= week_start.strftime("%Y-%m-%d")
        ]

        if not expenses:
            return "Is hafte koi kharcha nahi hua!"

        total = sum(e["amount"] for e in expenses)
        by_category = {}
        for e in expenses:
            cat = e["category"]
            by_category[cat] = by_category.get(cat, 0) + e["amount"]

        categories = self._data.get("categories", {})
        sorted_cats = sorted(by_category.items(), key=lambda x: -x[1])

        lines = [
            f"📊 Weekly Summary ({week_start.strftime('%d %b')} - {today.strftime('%d %b')}):",
        ]
        for cat, amt in sorted_cats:
            emoji = categories.get(cat, "📦")
            pct = int((amt / total) * 100) if total else 0
            bar = "█" * (pct // 10) + "░" * (10 - pct // 10)
            lines.append(f"  {emoji} {cat}: ₹{amt:.0f} ({pct}%) {bar}")
        lines.append(f"\n💰 Total: ₹{total:.0f}")

        return "\n".join(lines)

    def get_monthly_summary(self) -> str:
        """Get this month's expense summary."""
        month = self._this_month()

        expenses = [
            e for e in self._data["expenses"]
            if e["date"].startswith(month)
        ]
        income = [
            i for i in self._data["income"]
            if i["date"].startswith(month)
        ]

        total_expense = sum(e["amount"] for e in expenses)
        total_income = sum(i["amount"] for i in income)
        balance = total_income - total_expense

        by_category = {}
        for e in expenses:
            cat = e["category"]
            by_category[cat] = by_category.get(cat, 0) + e["amount"]

        categories = self._data.get("categories", {})
        sorted_cats = sorted(by_category.items(), key=lambda x: -x[1])

        lines = [
            f"📊 Monthly Summary ({month}):",
            f"  💵 Income: ₹{total_income:.0f}",
            f"  💸 Expenses: ₹{total_expense:.0f}",
            f"  {'📈' if balance >= 0 else '📉'} Balance: ₹{balance:.0f}",
            "",
            "Category Breakdown:",
        ]
        for cat, amt in sorted_cats[:8]:
            emoji = categories.get(cat, "📦")
            lines.append(f"  {emoji} {cat}: ₹{amt:.0f}")

        budget = self._data.get("monthly_budget", 0)
        if budget > 0:
            remaining = budget - total_expense
            pct_used = int((total_expense / budget) * 100)
            lines.append(f"\n🎯 Budget: ₹{budget:.0f}")
            lines.append(f"  Used: {pct_used}% | Remaining: ₹{remaining:.0f}")
            if pct_used > 90:
                lines.append("  ⚠️ Budget almost exhausted!")

        return "\n".join(lines)

    def set_budget(self, amount: float) -> str:
        """Set monthly budget."""
        self._data["monthly_budget"] = amount
        self._save_data()
        return f"🎯 Monthly budget set: ₹{amount:.0f}"

    # ══════════════════════════════════════════════════════════
    # ── BILL REMINDERS ──
    # ══════════════════════════════════════════════════════════
    def add_bill_reminder(self, name: str, amount: float,
                          due_date: str, recurring: bool = True) -> str:
        """Add a bill reminder."""
        reminder = {
            "id": len(self._data["bill_reminders"]) + 1,
            "name": name,
            "amount": amount,
            "due_date": due_date,  # DD of month or YYYY-MM-DD
            "recurring": recurring,
            "paid": False,
        }
        self._data["bill_reminders"].append(reminder)
        self._save_data()

        r_text = "Recurring monthly" if recurring else "One-time"
        return (
            f"📄 Bill reminder added:\n"
            f"  {name}: ₹{amount:.0f}\n"
            f"  Due: {due_date}\n"
            f"  Type: {r_text}"
        )

    def check_pending_bills(self) -> list:
        """Check for bills due soon. Returns list of reminders."""
        pending = []
        today = datetime.now()

        for bill in self._data.get("bill_reminders", []):
            if bill.get("paid"):
                continue

            due = bill.get("due_date", "")
            # Parse due date
            try:
                if len(due) <= 2:
                    # Day of month
                    due_day = int(due)
                    days_until = due_day - today.day
                    if days_until < 0:
                        days_until += 30  # Next month
                elif "-" in due:
                    due_date = datetime.strptime(due, "%Y-%m-%d")
                    days_until = (due_date - today).days
                else:
                    continue

                if 0 <= days_until <= 3:
                    pending.append({
                        "name": bill["name"],
                        "amount": bill["amount"],
                        "days_until": days_until,
                        "message": (
                            f"📄 {bill['name']}: ₹{bill['amount']:.0f} — "
                            f"{'Aaj due hai!' if days_until == 0 else f'{days_until} din mein due hai!'}"
                        ),
                    })
            except (ValueError, TypeError):
                continue

        return pending

    def mark_bill_paid(self, bill_id: int = None, name: str = None) -> str:
        """Mark a bill as paid."""
        for bill in self._data.get("bill_reminders", []):
            if (bill_id and bill.get("id") == bill_id) or \
               (name and name.lower() in bill.get("name", "").lower()):
                bill["paid"] = True
                if bill.get("recurring"):
                    bill["paid"] = False  # Reset for next month
                self._save_data()
                return f"✅ {bill['name']} paid!"

        return "Bill nahi mila."

    def list_bills(self) -> str:
        """List all bill reminders."""
        bills = self._data.get("bill_reminders", [])
        if not bills:
            return "Koi bill reminder nahi hai."

        lines = ["📄 Bill Reminders:"]
        for b in bills:
            status = "✅ Paid" if b.get("paid") else "⏳ Pending"
            recurring = " (monthly)" if b.get("recurring") else ""
            lines.append(
                f"  #{b['id']} {b['name']}: ₹{b['amount']:.0f} "
                f"| Due: {b['due_date']}{recurring} | {status}"
            )

        return "\n".join(lines)

    def delete_expense(self, expense_id: int) -> str:
        """Delete an expense by ID."""
        expenses = self._data.get("expenses", [])
        for i, e in enumerate(expenses):
            if e.get("id") == expense_id:
                removed = expenses.pop(i)
                self._save_data()
                return f"🗑️ Removed: ₹{removed['amount']:.0f} — {removed['description']}"
        return "Expense nahi mili with that ID."

    # ══════════════════════════════════════════════════════════
    # ── STATUS ──
    # ══════════════════════════════════════════════════════════
    def get_status(self) -> dict:
        """Get finance tracker status."""
        month = self._this_month()
        total_expense = sum(
            e["amount"] for e in self._data["expenses"]
            if e["date"].startswith(month)
        )
        return {
            "monthly_expense": total_expense,
            "budget": self._data.get("monthly_budget", 0),
            "total_entries": len(self._data["expenses"]),
            "pending_bills": len(self.check_pending_bills()),
        }
