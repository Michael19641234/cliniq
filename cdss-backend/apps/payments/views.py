from django.utils import timezone
from rest_framework import generics, status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from apps.accounts.models import User
from apps.payments.models import Payment
from apps.payments.serializers import PaymentCreateSerializer, PaymentSerializer


class PaymentListCreateView(generics.ListCreateAPIView):
    """Simulated Mobile Money payments -- see Payment model docstring.
    A patient pays for their own (or a dependent's) appointment; doctors/
    admins can view payment history for oversight."""

    def get_serializer_class(self):
        return PaymentCreateSerializer if self.request.method == "POST" else PaymentSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == User.Role.PATIENT:
            return Payment.objects.filter(patient__user=user)
        if user.role == User.Role.DOCTOR:
            return Payment.objects.filter(appointment__doctor=user)
        return Payment.objects.all()  # ADMIN

    def create(self, request, *args, **kwargs):
        if request.user.role != User.Role.PATIENT:
            raise PermissionDenied("Only patients can make a payment.")

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        appointment = serializer.validated_data["appointment"]
        if appointment.patient.user_id != request.user.id:
            raise ValidationError("You may only pay for your own or a managed family member's appointment.")

        # Simulated confirmation -- see Payment model docstring. Real
        # MTN MoMo / Orange Money calls would go here once merchant
        # credentials exist, replacing this immediate completion.
        payment = serializer.save(
            patient=appointment.patient,
            status=Payment.Status.COMPLETED,
            completed_at=timezone.now(),
        )
        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)
