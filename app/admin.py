from django.contrib import admin
from .models import Comment, Grade, Post, Student, StudyGroup, Subject


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ("student", "subject", "value", "date")
    list_filter = ("subject", "date")
    search_fields = (
        "student__user__first_name",
        "student__user__last_name",
        "student__user__username",
    )


admin.site.register(Student)
admin.site.register(StudyGroup)
admin.site.register(Subject)


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "author")
    search_fields = ("title", "author__username")
    inlines = [CommentInline]

# Register your models here.
