"""Absolute server deadline propagated into sync HTTP handlers by AnyIO."""
from contextvars import ContextVar
operation_deadline=ContextVar('eng01_operation_deadline',default=None)
