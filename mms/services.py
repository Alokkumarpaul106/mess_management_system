
from decimal import Decimal
from django.db.models import Sum

from .models import (
    Meal,
    Bazar,
    Deposit,
    Membership,
    MonthlyBill
)


def get_monthly_mess_report(mess, year, month):

    # Monthly total bazar
    total_bazar = Bazar.objects.filter(
        mess=mess,
        date__year=year,
        date__month=month
    ).aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')


    # Monthly total meals (including guest meals)
    meal_summary = Meal.objects.filter(
        member__mess=mess,
        date__year=year,
        date__month=month
    ).aggregate(
        total_meal=Sum('meal'),
        total_guest_meal=Sum('guest_meal')
    )

    total_meal = meal_summary['total_meal'] or Decimal('0.00')

    total_guest_meal = (
        meal_summary['total_guest_meal'] or Decimal('0.00')
    )

    total_meals = total_meal + total_guest_meal


    # Monthly meal rate
    if total_meals > 0:
        meal_rate = total_bazar / total_meals
    else:
        meal_rate = Decimal('0.00')


    # Member-wise report
    memberships = Membership.objects.filter(
        mess=mess
    )

    member_report = []

    for member in memberships:

        # Member's meals
        member_meal_summary = Meal.objects.filter(
            member=member,
            date__year=year,
            date__month=month
        ).aggregate(
            meal=Sum('meal'),
            guest_meal=Sum('guest_meal')
        )

        meal = member_meal_summary['meal'] or Decimal('0.00')

        guest_meal = (
            member_meal_summary['guest_meal'] or Decimal('0.00')
        )

        member_total_meal = meal + guest_meal


        # Member's meal cost
        meal_cost = meal_rate * member_total_meal


        # Member's monthly deposit
        deposit = Deposit.objects.filter(
            member=member,
            date__year=year,
            date__month=month
        ).aggregate(
            total=Sum('amount')
        )['total'] or Decimal('0.00')


        # Balance
        balance = deposit - meal_cost

        if balance > 0:
            status = 'will_get'

        elif balance < 0:
            status = 'will_pay'

        else:
            status = 'equal'


        member_report.append({
            'member_id': member.id,
            'member_code': member.member_id,
            'name': member.name,
            'meal': meal,
            'guest_meal': guest_meal,
            'total_meal': member_total_meal,
            'meal_rate': meal_rate,
            'meal_cost': meal_cost,
            'deposit': deposit,
            'balance': balance,
            'status': status,
        })


    # Monthly fixed bill
    monthly_bill = MonthlyBill.objects.filter(
        mess=mess,
        month__year=year,
        month__month=month
    ).first()


    if monthly_bill:

        fixed_bill = {
            'rent': monthly_bill.rent,
            'bua': monthly_bill.bua,
            'gas': monthly_bill.gas,
            'current': monthly_bill.current,
            'moila': monthly_bill.moila,
            'wifi': monthly_bill.wifi,
            'total': monthly_bill.total,
        }

    else:

        fixed_bill = {
            'rent': Decimal('0.00'),
            'bua': Decimal('0.00'),
            'gas': Decimal('0.00'),
            'current': Decimal('0.00'),
            'moila': Decimal('0.00'),
            'wifi': Decimal('0.00'),
            'total': Decimal('0.00'),
        }


    # Total monthly expense
    total_monthly_expense = (
        total_bazar + fixed_bill['total']
    )


    return {
    'total_bazar': total_bazar,
    'total_meal': total_meal,
    'total_guest_meal': total_guest_meal,
    'total_meals': total_meals,
    'meal_rate': meal_rate,
    'fixed_bills': {
        'Rent': fixed_bill['rent'],
        'Bua': fixed_bill['bua'],
        'Gas': fixed_bill['gas'],
        'Current': fixed_bill['current'],
        'Moila': fixed_bill['moila'],
        'WiFi': fixed_bill['wifi'],
    },
    'fixed_bill_total': fixed_bill['total'],
    'total_monthly_expense': total_monthly_expense,
    'member_report': member_report,
}