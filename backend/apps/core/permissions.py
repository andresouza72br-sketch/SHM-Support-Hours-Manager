from rest_framework.permissions import BasePermission


def is_empresa_admin(user) -> bool:
    return bool(
        user
        and user.is_authenticated
        and (user.role == "EMPRESA_ADMIN" or user.is_superuser or user.is_staff)
    )


class IsEmpresaAdmin(BasePermission):
    def has_permission(self, request, view):
        return is_empresa_admin(request.user)


class IsEmpresaUser(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (
                request.user.role in ("EMPRESA_ADMIN", "EMPRESA_TECNICO")
                or request.user.is_staff
                or request.user.is_superuser
            )
        )


class IsClienteGerente(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.role == "CLIENTE_GERENTE" or request.user.is_superuser)
        )

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True
        if request.user.role != "CLIENTE_GERENTE" or not request.user.cliente_id:
            return False

        target_cliente_id = None
        if hasattr(obj, "cliente_id"):
            target_cliente_id = obj.cliente_id
        else:
            pedido = getattr(obj, "pedido", None)
            if pedido is not None and hasattr(pedido, "cliente_id"):
                target_cliente_id = pedido.cliente_id
            else:
                ciclo = getattr(obj, "ciclo", None)
                ciclo_pedido = getattr(ciclo, "pedido", None) if ciclo is not None else None
                if ciclo_pedido is not None and hasattr(ciclo_pedido, "cliente_id"):
                    target_cliente_id = ciclo_pedido.cliente_id

        if target_cliente_id is None:
            return False
        return request.user.cliente_id == target_cliente_id


class IsClienteUser(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in ("CLIENTE_GERENTE", "CLIENTE_ANALISTA")
        )
