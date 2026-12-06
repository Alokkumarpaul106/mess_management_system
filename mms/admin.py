from django.contrib import admin
from .models import Mess, Membership, Meal, Bazar, MonthlyBill,Deposit
# Register your models here.

admin.site.register(Mess)
admin.site.register(Membership)
admin.site.register(Meal)
@admin.register(Bazar)
class BazarAdmin(admin.ModelAdmin):
    list_display = ('mess', 'amount', 'date')
    search_fields = ('mess',)

admin.site.register(MonthlyBill)
admin.site.register(Deposit)
