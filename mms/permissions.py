
from rest_framework.permissions import (
    BasePermission,
    SAFE_METHODS
)



# Manager Permission

class IsMessManager(BasePermission):

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
        )

    def has_object_permission(self, request, view, obj):

        
        if hasattr(obj, 'manager'):
            mess = obj

        # অন্য Model হলে তার mess relation check
        else:
            mess = obj.mess

        return mess.manager_id == request.user.id



# Manager CRUD Permission


class ManagerFullAccess(BasePermission):

    def has_permission(self, request, view):

        return (
            request.user
            and request.user.is_authenticated
        )

    def has_object_permission(self, request, view, obj):

        if hasattr(obj, 'manager'):
            mess = obj
        else:
            mess = obj.mess

        return mess.manager_id == request.user.id



# Public Read Only Permission

class PublicReadOnly(BasePermission):

    def has_permission(self, request, view):

        return request.method in SAFE_METHODS

    def has_object_permission(self, request, view, obj):

        return request.method in SAFE_METHODS
