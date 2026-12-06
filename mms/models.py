
import uuid
from django.db import models
from django.contrib.auth.models import User


class Mess(models.Model):
    manager = models.ForeignKey(User, on_delete=models.CASCADE, related_name='managed_messes')
    name = models.CharField(max_length=100)
    invite_code = models.CharField(max_length=12, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.invite_code:
            while True:
                code = uuid.uuid4().hex[:12].upper()
                if not Mess.objects.filter(invite_code=code).exists():
                    self.invite_code = code
                    break
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Membership(models.Model):
    mess = models.ForeignKey(Mess, on_delete=models.CASCADE, related_name='members')
    member_id = models.CharField(max_length=20, unique=True, editable=False)
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.member_id:
            self.member_id = f"MBR-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - {self.mess.name}"


class Meal(models.Model):
    member = models.ForeignKey(Membership, on_delete=models.CASCADE, related_name='meals')
    date = models.DateField()
    meal = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    guest_meal = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['member', 'date'], name='unique_member_meal_per_day')
        ]

    def __str__(self):
        return f"{self.member.name} - {self.date}"


class Bazar(models.Model):
    mess = models.ForeignKey(Mess, on_delete=models.CASCADE, related_name='bazars')
    bought_by = models.ForeignKey(Membership, on_delete=models.SET_NULL, null=True, blank=True, related_name='bazars')
    date = models.DateField()
    item = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.item} - {self.amount}"


class Deposit(models.Model):
    member = models.ForeignKey(Membership, on_delete=models.CASCADE, related_name='deposits')
    date = models.DateField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.member.name} - {self.amount}"


class MonthlyBill(models.Model):
    mess = models.ForeignKey(Mess, on_delete=models.CASCADE, related_name='monthly_bills')
    month = models.DateField()
    rent = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    bua = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    gas = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    current = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    moila = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    wifi = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['mess', 'month'], name='unique_monthly_bill_per_mess')
        ]

    @property
    def total(self):
        return self.rent + self.bua + self.gas + self.current + self.moila + self.wifi

    def __str__(self):
        return f"{self.mess.name} - {self.month}"
