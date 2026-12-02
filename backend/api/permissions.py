from rest_framework.permissions import SAFE_METHODS, BasePermission


class EsEncargadoOLectura(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return user.rol == 'encargado'
