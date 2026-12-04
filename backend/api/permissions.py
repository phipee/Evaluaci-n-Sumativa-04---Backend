from rest_framework.permissions import SAFE_METHODS, BasePermission


class EsEncargadoOLectura(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return user.rol == 'encargado'


class EsCliente(BasePermission):
    message = 'Solo los clientes pueden realizar esta acción.'

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.rol == 'cliente'


class EsEncargado(BasePermission):
    message = 'Solo los encargados pueden realizar esta acción.'

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.rol == 'encargado'


class EsEncargadoOBarista(BasePermission):
    message = 'Solo encargados y baristas pueden realizar esta acción.'

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.rol in ('encargado', 'barista')
        )
