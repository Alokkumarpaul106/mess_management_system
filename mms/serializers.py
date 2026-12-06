
from rest_framework import serializers
from .models import (
    Mess,
    Membership,
    Meal,
    Bazar,
    Deposit,
    MonthlyBill
)



# Helper Function


def get_manager_mess(request, mess):
    if not request or not request.user.is_authenticated:
        return False

    return Mess.objects.filter(
        id=mess.id,
        manager=request.user
    ).exists()



# Mess Serializer
class MessSerializer(serializers.ModelSerializer):

    class Meta:
        model = Mess
        fields = [
            'id',
            'name',
            'invite_code',
            'created_at'
        ]

        read_only_fields = [
            'id',
            'invite_code',
            'created_at'
        ]

# Membership Serializer
class MembershipSerializer(serializers.ModelSerializer):

    class Meta:
        model = Membership
        fields = [
            'id',
            'mess',
            'member_id',
            'name',
            'created_at'
        ]

        read_only_fields = [
            'id',
            'member_id',
            'created_at'
        ]

    def validate_mess(self, value):
        request = self.context.get('request')

        if not get_manager_mess(request, value):
            raise serializers.ValidationError(
                "You cannot manage another Mess."
            )

        return value

    def validate_name(self, value):
        return value.strip()



# Meal Serializer


class MealSerializer(serializers.ModelSerializer):

    class Meta:
        model = Meal
        fields = [
            'id',
            'member',
            'date',
            'meal',
            'guest_meal'
        ]

        read_only_fields = ['id']

    def validate_member(self, value):
        request = self.context.get('request')

        if not get_manager_mess(request, value.mess):
            raise serializers.ValidationError(
                "This Member does not belong to your Mess."
            )

        return value

    def validate(self, data):
        meal = data.get(
            'meal',
            self.instance.meal if self.instance else 0
        )

        guest_meal = data.get(
            'guest_meal',
            self.instance.guest_meal if self.instance else 0
        )

        if meal < 0:
            raise serializers.ValidationError({
                'meal': 'Meal cannot be negative.'
            })

        if guest_meal < 0:
            raise serializers.ValidationError({
                'guest_meal': 'Guest meal cannot be negative.'
            })

        return data

# Bazar Serializer
class BazarSerializer(serializers.ModelSerializer):

    class Meta:
        model = Bazar
        fields = [
            'id',
            'mess',
            'bought_by',
            'date',
            'item',
            'amount',
            'description'
        ]

        read_only_fields = ['id']

    def validate_mess(self, value):
        request = self.context.get('request')

        if not get_manager_mess(request, value):
            raise serializers.ValidationError(
                "You cannot manage another Mess."
            )

        return value

    def validate(self, data):
        mess = data.get(
            'mess',
            self.instance.mess if self.instance else None
        )

        bought_by = data.get(
            'bought_by',
            self.instance.bought_by if self.instance else None
        )

        amount = data.get(
            'amount',
            self.instance.amount if self.instance else 0
        )

        if amount < 0:
            raise serializers.ValidationError({
                'amount': 'Bazar amount cannot be negative.'
            })

        if bought_by and mess and bought_by.mess_id != mess.id:
            raise serializers.ValidationError({
                'bought_by': 'Member must belong to this Mess.'
            })

        return data



# Deposit Serializer


class DepositSerializer(serializers.ModelSerializer):

    class Meta:
        model = Deposit
        fields = [
            'id',
            'member',
            'date',
            'amount'
        ]

        read_only_fields = ['id']

    def validate_member(self, value):
        request = self.context.get('request')

        if not get_manager_mess(request, value.mess):
            raise serializers.ValidationError(
                "This Member does not belong to your Mess."
            )

        return value

    def validate_amount(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "Deposit amount cannot be negative."
            )

        return value

# Monthly Bill Serializer


class MonthlyBillSerializer(serializers.ModelSerializer):

    total = serializers.ReadOnlyField()

    class Meta:
        model = MonthlyBill
        fields = [
            'id',
            'mess',
            'month',
            'rent',
            'bua',
            'gas',
            'current',
            'moila',
            'wifi',
            'total'
        ]

        read_only_fields = ['id', 'total']

    def validate_mess(self, value):
        request = self.context.get('request')

        if not get_manager_mess(request, value):
            raise serializers.ValidationError(
                "You cannot manage another Mess."
            )

        return value

    def validate(self, data):
        fields = [
            'rent',
            'bua',
            'gas',
            'current',
            'moila',
            'wifi'
        ]

        for field in fields:
            value = data.get(
                field,
                getattr(self.instance, field, 0)
                if self.instance else 0
            )

            if value < 0:
                raise serializers.ValidationError({
                    field: 'Amount cannot be negative.'
                })

        return data
