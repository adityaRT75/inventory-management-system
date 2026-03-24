"""Authentication and authorization utilities"""
import streamlit as st
from typing import Optional
import config


def check_permission(permission: str) -> bool:
    """Check if current user has permission"""
    if "user" not in st.session_state:
        return False
    
    user_role = st.session_state.user.get("role")
    return permission in config.PERMISSIONS.get(user_role, [])


def require_permission(permission: str) -> bool:
    """Require permission and show warning if not authorized"""
    if not check_permission(permission):
        st.warning("⚠️ You don't have permission to perform this action.")
        return False
    return True


def logout():
    """Logout current user"""
    if "user" in st.session_state:
        del st.session_state.user
    st.rerun()
