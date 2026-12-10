from django.db.models import Avg, Count, Prefetch
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import BasePermission, SAFE_METHODS
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Comment, Grade, Post


class GradeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Grade
        fields = "__all__"

    def validate_value(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Оценка должна быть от 1 до 5.")
        return value


class IsTeacherOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return request.user.is_authenticated
        return bool(
            request.user.is_authenticated
            and request.user.groups.filter(name="Teacher").exists()
        )


class GradeViewSet(viewsets.ModelViewSet):
    serializer_class = GradeSerializer
    permission_classes = [IsTeacherOrReadOnly]

    def get_queryset(self):
        queryset = Grade.objects.all()
        user = self.request.user
        if not user.is_authenticated:
            return queryset.none()
        if user.groups.filter(name="Teacher").exists():
            return queryset
        if hasattr(user, "student"):
            return queryset.filter(student=user.student)
        return queryset.none()

    @action(detail=False, methods=["get"], url_path="average")
    def average(self, request):
        averages = self.get_queryset().values("subject__name").annotate(
            avg=Avg("value")
        )
        return Response(list(averages))


class PostAnalysisView(APIView):
    def get(self, request):
        posts = (
            Post.objects.select_related("author")
            .annotate(comments_count=Count("comments"))
            .prefetch_related(
                Prefetch(
                    "comments",
                    queryset=Comment.objects.select_related("author"),
                )
            )
        )
        return Response([
            {
                "title": post.title,
                "author": post.author.username,
                "comments_count": post.comments_count,
                "comments": [
                    {
                        "text": comment.text,
                        "author": comment.author.username,
                    }
                    for comment in post.comments.all()
                ],
            }
            for post in posts
        ])
