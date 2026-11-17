"""
Week 7 – GraphQL at /graphql/ (Graphene). Open it in the browser for the GraphiQL editor.

Example query:
    { listings(search: "python", first: 3) { id title price course { code } seller { username } } }
Example mutation (must be logged in on the site):
    mutation { toggleFavourite(listingId: 1) { saved favouriteCount } }
"""
import graphene
from django.contrib.auth import get_user_model
from django.db.models import Q
from graphene_django import DjangoObjectType

from .models import Course, Favourite, Listing, normalize_course_code


class SellerType(DjangoObjectType):
    class Meta:
        model = get_user_model()
        fields = ("id", "username", "first_name")  # never expose emails or passwords


class CourseType(DjangoObjectType):
    class Meta:
        model = Course
        fields = ("id", "code", "name", "program")


class ListingType(DjangoObjectType):
    class Meta:
        model = Listing
        fields = ("id", "title", "price", "condition", "category", "isbn", "description", "status", "created_at", "course", "seller")

    price = graphene.Float()

    def resolve_price(self, info):
        return float(self.price)


class Query(graphene.ObjectType):
    listings = graphene.List(ListingType, search=graphene.String(), category=graphene.String(), first=graphene.Int(default_value=20))
    listing = graphene.Field(ListingType, id=graphene.ID(required=True))
    courses = graphene.List(CourseType)
    course = graphene.Field(CourseType, code=graphene.String(required=True))

    def resolve_listings(root, info, search=None, category=None, first=20):
        qs = Listing.objects.active().select_related("course", "seller")
        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(course__code__icontains=normalize_course_code(search)))
        if category:
            qs = qs.filter(category=category)
        return qs[: max(1, min(first, 50))]

    def resolve_listing(root, info, id):
        return Listing.objects.active().filter(pk=id).first()

    def resolve_courses(root, info):
        return Course.objects.all()

    def resolve_course(root, info, code):
        return Course.objects.filter(code=normalize_course_code(code)).first()


class ToggleFavourite(graphene.Mutation):
    class Arguments:
        listing_id = graphene.ID(required=True)

    saved = graphene.Boolean()
    favourite_count = graphene.Int()

    def mutate(root, info, listing_id):
        user = info.context.user
        if not user.is_authenticated:
            raise Exception("Log in to save favourites.")
        listing = Listing.objects.visible().filter(pk=listing_id).first()
        if listing is None:
            raise Exception("Listing not found.")
        fav, created = Favourite.objects.get_or_create(user=user, listing=listing)
        if not created:
            fav.delete()
        return ToggleFavourite(saved=created, favourite_count=user.favourites.count())


class Mutation(graphene.ObjectType):
    toggle_favourite = ToggleFavourite.Field()


schema = graphene.Schema(query=Query, mutation=Mutation)
