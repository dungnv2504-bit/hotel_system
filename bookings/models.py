from django.db import models

class Room(models.Model):
    room_number = models.IntegerField(primary_key=True)
    room_type = models.CharField(max_length=20)
    price_per_night = models.FloatField()
    class Meta:
        db_table = 'rooms'
    def __str__(self):
        return f"Room {self.room_number} ({self.room_type})"

class Customer(models.Model):
    customer_id = models.AutoField(primary_key=True)
    customer_name = models.CharField(max_length=50)
    class Meta:
        db_table = 'customers'
    def __str__(self):
        return self.customer_name

class Booking(models.Model):
    booking_id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, db_column='customer_id')
    room = models.ForeignKey(Room, on_delete=models.CASCADE, db_column='room_number')
    check_in_date = models.DateField()
    check_out_date = models.DateField()
    class Meta:
        db_table = 'bookings'
    def __str__(self):
        return f"Booking {self.booking_id}: {self.customer} - Room {self.room.room_number}"



