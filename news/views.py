from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from .models import Article


def article_list(request):
    articles = Article.objects.filter(is_published=True).select_related("author").prefetch_related("courses")
    page = Paginator(articles, 6).get_page(request.GET.get("page"))
    return render(request, "news/article_list.html", {"page": page})


def article_detail(request, slug):
    # Unpublished drafts are only visible to staff (so editors can preview).
    qs = Article.objects.all() if request.user.is_staff else Article.objects.filter(is_published=True)
    article = get_object_or_404(qs.select_related("author").prefetch_related("courses"), slug=slug)
    more = Article.objects.filter(is_published=True).exclude(pk=article.pk)[:3]
    return render(request, "news/article_detail.html", {"article": article, "more": more})
