from functools import cached_property

from django.shortcuts import get_object_or_404
from rest_framework import filters, mixins, permissions, viewsets
from rest_framework.pagination import LimitOffsetPagination

from posts.models import Group, Post
from .permissions import IsAuthorOrReadOnly
from .serializers import (
    CommentSerializer, FollowSerializer, GroupSerializer, PostSerializer,
)


class AuthorContentViewSet(viewsets.ModelViewSet):
    permission_classes = (
        permissions.IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly,
    )
    lookup_value_regex = r'\d+'

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class PostViewSet(AuthorContentViewSet):
    queryset = Post.objects.select_related('author')
    serializer_class = PostSerializer
    pagination_class = LimitOffsetPagination


class CommentViewSet(AuthorContentViewSet):
    serializer_class = CommentSerializer

    @cached_property
    def parent_post(self):
        return get_object_or_404(Post, pk=self.kwargs['post_id'])

    def get_queryset(self):
        return self.parent_post.comments.select_related('author')

    def perform_create(self, serializer):
        serializer.save(author=self.request.user, post=self.parent_post)


class GroupViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Group.objects.all()
    serializer_class = GroupSerializer
    permission_classes = (permissions.AllowAny,)
    lookup_value_regex = r'\d+'


class FollowViewSet(mixins.ListModelMixin, mixins.CreateModelMixin,
                    viewsets.GenericViewSet):
    serializer_class = FollowSerializer
    permission_classes = (permissions.IsAuthenticated,)
    filter_backends = (filters.SearchFilter,)
    search_fields = ('following__username',)

    def get_queryset(self):
        return self.request.user.subscriptions.select_related(
            'user', 'following'
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
