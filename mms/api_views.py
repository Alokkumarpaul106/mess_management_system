
from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from .models import (
    Mess,
    Membership,
    Meal,
    Bazar,
    Deposit,
    MonthlyBill
)

from .serializers import (
    MessSerializer,
    MembershipSerializer,
    MealSerializer,
    BazarSerializer,
    DepositSerializer,
    MonthlyBillSerializer
)
from .services import get_monthly_mess_report
from django.utils import timezone

# ==========================================
# 4. Base Manager ViewSet
# ==========================================

class BaseMessViewSet(viewsets.ModelViewSet):

    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return self.queryset.none()


# ==========================================
# 5. Mess ViewSet
# ==========================================

class MessViewSet(viewsets.ModelViewSet):

    serializer_class = MessSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        return Mess.objects.filter(
            manager=self.request.user
        )

    def perform_create(self, serializer):

        serializer.save(
            manager=self.request.user
        )


# ==========================================
# 6. Membership ViewSet
# ==========================================

class MembershipViewSet(BaseMessViewSet):

    queryset = Membership.objects.all()
    serializer_class = MembershipSerializer

    def get_queryset(self):

        return Membership.objects.filter(
            mess__manager=self.request.user
        ).select_related('mess')


# ==========================================
# 7. Meal ViewSet
# ==========================================

class MealViewSet(BaseMessViewSet):

    queryset = Meal.objects.all()
    serializer_class = MealSerializer

    def get_queryset(self):

        return Meal.objects.filter(
            member__mess__manager=self.request.user
        ).select_related('member', 'member__mess')


# ==========================================
# 8. Bazar ViewSet
# ==========================================

class BazarViewSet(BaseMessViewSet):

    queryset = Bazar.objects.all()
    serializer_class = BazarSerializer

    def get_queryset(self):

        return Bazar.objects.filter(
            mess__manager=self.request.user
        ).select_related('mess', 'bought_by')


# ==========================================
# 9. Deposit ViewSet
# ==========================================

class DepositViewSet(BaseMessViewSet):

    queryset = Deposit.objects.all()
    serializer_class = DepositSerializer

    def get_queryset(self):

        return Deposit.objects.filter(
            member__mess__manager=self.request.user
        ).select_related('member', 'member__mess')


# ==========================================
# 10. Monthly Bill ViewSet
# ==========================================

class MonthlyBillViewSet(BaseMessViewSet):

    queryset = MonthlyBill.objects.all()
    serializer_class = MonthlyBillSerializer

    def get_queryset(self):

        return MonthlyBill.objects.filter(
            mess__manager=self.request.user
        ).select_related('mess')


# ==========================================
# 11. Viewer Access
# ==========================================

class ViewerAccessView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        mess_name = request.data.get('mess_name', '').strip()
        invite_code = request.data.get('invite_code', '').strip()

        if not mess_name or not invite_code:

            return Response({
                'error': 'Mess Name and Invite Code are required.'
            }, status=status.HTTP_400_BAD_REQUEST)

        mess = Mess.objects.filter(
            name__iexact=mess_name,
            invite_code=invite_code.upper()
        ).first()

        if not mess:

            return Response({
                'error': 'Invalid Mess Name or Invite Code.'
            }, status=status.HTTP_404_NOT_FOUND)

        request.session['viewer_mess_id'] = mess.id

        request.session.set_expiry(60 * 60 * 24 * 7)

        return Response({
            'message': 'Mess access successful.',
            'mess_id': mess.id,
            'mess_name': mess.name
        })


# ==========================================
# 12. Viewer Data
# ==========================================

class ViewerDataView(APIView):

    permission_classes = [AllowAny]

    def get(self, request):

        mess_id = request.session.get('viewer_mess_id')

        if not mess_id:

            return Response({
                'error': 'Please enter Mess Name and Invite Code first.'
            }, status=status.HTTP_401_UNAUTHORIZED)

        mess = Mess.objects.filter(
            id=mess_id
        ).first()

        if not mess:

            request.session.pop('viewer_mess_id', None)

            return Response({
                'error': 'Mess not found.'
            }, status=status.HTTP_404_NOT_FOUND)

        members = Membership.objects.filter(
            mess=mess
        )

        meals = Meal.objects.filter(
            member__mess=mess
        ).select_related('member')

        bazars = Bazar.objects.filter(
            mess=mess
        ).select_related('bought_by')

        deposits = Deposit.objects.filter(
            member__mess=mess
        ).select_related('member')

        monthly_bills = MonthlyBill.objects.filter(
            mess=mess
        )

        today = timezone.localdate()

        year = int(request.query_params.get('year', today.year))
        month = int(request.query_params.get('month', today.month))

        if not 1 <= month <= 12:
            return Response({
                'error': 'Invalid month.'
            }, status=status.HTTP_400_BAD_REQUEST)

        report = get_monthly_mess_report(
            mess,
            year,
            month
        )

        return Response({

            'mess': {
                'id': mess.id,
                'name': mess.name,
            },

            'members': MembershipSerializer(
                members,
                many=True
            ).data,

            'meals': MealSerializer(
                meals,
                many=True
            ).data,

            'bazars': BazarSerializer(
                bazars,
                many=True
            ).data,

            'deposits': DepositSerializer(
                deposits,
                many=True
            ).data,

            'monthly_bills': MonthlyBillSerializer(
                monthly_bills,
                many=True
            ).data,

            'monthly_report': report

        })


# ==========================================
# 13. Viewer Logout
# ==========================================

class ViewerLogoutView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        request.session.pop('viewer_mess_id', None)

        return Response({
            'message': 'Viewer access closed.'
        })