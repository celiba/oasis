from django.contrib import admin
from .models import *
from django import forms


@admin.register(OasisApproval)
class OasisApprovalAdmin(admin.ModelAdmin):
    list_display = ('approval_id','pack_id','user_id','booking_id','approve','reject','booking_status','expire_time')

@admin.register(OasisWallet)
class OasisWalletAdmin(admin.ModelAdmin):
    list_display = ('id','balance')

@admin.register(OasisWalletTransaction)
class OasisWalletTransactionAdmin(admin.ModelAdmin):
    list_display = ('wallet_id','amount','status_enum')
    def status_enum(self, obj):
        return dict(OasisWalletTransaction.STATUS_CHOICES)[obj.transaction_type]

@admin.register(OasisContent)
class OasisContentAdmin(admin.ModelAdmin):
    list_display = ('content_id',)

@admin.register(OasisUser)
class OasisUserAdmin(admin.ModelAdmin):
    list_display = ('id','username', 'email', 'mobile','active')
    
@admin.register(OasisLocation)
class OasisLocationAdmin(admin.ModelAdmin):
    list_display = ('location_id', 'location','location_desc')

@admin.register(OasisEvent)
class OasisEventAdmin(admin.ModelAdmin):
    list_display = ('event_name', 'event_start_date','event_end_date','location_id','capacity')

@admin.register(OasisBooking)
class OasisBookingAdmin(admin.ModelAdmin):
    list_display = ('booking_id','user_id','pack_id','event_id','court_id','slot_id','booking_status','prefer_from_time','prefer_to_time','payment_id','payment_status')

@admin.register(OasisCourt)
class OasisCourtAdmin(admin.ModelAdmin):
    list_display = ('court_id', 'location_id','court_name','capacity','is_premium')

@admin.register(OasisPackage)
class OasisPackageAdmin(admin.ModelAdmin):
    list_display = ('pack_id','pack_name', 'pack_price','days','is_weekend')

@admin.register(OasisSlot)
class OasisSlotAdmin(admin.ModelAdmin):
    list_display = ('slot_id','slot_name', 'slot_in_time','slot_out_time','active_status')

@admin.register(OasisPricing)
class OasisPriceAdmin(admin.ModelAdmin):
    list_display = ('price_name','is_weekend', 'price','start_time','end_time')
