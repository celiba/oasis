from django.db import models
import os
import bcrypt
import json
from ckeditor.fields import RichTextField

class OasisUser(models.Model):
    id = models.AutoField(primary_key=True)
    username = models.CharField(max_length=225)
    email = models.CharField(max_length=225)
    mobile = models.CharField(max_length=20,blank=True)
    password_hash = models.CharField(max_length=225)
    otp_code = models.CharField(max_length=6,editable=False)
    otp_verified = models.BooleanField(max_length=225,default=False)
    photo = models.BinaryField(blank=True)
    street_address = models.CharField(max_length=225,blank=True)
    city = models.CharField(max_length=225,blank=True)
    state_province = models.CharField(max_length=225,blank=True)
    postal_code = models.CharField(max_length=20,blank=True)
    country = models.CharField(max_length=225,blank=True)
    active = models.BooleanField(max_length=225,default=False)
    device_id = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    def return_json(self):
        return json.dumps(self.data)
        
    def set_password(self, password):
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        self.password_hash = hashed_password.decode('utf-8')

    def check_password(self, password):
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))

    def save(self, *args, **kwargs):
        if not self.id:
            self.set_password(self.password_hash)
        super(OasisUser, self).save(*args, **kwargs)

    def __str__(self):
        return self.username
        
    

    class Meta:
        app_label = 'apis'
        db_table = 'oasis_users'

class OasisLocation(models.Model):
    location_id = models.AutoField(primary_key=True)
    location = models.CharField(max_length=225)
    location_desc = models.CharField(max_length=333)

    def __str__(self):
        return self.location
        
    def return_json(self):
        return json.dumps(self.data)

    class Meta:
        app_label = 'apis'
        db_table = 'oasis_locations'
        
class OasisCourt(models.Model):
    court_id = models.AutoField(primary_key=True)
    location = models.ForeignKey(OasisLocation,on_delete=models.CASCADE)
    photo = models.ImageField()
    court_name = models.CharField(max_length=255)
    capacity = models.IntegerField()
    is_premium = models.BooleanField(default=False)

    def __str__(self):
        return self.court_name
        
    def return_json(self):
        return json.dumps(self.data)
    
    class Meta:
        app_label = 'apis'
        db_table = 'oasis_courts'

class OasisEvent(models.Model):
    event_id = models.AutoField(primary_key=True)
    event_name = models.CharField(max_length=225)
    event_start_date = models.DateField()
    event_start_time = models.TimeField()
    event_end_date = models.DateField()
    event_end_time = models.TimeField()
    photo = models.ImageField()
    location = models.ForeignKey(OasisLocation,on_delete=models.CASCADE)
    event_desc = models.TextField()
    capacity = models.IntegerField()
    price = models.IntegerField(blank=True)

    def __str__(self):
        return self.event_name
        
    def return_json(self):
        return json.dumps(self.data)

    class Meta:
        app_label = 'apis'
        db_table = 'oasis_events'

class OasisPricing(models.Model):
    price_id = models.AutoField(primary_key=True)
    price_name = models.CharField(max_length=225)
    is_weekend = models.BooleanField(default=False)
    is_special_hrs = models.BooleanField(default=False)
    price = models.FloatField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    game=models.ForeignKey(OasisLocation,on_delete=models.CASCADE)

    def __str__(self):
        return self.price_name
        
    def return_json(self):
        return json.dumps(self.data)

    class Meta:
        app_label = 'apis'
        db_table = 'oasis_pricing'


class OasisPackage(models.Model):
    pack_id = models.AutoField(primary_key=True)
    pack_name = models.CharField(max_length=225)
    pack_desc = models.TextField()
    days=models.IntegerField()
    pack_price = models.IntegerField()
    is_weekend = models.BooleanField(default=False)
    is_special_hrs = models.BooleanField(default=False)

    def __str__(self):
        return self.pack_name

    def return_json(self):
        return json.dumps(self.data)

    class Meta:
        app_label = 'apis'
        db_table = 'oasis_packages'

class OasisSlot(models.Model):
    slot_id = models.AutoField(primary_key=True)
    slot_name = models.CharField(max_length=225)
    slot_in_time = models.TimeField()
    slot_out_time = models.TimeField()
    active_status = models.BooleanField(default=True)
    def __str__(self):
        return self.slot_name
        
    def return_json(self):
        return json.dumps(self.data)

    class Meta:
        app_label = 'apis'
        db_table = 'oasis_slots'

class OasisBooking(models.Model):
    booking_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(OasisUser,on_delete=models.CASCADE)
    pack = models.ForeignKey(OasisPackage,on_delete=models.CASCADE,blank=True)
    event = models.ForeignKey(OasisEvent,on_delete=models.CASCADE,blank=True)
    court = models.ForeignKey(OasisCourt,on_delete=models.CASCADE,blank=True)
    slot = models.ForeignKey(OasisSlot,on_delete=models.CASCADE,blank=True)
    location = models.ForeignKey(OasisLocation,on_delete=models.CASCADE,blank=True)
    booking_from = models.DateField(blank=True)
    booking_to = models.DateField(blank=True)
    prefer_from_time = models.TimeField(blank=True)
    prefer_to_time = models.TimeField(blank=True)
    booking_status = models.BooleanField(default=False)
    admin_block = models.BooleanField(default=False)
    payment_id = models.CharField(max_length=225,blank=True)
    payment_status = models.CharField(max_length=225,blank=True)
    booking_amount = models.FloatField(max_length=10,blank=True)
    

    def __str__(self):
        return str(self.booking_id)
        
    def return_json(self):
        return json.dumps(self.data)

    class Meta:
        app_label = 'apis'
        db_table = 'oasis_bookings'


class OasisApproval(models.Model):
    approval_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(OasisUser,on_delete=models.CASCADE)
    pack = models.ForeignKey(OasisPackage,on_delete=models.CASCADE)
    booking = models.ForeignKey(OasisBooking,on_delete=models.CASCADE)
    approve = models.BooleanField(default=False)
    reject = models.BooleanField(default=False)
    description = models.TextField()
    expire_time = models.DateTimeField(blank=True)
    booking_status = models.BooleanField(default=False)

    def __str__(self):
        return str(self.approval_id)
        
    def return_json(self):
        return json.dumps(self.data)

    class Meta:
        app_label = 'apis'
        db_table = 'oasis_admin_approval'

class OasisContent(models.Model):
    content_id = models.AutoField(primary_key=True)
    privacy_policy = RichTextField()
    terms = RichTextField()

    def __str__(self):
        return str(self.content_id)
        
    def return_json(self):
        return json.dumps(self.data)

    class Meta:
        app_label = 'apis'
        db_table = 'oasis_content'

class OasisWallet(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(OasisUser,on_delete=models.CASCADE)
    balance = models.FloatField()

    def __str__(self):
        return str(self.balance)
        
    def return_json(self):
        return json.dumps(self.data)

    class Meta:
        app_label = 'apis'
        db_table = 'wallet'

class OasisWalletTransaction(models.Model):
    STATUS_CHOICES = (
        ('credit', 'credit'),
        ('debit', 'debit'),
    )
    id = models.AutoField(primary_key=True)
    wallet = models.ForeignKey(OasisWallet,on_delete=models.CASCADE)
    transaction_type = models.CharField(max_length=20,choices=STATUS_CHOICES)
    amount = models.FloatField()
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return str(self.id)
        
    def return_json(self):
        return json.dumps(self.data)

    class Meta:
        app_label = 'apis'
        db_table = 'wallet_transaction'
