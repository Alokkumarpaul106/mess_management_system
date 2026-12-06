
from rest_framework.routers import DefaultRouter

from .api_views import (
    MessViewSet,
    MembershipViewSet,
    MealViewSet,
    BazarViewSet,
    DepositViewSet,
    MonthlyBillViewSet,
)

router = DefaultRouter()

router.register('messes', MessViewSet, basename='mess')
router.register('memberships', MembershipViewSet, basename='membership')
router.register('meals', MealViewSet, basename='meal')
router.register('bazars', BazarViewSet, basename='bazar')
router.register('deposits', DepositViewSet, basename='deposit')
router.register('monthly-bills', MonthlyBillViewSet, basename='monthly-bill')
