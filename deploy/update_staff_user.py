#!/usr/bin/env python3
"""Rename the existing staff user and set a new password.

Reads STAFF_USERNAME and STAFF_PASSWORD from the environment.
"""
import os
import sys

os.chdir(os.environ.get('STANTHONY_APP', '/srv/stanthony'))
sys.path.insert(0, os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django

django.setup()

from django.contrib.auth import get_user_model

username = (os.environ.get('STAFF_USERNAME') or '').strip()
password = os.environ.get('STAFF_PASSWORD') or ''
if not username or not password:
    raise SystemExit('STAFF_USERNAME and STAFF_PASSWORD are required')

User = get_user_model()
print('BEFORE', list(User.objects.values_list('id', 'username', 'is_staff', 'is_superuser')))

target = User.objects.filter(username=username).first()
if target is None:
    staff = list(User.objects.filter(is_staff=True).order_by('id'))
    if not staff:
        staff = list(User.objects.order_by('id'))
    if staff:
        target = staff[0]
    else:
        target = User(username=username, is_staff=True, is_superuser=True)

# If another account already uses the new name, keep that row and drop duplicates later.
existing_named = User.objects.filter(username=username).exclude(pk=target.pk).first()
if existing_named is not None:
    target = existing_named

target.username = username
target.is_staff = True
target.is_superuser = True
target.is_active = True
target.set_password(password)
target.save()

# Keep a single staff login: deactivate other staff accounts.
User.objects.exclude(pk=target.pk).filter(is_staff=True).update(is_active=False)

print('UPDATED', target.username, 'staff', target.is_staff, 'active', target.is_active)
print('AFTER', list(User.objects.values_list('id', 'username', 'is_staff', 'is_superuser', 'is_active')))
