""" Register all models in the admin site """

from django.contrib import admin

from courses.models import Module, Course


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

    list_display = ("id", "name", "created_at")
    list_filter = ("created_at", "name")
    search_fields = ("name",)
    model = Course


admin.site.register(Course, CourseAdmin)
