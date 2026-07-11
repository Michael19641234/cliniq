from django.urls import path

from apps.accounts.views import DoctorListView, StaffListCreateView

urlpatterns = [
    path("staff/", StaffListCreateView.as_view(), name="staff-list-create"),
    path("doctors/", DoctorListView.as_view(), name="doctor-list"),
]
