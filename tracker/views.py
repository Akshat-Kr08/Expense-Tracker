from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.db.models import Sum
from datetime import datetime, timedelta
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend to avoid tkinter issues
import matplotlib.pyplot as plt
import io
import base64
from io import BytesIO
import pandas as pd
from openpyxl.utils import get_column_letter
from tracker.models import IncomeSource, ExpenseCategory, UserProfile
from tracker.forms import IncomeForm, ExpenseForm

def get_chart_image(data, labels, title, chart_type='pie'):
    """Generate chart image and return as base64"""
    fig, ax = plt.subplots(figsize=(8, 5))
    fig.patch.set_facecolor('#f8f9fa')
    
    if chart_type == 'pie':
        ax.pie(data, labels=labels, autopct='%1.1f%%', startangle=90)
    elif chart_type == 'bar':
        ax.bar(labels, data, color='#4CAF50')
        ax.set_ylabel('Amount')
    elif chart_type == 'line':
        ax.plot(labels, data, marker='o', linestyle='-', color='#2196F3')
        ax.set_ylabel('Amount')
    
    ax.set_title(title, fontsize=12, fontweight='bold')
    
    buffer = BytesIO()
    fig.savefig(buffer, format='png', bbox_inches='tight')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close(fig)
    plt.clf()  # Clear the current figure
    buffer.close()  # Close the buffer
    return image_base64

