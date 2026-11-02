from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth import views as auth_views
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from market.models import Listing, ListingPhoto
from market.utils import member_required

from .forms import LoginForm, ProfileForm, SignupForm, UserNameForm

User = get_user_model()


def _next_url(request):
    nxt = request.POST.get("next") or request.GET.get("next") or ""
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return nxt
    return ""


def signup(request):
    if request.user.is_authenticated:
        return redirect("market:home")
    form = SignupForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            user = form.save()
        login(request, user, backend="accounts.backends.UsernameOrEmailBackend")
        messages.success(request, f"Welcome to CampusSwap, {user.first_name}! You can now post, message and save items.")
        return redirect(_next_url(request) or "market:home")
    return render(request, "accounts/signup.html", {"form": form, "next": _next_url(request)})


class LoginView(auth_views.LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        response = super().form_valid(form)
        user = form.get_user()
        messages.success(self.request, f"Welcome back, {user.first_name or user.username}!")
        return response


def profile(request, username):
    person = get_object_or_404(User.objects.select_related("profile"), username=username, is_active=True)
    listings = (
        Listing.objects.visible()
        .filter(seller=person, status=Listing.Status.AVAILABLE)
        .select_related("course")
        .prefetch_related("photos")
    )
    from market.models import Review

    reviews = Review.objects.filter(listing__seller=person).select_related("reviewer", "listing")[:10]
    fav_ids = set(request.user.favourites.values_list("listing_id", flat=True)) if request.user.is_authenticated else set()
    sold_count = Listing.objects.filter(seller=person, status=Listing.Status.SOLD).count()
    return render(
        request,
        "accounts/profile.html",
        {
            "person": person,
            "listings": listings,
            "reviews": reviews,
            "rating": person.profile.rating_summary(),
            "fav_ids": fav_ids,
            "sold_count": sold_count,
            "is_me": request.user == person,
        },
    )


@member_required("edit your profile")
def profile_edit(request):
    profile = request.user.profile
    uform = UserNameForm(request.POST or None, instance=request.user)
    pform = ProfileForm(request.POST or None, request.FILES or None, instance=profile)
    if request.method == "POST" and uform.is_valid() and pform.is_valid():
        uform.save()
        pform.save()
        messages.success(request, "Profile saved.")
        return redirect("accounts:profile", username=request.user.username)
    return render(request, "accounts/profile_edit.html", {"uform": uform, "pform": pform})
