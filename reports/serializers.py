from rest_framework import serializers
from .models import Report

class ReportSerializer(serializers.ModelSerializer):
    reporter = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Report
        fields = ["id", "reporter", "property", "reported_user", "reason", "description", "status", "created_at", "resolved_at"]
        read_only_fields = ["status", "created_at", "resolved_at"]

    def create(self, validated_data):
        # reporter must be set from request.user in view
        return super().create(validated_data)
