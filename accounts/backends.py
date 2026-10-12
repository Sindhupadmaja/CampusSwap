from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend


class UsernameOrEmailBackend(ModelBackend):
    """Lets students sign in with either their username or their student email."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None:
            username = kwargs.get(get_user_model().USERNAME_FIELD)
        if not username or password is None:
            return None
        User = get_user_model()
        lookup = {"email__iexact": username.strip()} if "@" in username else {"username__iexact": username.strip()}
        user = User.objects.filter(**lookup).order_by("id").first()
        if user is None:
            User().set_password(password)  # equalise timing to avoid user enumeration
            return None
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
