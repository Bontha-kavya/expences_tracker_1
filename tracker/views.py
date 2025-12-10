from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import models
from django.http import JsonResponse
from datetime import datetime, timedelta, date
from decimal import Decimal, InvalidOperation
from django.db.models import Sum, Count
from collections import defaultdict # To help with grouping for charts
import json
from django.conf import settings

from .models import UserProfile, Expense, Income

# Create your views here.

def index(request):
    """Redirect to home or login based on auth status"""
    if request.user.is_authenticated:
        return redirect('home')
    return redirect('login')


def register(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        
        # Validation
        if not username or not email or not password1 or not password2:
            messages.error(request, 'All fields are required!')
            return redirect('register')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
            return redirect('register')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered!')
            return redirect('register')
        
        if password1 != password2:
            messages.error(request, 'Passwords do not match!')
            return redirect('register')
        
        if len(password1) < 8:
            messages.error(request, 'Password must be at least 8 characters long!')
            return redirect('register')
        
        # Create user
        user = User.objects.create_user(username=username, email=email, password=password1)
        
        # Create user profile
        UserProfile.objects.create(user=user)
        
        messages.success(request, 'Registration successful! Please log in.')
        return redirect('login')
    
    return render(request, 'register.html')


def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {username}!')
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password!')
            return redirect('login')
    
    return render(request, 'login.html')


def logout_view(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully!')
    return redirect('login')


@login_required(login_url='login')
def home(request):
    """Home/Dashboard view"""
    # Get recent expenses (last 5)
    recent_expenses_qs = Expense.objects.filter(user=request.user).order_by('-date', '-time')[:5]
    
    # Calculate total spending
    total_spending_decimal = Expense.objects.filter(user=request.user).aggregate(
        total=models.Sum('amount')
    )['total'] or Decimal('0.00')
    
    # Get monthly spending
    today = datetime.now().date()
    first_day_of_month = today.replace(day=1)
    monthly_spending_decimal = Expense.objects.filter(
        user=request.user,
        date__gte=first_day_of_month
    ).aggregate(total=models.Sum('amount'))['total'] or Decimal('0.00')
    
    # Treat stored amounts as INR (no conversion)
    total_spending_inr = float(total_spending_decimal.quantize(Decimal('0.01')))
    monthly_spending_inr = float(monthly_spending_decimal.quantize(Decimal('0.01')))

    # Ensure recent expenses show stored amount as INR (no rate applied)
    recent_expenses = []
    for exp in recent_expenses_qs:
        try:
            exp.amount_inr = float(Decimal(exp.amount).quantize(Decimal('0.01')))
        except Exception:
            exp.amount_inr = 0.00
        recent_expenses.append(exp)

    # Category spending: use totals directly, no conversion
    qs = Expense.objects.filter(user=request.user).values('category').annotate(
        total=models.Sum('amount')
    )

    # Build a list with percentage (0-100) for each category so templates can use it safely
    category_spending = []
    for item in qs:
        amt_decimal = item.get('total') or Decimal('0.00')
        if total_spending_decimal > Decimal('0.00'):
            percent = (amt_decimal / total_spending_decimal) * Decimal('100')
        else:
            percent = Decimal('0.00')
        
        # cap between 0 and 100
        percent = max(Decimal('0.00'), min(Decimal('100.00'), percent))

        category_spending.append({
            'category': item.get('category'),
            'total': float(amt_decimal),
            'total_inr': float(amt_decimal.quantize(Decimal('0.01'))), # no conversion
            'percentage': float(percent),
        })

    # Compute alert messages if enabled
    alerts = []
    try:
        user_profile = UserProfile.objects.get(user=request.user)
        if user_profile.alerts_enabled:
            # Trend alert: compare last 30 days vs previous 30 days
            last_30_date = today - timedelta(days=30)
            prev_30_start_date = last_30_date - timedelta(days=30)

            sum_last_30_decimal = Expense.objects.filter(user=request.user, date__gte=last_30_date).aggregate(total=models.Sum('amount'))['total'] or Decimal('0.00')
            sum_prev_30_decimal = Expense.objects.filter(user=request.user, date__gte=prev_30_start_date, date__lt=last_30_date).aggregate(total=models.Sum('amount'))['total'] or Decimal('0.00')

            if sum_prev_30_decimal > Decimal('0.00') and sum_last_30_decimal > sum_prev_30_decimal:
                alerts.append({'type': 'warning', 'message': 'Your expenses are increasing compared to the previous period.'})

            # Budget alert: if budget > 0 and total_spending_inr exceeds or is near budget
            budget_decimal = user_profile.budget or Decimal('0.00')

            if budget_decimal > Decimal('0.00') and total_spending_decimal >= budget_decimal: # Compare Decimals
                alerts.append({'type': 'danger', 'message': 'Your expenses have reached or exceeded your budget.'})
            elif budget_decimal > Decimal('0.00') and total_spending_decimal >= (budget_decimal * Decimal('0.8')): # Compare Decimals
                alerts.append({'type': 'info', 'message': 'Your expenses are nearing your budget (>= 80%).'})
    except UserProfile.DoesNotExist:
        alerts = []

    
    context = {
        'recent_expenses': recent_expenses,
        'total_spending': float(total_spending_decimal), # Convert to float for template
        'monthly_spending': float(monthly_spending_decimal), # Convert to float for template
        'category_spending': category_spending,
        'alerts': alerts,
        'total_spending_inr': total_spending_inr,
        'monthly_spending_inr': monthly_spending_inr,
        'currency_symbol': getattr(settings, 'CURRENCY_SYMBOL', '₹'),
    }
    
    # --- NEW: read month/year from GET safely and prepare defaults ---
    sel_month = request.GET.get('month')  # may be None or string like '5'
    sel_year_str = request.GET.get('year')  # may be None
    # default current values
    current_year = today.year
    selected_month = None
    selected_year = None
    try:
        if sel_month:
            selected_month = int(sel_month)
        if sel_year_str:
            selected_year = int(sel_year_str)
    except (ValueError, TypeError):
        selected_month = None
        selected_year = None
    # fallback for template use
    selected_month = selected_month or ''
    selected_year = selected_year or current_year
    # --- END NEW ---

    # --- NEW: compute selected_month_summary if user provided a valid month (1-12) ---
    selected_month_summary = None
    try:
        if sel_month:
            m = int(sel_month)
            y = int(sel_year_str) if sel_year_str else today.year
            if 1 <= m <= 12:
                month_expenses_qs = Expense.objects.filter(user=request.user, date__year=y, date__month=m)
                month_incomes_qs = Income.objects.filter(user=request.user, date__year=y, date__month=m)

                month_total_expenses = month_expenses_qs.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
                month_total_incomes = month_incomes_qs.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')

                month_expense_count = month_expenses_qs.count()
                month_income_count = month_incomes_qs.count()

                month_avg_expense = (month_total_expenses / month_expense_count) if month_expense_count > 0 else Decimal('0.00')
                month_avg_income = (month_total_incomes / month_income_count) if month_income_count > 0 else Decimal('0.00')

                month_cat_qs = month_expenses_qs.values('category').annotate(total=Sum('amount'), count=Count('id')).order_by('-total')
                month_category_spending = []
                for it in month_cat_qs:
                    amt = it.get('total') or Decimal('0.00')
                    percent = (amt / month_total_expenses * Decimal('100')) if month_total_expenses > Decimal('0.00') else Decimal('0.00')
                    month_category_spending.append({
                        'category': it.get('category'),
                        'total': float(Decimal(amt).quantize(Decimal('0.01'))),
                        'count': it.get('count'),
                        'percentage': float(percent.quantize(Decimal('0.01')))
                    })

                months_names = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
                selected_month_summary = {
                    'year': y,
                    'month': m,
                    'month_name': months_names[m-1],
                    'total_expenses': float(month_total_expenses.quantize(Decimal('0.01'))),
                    'total_incomes': float(month_total_incomes.quantize(Decimal('0.01'))),
                    'expense_count': month_expense_count,
                    'income_count': month_income_count,
                    'avg_expense': float(month_avg_expense.quantize(Decimal('0.01'))),
                    'avg_income': float(month_avg_income.quantize(Decimal('0.01'))),
                    'net_balance': float((month_total_incomes - month_total_expenses).quantize(Decimal('0.01'))),
                    'category_spending': month_category_spending,
                }
    except Exception:
        selected_month_summary = None
    # --- END NEW ---
    
    # --- NEW: if a month was selected, show only that month's data on the page and persist selection in session ---
    if sel_month:
        # recent 5 for the selected month
        month_recent_qs = month_expenses_qs.order_by('-date', '-time')[:5]
        recent_expenses = []
        for exp in month_recent_qs:
            try:
                exp.amount_inr = float(Decimal(str(exp.amount)).quantize(Decimal('0.01')))
            except Exception:
                exp.amount_inr = 0.00
            recent_expenses.append(exp)

        # override totals and category_spending with selected month values
        total_spending_inr = selected_month_summary.get('total_expenses', 0.00)
        monthly_spending_inr = selected_month_summary.get('total_expenses', 0.00)
        category_spending = []
        for c in selected_month_summary.get('category_spending', []):
            category_spending.append({
                'category': c.get('category'),
                'total': c.get('total'),
                'total_inr': c.get('total'),
                'percentage': c.get('percentage'),
            })

    # Persist selection in session so dashboard can use it
    try:
        if sel_month:
            request.session['selected_month'] = int(sel_month)
            request.session['selected_year'] = int(sel_year_str) if sel_year_str else today.year
        else:
            request.session.pop('selected_month', None)
            request.session.pop('selected_year', None)
    except Exception:
        pass
    # --- END NEW ---

    # --- NEW: compute selected-month totals and budget remaining for Home display ---
    # Use GET params if provided (we already parsed sel_month/sel_year earlier in the file),
    # fall back to None when not present.
    try:
        sel_month_param = request.GET.get('month')
        sel_year_param = request.GET.get('year')
        if sel_month_param:
            sel_m = int(sel_month_param)
            sel_y = int(sel_year_param) if sel_year_param else today.year
            if 1 <= sel_m <= 12:
                # month total (Decimal)
                month_total_decimal = Expense.objects.filter(
                    user=request.user, date__year=sel_y, date__month=sel_m
                ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
            else:
                month_total_decimal = None
        else:
            month_total_decimal = None
    except (ValueError, TypeError):
        month_total_decimal = None

    # read user budget (Decimal) if present
    try:
        up = UserProfile.objects.get_or_create(user=request.user)[0]
        budget_decimal = up.budget or Decimal('0.00')
    except Exception:
        budget_decimal = Decimal('0.00')

    # If a month is selected, show totals for that month and compute remaining against budget
    if month_total_decimal is not None:
        total_spending_inr = float(month_total_decimal.quantize(Decimal('0.01')))
        monthly_spending_inr = total_spending_inr
        if budget_decimal > Decimal('0.00'):
            budget_remaining_decimal = budget_decimal - month_total_decimal
            budget_remaining_value = float(budget_remaining_decimal.quantize(Decimal('0.01')))
        else:
            budget_remaining_value = None
    else:
        # keep previously computed totals (overall/current-month) and set remaining based on current month
        try:
            # if budget exists, compute remaining for current month (first_day_of_month earlier computed)
            if budget_decimal > Decimal('0.00'):
                budget_remaining_decimal = budget_decimal - monthly_spending_decimal
                budget_remaining_value = float(budget_remaining_decimal.quantize(Decimal('0.01')))
            else:
                budget_remaining_value = None
        except Exception:
            budget_remaining_value = None

    # Expose budget and remaining values to template (budget_inr always present)
    budget_inr_value = float(budget_decimal.quantize(Decimal('0.01'))) if budget_decimal is not None else None
    # --- END NEW ---

    context.update({
        # existing keys...
        'recent_expenses': recent_expenses,
        'total_spending_inr': total_spending_inr,
        'monthly_spending_inr': monthly_spending_inr,
        'currency_symbol': getattr(settings, 'CURRENCY_SYMBOL', '₹'),
        # new budget values
        'budget_inr': budget_inr_value,
        'budget_remaining': budget_remaining_value,
        # selection/context keys
        'selected_month_summary': selected_month_summary,
        'selected_month': selected_month,
        'selected_year': selected_year,
        'current_year': current_year,
    })

    return render(request, 'home.html', context)


@login_required(login_url='login')
def profile(request):
    """User profile view"""
    # Use get_or_create to ensure a UserProfile always exists for the user
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        user_profile.bio = request.POST.get('bio', '')
        user_profile.phone = request.POST.get('phone', '')
        # notification toggle and budget
        alerts_enabled = request.POST.get('alerts_enabled')
        user_profile.alerts_enabled = True if alerts_enabled == 'on' else False
        budget_val = request.POST.get('budget')
        try:
            user_profile.budget = Decimal(budget_val) if budget_val not in (None, '') else Decimal('0.00')
        except Exception:
            user_profile.budget = user_profile.budget # Keep existing budget if conversion fails
        user_profile.save()
        
        # Update user info
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')
        request.user.save()
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')
    
    # compute total spending for this user and convert to INR
    total_spending_decimal = Expense.objects.filter(user=request.user).aggregate(
        total=models.Sum('amount')
    )['total'] or Decimal('0.00')

    total_spending_inr = float(total_spending_decimal.quantize(Decimal('0.01')))

    context = {
        'user_profile': user_profile,
        'total_spending': float(total_spending_decimal), # Convert to float for template
        'total_spending_inr': total_spending_inr,
        'currency_symbol': getattr(settings, 'CURRENCY_SYMBOL', '₹'),
    }
    return render(request, 'profile.html', context)


@login_required(login_url='login')
def dashboard(request):
    """Dashboard view with expenses analytics"""
    # Handle POST requests first (add expense/income actions) - these now go to dedicated views
    # No need for the 'action' branching here anymore as forms target specific URLs

    # --- GET request logic ---
    # start from base querysets
    user_expenses_qs = Expense.objects.filter(user=request.user).order_by('-date', '-time')
    user_incomes_qs = Income.objects.filter(user=request.user).order_by('-date', '-time')

    # Read month/year selection: prefer GET, fallback to session, else None
    sel_month = request.GET.get('month')
    sel_year = request.GET.get('year')

    if not sel_month:
        sel_month = request.session.get('selected_month', None)
    if not sel_year:
        sel_year = request.session.get('selected_year', None)

    # normalize and decide whether to filter by month
    filter_by_month = False
    try:
        if sel_month not in (None, '', 'None'):
            sel_month = int(sel_month)
            sel_year = int(sel_year) if sel_year not in (None, '', 'None') else date.today().year
            if 1 <= sel_month <= 12:
                filter_by_month = True
    except (ValueError, TypeError):
        sel_month = None
        sel_year = None
        filter_by_month = False

    # Apply month filter if requested
    if filter_by_month:
        user_expenses = user_expenses_qs.filter(date__year=sel_year, date__month=sel_month)
        user_incomes = user_incomes_qs.filter(date__year=sel_year, date__month=sel_month)
    else:
        user_expenses = user_expenses_qs
        user_incomes = user_incomes_qs

    # Get selected year for monthly chart (default to current year)
    selected_year_for_chart = request.GET.get('year', date.today().year)
    try:
        selected_year_for_chart = int(selected_year_for_chart)
    except (ValueError, TypeError):
        selected_year_for_chart = date.today().year

    # Calculations for expenses
    total_expenses_decimal = user_expenses.aggregate(Sum('amount'))['amount__sum'] or Decimal('0.00')
    expense_count = user_expenses.count()
    avg_decimal = (total_expenses_decimal / expense_count) if expense_count > 0 else Decimal('0.00')

    # Calculations for incomes
    total_income_decimal = user_incomes.aggregate(Sum('amount'))['amount__sum'] or Decimal('0.00')
    income_count = user_incomes.count()
    avg_income_decimal = (total_income_decimal / income_count) if income_count > 0 else Decimal('0.00')

    # Calculate remaining balance (Income - Expense)
    remaining_balance_decimal = total_income_decimal - total_expenses_decimal

    # Budget-related calculations (use current month always or selected month if filtering)
    budget_inr_decimal = Decimal('0.00')
    try:
        user_profile = UserProfile.objects.get_or_create(user=request.user)[0]
        budget_inr_decimal = user_profile.budget or Decimal('0.00')
    except Exception:
        budget_inr_decimal = Decimal('0.00')

    if filter_by_month:
        current_month = sel_month
        current_year = sel_year
    else:
        current_month = date.today().month
        current_year = date.today().year

    monthly_spending_decimal = user_expenses_qs.filter(date__month=current_month, date__year=current_year).aggregate(Sum('amount'))['amount__sum'] or Decimal('0.00')

    budget_used_pct_decimal = (monthly_spending_decimal / budget_inr_decimal * Decimal('100')) if budget_inr_decimal > Decimal('0.00') else Decimal('0.00')
    budget_remaining_decimal = budget_inr_decimal - monthly_spending_decimal

    # --- Data for Monthly Expenses/Incomes Chart ---
    months_labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    
    monthly_expenses_data = [0.0] * 12
    monthly_incomes_data = [0.0] * 12

    # For chart we keep year-based aggregation using selected_year_for_chart
    expenses_by_month = Expense.objects.filter(user=request.user, date__year=selected_year_for_chart).values('date__month').annotate(total=Sum('amount'))
    for entry in expenses_by_month:
        month_index = entry['date__month'] - 1
        monthly_expenses_data[month_index] = float(Decimal(entry['total']).quantize(Decimal('0.01')))

    incomes_by_month = Income.objects.filter(user=request.user, date__year=selected_year_for_chart).values('date__month').annotate(total=Sum('amount'))
    for entry in incomes_by_month:
        month_index = entry['date__month'] - 1
        monthly_incomes_data[month_index] = float(Decimal(entry['total']).quantize(Decimal('0.01')))

    # Ensure each expense has amount_inr
    for exp in user_expenses:
        try:
            exp.amount_inr = float(Decimal(str(exp.amount)).quantize(Decimal('0.01')))
        except Exception:
            exp.amount_inr = 0.00

    # For incomes: set a safe attribute 'amount_display' for template rendering
    for inc in user_incomes:
        try:
            inc.amount_display = float(Decimal(str(inc.amount)).quantize(Decimal('0.01')))
        except Exception:
            # fallback to numeric conversion or 0.00
            try:
                inc.amount_display = float(inc.amount)
            except Exception:
                inc.amount_display = 0.00

    # --- Data for Category Breakdown ---
    category_spending_data = user_expenses.values('category').annotate(
        total=Sum('amount'),
        count=Count('id') 
    ).order_by('-total')

    category_stats = []
    total_for_category_breakdown_decimal = total_expenses_decimal 
    for stat in category_spending_data:
        category_display = dict(Expense.CATEGORY_CHOICES).get(stat['category'], stat['category'])
        
        stat_total_decimal = stat['total']
        
        category_stats.append({
            'category': stat['category'],
            'category_display': category_display,
            'total': float(stat_total_decimal), # Convert to float for template display
            'total_inr': float(stat_total_decimal.quantize(Decimal('0.01'))), # Assuming total_inr is not currency-converted in this context
            'count': stat['count'],
            'percentage': (stat_total_decimal / total_for_category_breakdown_decimal * Decimal('100')) if total_for_category_breakdown_decimal > Decimal('0.00') else Decimal('0.00')
        })

    total_for_width_ratio_decimal = total_expenses_decimal 

    context = {
        'expenses': user_expenses,
        'incomes': user_incomes,
        'selected_month': sel_month if filter_by_month else '',
        'selected_year': sel_year if filter_by_month else '',
        'currency_symbol': getattr(settings, 'CURRENCY_SYMBOL', '₹'),
        'expense_count': expense_count,
        'total_expenses_inr': float(total_expenses_decimal.quantize(Decimal('0.01'))),
        'avg_inr': float(avg_decimal),
        'total_income_inr': float(total_income_decimal),
        'income_count': income_count,
        'avg_income_inr': float(avg_income_decimal),
        'remaining_balance': float(remaining_balance_decimal),
        
        # Chart data already converted to float
        'months_labels_json': json.dumps(months_labels), # Use json.dumps for safe JSON serialization
        'monthly_by_year_inr_json': monthly_expenses_data,
        'monthly_income_by_year_inr_json': monthly_incomes_data, # Use json.dumps
        'selected_year': selected_year_for_chart,

        'budget_inr': float(budget_inr_decimal),
        'monthly_spending_inr': float(monthly_spending_decimal.quantize(Decimal('0.01'))),
        'budget_used_pct': float(budget_used_pct_decimal),
        'budget_remaining': float(budget_remaining_decimal),
        
        'category_stats': category_stats,
        'total_expenses': float(total_for_width_ratio_decimal),
        'selected_category': request.GET.get('category', ''),
    }
    return render(request, 'dashboard.html', context)


@login_required
def add_income(request):
	if request.method == 'POST':
		title = request.POST.get('title')
		amount = request.POST.get('amount')
		source = request.POST.get('source')
		date_str = request.POST.get('date')
		description = request.POST.get('description')
		
		try:
			income_date = date.fromisoformat(date_str) if date_str else date.today()
			# validate amount
			amount_dec = Decimal(str(amount)) if amount not in (None, '') else None
			if amount_dec is None:
				raise InvalidOperation("Empty amount")
			Income.objects.create(
				user=request.user,
				title=title,
				amount=amount_dec,
				source=source,
				date=income_date,
				description=description
			)
			messages.success(request, 'Income added successfully!')
		except (InvalidOperation, ValueError):
			messages.error(request, 'Invalid amount or date for income.')
		except Exception as e:
			messages.error(request, f'Error adding income: {e}')
		return redirect('dashboard')
	messages.error(request, 'Invalid request to add income.')
	return redirect('dashboard')

@login_required
def edit_income(request, income_id):
	income = get_object_or_404(Income, id=income_id, user=request.user)
	if request.method == 'POST':
		income.title = request.POST.get('title')
		try:
			income.amount = Decimal(str(request.POST.get('amount')))
		except (InvalidOperation, TypeError):
			messages.error(request, 'Invalid amount format.')
			return redirect('dashboard')
		income.source = request.POST.get('source')
		date_str = request.POST.get('date') 
		income.description = request.POST.get('description')
		try:
			income.date = date.fromisoformat(date_str)
			income.save()
			messages.success(request, 'Income updated successfully!')
		except ValueError:
			messages.error(request, 'Invalid date format.')
		except Exception as e:
			messages.error(request, f'Error updating income: {e}')
		return redirect('dashboard')
	messages.error(request, 'Invalid request to edit income.')
	return redirect('dashboard') # Or render edit form

@login_required
def delete_income(request, income_id):
    income = get_object_or_404(Income, id=income_id, user=request.user)
    if request.method == 'POST':
        try:
            income.delete()
            messages.success(request, 'Income deleted successfully!')
        except Exception as e:
            messages.error(request, f'Error deleting income: {e}')
        return redirect('dashboard')
    messages.error(request, 'Invalid request to delete income.')
    return redirect('dashboard') # Or render confirmation page


# --- Existing Expense-related views (ensure these exist) ---
@login_required
def add_expense(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        amount = request.POST.get('amount')
        category = request.POST.get('category')
        date_str = request.POST.get('date')
        description = request.POST.get('description')

        try:
            expense_date = date.fromisoformat(date_str) if date_str else date.today()
            # Ensure amount is Decimal when creating to match model field type
            Expense.objects.create(
                user=request.user,
                title=title,
                amount=Decimal(amount), # Store as Decimal
                category=category,
                date=expense_date,
                description=description
            )
            messages.success(request, 'Expense added successfully!')
        except ValueError:
            messages.error(request, 'Invalid amount or date for expense.')
        except Exception as e:
            messages.error(request, f'Error adding expense: {e}')
        return redirect('dashboard')
    messages.error(request, 'Invalid request to add expense.')
    return redirect('dashboard')


@login_required
def edit_expense(request, expense_id):
    expense = get_object_or_404(Expense, id=expense_id, user=request.user)
    if request.method == 'POST':
        expense.title = request.POST.get('title')
        expense.amount = Decimal(request.POST.get('amount')) # Ensure amount is Decimal
        expense.category = request.POST.get('category')
        date_str = request.POST.get('date') 
        expense.description = request.POST.get('description')
        try:
            expense.date = date.fromisoformat(date_str) 
            expense.save()
            messages.success(request, 'Expense updated successfully!')
        except ValueError:
            messages.error(request, 'Invalid date format.')
        except Exception as e:
            messages.error(request, f'Error updating expense: {e}')
        return redirect('dashboard')
    messages.error(request, 'Invalid request to edit expense.')
    return redirect('dashboard') # Or render edit form


@login_required
def delete_expense(request, expense_id):
    expense = get_object_or_404(Expense, id=expense_id, user=request.user)
    if request.method == 'POST':
        try:
            expense.delete()
            messages.success(request, 'Expense deleted successfully!')
        except Exception as e:
            messages.error(request, f'Error deleting expense: {e}')
        return redirect('dashboard')
    messages.error(request, 'Invalid request to delete expense.')
    return redirect('dashboard') # Or render confirmation page

# ... any other views ...
