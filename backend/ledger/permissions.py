from rest_framework.permissions import BasePermission, SAFE_METHODS

class StaffOrReadOnly(BasePermission):
    message = 'Только сотрудник с правом редактирования может изменять данные.'
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and (request.method in SAFE_METHODS or request.user.is_staff))
