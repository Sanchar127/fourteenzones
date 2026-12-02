"""RBAC service layer for role and permission management."""

from typing import List, Optional
from uuid import UUID

from sqlalchemy import insert
from sqlalchemy.orm import Session

from app.models.permission import Permission
from app.models.rbac import role_permissions, user_roles
from app.models.role import Role
from app.models.user import User
from app.schemas.rbac import (
    PermissionCreate,
    PermissionResponse,
    RoleCreate,
    RolePermissionAssign,
    RoleResponse,
    RoleUpdate,
    UserRoleAssign,
    UserRoleResponse,
)


class RBACService:
    """Role-based access control business logic."""

    # --- Role management ---

    @staticmethod
    def create_role(db: Session, role_in: RoleCreate) -> Role:
        """Create a new role."""
        existing = db.query(Role).filter(Role.name == role_in.name).first()
        if existing:
            raise ValueError(f"Role '{role_in.name}' already exists")

        role = Role(
            name=role_in.name,
            description=role_in.description,
            is_active=role_in.is_active,
        )
        db.add(role)
        db.commit()
        db.refresh(role)
        return role

    @staticmethod
    def get_role(db: Session, role_id: UUID) -> Optional[Role]:
        """Get a role by ID."""
        return db.query(Role).filter(Role.id == role_id).first()

    @staticmethod
    def get_role_by_name(db: Session, name: str) -> Optional[Role]:
        """Get a role by name."""
        return db.query(Role).filter(Role.name == name).first()

    @staticmethod
    def list_roles(db: Session, active_only: bool = True) -> List[Role]:
        """List all roles."""
        query = db.query(Role)
        if active_only:
            query = query.filter(Role.is_active == True)
        return query.all()

    @staticmethod
    def update_role(db: Session, role_id: UUID, role_in: RoleUpdate) -> Optional[Role]:
        """Update a role."""
        role = db.query(Role).filter(Role.id == role_id).first()
        if not role:
            return None

        update_data = role_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(role, field, value)

        db.commit()
        db.refresh(role)
        return role

    @staticmethod
    def delete_role(db: Session, role_id: UUID) -> bool:
        """Delete a role."""
        role = db.query(Role).filter(Role.id == role_id).first()
        if not role:
            return False
        db.delete(role)
        db.commit()
        return True

    # --- Permission management ---

    @staticmethod
    def create_permission(db: Session, perm_in: PermissionCreate) -> Permission:
        """Create a new permission."""
        existing = (
            db.query(Permission).filter(Permission.name == perm_in.name).first()
        )
        if existing:
            raise ValueError(f"Permission '{perm_in.name}' already exists")

        permission = Permission(
            name=perm_in.name,
            description=perm_in.description,
        )
        db.add(permission)
        db.commit()
        db.refresh(permission)
        return permission

    @staticmethod
    def get_permission(db: Session, perm_id: UUID) -> Optional[Permission]:
        """Get a permission by ID."""
        return db.query(Permission).filter(Permission.id == perm_id).first()

    @staticmethod
    def get_permission_by_name(
        db: Session, name: str
    ) -> Optional[Permission]:
        """Get a permission by name."""
        return db.query(Permission).filter(Permission.name == name).first()

    @staticmethod
    def list_permissions(db: Session) -> List[Permission]:
        """List all permissions."""
        return db.query(Permission).all()

    # --- Role-Permission assignment ---

    @staticmethod
    def assign_permission_to_role(
        db: Session, role_id: UUID, perm_in: RolePermissionAssign
    ) -> bool:
        """Assign a permission to a role."""
        role = db.query(Role).filter(Role.id == role_id).first()
        if not role:
            return False

        permission = (
            db.query(Permission).filter(Permission.id == perm_in.permission_id).first()
        )
        if not permission:
            return False

        existing = (
            db.query(role_permissions)
            .filter(
                role_permissions.c.role_id == role_id,
                role_permissions.c.permission_id == perm_in.permission_id,
            )
            .first()
        )
        if existing:
            return True  # Already assigned

        db.execute(
            insert(role_permissions).values(
                role_id=role_id,
                permission_id=perm_in.permission_id,
            )
        )
        db.commit()
        return True

    @staticmethod
    def remove_permission_from_role(
        db: Session, role_id: UUID, permission_id: UUID
    ) -> bool:
        """Remove a permission from a role."""
        from sqlalchemy import delete

        result = db.execute(
            delete(role_permissions).where(
                role_permissions.c.role_id == role_id,
                role_permissions.c.permission_id == permission_id,
            )
        )
        db.commit()
        return result.rowcount > 0

    @staticmethod
    def get_role_permissions(db: Session, role_id: UUID) -> List[Permission]:
        """Get all permissions for a role."""
        role = db.query(Role).filter(Role.id == role_id).first()
        if not role:
            return []
        return role.permissions

    @staticmethod
    def get_role_with_permissions(db: Session, role_id: UUID) -> Optional[Role]:
        """Get a role with its permissions loaded."""
        return db.query(Role).filter(Role.id == role_id).first()

    # --- User-Role assignment ---

    @staticmethod
    def assign_role_to_user(
        db: Session, user_id: UUID, role_in: UserRoleAssign
    ) -> bool:
        """Assign a role to a user."""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False

        role = db.query(Role).filter(Role.id == role_in.role_id).first()
        if not role:
            return False

        existing = (
            db.query(user_roles)
            .filter(
                user_roles.c.user_id == user_id,
                user_roles.c.role_id == role_in.role_id,
            )
            .first()
        )
        if existing:
            return True  # Already assigned

        db.execute(
            insert(user_roles).values(
                user_id=user_id,
                role_id=role_in.role_id,
            )
        )
        db.commit()
        return True

    @staticmethod
    def remove_role_from_user(db: Session, user_id: UUID, role_id: UUID) -> bool:
        """Remove a role from a user."""
        from sqlalchemy import delete

        result = db.execute(
            delete(user_roles).where(
                user_roles.c.user_id == user_id,
                user_roles.c.role_id == role_id,
            )
        )
        db.commit()
        return result.rowcount > 0

    @staticmethod
    def get_user_roles(db: Session, user_id: UUID) -> List[Role]:
        """Get all roles for a user."""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return []
        return user.roles

    @staticmethod
    def get_user_permissions(db: Session, user_id: UUID) -> List[Permission]:
        """Get all permissions for a user through their roles."""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return []

        permissions = []
        seen_ids = set()
        for role in user.roles:
            for perm in role.permissions:
                if perm.id not in seen_ids:
                    permissions.append(perm)
                    seen_ids.add(perm.id)
        return permissions

    @staticmethod
    def user_has_permission(db: Session, user_id: UUID, permission_name: str) -> bool:
        """Check if a user has a specific permission."""
        permissions = RBACService.get_user_permissions(db, user_id)
        return any(p.name == permission_name for p in permissions)

    @staticmethod
    def user_has_role(db: Session, user_id: UUID, role_name: str) -> bool:
        """Check if a user has a specific role."""
        roles = RBACService.get_user_roles(db, user_id)
        return any(r.name == role_name for r in roles)
