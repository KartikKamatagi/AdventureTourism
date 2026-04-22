from django.contrib import admin
from .models import TourPackage, Booking, CustomerFeedback
from .models import Enquiry


class TourPackageAdmin(admin.ModelAdmin):
    list_display = ('destination', 'price', 'details')
    search_fields = ('destination',)

class BookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'tour_package', 'status')
    search_fields = ('user__username', 'tour_package__destination')

class CustomerFeedbackAdmin(admin.ModelAdmin):
    list_display = ('user', 'tour_package', 'rating')
    search_fields = ('user__username', 'tour_package__destination')

admin.site.register(TourPackage, TourPackageAdmin)
admin.site.register(Booking, BookingAdmin)
admin.site.register(CustomerFeedback, CustomerFeedbackAdmin)

@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'created_at')
    search_fields = ('name', 'email', 'phone')