from django.contrib import admin

from .models import Userprofile, Userimages, Chatbot, Product, Payment

# # Register your models here.

admin.site.register(Userprofile)
admin.site.register(Userimages)
admin.site.register(Chatbot)
admin.site.register(Product)
admin.site.register(Payment)