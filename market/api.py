"""
Week 7 – REST API at /api/v1/ (Django REST Framework, function views with @api_view).

    GET    /api/v1/listings/?q=python&category=BOOK   anyone      list (paginated)
    POST   /api/v1/listings/                          logged in   create
    GET    /api/v1/listings/<id>/                     anyone      one listing
    PUT/PATCH/DELETE /api/v1/listings/<id>/           the seller  change / delete
    GET    /api/v1/courses/                           anyone      courses + item counts
    POST   /api/v1/me/export/                         logged in   queue a CSV email (Celery) -> 202

Permissions: the project default is IsAuthenticated; reading is opened up with
IsAuthenticatedOrReadOnly / AllowAny, and only the seller may change a listing.
"""
from django.db.models import Count, Q
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.reverse import reverse

from .models import Course, Listing, normalize_course_code
from .serializers import CourseSerializer, ListingSerializer


class ListingPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"  # the live search asks for 5
    max_page_size = 50


@api_view(["GET"])
@permission_classes([AllowAny])
def api_root(request, format=None):
    return Response(
        {
            "listings": reverse("api:listings", request=request, format=format),
            "courses": reverse("api:courses", request=request, format=format),
            "graphql": request.build_absolute_uri("/graphql/"),
        }
    )


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticatedOrReadOnly])
def listings(request):
    if request.method == "POST":
        serializer = ListingSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)  # 400 with field errors if invalid
        serializer.save(seller=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    qs = Listing.objects.active().select_related("course", "seller").prefetch_related("photos")
    q = request.query_params.get("q", "").strip()
    if q:
        qs = qs.filter(
            Q(title__icontains=q) | Q(course__code__icontains=normalize_course_code(q)) | Q(isbn__icontains=q.replace("-", ""))
        )
    category = request.query_params.get("category")
    if category:
        qs = qs.filter(category=category)
    paginator = ListingPagination()
    page = paginator.paginate_queryset(qs.order_by("-created_at"), request)
    return paginator.get_paginated_response(ListingSerializer(page, many=True, context={"request": request}).data)


@api_view(["GET", "PUT", "PATCH", "DELETE"])
@permission_classes([IsAuthenticatedOrReadOnly])
def listing_detail(request, pk):
    listing = Listing.objects.visible().select_related("course", "seller").filter(pk=pk).first()
    if listing is None:
        return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
    if request.method == "GET":
        return Response(ListingSerializer(listing, context={"request": request}).data)
    if listing.seller_id != request.user.id:
        return Response({"detail": "Only the seller can change this listing."}, status=status.HTTP_403_FORBIDDEN)
    if request.method == "DELETE":
        listing.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    serializer = ListingSerializer(listing, data=request.data, partial=request.method == "PATCH", context={"request": request})
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)


@api_view(["GET"])
@permission_classes([AllowAny])
def courses(request):
    qs = Course.objects.annotate(
        available=Count("listings", filter=Q(listings__status="AVAILABLE", listings__is_hidden=False))
    )
    return Response(CourseSerializer(qs, many=True).data)


@api_view(["POST"])
def export_my_listings(request):
    """Queue the CSV export as a background job and answer 202 Accepted immediately."""
    from .tasks import email_listings_export

    if not request.user.email:
        return Response({"detail": "Add an email address to your profile first."}, status=status.HTTP_400_BAD_REQUEST)
    email_listings_export.delay(request.user.pk)
    return Response({"status": "queued", "email": request.user.email}, status=status.HTTP_202_ACCEPTED)
