from django.urls import include, path

urlpatterns = [
    path("api/", include("meian.urls")),
]
