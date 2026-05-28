from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.urls import reverse
from .models import Room, Booking, Customer
from datetime import date, timedelta, datetime
import calendar

# Create your views here.
def main(request):
    return render(request, 'main.html')

def room_list(request):
    rooms = Room.objects.all()
    return render(request, 'rooms.html', {'rooms':rooms})

def booking_list(request):
    bookings = Booking.objects.select_related('customer', 'room').order_by('booking_id')
    return render(request, 'bookings.html', {'bookings': bookings})

def individual_booking_list(request):
    name = request.GET.get('customer_name', '').strip()
    bookings = None
    searched = False
    if name:
        searched = True
        bookings = Booking.objects.select_related('customer', 'room').filter(customer__customer_name=name).order_by('booking_id')
    context = {
        'name':name,
        'bookings':bookings,
        'searched':searched,
    }
    return render(request, 'individual_bookings.html', context)

def create_booking(request):
    if request.method == 'POST':
        new_customer_name = request.POST.get('new_customer_name')
        customer_id = request.POST.get('customer_id')
        room_number = request.POST.get('room_number')
        check_in_date = request.POST.get('check_in_date')
        check_out_date = request.POST.get('check_out_date')
        checkin = datetime.strptime(check_in_date, "%Y-%m-%d").date()
        checkout = datetime.strptime(check_out_date, "%Y-%m-%d").date()
        new_name = new_customer_name.strip().title()
        if checkin >= checkout:
            customers = Customer.objects.all()
            return render(request, 'create_booking.html', {'customers': customers, 
                                                           'error': 'Check-out date must be after check-in date. Please try again.'})
        if new_name != "" and customer_id:
            customers = Customer.objects.all()
            return render(request, 'create_booking.html', {'customers':customers,
                                                               'error': 'Please CHOOSE ONLY ONE option: Select an existing customer OR type a new name, do not do both!'})
        if Customer.objects.filter(customer_name=new_name):
            customers = Customer.objects.all()
            return render(request, 'create_booking.html', {'customers': customers,
                                                                   'error': f'The customer "{new_name}" already exists in the system! Please select them from "Option A" instead of typing.'})
        if room_number:
            is_room_taken = Booking.objects.filter(room__room_number=room_number, 
                                                check_in_date__lt=check_out_date,
                                                check_out_date__gt=check_in_date).exists()
            if is_room_taken:
                customers = Customer.objects.all()
                return render(request, 'create_booking.html', {'customers': customers,
                                                               'error': f'Room {room_number} has just been booked by someone else during this period! Please choose another date or room.'})
            
            if new_name != "":
                customer = Customer.objects.create(customer_name=new_name)
            elif customer_id:
                customer = Customer.objects.get(customer_id=customer_id)
            else:
                customers = Customer.objects.all()
                return render(request, 'create_booking.html',{'customers': customers,
                                                              'error': 'Please either select an existing customer or enter a new customer name!'})
            room_obj = Room.objects.get(room_number=room_number)
            new_booking = Booking.objects.create(customer=customer, room=room_obj, check_in_date=checkin, check_out_date=checkout)
            messages.success(request, f"Booking create successfully for booking ID: {new_booking.booking_id} room {room_number} from {str(checkin)} to {str(checkout)}.")
            booked_customer_name = customer.customer_name
            return redirect(reverse('individual_booking_list')+f'?customer_name={booked_customer_name}')
        else:
            booked_room_number = Booking.objects.filter(check_in_date__lt=check_out_date, 
                                                        check_out_date__gt=check_in_date).values_list('room', flat=True)
            available_rooms = Room.objects.exclude(room_number__in=booked_room_number)
            return render(request, 'select_room.html', {'customer_id':customer_id, 
                                                        'customer_name':new_customer_name,
                                                        'check_in_date':check_in_date,
                                                        'check_out_date':check_out_date,
                                                        'available_rooms':available_rooms})
    customers = Customer.objects.all()
    return render(request, 'create_booking.html', {'customers':customers})

def receipt(request, booking_id):
    booking = get_object_or_404(Booking.objects.select_related('customer','room'), booking_id=booking_id)
    staying_days = (booking.check_out_date - booking.check_in_date).days
    total_money = staying_days*booking.room.price_per_night
    name = booking.customer.customer_name
    context = {
        'booking':booking,
        'staying_days':staying_days,
        'total_money':total_money,
        'name':name,
    }
    return render(request, 'receipt.html', context)

def revenue(request):
    choose_month = request.GET.get('month')
    choose_year = request.GET.get('year')
    bookings = Booking.objects.select_related('room').order_by('booking_id')
    total_revenue = 0
    searched = False
    selected_month = ""
    selected_year = ""
    current_year = datetime.now().year
    year_list = range(current_year - 5, current_year + 1)
    if choose_month and choose_year:
        searched = True
        choose_month = int(choose_month)
        choose_year = int(choose_year)
        selected_month = choose_month
        selected_year = choose_year
        first_day = date(choose_year, choose_month, 1)
        last_day = date(choose_year, choose_month, calendar.monthrange(choose_year,choose_month)[1])

        for booking in bookings:
            price_per_night = booking.room.price_per_night
            checkin = booking.check_in_date
            checkout = booking.check_out_date
            last_night_stay = checkout - timedelta(days=1)
            start_day = max(checkin, first_day)
            end_day = min(last_night_stay, last_day)
            if start_day <= end_day:
                days = (end_day - start_day).days + 1
                total_revenue += days*price_per_night
    context = {
        'bookings':bookings,
        'total_revenue':float(total_revenue),
        'searched':searched,
        'month':selected_month,
        'year':selected_year,
        'month_list':range(1,13),
        'year_list': year_list

    }
    return render(request, 'monthly_revenue.html', context)

