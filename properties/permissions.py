from rest_framework import permissions

class IsOwnerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.landlord_id == request.user.id

class IsLandlord(permissions.BasePermission):
    def has_permission(self, request, view):
        # placeholder: ideally check user.role == 'LANDLORD'
        return request.user and request.user.is_authenticated
