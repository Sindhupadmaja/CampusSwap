from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve
from graphene_django.views import GraphQLView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),       # app 1: accounts
    path("news/", include("news.urls")),               # app 3: news (mini-CMS)
    path("api/v1/", include("market.api_urls")),       # REST API (DRF)
    path("graphql/", GraphQLView.as_view(graphiql=True)),  # GraphQL + GraphiQL editor
    path("", include("market.urls")),                  # app 2: marketplace
]

# Uploaded photos. Fine for a class project; a real deployment would use cloud storage.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
else:
    urlpatterns += [re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT})]