def update_booking(request, booking_id):
    booking = get_object_or_404(Booking, booking_id=booking_id)
    booked_room_number = Booking.objects.filter(check_in_date__lt=booking.check_out_date, 
                                             check_out_date__gt=booking.check_in_date).exclude(booking_id=booking_id).values_list('room', flat=True)
    available_rooms = Room.objects.exclude(room_number__in = booked_room_number)
    if request.method == 'POST':
        action_type = request.POST.get('action_type')

        if action_type == 'update_name':
            new_name = request.POST.get('new_name')
            name_clean = new_name.strip().title() if new_name else ""
            if name_clean == booking.customer.customer_name or name_clean == "":
                messages.info(request, 'No changes to customer name.')
                return redirect(reverse('individual_booking_list') + f'?customer_name={booking.customer.customer_name}')
            existing_customer = Customer.objects.filter(customer_name__iexact = name_clean)
            if existing_customer:
                customer_obj = existing_customer.first()
                if customer_obj.customer_name != name_clean:
                    customer_obj.customer_name = name_clean
                    customer_obj.save()
                created = False
            else:
                customer_obj = Customer.objects.create(customer_name = name_clean)
                created = True
            booking.customer = customer_obj
            booking.save()
            if created:
                messages.success(request, f"Created a brand new customer profile for '{name_clean}' (Booking ID: {booking.booking_id}).")
            else:
                messages.success(request, f"Linked this booking to the existing customer profile of '{name_clean}' (Booking ID: {booking.booking_id}).")
            return redirect(reverse('individual_booking_list') + f'?customer_name={name_clean}')
            
        elif action_type == 'update_room':
            new_room_number = request.POST.get('new_room_number')
            if new_room_number:
                is_room_taken = Booking.objects.filter(room__room_number=new_room_number,
                                                    check_in_date__lt=booking.check_out_date,
                                                    check_out_date__gt=booking.check_in_date,).exclude(booking_id=booking_id).exists()
                if int(new_room_number) == booking.room.room_number:
                    messages.info(request, 'No changes to room choice.')
                    return redirect(reverse('individual_booking_list') + f'?customer_name={booking.customer.customer_name}')
                if is_room_taken:
                    return render(request, 'update_booking.html', {'booking':booking,
                                                                   'available_rooms':available_rooms,
                                                                   'error': f'Room {new_room_number} is already booked during this period!'})
                room_obj = Room.objects.get(room_number=new_room_number)
                booking.room = room_obj
                booking.save()
                messages.success(request, f"Booking ID: {booking.booking_id}. Room updated to room {new_room_number} successfully")
                return redirect(reverse('individual_booking_list') + f'?customer_name={booking.customer.customer_name}')
            
        elif action_type == 'update_dates':
            new_check_in_date = request.POST.get('check_in_date')  
            new_check_out_date = request.POST.get('check_out_date')
            try:
                new_checkin = datetime.strptime(new_check_in_date, '%Y-%m-%d').date()
                new_checkout = datetime.strptime(new_check_out_date, '%Y-%m-%d').date()
                if new_checkin == booking.check_in_date and new_checkout == booking.check_out_date:
                    messages.info(request, 'No changes to check-in and check-out date.')
                    return redirect(reverse('individual_booking_list') + f'?customer_name={booking.customer.customer_name}')
                if new_checkin >= new_checkout:
                    return render(request, 'update_booking.html', {'booking':booking,
                                                                   'available_rooms': available_rooms,
                                                                   'error': 'Check-out date must be after check-in date!'})
                is_date_conflict = Booking.objects.filter(room=booking.room, 
                                                          check_in_date__lt = new_checkout,
                                                          check_out_date__gt = new_checkin).exclude(booking_id=booking_id).exists()
                if is_date_conflict:
                    return render(request, 'update_booking.html', {'booking':booking,
                                                                   'available_rooms': available_rooms,
                                                                   'error': f'Room {booking.room.room_number} is already taken from {new_check_in_date} to {new_check_out_date}!'})
                booking.check_in_date = new_checkin
                booking.check_out_date = new_checkout
                booking.save()
                messages.success(request, f'Booking ID: {booking.booking_id}. Booking dates updated successfully.\nNew check-in date: {new_check_in_date}.\nNew check-out date: {new_check_out_date}.')
                return redirect(reverse('individual_booking_list') + f'?customer_name={booking.customer.customer_name}')
            except ValueError:
                return render(request, 'update_booking.html', {
                    'booking': booking, 'available_rooms': available_rooms,
                    'error': 'Invalid date format!'
                })
    return render(request, 'update_booking.html', {'booking':booking,
                                                   'available_rooms':available_rooms})