"""Temporal activities package.

Keep this package import-light so backend startup does not eagerly import
optional worker dependencies or DB-backed activity modules.
"""
