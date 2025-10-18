from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response

from .models import Report
from .serializers import ReportSerializer

class ReportViewSet(viewsets.ModelViewSet):
    serializer_class = ReportSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # For non-admin: return reports by requester
        user = self.request.user
        if user.is_staff:
            return Report.objects.all().order_by('-created_at')
        return Report.objects.filter(reporter=user).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(reporter=self.request.user)

    # Admin actions
    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser], url_path='resolve')
    def resolve(self, request, pk=None):
        rep = self.get_object()
        rep.status = "RESOLVED"
        rep.resolved_at = timezone.now()
        rep.save()
        return Response({"status":"resolved"})

    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser], url_path='dismiss')
    def dismiss(self, request, pk=None):
        rep = self.get_object()
        rep.status = "DISMISSED"
        rep.resolved_at = timezone.now()
        rep.save()
        return Response({"status":"dismissed"})
