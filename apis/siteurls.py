from django.urls import path
from . import views
from .ccavResponseHandler import res

urlpatterns = [
    path('',views.index),
    path('about',views.about),
    path('training',views.service),
    path('contact',views.contact),
    path('terms',views.terms),
    path('privacy',views.privacy),
    path('login',views.login),
    path('booking',views.booking),
    path('reschedule/<int:id>',views.re_schedule),
    path('info',views.info),
    path('home',views.home),
    path('events',views.events),
    path('packages',views.packages),
    path('wallet',views.wallet),
    path('allBookings',views.allBooking),
    path('profile',views.profile),
    path('response',views.response),
    path('register',views.register),
    path('forgot',views.forgot),
    path('otp',views.otp),
    path('vat',views.vat),
    path('blank',views.blank),
    path('createPassword',views.createPassword),
]
