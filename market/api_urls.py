from django.urls import path

from . import api

app_name = "api"

urlpatterns = [
    path("", api.api_root, name="root"),
    path("listings/", api.listings, name="listings"),
    path("listings/<int:pk>/", api.listing_detail, name="listing_detail"),
    path("courses/", api.courses, name="courses"),
    path("me/export/", api.export_my_listings, name="export"),
]
