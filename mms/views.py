from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from decimal import Decimal

from .models import (
    Mess,
    Membership,
    Meal,
    Bazar,
    Deposit,
    MonthlyBill
)

from .services import get_monthly_mess_report

def home(request):
    return render(request, 'home.html')

def register_view(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Registration successful! এখন Login করো।'
            )
            return redirect('login')

    else:
        form = UserCreationForm()

    return render(request, 'register.html', {'form': form})



#   Manager Login
def login_view(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('dashboard')

        return render(request, 'login.html', {
            'error': 'Invalid username or password.'
        })

    return render(request, 'login.html')



# Manager Logout


@login_required
def logout_view(request):

    if request.method == 'POST':
        logout(request)
        return redirect('login')

    return redirect('dashboard')



#  Manager Dashboard


@login_required
def create_mess_view(request):

    # Manager-এর আগে থেকেই Mess থাকলে Dashboard-এ পাঠাবে
    existing_mess = Mess.objects.filter(
        manager=request.user
    ).first()

    if existing_mess:
        return redirect('dashboard')

    if request.method == 'POST':

        mess_name = request.POST.get('name', '').strip()

        if not mess_name:
            messages.error(request, 'মেসের নাম লিখুন।')

        else:
            Mess.objects.create(
                manager=request.user,
                name=mess_name
            )

            messages.success(
                request,
                'আপনার মেস সফলভাবে তৈরি হয়েছে।'
            )

            return redirect('dashboard')

    return render(request, 'create_mess.html')

@login_required
def dashboard(request):

    today = timezone.localdate()

    mess = Mess.objects.filter(
        manager=request.user
    ).first()

    if not mess:

        context = {
            'mess': None,
            'total_members': 0,
            'today_meals': 0,
            'monthly_bazar': 0,
            'meal_rate': 0,
        }

        return render(request, 'dashboard.html', context)

    total_members = Membership.objects.filter(
        mess=mess
    ).count()

    today_meals = Meal.objects.filter(
        member__mess=mess,
        date=today
    ).aggregate(
        total=Sum('meal') + Sum('guest_meal')
    )['total'] or 0

    monthly_bazar = Bazar.objects.filter(
        mess=mess,
        date__year=today.year,
        date__month=today.month
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    report = get_monthly_mess_report(
        mess,
        today.year,
        today.month
    )

    context = {
        'mess': mess,
        'total_members': total_members,
        'today_meals': today_meals,
        'monthly_bazar': monthly_bazar,
        'meal_rate': report['meal_rate'],
    }

    return render(request, 'dashboard.html', context)


@login_required
def members_page(request):

    mess = Mess.objects.filter(
        manager=request.user
    ).first()

    if not mess:
        return redirect('dashboard')

    members = Membership.objects.filter(
        mess=mess
    ).order_by('id')

    context = {
        'mess': mess,
        'members': members,
    }

    return render(request, 'member.html', context)


@login_required
def meals_page(request):

    mess = Mess.objects.filter(
        manager=request.user
    ).first()

    if not mess:
        return redirect('dashboard')

    members = Membership.objects.filter(
        mess=mess
    ).order_by('id')

    meals = Meal.objects.filter(
        member__mess=mess
    ).select_related(
        'member'
    ).order_by('date')

    context = {
        'mess': mess,
        'members': members,
        'meals': meals,
        'today': timezone.localdate(),
    }

    return render(request, 'meals.html', context)


@login_required
def bazar_page(request):
    mess = Mess.objects.filter(manager=request.user).first()

    if not mess:
        return redirect('dashboard')

    members = Membership.objects.filter(
        mess=mess
    ).order_by('id')

    bazars = Bazar.objects.filter(
        mess=mess
    ).select_related(
        'bought_by'
    ).order_by('-date', '-id')

    total_bazar = bazars.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    context = {
        'mess': mess,
        'members': members,
        'bazars': bazars,
        'total_bazar': total_bazar,
        'today': timezone.localdate(),
    }

    return render(request, 'bazar.html', context)


@login_required
def deposits_page(request):
    mess = Mess.objects.filter(manager=request.user).first()

    if not mess:
        return redirect('dashboard')

    members = Membership.objects.filter(
        mess=mess
    ).order_by('id')

    deposits = Deposit.objects.filter(
        member__mess=mess
    ).select_related(
        'member'
    ).order_by('-date', '-id')

    total_deposit = deposits.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    context = {
        'mess': mess,
        'members': members,
        'deposits': deposits,
        'total_deposit': total_deposit,
        'today': timezone.localdate(),
    }

    return render(request, 'deposits.html', context)

@login_required
def monthly_bills_page(request):
    mess = Mess.objects.filter(manager=request.user).first()

    if not mess:
        return redirect('dashboard')

    bills = MonthlyBill.objects.filter(
        mess=mess
    ).order_by('-month')

    context = {
        'mess': mess,
        'bills': bills,
    }

    return render(request, 'monthly_bills.html', context)


from .services import get_monthly_mess_report


@login_required
def monthly_report_page(request):

    mess = Mess.objects.filter(
        manager=request.user
    ).first()

    if not mess:
        return redirect('dashboard')

    today = timezone.localdate()

    try:
        year = int(request.GET.get('year', today.year))
        month = int(request.GET.get('month', today.month))

        if not 2000 <= year <= 2100 or not 1 <= month <= 12:
            raise ValueError

    except (ValueError, TypeError):
        year = today.year
        month = today.month

    report = get_monthly_mess_report(
        mess=mess,
        year=year,
        month=month
    )

    context = {
        'mess': mess,
        'year': year,
        'month': month,

        'total_bazar': report['total_bazar'],
        'total_meal': report['total_meal'],
        'total_guest_meal': report['total_guest_meal'],
        'total_meals': report['total_meals'],
        'meal_rate': report['meal_rate'],

        'fixed_bills': report['fixed_bills'],
        'fixed_bill_total': report['fixed_bill_total'],
        'total_monthly_expense': report['total_monthly_expense'],

        'member_report': report['member_report'],

        'months': [
            (1, 'January'), (2, 'February'),
            (3, 'March'), (4, 'April'),
            (5, 'May'), (6, 'June'),
            (7, 'July'), (8, 'August'),
            (9, 'September'), (10, 'October'),
            (11, 'November'), (12, 'December'),
        ],
    }

    return render(request, 'monthly_report.html', context)

# viewer pages
def viewer_access_page(request):
    if request.method == 'POST':

        mess_name = request.POST.get('mess_name', '').strip()
        invite_code = request.POST.get('invite_code', '').strip().upper()

        mess = Mess.objects.filter(
            name__iexact=mess_name,
            invite_code=invite_code
        ).first()

        if mess:
            request.session['viewer_mess_id'] = mess.id
            request.session.set_expiry(60 * 60 * 24 * 7)

            return redirect('viewer-data-page')

        return render(request, 'viewer_access.html', {
            'error': 'Invalid Mess Name or Invite Code.'
        })

    return render(request, 'viewer_access.html')


def viewer_data_page(request):

    mess_id = request.session.get('viewer_mess_id')

    if not mess_id:
        return redirect('viewer-access-page')

    try:
        mess = Mess.objects.get(id=mess_id)
    except Mess.DoesNotExist:
        request.session.pop('viewer_mess_id', None)
        return redirect('viewer-access-page')

    today = timezone.localdate()

    try:
        year = int(request.GET.get('year', today.year))
        month = int(request.GET.get('month', today.month))

        if not 2000 <= year <= 2100 or not 1 <= month <= 12:
            raise ValueError

    except (ValueError, TypeError):
        year = today.year
        month = today.month

    report = get_monthly_mess_report(
        mess=mess,
        year=year,
        month=month
    )

    members = Membership.objects.filter(
        mess=mess
    ).order_by('id')

    meals = Meal.objects.filter(
        member__mess=mess,
        date__year=year,
        date__month=month
    ).select_related('member').order_by('date', 'id')

    bazars = Bazar.objects.filter(
        mess=mess,
        date__year=year,
        date__month=month
    ).select_related('bought_by').order_by('-date', '-id')

    deposits = Deposit.objects.filter(
        member__mess=mess,
        date__year=year,
        date__month=month
    ).select_related('member').order_by('-date', '-id')

    total_deposit = deposits.aggregate(
            total=Sum('amount')
        )['total'] or Decimal('0.00')
   
    context = {
        'mess': mess,
        'year': year,
        'month': month,
        'members': members,
        'meals': meals,
        'bazars': bazars,
        'deposits': deposits,
        'total_deposit':total_deposit,
        
        
       

        'total_bazar': report['total_bazar'],
        'total_meal': report['total_meal'],
        'total_guest_meal': report['total_guest_meal'],
        'total_meals': report['total_meals'],
        'meal_rate': report['meal_rate'],
        'fixed_bills': report['fixed_bills'],
        'fixed_bill_total': report['fixed_bill_total'],
        # 'total_monthly_expense': report['total_monthly_expense'],
        'member_report': report['member_report'],
        
        'months': [
            (1, 'January'), (2, 'February'),
            (3, 'March'), (4, 'April'),
            (5, 'May'), (6, 'June'),
            (7, 'July'), (8, 'August'),
            (9, 'September'), (10, 'October'),
            (11, 'November'), (12, 'December'),
        ],
    }

    return render(request, 'viewer_data.html', context)

