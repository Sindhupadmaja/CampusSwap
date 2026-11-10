from django.contrib import admin

from .models import Article


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "is_published", "created_at")
    list_filter = ("is_published", "courses__program")
    list_editable = ("is_published",)
    search_fields = ("title", "summary", "body")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("courses",)
    actions = ["publish", "unpublish"]

    def save_model(self, request, obj, form, change):
        if not obj.author_id:
            obj.author = request.user
        super().save_model(request, obj, form, change)

    @admin.action(description="Publish selected articles")
    def publish(self, request, queryset):
        self.message_user(request, f"Published {queryset.update(is_published=True)} article(s).")

    @admin.action(description="Unpublish selected articles")
    def unpublish(self, request, queryset):
        self.message_user(request, f"Unpublished {queryset.update(is_published=False)} article(s).")
