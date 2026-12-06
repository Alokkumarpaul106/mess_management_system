
from django.urls import path, include
from .router_url import router

from .views import (
    register_view,
    login_view,
    logout_view,
    create_mess_view,
    dashboard,
    home,
    members_page,
    viewer_access_page,
    meals_page,
    bazar_page,
    deposits_page,
    monthly_bills_page,
    monthly_report_page,
    viewer_data_page,
)

from .api_views import (
    ViewerAccessView,
    ViewerDataView,
    ViewerLogoutView,
)


urlpatterns = [
    # Manager Frontend
    path('', home, name='home'),
    path('dashboard/', dashboard, name='dashboard'),

    path('manager/members/', members_page, name='members-page'),
    path('manager/meals/', meals_page, name='meals-page'),
    path('manager/bazar/', bazar_page, name='bazar-page'),
    path('manager/deposits/', deposits_page, name='deposits-page'),
    path('manager/monthly-bills/', monthly_bills_page, name='monthly-bills-page'),
    path('manager/monthly-report/', monthly_report_page, name='monthly-report-page'),

    # Viewer Pages
    path('viewer/', viewer_access_page, name='viewer-access-page'),
    path('viewer/data/', viewer_data_page, name='viewer-data-page'),

    # Manager Authentication
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('manager/create-mess/', create_mess_view, name='create-mess'),
    path('logout/', logout_view, name='logout'),

    # Manager APIs
    path('api/', include(router.urls)),

    # Viewer APIs
    path('api/viewer/access/', ViewerAccessView.as_view(), name='viewer-access'),
    path('api/viewer/data/', ViewerDataView.as_view(), name='viewer-data'),
    path('api/viewer/logout/', ViewerLogoutView.as_view(), name='viewer-logout'),
]
