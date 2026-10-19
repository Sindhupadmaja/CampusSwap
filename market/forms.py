from django import forms
from django.conf import settings

from .models import Course, Listing, Message, Report, Review, normalize_course_code


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    """Accepts several images in one <input type=file multiple>. Each is validated by Pillow."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput(attrs={"accept": "image/*", "multiple": True}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single = super().clean
        if isinstance(data, (list, tuple)):
            return [single(d, initial) for d in data if d]
        return [single(data, initial)] if data else []


class ListingForm(forms.ModelForm):
    course_code = forms.CharField(
        label="Course code",
        required=False,
        max_length=12,
        help_text="Optional – links your item to a course so classmates can find it (e.g. COMP 1030).",
        widget=forms.TextInput(attrs={"list": "course-codes", "placeholder": "COMP 1030", "autocomplete": "off"}),
    )
    # One-time key so the same submission can't create two listings (see listing_create).
    submit_key = forms.UUIDField(required=False, widget=forms.HiddenInput)
    photos = MultipleImageField(
        required=False,
        label="Photos",
        help_text=f"Up to {settings.MAX_LISTING_PHOTOS} images, {settings.MAX_PHOTO_MB} MB each. The first one is the cover.",
    )

    class Meta:
        model = Listing
        fields = ("title", "category", "condition", "price", "course_code", "isbn", "description")
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "e.g. Starting Out with Python, 5th Ed."}),
            "price": forms.NumberInput(attrs={"min": "0", "max": "5000", "step": "0.01", "placeholder": "40"}),
            "isbn": forms.TextInput(attrs={"placeholder": "978-0-13-492988-4"}),
            "description": forms.Textarea(attrs={"rows": 4, "placeholder": "Highlighting? Missing pages? Where can you meet?"}),
            "condition": forms.RadioSelect,
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk and self.instance.course:
            self.fields["course_code"].initial = self.instance.course.code
        self.existing_photo_count = self.instance.photos.count() if self.instance.pk else 0

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if len(title) < 3:
            raise forms.ValidationError("Give your item a slightly longer title.")
        return title

    def clean_course_code(self):
        raw = self.cleaned_data.get("course_code", "").strip()
        if not raw:
            self.cleaned_course = None
            return ""
        code = normalize_course_code(raw)
        course = Course.objects.filter(code=code).first()
        if course is None:
            raise forms.ValidationError(f"We couldn't find “{code}”. Pick a course from the suggestions or leave it blank.")
        self.cleaned_course = course
        return code

    def clean_photos(self):
        photos = self.cleaned_data.get("photos") or []
        limit = settings.MAX_LISTING_PHOTOS
        if self.existing_photo_count + len(photos) > limit:
            left = max(limit - self.existing_photo_count, 0)
            raise forms.ValidationError(f"Max {limit} photos per listing – you can add {left} more.")
        for p in photos:
            if p.size > settings.MAX_PHOTO_MB * 1024 * 1024:
                raise forms.ValidationError(f"“{p.name}” is larger than {settings.MAX_PHOTO_MB} MB.")
        return photos

    def save(self, commit=True):
        listing = super().save(commit=False)
        listing.course = getattr(self, "cleaned_course", None)
        if commit:
            listing.save()
        return listing


class SearchForm(forms.Form):
    SORT_CHOICES = [
        ("newest", "Newest first"),
        ("price_asc", "Price: low to high"),
        ("price_desc", "Price: high to low"),
    ]
    q = forms.CharField(required=False, max_length=100)
    category = forms.ChoiceField(required=False, choices=[("", "All categories")] + list(Listing.Category.choices))
    condition = forms.ChoiceField(required=False, choices=[("", "Any condition")] + list(Listing.Condition.choices))
    min_price = forms.DecimalField(required=False, min_value=0, max_digits=7, decimal_places=2)
    max_price = forms.DecimalField(required=False, min_value=0, max_digits=7, decimal_places=2)
    sort = forms.ChoiceField(required=False, choices=SORT_CHOICES)

    def clean(self):
        data = super().clean()
        lo, hi = data.get("min_price"), data.get("max_price")
        if lo is not None and hi is not None and lo > hi:
            # Be forgiving: swap instead of erroring.
            data["min_price"], data["max_price"] = hi, lo
        return data


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ("body",)
        labels = {"body": ""}
        widgets = {"body": forms.Textarea(attrs={"rows": 2, "placeholder": "Write a message…", "maxlength": 1000})}

    def clean_body(self):
        body = self.cleaned_data["body"].strip()
        if not body:
            raise forms.ValidationError("Message can't be empty.")
        return body


class ReviewForm(forms.ModelForm):
    rating = forms.TypedChoiceField(
        coerce=int,
        choices=[(i, f"{i} star{'s' if i > 1 else ''}") for i in range(5, 0, -1)],
        widget=forms.RadioSelect,
    )

    class Meta:
        model = Review
        fields = ("rating", "comment")
        widgets = {"comment": forms.TextInput(attrs={"placeholder": "Quick, friendly, book exactly as described…"})}


class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ("reason", "details")
        widgets = {
            "reason": forms.RadioSelect,
            "details": forms.Textarea(attrs={"rows": 3, "placeholder": "Anything that helps a moderator (optional)."}),
        }
