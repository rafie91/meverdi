from django.contrib import admin
from .models import Source, Series, Observation, Article

@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ("name","category","rights")
    list_filter = ("rights","category")
    search_fields = ("name","coverage")
@admin.register(Series)
class SeriesAdmin(admin.ModelAdmin):
    list_display = ("title","origin","kind","currency","unit","source")
    list_filter = ("origin","kind","source")
    prepopulated_fields = {"slug":("title",)}
@admin.register(Observation)
class ObservationAdmin(admin.ModelAdmin):
    list_display = ("series","observed_on","low","high","status")
    list_filter = ("status","series__origin","series__source")
    readonly_fields = ("published_at","updated_at")
    search_fields = ("source_reference","series__title")
@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title","category","byline","published_at")
    prepopulated_fields = {"slug":("title",)}
    list_filter = ("category",)
    search_fields = ("title","byline")
