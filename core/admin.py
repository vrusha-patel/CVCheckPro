from django.contrib import admin
from .models import ResetCode, Contact, UserAccount

admin.site.register(ResetCode)
admin.site.register(Contact)
admin.site.register(UserAccount)
