"""
Charts and Analytics - Real-time graphs for progress and finance
Uses matplotlib for visualization
"""

import matplotlib
matplotlib.use('Agg')  # Must be set before importing pyplot to avoid Qt5Agg backend conflict
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import io
from PIL import Image


class ChartGenerator:
    """Generates charts and graphs for visualization"""
    
    @staticmethod
    def create_task_progress_chart(daily_progress_list: List) -> Image.Image:
        """Create task completion progress chart (last 7 days)"""
        if not daily_progress_list:
            return None
        
        # Get last 7 days
        progress_data = daily_progress_list[-7:]
        
        dates = [p.date for p in progress_data]
        completed = [p.tasks_completed for p in progress_data]
        total = [p.tasks_total for p in progress_data]
        
        fig, ax = plt.subplots(figsize=(10, 6), facecolor='#1a1a1a')
        ax.set_facecolor('#1a1a1a')
        
        # Plot lines
        ax.plot(dates, completed, marker='o', color='#5e7ce0', linewidth=2.5, 
                label='Completed', markersize=8)
        ax.plot(dates, total, marker='s', color='#e74c3c', linewidth=2.5, 
                label='Total Tasks', markersize=8)
        
        ax.set_xlabel('Date', color='#e0e0e0', fontsize=10)
        ax.set_ylabel('Tasks', color='#e0e0e0', fontsize=10)
        ax.set_title('Weekly Task Progress', color='#e0e0e0', fontsize=14, fontweight='bold')
        ax.tick_params(colors='#e0e0e0')
        ax.legend(facecolor='#2a2a2a', edgecolor='#5e7ce0', labelcolor='#e0e0e0')
        ax.grid(True, alpha=0.2, color='#5e7ce0')
        
        plt.tight_layout()
        
        # Convert to PIL Image
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=100, facecolor='#1a1a1a')
        buf.seek(0)
        image = Image.open(buf)
        plt.close()
        
        return image
    
    @staticmethod
    def create_productivity_chart(daily_progress_list: List) -> Image.Image:
        """Create productivity score trend chart (last 30 days)"""
        if not daily_progress_list:
            return None
        
        # Get last 30 days
        progress_data = daily_progress_list[-30:]
        
        dates = [p.date for p in progress_data]
        scores = [p.productivity_score for p in progress_data]
        
        fig, ax = plt.subplots(figsize=(10, 6), facecolor='#1a1a1a')
        ax.set_facecolor('#1a1a1a')
        
        # Create bar chart
        colors = ['#5e7ce0' if s >= 70 else '#f39c12' if s >= 50 else '#e74c3c' 
                  for s in scores]
        ax.bar(dates, scores, color=colors, alpha=0.8, edgecolor='#5e7ce0')
        
        # Add average line
        avg_score = sum(scores) / len(scores) if scores else 0
        ax.axhline(y=avg_score, color='#2ecc71', linestyle='--', linewidth=2, 
                   label=f'Average: {avg_score:.1f}')
        
        ax.set_xlabel('Date', color='#e0e0e0', fontsize=10)
        ax.set_ylabel('Productivity Score', color='#e0e0e0', fontsize=10)
        ax.set_title('Monthly Productivity Trend', color='#e0e0e0', fontsize=14, fontweight='bold')
        ax.set_ylim(0, 100)
        ax.tick_params(colors='#e0e0e0')
        ax.legend(facecolor='#2a2a2a', edgecolor='#5e7ce0', labelcolor='#e0e0e0')
        ax.grid(True, alpha=0.2, axis='y', color='#5e7ce0')
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=100, facecolor='#1a1a1a')
        buf.seek(0)
        image = Image.open(buf)
        plt.close()
        
        return image
    
    @staticmethod
    def create_finance_chart(finance_data: Dict[str, float]) -> Image.Image:
        """Create pie chart for expense breakdown"""
        if not finance_data:
            return None
        
        fig, ax = plt.subplots(figsize=(10, 6), facecolor='#1a1a1a')
        ax.set_facecolor('#1a1a1a')
        
        categories = list(finance_data.keys())
        amounts = list(finance_data.values())
        
        # Color palette
        colors = ['#5e7ce0', '#2ecc71', '#e74c3c', '#f39c12', '#9b59b6', 
                  '#1abc9c', '#e67e22', '#34495e', '#c0392b', '#2980b9']
        colors = (colors * (len(categories) // len(colors) + 1))[:len(categories)]
        
        wedges, texts, autotexts = ax.pie(amounts, labels=categories, autopct='%1.1f%%',
                                           colors=colors, startangle=90)
        
        # Style text
        for text in texts:
            text.set_color('#e0e0e0')
            text.set_fontsize(10)
        
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(9)
            autotext.set_fontweight('bold')
        
        ax.set_title('Expense Breakdown by Category', color='#e0e0e0', 
                    fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=100, facecolor='#1a1a1a')
        buf.seek(0)
        image = Image.open(buf)
        plt.close()
        
        return image
    
    @staticmethod
    def create_income_vs_expense_chart(transactions: List) -> Image.Image:
        """Create comparison chart of income vs expenses (last 30 days)"""
        if not transactions:
            return None
        
        # Group by date
        data_by_date = {}
        today = datetime.now()
        
        for i in range(30, -1, -1):
            date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            data_by_date[date] = {'income': 0, 'expense': 0}
        
        for transaction in transactions:
            if transaction.date in data_by_date:
                if transaction.transaction_type == 'income':
                    data_by_date[transaction.date]['income'] += transaction.amount
                else:
                    data_by_date[transaction.date]['expense'] += transaction.amount
        
        dates = sorted(data_by_date.keys())
        incomes = [data_by_date[d]['income'] for d in dates]
        expenses = [data_by_date[d]['expense'] for d in dates]
        
        fig, ax = plt.subplots(figsize=(12, 6), facecolor='#1a1a1a')
        ax.set_facecolor('#1a1a1a')
        
        x = range(len(dates))
        width = 0.35
        
        ax.bar([i - width/2 for i in x], incomes, width, label='Income', 
               color='#2ecc71', alpha=0.8, edgecolor='#27ae60')
        ax.bar([i + width/2 for i in x], expenses, width, label='Expense', 
               color='#e74c3c', alpha=0.8, edgecolor='#c0392b')
        
        ax.set_xlabel('Date', color='#e0e0e0', fontsize=10)
        ax.set_ylabel('Amount (₹)', color='#e0e0e0', fontsize=10)
        ax.set_title('Income vs Expenses (Last 30 Days)', color='#e0e0e0', 
                    fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels([d[5:] for d in dates], rotation=45)
        ax.tick_params(colors='#e0e0e0')
        ax.legend(facecolor='#2a2a2a', edgecolor='#5e7ce0', labelcolor='#e0e0e0')
        ax.grid(True, alpha=0.2, axis='y', color='#5e7ce0')
        
        plt.tight_layout()
        
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=100, facecolor='#1a1a1a')
        buf.seek(0)
        image = Image.open(buf)
        plt.close()
        
        return image
    
    @staticmethod
    def create_study_hours_chart(daily_progress_list: List) -> Image.Image:
        """Create study hours trend chart (last 30 days)"""
        if not daily_progress_list:
            return None
        
        progress_data = daily_progress_list[-30:]
        
        dates = [p.date for p in progress_data]
        hours = [p.study_hours for p in progress_data]
        
        fig, ax = plt.subplots(figsize=(10, 6), facecolor='#1a1a1a')
        ax.set_facecolor('#1a1a1a')
        
        ax.fill_between(range(len(dates)), hours, alpha=0.3, color='#5e7ce0')
        ax.plot(dates, hours, marker='o', color='#5e7ce0', linewidth=2.5, markersize=6)
        
        # Add average line
        avg_hours = sum(hours) / len(hours) if hours else 0
        ax.axhline(y=avg_hours, color='#f39c12', linestyle='--', linewidth=2, 
                   label=f'Average: {avg_hours:.1f} hrs')
        
        ax.set_xlabel('Date', color='#e0e0e0', fontsize=10)
        ax.set_ylabel('Study Hours', color='#e0e0e0', fontsize=10)
        ax.set_title('Monthly Study Hours', color='#e0e0e0', fontsize=14, fontweight='bold')
        ax.tick_params(colors='#e0e0e0')
        ax.legend(facecolor='#2a2a2a', edgecolor='#5e7ce0', labelcolor='#e0e0e0')
        ax.grid(True, alpha=0.2, color='#5e7ce0')
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=100, facecolor='#1a1a1a')
        buf.seek(0)
        image = Image.open(buf)
        plt.close()
        
        return image


def image_to_pixmap(image: Image.Image):
    """Convert PIL image to QPixmap for PyQt5"""
    from PyQt5.QtGui import QPixmap, QImage
    
    # Convert PIL to QImage
    data = image.tobytes('raw', 'RGB')
    qimage = QImage(data, image.width, image.height, QImage.Format_RGB888)
    
    # Convert to QPixmap
    return QPixmap.fromImage(qimage)