@login_required(login_url='login')
def dashboard_view(request):
    user = request.user
    today = datetime.now().date()
    month_start = today.replace(day=1)
    
    # Get income and expense data
    total_income = IncomeSource.objects.filter(user=user).aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense = ExpenseCategory.objects.filter(user=user).aggregate(Sum('amount'))['amount__sum'] or 0
    balance = total_income - total_expense
    
    # Current month data
    month_income = IncomeSource.objects.filter(user=user, date__gte=month_start).aggregate(Sum('amount'))['amount__sum'] or 0
    month_expense = ExpenseCategory.objects.filter(user=user, date__gte=month_start).aggregate(Sum('amount'))['amount__sum'] or 0
    month_balance = month_income - month_expense
    
    # Recent transactions
    recent_income = IncomeSource.objects.filter(user=user)[:5]
    recent_expense = ExpenseCategory.objects.filter(user=user)[:5]
    
    # Charts - Category wise expenses
    expenses_by_category = ExpenseCategory.objects.filter(user=user).values('category').annotate(total=Sum('amount')).order_by('-total')
    if expenses_by_category:
        categories = [cat['category'] for cat in expenses_by_category]
        amounts = [float(cat['total']) for cat in expenses_by_category]
        category_chart = get_chart_image(amounts, categories, 'Expenses by Category', 'pie')
    else:
        category_chart = None
    
    # Charts - Income wise
    income_by_source = IncomeSource.objects.filter(user=user).values('source').annotate(total=Sum('amount')).order_by('-total')
    if income_by_source:
        sources = [inc['source'] for inc in income_by_source]
        amounts = [float(inc['total']) for inc in income_by_source]
        income_chart = get_chart_image(amounts, sources, 'Income by Source', 'pie')
    else:
        income_chart = None
    
    # Monthly trend (last 6 months)
    monthly_data = []
    for i in range(5, -1, -1):
        month_date = today - timedelta(days=30*i)
        month_start_date = month_date.replace(day=1)
        month_end_date = (month_start_date + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        
        month_income = IncomeSource.objects.filter(user=user, date__range=[month_start_date, month_end_date]).aggregate(Sum('amount'))['amount__sum'] or 0
        month_expense = ExpenseCategory.objects.filter(user=user, date__range=[month_start_date, month_end_date]).aggregate(Sum('amount'))['amount__sum'] or 0
        monthly_data.append({
            'month': month_date.strftime('%b'),
            'income': float(month_income),
            'expense': float(month_expense)
        })
    
    context = {
        'total_income': total_income,
        'total_expense': total_expense,
        'balance': balance,
        'month_income': month_income,
        'month_expense': month_expense,
        'month_balance': month_balance,
        'recent_income': recent_income,
        'recent_expense': recent_expense,
        'category_chart': category_chart,
        'income_chart': income_chart,
        'monthly_data': monthly_data,
    }
    return render(request, 'tracker/dashboard.html', context)

@login_required(login_url='login')
def add_income_view(request):
    if request.method == 'POST':
        form = IncomeForm(request.POST)
        if form.is_valid():
            income = form.save(commit=False)
            income.user = request.user
            income.save()
            messages.success(request, 'Income added successfully.')
            return redirect('dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = IncomeForm()
    return render(request, 'tracker/add_income.html', {'form': form})

@login_required(login_url='login')
def add_expense_view(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.user = request.user
            expense.save()
            messages.success(request, 'Expense added successfully.')
            return redirect('dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = ExpenseForm()
    return render(request, 'tracker/add_expense.html', {'form': form})

@login_required(login_url='login')
def view_income_view(request):
    income = IncomeSource.objects.filter(user=request.user)
    context = {'income': income}
    return render(request, 'tracker/view_income.html', context)

@login_required(login_url='login')
def view_expense_view(request):
    expense = ExpenseCategory.objects.filter(user=request.user)
    context = {'expense': expense}
    return render(request, 'tracker/view_expense.html', context)

@login_required(login_url='login')
def delete_income_view(request, pk):
    income = get_object_or_404(IncomeSource, pk=pk, user=request.user)
    income.delete()
    messages.success(request, 'Income deleted successfully.')
    return redirect('view_income')

@login_required(login_url='login')
def delete_expense_view(request, pk):
    expense = get_object_or_404(ExpenseCategory, pk=pk, user=request.user)
    expense.delete()
    messages.success(request, 'Expense deleted successfully.')
    return redirect('view_expense')

@login_required(login_url='login')
def export_income_view(request):
    income = IncomeSource.objects.filter(user=request.user).order_by('-date')
    
    if not income.exists():
        messages.warning(request, 'No income records to export.')
        return redirect('view_income')
    
    # Prepare data for export
    data = []
    for inc in income:
        data.append({
            'Source': inc.get_source_display(),
            'Amount': float(inc.amount),
            'Date': inc.date.strftime('%Y-%m-%d'),
            'Description': inc.description or ''
        })
    
    df = pd.DataFrame(data)
    
    # Create Excel file
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    filename = f"income_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    # Write to Excel with formatting
    with pd.ExcelWriter(response, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Income')
        
        # Get the worksheet for formatting
        worksheet = writer.sheets['Income']
        
        # Auto-adjust column widths
        for idx, col in enumerate(df.columns, 1):
            max_length = max(
                df[col].astype(str).map(len).max(),
                len(str(col))
            )
            worksheet.column_dimensions[get_column_letter(idx)].width = min(max_length + 2, 50)
    
    messages.success(request, 'Income data exported successfully!')
    return response

@login_required(login_url='login')
def export_expense_view(request):
    expense = ExpenseCategory.objects.filter(user=request.user).order_by('-date')
    
    if not expense.exists():
        messages.warning(request, 'No expense records to export.')
        return redirect('view_expense')
    
    # Prepare data for export
    data = []
    for exp in expense:
        data.append({
            'Category': exp.get_category_display(),
            'Amount': float(exp.amount),
            'Date': exp.date.strftime('%Y-%m-%d'),
            'Description': exp.description or ''
        })
    
    df = pd.DataFrame(data)
    
    # Create Excel file
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    filename = f"expense_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    # Write to Excel with formatting
    with pd.ExcelWriter(response, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Expense')
        
        # Get the worksheet for formatting
        worksheet = writer.sheets['Expense']
        
        # Auto-adjust column widths
        for idx, col in enumerate(df.columns, 1):
            max_length = max(
                df[col].astype(str).map(len).max(),
                len(str(col))
            )
            worksheet.column_dimensions[get_column_letter(idx)].width = min(max_length + 2, 50)
    
    messages.success(request, 'Expense data exported successfully!')
    return response

@login_required(login_url='login')
def delete_account_view(request):
    if request.method == 'POST':
        user = request.user
        user.delete()
        messages.success(request, 'Account deleted successfully.')
        return redirect('login')
    return render(request, 'tracker/delete_account.html')