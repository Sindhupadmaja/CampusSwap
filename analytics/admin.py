from django.contrib import admin

from .models import Event, EventCount


@admin.register(EventCount)
class EventCountAdmin(admin.ModelAdmin):
    list_display = ("type", "count", "last_seen")


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("type", "created_at", "processed")
    list_filter = ("type", "processed")
    readonly_fields = ("id", "type", "data", "created_at")
