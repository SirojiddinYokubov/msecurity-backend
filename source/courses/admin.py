""" Register all models in the admin site """

from django.apps import apps

from django.contrib import admin

models = apps.get_models()

for model in models:
    try:

        class Admin(admin.ModelAdmin):
            """Admin class for the model"""

            if hasattr(model, "slug"):
                readonly_fields = ("slug",)

        admin.site.register(model, Admin)
    except admin.sites.AlreadyRegistered:
        pass
