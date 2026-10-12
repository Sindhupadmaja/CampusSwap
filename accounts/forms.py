from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Program, Profile

User = get_user_model()


def is_student_email(email: str) -> bool:
    domains = getattr(settings, "STUDENT_EMAIL_DOMAINS", ())
    if not domains:
        return True
    email = email.lower()
    host = email.rsplit("@", 1)[-1]
    for d in domains:
        d = d.lower()
        # ".ca" matches any *.ca host; "georgebrown.ca" matches that host and its subdomains.
        if d.startswith("."):
            if host.endswith(d):
                return True
        elif host == d or host.endswith("." + d):
            return True
    return False


class SignupForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, label="First name")
    last_name = forms.CharField(max_length=30, label="Last name", required=False)
    email = forms.EmailField(
        label="Student email",
        help_text="Use your college email – this keeps CampusSwap student-only.",
    )
    program = forms.ChoiceField(choices=[("", "Choose your program…")] + list(Program.choices))
    agree = forms.BooleanField(
        label="I agree to trade respectfully and meet in safe, public places on campus.",
        error_messages={"required": "Please agree to the community guidelines to continue."},
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("first_name", "last_name", "username", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].help_text = "Shown on your listings. Letters, digits and @/./+/-/_ only."
        self.fields["password1"].help_text = "At least 8 characters, not all numbers, not too common."
        placeholders = {
            "first_name": "Priya",
            "last_name": "Sharma",
            "username": "priya_s",
            "email": "you@yourcollege.ca",
        }
        for name, ph in placeholders.items():
            self.fields[name].widget.attrs["placeholder"] = ph
        self.fields["email"].widget.attrs["autocomplete"] = "email"

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if not is_student_email(email):
            allowed = ", ".join(settings.STUDENT_EMAIL_DOMAINS)
            raise forms.ValidationError(
                f"CampusSwap is for students only. Please use your college email (ending in {allowed})."
            )
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists. Try logging in instead.")
        return email

    def clean_username(self):
        username = super().clean_username()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("That username is taken – try another.")
        return username

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"].strip()
        user.last_name = self.cleaned_data.get("last_name", "").strip()
        if commit:
            user.save()
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.program = self.cleaned_data["program"]
            profile.save()
        return user


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Username or student email",
        widget=forms.TextInput(attrs={"autofocus": True, "autocomplete": "username", "placeholder": "priya_s or you@college.ca"}),
    )

    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "That username/email and password don't match. Passwords are case-sensitive.",
    }


class UserNameForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name")


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("program", "photo", "bio")
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 3, "placeholder": "e.g. 2nd-year CP student, usually on campus Tue/Thu."}),
            "photo": forms.ClearableFileInput(attrs={"accept": "image/*"}),
        }

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")
        if photo and hasattr(photo, "size") and photo.size > settings.MAX_PHOTO_MB * 1024 * 1024:
            raise forms.ValidationError(f"Photo must be under {settings.MAX_PHOTO_MB} MB.")
        return photo
