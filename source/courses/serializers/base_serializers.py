"""
This module contains serializers for handling module-related data.
"""

from drf_writable_nested import WritableNestedModelSerializer
from rest_framework import serializers

from courses.models import Module, VideoBlock, TextBlock, FileBlock, Lesson, Topic


class ModuleShortSerializer(serializers.ModelSerializer):
    """This class will serialize the module data"""

    class Meta:  # pylint: disable=too-few-public-methods
        """Metaclass to map serializer's fields with the model fields.'"""

        model = Module
        fields = [
            "id",
            "name",
            "sort",
            "slug",
        ]


class ModuleSerializer(ModuleShortSerializer):
    """This class will serialize the module data"""

    slug = serializers.SlugField(read_only=True)

    class Meta(ModuleShortSerializer.Meta):  # pylint: disable=too-few-public-methods
        """Metaclass to map serializer's fields with the model fields.'"""

        fields = ModuleShortSerializer.Meta.fields + [
            "short_description",
            "long_description",
            "photo",
            "level",
            "course",
        ]


class LessonShortSerializer(serializers.ModelSerializer):
    """This class will serialize the lesson data"""

    slug = serializers.SlugField(required=False, allow_blank=True)

    class Meta:
        """Metaclass to map serializer's fields with the model fields.'"""

        model = Lesson
        fields = [
            "id",
            "name",
            "sort",
            "slug",
        ]


class VideoBlockSerializer(serializers.ModelSerializer):
    """This class will serialize the video block data"""

    class Meta:
        """Metaclass to map serializer's fields with the model fields."""

        model = VideoBlock
        fields = [
            "id",
            "video_id",
            "sort",
        ]


class TextBlockSerializer(serializers.ModelSerializer):
    """This class will serialize the video block data"""

    class Meta:
        """Metaclass to map serializer's fields with the model fields.'"""

        model = TextBlock
        fields = [
            "id",
            "content",
            "sort",
        ]


class FileBlockSerializer(serializers.ModelSerializer):
    """This class will serialize the video block data"""

    class Meta:
        """Metaclass to map serializer's fields with the model fields.'"""

        model = FileBlock
        fields = [
            "id",
            "file",
            "sort",
        ]


class LessonSerializer(WritableNestedModelSerializer, LessonShortSerializer):
    """This class will serialize the lesson data"""

    module = ModuleShortSerializer(read_only=True)

    videoblocks = VideoBlockSerializer(many=True, required=False)
    textblocks = TextBlockSerializer(many=True, required=False)
    fileblocks = FileBlockSerializer(many=True, required=False)

    class Meta(LessonShortSerializer.Meta):
        """Metaclass to map serializer's fields with the model fields."""

        fields = LessonShortSerializer.Meta.fields + [
            "module",
            "is_free",
            "level",
            "short_description",
            "long_description",
            "photo",
            "duration",
            "videoblocks",
            "textblocks",
            "fileblocks",
        ]


class TopicShortSerializer(serializers.ModelSerializer):
    """This class will serialize the topic data"""

    slug = serializers.SlugField(required=False, allow_blank=True)

    class Meta:
        """Metaclass to map serializer's fields with the model fields."""

        model = Topic
        fields = [
            "id",
            "name",
            "sort",
            "slug",
        ]


class TopicSerializer(TopicShortSerializer):
    """This class will serialize the topic data"""

    class Meta(TopicShortSerializer.Meta):
        """Metaclass to map serializer's fields with the model fields."""

        fields = TopicShortSerializer.Meta.fields + [
            "short_description",
            "long_description",
            "photo",
        ]
