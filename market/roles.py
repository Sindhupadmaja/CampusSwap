"""
Week 5 – permissions and groups.

Two roles on top of normal students:
  * Moderators (group) – can view the dashboard and reports, hide listings,
    resolve reports and delete reviews, but cannot manage users.
  * Superusers – everything.
The group is created automatically after `migrate`.
"""

MODERATOR_GROUP = "Moderators"
MODERATOR_PERMS = [
    ("market", "view_listing"),
    ("market", "change_listing"),
    ("market", "view_report"),
    ("market", "change_report"),
    ("market", "view_review"),
    ("market", "delete_review"),
    ("market", "view_course"),
    ("market", "view_message"),
    ("news", "view_article"),
    ("news", "add_article"),
    ("news", "change_article"),
]


def ensure_moderators_group(sender=None, **kwargs):
    from django.contrib.auth.models import Group, Permission

    group, _ = Group.objects.get_or_create(name=MODERATOR_GROUP)
    perms = []
    for app_label, codename in MODERATOR_PERMS:
        p = Permission.objects.filter(content_type__app_label=app_label, codename=codename).first()
        if p:
            perms.append(p)
    group.permissions.add(*perms)
    return group
