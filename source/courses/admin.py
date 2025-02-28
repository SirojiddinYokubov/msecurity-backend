""" Register all models in the admin site """

from django.contrib import admin

from courses.models import (
    Module,
    Course,
    Lesson,
    VideoBlock,
    FileBlock,
    TextBlock,
    ButtonBlock,
    Topic,
    CourseGroup,
    CompletedLesson,
    CourseAdvantageBlock,
    CourseGoalBlock,
    CourseAboutProfessionBlock,
    CourseWhatLearnBlock,
    Review,
    EnrolledCourse,
    Category,
)


class TopicAdmin(admin.ModelAdmin):
    """Admin class for the Topic."""

    list_display = ("id", "course", "name")


admin.site.register(Topic, TopicAdmin)


class ModuleAdmin(admin.ModelAdmin):
    """Admin class for the module"""

    list_display = ("id", "name", "level", "course")
    list_filter = ("level", "course", "created_at")
    search_fields = ("course__name", "level")
    ordering = ("course", "level")
    model = Module


admin.site.register(Module, ModuleAdmin)


class CourseAdmin(admin.ModelAdmin):
    """Admin class for the course"""

    list_display = ("id", "name", "is_free", "visibility", "price", "created_at")
    list_display_links = ("id", "name")
    list_filter = ("created_at", "is_free", "visibility")
    search_fields = ("name",)
    model = Course


class VideoBlockInline(admin.TabularInline):
    """Admin inline class for video blocks."""

    model = VideoBlock


class FileBlockInline(admin.TabularInline):
    """Admin inline class for file blocks."""

    model = FileBlock


class TextBlockInline(admin.TabularInline):
    """Admin inline class for text blocks."""

    model = TextBlock


class ButtonBlockInline(admin.TabularInline):
    """Admin inline class for button blocks."""

    model = ButtonBlock


admin.site.register(Course, CourseAdmin)


class LessonAdmin(admin.ModelAdmin):
    """Admin class for the lesson"""

    list_display = ("id", "name", "module", "level", "created_at")
    list_filter = ("module", "level", "created_at")
    inlines = [VideoBlockInline, FileBlockInline, TextBlockInline, ButtonBlockInline]

    def save_model(self, request, obj, form, change):
        """Save the lesson and associate related blocks."""
        super().save_model(request, obj, form, change)
        for inline in self.inlines:
            inline_model = inline.model
            related_blocks = inline_model.objects.filter(
                lesson=None
            )  # pylint: disable=no-member
            for block in related_blocks:
                block.lesson = obj
                block.save()


admin.site.register(Lesson, LessonAdmin)


class TextBlockAdmin(admin.ModelAdmin):
    """Admin class for the TextBlock."""

    list_display = ("id", "lesson", "content")


admin.site.register(TextBlock, TextBlockAdmin)


class VideoBlockAdmin(admin.ModelAdmin):
    """Admin class for the VideoBlock."""

    list_display = ("id", "lesson", "video_id")


admin.site.register(VideoBlock, VideoBlockAdmin)


@admin.register(FileBlock)
class FileBlockAdmin(admin.ModelAdmin):
    """Admin class for the FileBlock."""

    list_filter = ("id", "lesson", "file")


@admin.register(CourseGroup)
class CourseGroupAdmin(admin.ModelAdmin):
    """Admin class for the CourseGroup."""

    list_filter = ("id", "is_main")


@admin.register(CompletedLesson)
class CompletedLessonAdmin(admin.ModelAdmin):
    """Admin class for the CompletedLesson."""

    list_display = ("id", "lesson", "created_at", "user")


@admin.register(EnrolledCourse)
class EnrolledCourseAdmin(admin.ModelAdmin):
    """Admin class for the EnrolledCourse."""

    list_display = ["id", "course", "user", "plan"]
    list_display_links = ["id", "course"]


@admin.register(CourseAdvantageBlock)
class CourseAdvantageBlockAdmin(admin.ModelAdmin):
    """Admin class for the CourseAdvantageBlock."""

    list_display = ["id", "name", "course"]


@admin.register(CourseGoalBlock)
class CourseGoalBlockAdmin(admin.ModelAdmin):
    """Admin class for the CourseGoalBlock."""

    list_display = ["id", "name", "course"]


@admin.register(CourseAboutProfessionBlock)
class CourseAboutProfessionBlockAdmin(admin.ModelAdmin):
    """Admin class for the CourseAboutProfessionBlock."""

    list_display = ["id", "name", "course"]


@admin.register(CourseWhatLearnBlock)
class CourseWhatLearnBlockAdmin(admin.ModelAdmin):
    """Admin class for the CourseWhatLearnBlock."""

    list_display = ["id", "name", "course"]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Admin class for the Review."""

    list_display = ["id", "course", "user", "rating", "is_verified", "created_at"]
    list_filter = ["course", "rating", "created_at", "is_verified"]
    search_fields = ["course", "rating", "created_at"]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin class for the Category."""

    list_display = ["id", "name", "created_at"]
    list_filter = ["created_at"]
    search_fields = ["name"]
    ordering = ["name"]
    model = Category
