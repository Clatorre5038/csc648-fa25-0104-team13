from django.contrib import admin
from .models import RegisteredUser, Listing, Transaction, LostFound, Image

admin.site.register(RegisteredUser)
admin.site.register(Transaction)
admin.site.register(LostFound)
admin.site.register(Image)

@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ['title', 'seller', 'listing_status', 'is_approved', 'date_listed']
    list_filter = ['is_approved', 'listing_status']
    search_fields = ['title', 'description', 'seller__username']