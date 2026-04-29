"""
Finance Manager - Tracks expenses, income, and budget
Provides financial analytics and categorization
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from enum import Enum


class ExpenseCategory(Enum):
    """Expense categories for MCA students"""
    FOOD = "Food & Dining"
    TRANSPORT = "Transportation"
    BOOKS = "Books & Materials"
    TUITION = "Tuition & Fees"
    ACCOMMODATION = "Accommodation"
    ENTERTAINMENT = "Entertainment"
    UTILITIES = "Utilities"
    HEALTH = "Health & Medical"
    SHOPPING = "Shopping"
    OTHER = "Other"


class IncomeSource(Enum):
    """Income sources for MCA students"""
    STIPEND = "Stipend/Scholarship"
    PART_TIME = "Part-time Job"
    FREELANCE = "Freelance Work"
    INTERNSHIP = "Internship"
    FAMILY = "Family Support"
    OTHER = "Other"


class FinanceTransaction:
    """Represents a single financial transaction"""
    
    def __init__(self, transaction_id: str = None, amount: float = 0.0,
                 date: str = None, category: str = "", description: str = "",
                 transaction_type: str = "expense"):  # expense or income
        import uuid
        self.transaction_id = transaction_id or str(uuid.uuid4())
        self.amount = amount
        self.date = date or datetime.now().strftime("%Y-%m-%d")
        self.category = category
        self.description = description
        self.transaction_type = transaction_type  # "expense" or "income"
        self.timestamp = datetime.now().isoformat()
        
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "transaction_id": self.transaction_id,
            "amount": self.amount,
            "date": self.date,
            "category": self.category,
            "description": self.description,
            "transaction_type": self.transaction_type,
            "timestamp": self.timestamp
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'FinanceTransaction':
        """Create from dictionary"""
        transaction = FinanceTransaction(
            transaction_id=data.get("transaction_id"),
            amount=data.get("amount", 0.0),
            date=data.get("date"),
            category=data.get("category", ""),
            description=data.get("description", ""),
            transaction_type=data.get("transaction_type", "expense")
        )
        transaction.timestamp = data.get("timestamp", datetime.now().isoformat())
        return transaction


class BudgetPlan:
    """Budget planning for categories"""
    
    def __init__(self, category: str = "", monthly_limit: float = 0.0):
        self.category = category
        self.monthly_limit = monthly_limit
        self.created_at = datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "category": self.category,
            "monthly_limit": self.monthly_limit,
            "created_at": self.created_at
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'BudgetPlan':
        """Create from dictionary"""
        plan = BudgetPlan(
            category=data.get("category", ""),
            monthly_limit=data.get("monthly_limit", 0.0)
        )
        plan.created_at = data.get("created_at", datetime.now().isoformat())
        return plan


class FinanceManager:
    """Manages all financial transactions and analytics"""
    
    def __init__(self, transactions_file: str = "finance_transactions.json",
                 budget_file: str = "budget_plan.json"):
        self.transactions_file = transactions_file
        self.budget_file = budget_file
        self.transactions: List[FinanceTransaction] = []
        self.budgets: Dict[str, BudgetPlan] = {}
        self.load_transactions()
        self.load_budgets()
    
    def load_transactions(self):
        """Load all transactions from file"""
        try:
            if os.path.exists(self.transactions_file):
                with open(self.transactions_file, 'r') as f:
                    data = json.load(f)
                    self.transactions = [
                        FinanceTransaction.from_dict(item) for item in data
                    ]
            else:
                self.transactions = []
        except Exception as e:
            print(f"Error loading transactions: {e}")
            self.transactions = []
    
    def save_transactions(self):
        """Save transactions to file"""
        try:
            data = [t.to_dict() for t in self.transactions]
            with open(self.transactions_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving transactions: {e}")
    
    def load_budgets(self):
        """Load budget plans from file"""
        try:
            if os.path.exists(self.budget_file):
                with open(self.budget_file, 'r') as f:
                    data = json.load(f)
                    self.budgets = {
                        key: BudgetPlan.from_dict(value)
                        for key, value in data.items()
                    }
            else:
                self.budgets = {}
        except Exception as e:
            print(f"Error loading budgets: {e}")
            self.budgets = {}
    
    def save_budgets(self):
        """Save budget plans to file"""
        try:
            data = {key: plan.to_dict() for key, plan in self.budgets.items()}
            with open(self.budget_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving budgets: {e}")
    
    def add_expense(self, amount: float, category: str, description: str = "") -> FinanceTransaction:
        """Add an expense transaction"""
        transaction = FinanceTransaction(
            amount=amount,
            category=category,
            description=description,
            transaction_type="expense"
        )
        self.transactions.append(transaction)
        self.save_transactions()
        return transaction
    
    def add_income(self, amount: float, source: str, description: str = "") -> FinanceTransaction:
        """Add an income transaction"""
        transaction = FinanceTransaction(
            amount=amount,
            category=source,
            description=description,
            transaction_type="income"
        )
        self.transactions.append(transaction)
        self.save_transactions()
        return transaction
    
    def set_budget(self, category: str, limit: float):
        """Set monthly budget for a category"""
        self.budgets[category] = BudgetPlan(category, limit)
        self.save_budgets()
    
    def get_today_expenses(self) -> float:
        """Get total expenses for today"""
        today = datetime.now().strftime("%Y-%m-%d")
        return sum(t.amount for t in self.transactions 
                  if t.date == today and t.transaction_type == "expense")
    
    def get_today_income(self) -> float:
        """Get total income for today"""
        today = datetime.now().strftime("%Y-%m-%d")
        return sum(t.amount for t in self.transactions 
                  if t.date == today and t.transaction_type == "income")
    
    def get_month_expenses(self, year: int = None, month: int = None) -> float:
        """Get total expenses for a month"""
        if year is None or month is None:
            today = datetime.now()
            year, month = today.year, today.month
        
        month_str = f"{year}-{month:02d}"
        return sum(t.amount for t in self.transactions 
                  if t.date.startswith(month_str) and t.transaction_type == "expense")
    
    def get_month_income(self, year: int = None, month: int = None) -> float:
        """Get total income for a month"""
        if year is None or month is None:
            today = datetime.now()
            year, month = today.year, today.month
        
        month_str = f"{year}-{month:02d}"
        return sum(t.amount for t in self.transactions 
                  if t.date.startswith(month_str) and t.transaction_type == "income")
    
    def get_expenses_by_category(self, year: int = None, month: int = None) -> Dict[str, float]:
        """Get expenses breakdown by category for a month"""
        if year is None or month is None:
            today = datetime.now()
            year, month = today.year, today.month
        
        month_str = f"{year}-{month:02d}"
        expenses_by_category = {}
        
        for transaction in self.transactions:
            if (transaction.date.startswith(month_str) and 
                transaction.transaction_type == "expense"):
                category = transaction.category
                expenses_by_category[category] = (
                    expenses_by_category.get(category, 0) + transaction.amount
                )
        
        return expenses_by_category
    
    def get_balance(self) -> float:
        """Calculate current balance (income - expenses)"""
        total_income = sum(t.amount for t in self.transactions 
                          if t.transaction_type == "income")
        total_expenses = sum(t.amount for t in self.transactions 
                            if t.transaction_type == "expense")
        return total_income - total_expenses
    
    def check_budget_status(self, year: int = None, month: int = None) -> Dict[str, Dict]:
        """Check budget status for all categories"""
        expenses_by_category = self.get_expenses_by_category(year, month)
        status = {}
        
        for category, limit in [(k, v.monthly_limit) for k, v in self.budgets.items()]:
            spent = expenses_by_category.get(category, 0)
            status[category] = {
                "budget": limit,
                "spent": spent,
                "remaining": limit - spent,
                "percentage": (spent / limit * 100) if limit > 0 else 0,
                "exceeded": spent > limit
            }
        
        return status
    
    def get_week_transactions(self) -> List[FinanceTransaction]:
        """Get transactions from last 7 days"""
        from datetime import timedelta
        today = datetime.now()
        week_ago = (today - timedelta(days=7)).strftime("%Y-%m-%d")
        
        return [t for t in self.transactions if t.date >= week_ago]
    
    def get_statistics(self, year: int = None, month: int = None) -> Dict:
        """Get comprehensive financial statistics"""
        if year is None or month is None:
            today = datetime.now()
            year, month = today.year, today.month
        
        total_income = self.get_month_income(year, month)
        total_expenses = self.get_month_expenses(year, month)
        
        return {
            "period": f"{year}-{month:02d}",
            "total_income": total_income,
            "total_expenses": total_expenses,
            "balance": total_income - total_expenses,
            "avg_daily_expense": total_expenses / 30,
            "expense_by_category": self.get_expenses_by_category(year, month),
            "transaction_count": len([t for t in self.transactions 
                                     if t.date.startswith(f"{year}-{month:02d}")]),
            "budget_status": self.check_budget_status(year, month)
        }
