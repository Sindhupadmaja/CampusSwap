from rest_framework import serializers

from .models import Course, Listing, normalize_course_code


class CourseCodeField(serializers.SlugRelatedField):
    """Accepts 'comp1030', 'COMP-1030' or 'COMP 1030' – same rule as the website."""

    def to_internal_value(self, data):
        return super().to_internal_value(normalize_course_code(str(data)))


class CourseSerializer(serializers.ModelSerializer):
    available = serializers.IntegerField(read_only=True)

    class Meta:
        model = Course
        fields = ["id", "code", "name", "program", "available"]


class ListingSerializer(serializers.ModelSerializer):
    seller = serializers.CharField(source="seller.username", read_only=True)
    course = CourseCodeField(slug_field="code", queryset=Course.objects.all(), required=False, allow_null=True)
    cover = serializers.SerializerMethodField()
    url = serializers.SerializerMethodField()

    class Meta:
        model = Listing
        fields = [
            "id", "title", "price", "condition", "category", "course", "isbn",
            "description", "status", "seller", "cover", "url", "created_at",
        ]
        read_only_fields = ["status", "created_at"]

    def get_cover(self, obj):
        photo = obj.cover
        if not photo:
            return None
        request = self.context.get("request")
        return request.build_absolute_uri(photo.image.url) if request else photo.image.url

    def get_url(self, obj):
        request = self.context.get("request")
        return request.build_absolute_uri(obj.get_absolute_url()) if request else obj.get_absolute_url()

    def validate_title(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError("Give your item a slightly longer title.")
        return value.strip()
