from django.urls import path
from .views import main, room_list, booking_list, individual_booking_list, receipt, revenue, create_booking, update_booking

urlpatterns = [path('rooms/', room_list, name='room_list',),
               path('bookings/', booking_list, name='booking_list'),
               path('individual_bookings/', individual_booking_list, name='individual_booking_list'),
               path('receipt/<int:booking_id>/', receipt, name='receipt'),
               path('monthly_revenue/', revenue, name='revenue'),
               path('create_booking/', create_booking, name='create_booking'),
               path('update_booking/<int:booking_id>/', update_booking, name='update_booking'),
               path('', main, name='main'),
               ]