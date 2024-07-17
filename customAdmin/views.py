import base64
from django.conf import settings
from django.contrib import messages
from django.shortcuts import get_object_or_404, render,redirect
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.models import User
from django.http import HttpResponse, HttpResponseRedirect
from apis.models import *
from django.db.models import Sum
from django import forms
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime, timedelta
from django.core.paginator import Paginator
import pandas as pd
from django.db.models import Q
from rest_framework.decorators import api_view
from rest_framework.response import Response

class LocationForm(forms.ModelForm):
    class Meta:
        model = OasisLocation
        fields = ['location','location_desc']

class ApprovalForm(forms.ModelForm):
    class Meta:
        model = OasisApproval
        fields = ['approve','reject']

class UserForm(forms.ModelForm):
    class Meta:
        model = OasisUser
        fields = ['username','password_hash', 'email', 'mobile','street_address','city','state_province','postal_code','active']

class CourtForm(forms.ModelForm):
    class Meta:
        model = OasisCourt
        fields = ['court_name','photo', 'location', 'capacity','is_premium']

class SlotForm(forms.ModelForm):
    class Meta:
        model = OasisSlot
        fields = ['slot_name','slot_in_time', 'slot_out_time', 'active_status']

class PriceForm(forms.ModelForm):
    class Meta:
        model = OasisPricing
        fields = ['price_name','is_weekend', 'is_special_hrs', 'price','start_time','end_time']

class EventForm(forms.ModelForm):
    class Meta:
        model = OasisEvent
        fields = ['event_name','event_start_date', 'event_start_time', 'event_end_date','event_end_time','photo','location','event_desc','capacity','price']

class ContentForm(forms.ModelForm):
    class Meta:
        model = OasisContent
        fields = ['terms','privacy_policy']

class BookingForm(forms.ModelForm):
    class Meta:
        model=OasisBooking
        fields = ['user','court','slot','booking_from','booking_to','booking_status','admin_block']

class AllBookingForm(forms.ModelForm):
    class Meta:
        model=OasisBooking
        fields = ['user','court','slot','booking_from','booking_to','event','pack']

class PackForm(forms.ModelForm):
    class Meta:
        model=OasisPackage
        fields = ['pack_name','pack_desc','pack_price','days','is_weekend','is_special_hrs']
        
def adminlogin(request):
    try:
        if request.method == "POST":
            username = request.POST.get('username')
            password = request.POST.get('password')
            user = authenticate(request,username=username,password=password)
            if user is not None:
                login(request,user)
                if user.is_authenticated:
                    return redirect('/oasisAdmin/dashboard')
            else:
                messages.error(request, 'Invalid username or password.')
        return render(request, 'clogin.html')
    except Exception as e:
        return render(request, 'clogin.html')
    
def logout_view(request):
    logout(request)
    return redirect('/oasisAdmin')
def dashboard(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        userCount = OasisUser.objects.count()
        bookingCount = OasisBooking.objects.filter(booking_status=True).count()
        walletTotal = OasisWallet.objects.aggregate(total_price=Sum('balance'))
        all_entries = OasisUser.objects.all()
        all_entries = all_entries.order_by('-id')
        last_5_entries = all_entries[:5]
        all_approval = OasisBooking.objects.all()
        all_approval = all_approval.order_by('-booking_id')
        last_5_app = all_approval[:5]
        context={
            "users":last_5_entries,
            "booking":last_5_app,
            "uCount":userCount,
            "bCount":bookingCount,
            "balance":walletTotal
        }
        return render(request, 'cdashboard.html',context)
    
def location(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method=="POST":
            locForm = LocationForm(request.POST)
            if locForm.is_valid():
                post = locForm.save()
                return HttpResponseRedirect('/oasisAdmin/game')
            else:
                messages.error(request,'Please check all the fields.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/game')
        elif request.method=="GET":
            loc = OasisLocation.objects.all()
            return render(request, 'clocation.html',{'url':'/oasisAdmin/game','location':loc})
        
def location_edit(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method == 'GET':
            loc = OasisLocation.objects.all()
            instance = get_object_or_404(OasisLocation, location_id=id)
            context = {
                    "location_name": instance.location,
                    "location_desc": instance.location_desc,
                    "location":loc,
                    "id":instance.location_id,
                    'url':f'/oasisAdmin/game/edit/{instance.location_id}'
                    }
            return render(request, 'clocation.html',context)
        elif request.method == 'POST':
            instance = get_object_or_404(OasisLocation, location_id=id)
            locForm = LocationForm(request.POST,instance=instance)
            if locForm.is_valid():
                post = locForm.save()
                messages.success(request, 'The game has been saved successfully.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/game')
            else:
                messages.error(request,'Please check all the fields.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/game/',str({id}))

def location_delete(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        loc = get_object_or_404(OasisLocation, location_id=id)
        context = {'callback':'/oasisAdmin/location','title':'Delete Game','message':f'Are you sure that you want to delete the game "{loc.location}"?'}
        if request.method == 'GET':
            return render(request, 'confirm_delete.html',context)
        elif request.method == 'POST':
            loc.delete()
            messages.success(request,  'The Game has been deleted successfully.')
            return HttpResponseRedirect('/oasisAdmin/game')
        
def user_delete(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        user = get_object_or_404(OasisUser, id=id)
        context = {'callback':'/oasisAdmin/users','title':'Delete User','message':f'Are you sure that you want to delete the user "{user.username}"?'}
        if request.method == 'GET':
            return render(request, 'confirm_delete.html',context)
        elif request.method == 'POST':
            user.delete()
            messages.success(request,  'The user has been deleted successfully.')
            return HttpResponseRedirect('/oasisAdmin/users')

def pack_delete(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        pack = get_object_or_404(OasisPackage, pack_id=id)
        context = {'callback':'/oasisAdmin/packages','title':'Delete Package','message':f'Are you sure that you want to delete the package "{pack.pack_name}"?'}
        if request.method == 'GET':
            return render(request, 'confirm_delete.html',context)
        elif request.method == 'POST':
            pack.delete()
            messages.success(request,  'The pack has been deleted successfully.')
            return HttpResponseRedirect('/oasisAdmin/packages')
        
def booking_delete(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        book = get_object_or_404(OasisBooking, booking_id=id)
        context = {'callback':'/oasisAdmin/all_booking','title':'Delete Booking','message':f'Are you sure that you want to delete the Booking "{book.user}"?'}
        if request.method == 'GET':
            return render(request, 'confirm_delete.html',context)
        elif request.method == 'POST':
            book.delete()
            messages.success(request,  'The booking has been deleted successfully.')
            return HttpResponseRedirect('/oasisAdmin/all_booking')
        
def banner_delete(request,name):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        context = {'callback':'/oasisAdmin/banners','title':'Delete Banner','message':f'Are you sure that you want to delete the banner "{name}"?'}
        if request.method == 'GET':
            return render(request, 'confirm_delete.html',context)
        elif request.method == 'POST':
            file_path = os.path.join(settings.MEDIA_ROOT, 'banner', name)
            os.remove(file_path)
            messages.success(request, 'Data has been deleted successfully.')
            return HttpResponseRedirect('/oasisAdmin/banners')
        
def password(request):
    if request.method == 'GET':
        return render(request,'change_password.html')
    else:
        auth = authenticate(request,username=request.user,password=request.POST['oPassword'])
        if auth:
            if request.POST['nPassword'] == request.POST['ncPassword'] and request.POST['ncPassword'] !='':
                user = User.objects.get(username=request.user)
                user.set_password(request.POST['nPassword'])
                user.save()
                return redirect('/oasisAdmin')
            else:
                messages.error(request,'New passwords not match.')
        else:
            messages.error(request,'Invalid old password.')
        return render(request,'change_password.html')

def court_delete(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        court = get_object_or_404(OasisCourt, court_id=id)
        context = {'callback':'/oasisAdmin/courts','title':'Delete Court','message':f'Are you sure that you want to delete the court "{court.court_name}"?'}
        if request.method == 'GET':
            return render(request, 'confirm_delete.html',context)
        elif request.method == 'POST':
            court.delete()
            messages.success(request,  'The court has been deleted successfully.')
            return HttpResponseRedirect('/oasisAdmin/courts')
def slot_delete(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        slot = get_object_or_404(OasisSlot, slot_id=id)
        context = {'callback':'/oasisAdmin/slots','title':'Delete Slot','message':f'Are you sure that you want to delete the slot "{slot.slot_name}"?'}
        if request.method == 'GET':
            return render(request, 'confirm_delete.html',context)
        elif request.method == 'POST':
            slot.delete()
            messages.success(request,  'The court has been deleted successfully.')
            return HttpResponseRedirect('/oasisAdmin/slots')
def price_delete(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        price = get_object_or_404(OasisPricing, price_id=id)
        context = {'callback':'/oasisAdmin/pricing','title':'Delete Price','message':f'Are you sure that you want to delete the price "{price.price_name}"?'}
        if request.method == 'GET':
            return render(request, 'confirm_delete.html',context)
        elif request.method == 'POST':
            price.delete()
            messages.success(request,  'The price has been deleted successfully.')
            return HttpResponseRedirect('/oasisAdmin/pricing')
def event_delete(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        event = get_object_or_404(OasisEvent, event_id=id)
        context = {'callback':'/oasisAdmin/events','title':'Delete Event','message':f'Are you sure that you want to delete the event "{event.event_name}"?'}
        if request.method == 'GET':
            return render(request, 'confirm_delete.html',context)
        elif request.method == 'POST':
            event.delete()
            messages.success(request,  'The event has been deleted successfully.')
            return HttpResponseRedirect('/oasisAdmin/events')
def content_delete(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        content = get_object_or_404(OasisContent, content_id=id)
        context = {'callback':'/oasisAdmin/contents','title':'Delete Content','message':f'Are you sure that you want to delete the terms and privacy policy"?'}
        if request.method == 'GET':
            return render(request, 'confirm_delete.html',context)
        elif request.method == 'POST':
            content.delete()
            messages.success(request,  'The content has been deleted successfully.')
            return HttpResponseRedirect('/oasisAdmin/contents')
def approvals(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        approval = OasisApproval.objects.all()
        return render(request, 'capproval.html',{'url':'/oasisAdmin/approval','approval':approval})

def approval_approve(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        instance = get_object_or_404(OasisApproval, approval_id=id)
        appForm = ApprovalForm(request.POST, instance=instance)
        if request.method == 'GET':
            approval = OasisApproval.objects.get(approval_id=id)
            return render(request, 'confirm_approve.html',{'url':f'/oasisAdmin/approval/{approval.approval_id}','approval':approval})
        elif request.method == 'POST':
            if appForm.is_valid():
                appForm.save()
            return HttpResponseRedirect('/oasisAdmin/approval')
        
def courts(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method == 'GET':
            court = OasisCourt.objects.all()
            return render(request, 'ccourts.html',{'courts':court})
def users(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method == 'GET':
            user = OasisUser.objects.all()
            return render(request, 'cusers.html',{'users':user})
        
def contents(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method == 'GET':
            content = OasisContent.objects.all()
            return render(request, 'ccontents.html',{'content':content})
def add_content(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method == 'GET':
            return render(request, 'add_content.html')
        elif request.method == 'POST':
            contentForm = ContentForm(request.POST)
            if contentForm.is_valid():
                contentForm.save()
                return HttpResponseRedirect('/oasisAdmin/contents')
                    
def add_users(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method == 'GET':
            return render(request, 'add_user.html')
        elif request.method == 'POST':
            userForm = UserForm(request.POST)
            if userForm.is_valid():
                userForm.save()
                messages.success(request,'User created successfully.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/users')
            else:
                messages.error(request,'Please check all the fields.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/user')
def add_courts(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method == 'GET':
            opt = OasisLocation.objects.all()
            context={
                "locOption":opt,
            }
            return render(request, 'add_courts.html',context)
        elif request.method == 'POST':
            courtForm = CourtForm(request.POST,request.FILES)
            if courtForm.is_valid():
                courtForm.save()
                messages.success(request,'Court created successfully.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/courts')
            else:
                messages.error(request,'Please check all the fields.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/court')
def add_slots(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method == 'GET':
            return render(request, 'add_slots.html')
        elif request.method == 'POST':
            slotForm = SlotForm(request.POST)
            if slotForm.is_valid():
                slotForm.save()
                messages.success(request,'Slot created successfully.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/slots')
            else:
                messages.error(request,'Please check all the fields.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/slot')
def add_pricing(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method == 'GET':
            return render(request, 'add_pricing.html')
        elif request.method == 'POST':
            priceForm = PriceForm(request.POST)
            if priceForm.is_valid():
                priceForm.save()
                messages.success(request,'Price created successfully.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/pricing')
            else:
                messages.error(request,'Please check all the fields.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/price')
def add_events(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method == 'GET':
            opt = OasisLocation.objects.all()
            return render(request, 'add_events.html',{"locOption":opt})
        elif request.method == 'POST':
            eventForm = EventForm(request.POST,request.FILES)
            if eventForm.is_valid():
                eventForm.save()
                messages.success(request,'Event created successfully.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/events')
            else:
                messages.error(request,'Please check all the fields.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/event')

def add_package(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method == 'GET':
            opt = OasisLocation.objects.all()
            return render(request, 'addpack.html',{"locOption":opt})
        elif request.method == 'POST':
            packForm = PackForm(request.POST)
            if packForm.is_valid():
                packForm.save()
                messages.success(request,'Package created successfully.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/packages')
            else:
                messages.error(request,'Please check all the fields.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/package/add')
            
def subscription(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method == 'GET':
            context = {
                'users':OasisUser.objects.all().filter(active=True),
                'courts':OasisCourt.objects.all(),
                'packages':OasisPackage.objects.all(),
                'slots':OasisSlot.objects.all()
            }
            return render(request, 'csubscription.html',context)
        else:
            try:
                start_date = request.POST.get('booking_from') 
                end_date = request.POST.get('booking_to')
                days=request.POST.getlist('days[]')
                
                if start_date == '' or start_date == None or end_date =='' or end_date == None or (start_date > end_date):
                    messages.error(request,'Please check all the fields.',{'messages':messages})
                    context = {
                        'users':OasisUser.objects.all().filter(active=True),
                        'courts':OasisCourt.objects.all(),
                        'packages':OasisPackage.objects.all(),
                        'slots':OasisSlot.objects.all()
                    }
                    return render(request, 'csubscription.html',context)
                start_date = datetime.strptime(request.POST.get('booking_from'), '%Y-%m-%d')
                end_date =  datetime.strptime(request.POST.get('booking_to'), '%Y-%m-%d')
                entries_to_create = []
                current_date = start_date
                while current_date <= end_date:
                    isInsideDay =  get_all_dates(current_date,current_date,days)
                    if isInsideDay:
                        entries_to_create.append(OasisBooking(user=OasisUser.objects.get(id=request.POST.get('user')),
                                                            court=OasisCourt.objects.get(court_id=request.POST.get('court')),
                                                            slot=OasisSlot.objects.get(slot_id=request.POST.get('slot')),
                                                            booking_from=current_date,
                                                            booking_to=current_date,
                                                            booking_status=True))
                    current_date += timedelta(days=1)
                OasisBooking.objects.bulk_create(entries_to_create)
                messages.success(request,'Booking created successfully.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/booking')
            except Exception as e:
                messages.error(request,'Please check all the fields.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/subscription')
            
def edit_users(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        instance = get_object_or_404(OasisUser, id=id)
        if request.method == 'GET':
            context = {
            "username": instance.username,
            "password_hash": instance.password_hash,
            "email":instance.email,
            "mobile":instance.mobile,
            "city":instance.city,
            "street_address":instance.street_address,
            "state_province":instance.state_province,
            "postal_code":instance.postal_code,
            "active":instance.active,
            "id":id
            }
            return render(request, 'add_user.html',context)
        else:
            userForm = UserForm(request.POST,instance=instance)
            if userForm.is_valid():
                userForm.save()
                messages.success(request,'Data saved successfully.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/users')
            else:
                messages.error(request,'Please check all the fields.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/user/'+str(id))

def edit_courts(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        instance = get_object_or_404(OasisCourt, court_id=id)
        if request.method == 'GET':
            opt = OasisLocation.objects.all()
            context = {
            "courtName": instance.court_name,
            "image": instance.photo,
            "location":instance.location,
            "locOption":opt,
            "capacity":instance.capacity,
            "premium":instance.is_premium,
            "id":id
            }
            return render(request, 'add_courts.html',context)
        elif request.method == 'POST':
            courtForm = CourtForm(request.POST,request.FILES,instance=instance)
            if courtForm.is_valid():
                courtForm.save()
                messages.success(request,'Data saved successfully.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/courts')
            else:
                messages.error(request,'Please check all the fields.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/court/'+str(id))
            
def edit_slots(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        instance = get_object_or_404(OasisSlot, slot_id=id)
        if request.method == 'GET':
            context = {
            "slot_name": instance.slot_name,
            "slot_in_time": instance.slot_in_time,
            "slot_out_time":instance.slot_out_time,
            "active_status":instance.active_status,
            "id":id
            }
            return render(request, 'add_slots.html',context)
        elif request.method == 'POST':
            slotForm = SlotForm(request.POST,instance=instance)
            if slotForm.is_valid():
                slotForm.save()
                messages.success(request,'Data saved successfully.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/slots')
            else:
                messages.error(request,'Please check all the fields.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/slot/'+str(id))
            
def edit_package(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        instance = get_object_or_404(OasisPackage, pack_id=id)
        if request.method == 'GET':
            context = {
            "pack_name": instance.pack_name,
            "pack_desc": instance.pack_desc,
            "pack_price":instance.pack_price,
            "days":instance.days,
            "is_weekend":instance.is_weekend,
            "is_special_hrs":instance.is_special_hrs,
            "id":id
            }
            return render(request, 'addpack.html',context)
        elif request.method == 'POST':
            packForm = PackForm(request.POST,instance=instance)
            if packForm.is_valid():
                packForm.save()
                messages.success(request,'Data saved successfully.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/packages')
            else:
                messages.error(request,'Please check all the fields.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/package/'+str(id))
def edit_price(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        instance = get_object_or_404(OasisPricing, price_id=id)
        if request.method == 'GET':
            context = {
            "price_name": instance.price_name,
            "is_weekend": instance.is_weekend,
            "is_special_hrs":instance.is_special_hrs,
            "price":instance.price,
            "start_time":instance.start_time,
            "end_time":instance.end_time,
            "id":id
            }
            return render(request, 'add_pricing.html',context)
        elif request.method == 'POST':
            priceForm = PriceForm(request.POST,instance=instance)
            if priceForm.is_valid():
                priceForm.save()
                messages.success(request,'Data saved successfully.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/pricing')
            else:
                messages.error(request,'Please check all the fields.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/price/'+str(id))

def edit_booking(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        instance = get_object_or_404(OasisBooking, booking_id=id)
        if request.method == 'GET':
            context = {
            "booking_from": instance.booking_from.strftime('%Y-%m-%d'),
            "booking_to": instance.booking_to.strftime('%Y-%m-%d'),
            "slot":instance.slot.slot_id,
            "edit_user":instance.user.id,
            "booking_status":instance.booking_status,
            "admin_block":instance.admin_block,
            "id":id
            }
            c = request.GET.get("court")
            court = OasisCourt.objects.all().order_by('court_id')
            if c:
                c = request.GET.get("court")
            else:
                c=court[0].court_id
            bArray=[]
            currentDate = datetime.today()
            seventhDay = currentDate+timedelta(days=49)
            date_array = str(currentDate)[0:10].split('-')
            end_array = str(seventhDay)[0:10].split('-')
            start_date = datetime(int(date_array[0]), int(date_array[1]), int(date_array[2]))
            end_date = datetime(int(end_array[0]), int(end_array[1]), int(end_array[2]))
            current_date = start_date
            while current_date <= end_date:
                obj={'booking_from':str(current_date)[0:10],'slots':[]}
                slotsData = OasisBooking.objects.filter(booking_from=str(current_date)[0:10],court_id=c)
                slots = OasisSlot.objects.all().order_by('slot_in_time')
                for slt in slots:
                    udata={}
                    udata['slot_id']=slt.slot_id
                    for sd in slotsData:
                        if sd.slot.slot_id == slt.slot_id:
                            udata['name']=sd.user.username
                            udata['booking_id']=sd.booking_id
                            udata['booking_status']=sd.booking_status
                            udata['admin_block']=sd.admin_block
                            if sd.admin_block and sd.booking_status:
                                udata['status']="danger"
                            elif sd.booking_status and sd.admin_block != True:
                                udata['status']="secondary"
                                udata['edit']=False
                            elif sd.admin_block:
                                udata['status']="warning"
                            else:
                                udata['status']="success"

                    obj['slots'].append(udata)
                bArray.append(obj)
                current_date += timedelta(days=1)
            
            paginator = Paginator(bArray, 7)
            page_number = request.GET.get("page")
            page_obj = paginator.get_page(page_number)
            users = OasisUser.objects.all()
            for crt in court:
                crt.court_name = crt.court_name+' - '+crt.location.location
            context.update({'booking':page_obj,'slots':slots,'users':users,'courts':court,'current_court':int(c)})
            return render(request, 'cbooking.html',context)
        elif request.method == 'POST':
            bookingForm = BookingForm(request.POST,instance=instance)
            if bookingForm.is_valid():
                bookingForm.save()
                messages.success(request,'Data saved successfully.',{'messages':messages})
                return redirect('/oasisAdmin/booking?court='+request.POST.get('court'))
            else:
                messages.error(request,'Please check all the fields.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/booking/'+str(id))


def edit_event(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        instance = get_object_or_404(OasisEvent, event_id=id)
        if request.method == 'GET':
            opt = OasisLocation.objects.all()
            context = {
            "event_name": instance.event_name,
            "event_start_date": instance.event_start_date,
            "event_start_date":instance.event_start_date,
            "event_end_date":instance.event_end_date,
            "event_start_time":instance.event_start_time,
            "event_end_time":instance.event_end_time,
            "photo":instance.photo,
            "event_desc":instance.event_desc,
            "capacity":instance.capacity,
            "price":instance.price,
            "location":instance.location,
            "locOption":opt,
            "id":id
            }
            return render(request, 'add_events.html',context)
        elif request.method == 'POST':
            eventForm = EventForm(request.POST,instance=instance)
            if eventForm.is_valid():
                eventForm.save()
                messages.success(request,'Data saved successfully.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/events')
            else:
                messages.error(request,'Please check all the fields.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/event/'+str(id))
def edit_content(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        instance = get_object_or_404(OasisContent, content_id=id)
        if request.method == 'GET':
            context = {
            "terms": instance.terms,
            "privacy_policy": instance.privacy_policy,
            "id":id
            }
            return render(request, 'add_content.html',context)
        elif request.method == 'POST':
            contentForm = ContentForm(request.POST,instance=instance)
            if contentForm.is_valid():
                contentForm.save()
                messages.success(request,'Data saved successfully.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/contents')
            else:
                messages.error(request,'Please check all the fields.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/content/'+str(id))
def slots(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method == 'GET':
            slot = OasisSlot.objects.all()
            return render(request, 'cslots.html',{'slots':slot})
def pricing(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method == 'GET':
            price = OasisPricing.objects.all()
            return render(request, 'cprice.html',{'prices':price})
            
        
def allBooking(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method == 'GET':
            allBooking = OasisBooking.objects.filter(booking_status=True).order_by('-booking_id')
            allUser = OasisUser.objects.filter(active=True)
            allEvent = OasisEvent.objects.all()
            allPack = OasisPackage.objects.all()
            allCourt = OasisCourt.objects.all()
            paginator = Paginator(allBooking, 25)
            page_number = request.GET.get("page")
            page_obj = paginator.get_page(page_number)
        else:
            dynamic_query = Q()
            if request.POST['user'] != '0':
                dynamic_query &= Q(user=request.POST['user'])

            if request.POST['court'] != '0':
                dynamic_query &= Q(court=request.POST['court'])

            if request.POST['pack'] != '0':
                dynamic_query &= Q(pack=request.POST['pack'])
            
            if request.POST['event'] != '0':
                dynamic_query &= Q(event=request.POST['event'])
            
            if request.POST['from_date'] != '':
                dynamic_query &= Q(booking_from__gte = request.POST['from_date'])
            
            if request.POST['to_date'] != '':
                dynamic_query &= Q(booking_to__lte = request.POST['to_date'])

            allBooking = OasisBooking.objects.filter(dynamic_query,booking_status=True).order_by('-booking_id')
            if request.POST['action'] == 'filter':
                allUser = OasisUser.objects.filter(active=True)
                allEvent = OasisEvent.objects.all()
                allPack = OasisPackage.objects.all()
                allCourt = OasisCourt.objects.all()
                paginator = Paginator(allBooking, 25)
                page_number = request.GET.get("page")
                page_obj = paginator.get_page(page_number)
            elif request.POST['action'] == 'export':
                allBookingArray=[]
                for ab in allBooking:
                    obj ={}
                    obj['Booking ID']=ab.booking_id
                    obj['Username']=ab.user.username
                    obj['Mobile']=ab.user.mobile
                    obj['Email']=ab.user.email
                    try:
                        pack = OasisPackage.objects.get(pack_id=ab.pack.pack_id)
                        obj['Package']=pack.pack_name
                    except Exception as e:
                        obj['Package']='-'
                    
                    try:
                        event = OasisEvent.objects.get(event_id=ab.event.event_id)
                        obj['Event']=event.event_name
                    except Exception as e:
                        obj['Event']='-'

                    try:
                        court = OasisCourt.objects.get(court_id=ab.court.court_id)
                        obj['Court'] = court.court_name
                        obj['Game'] = court.location.location
                    except Exception as e:
                        obj['Court'] = '-'
                        obj['Game'] = '-'

                    try:
                        slot = OasisSlot.objects.get(slot_id=ab.slot.slot_id)
                        obj['Slot']=slot.slot_name
                    except Exception as e:
                        obj['Slot']='-'

                    obj['Booking Date']=ab.booking_from
                    #obj['booking to']=ab.booking_to
                    obj['Booking Status']=ab.booking_status
                    obj['Booking Type']= "Regular" if ab.booking_status and ab.booking_amount else "Admin"
                    obj['Booking Amount'] = ab.booking_amount if ab.booking_amount else "-"
                    allBookingArray.append(obj)

                df = pd.DataFrame(list(allBookingArray))
                
                current_directory = os.path.dirname(os.path.abspath(__file__))
                parent_directory = os.path.abspath(os.path.join(current_directory, '..'))
                files = os.path.join(parent_directory, 'media','export_data.xlsx')
                df.to_excel(files, index=False)
                if os.path.exists(files):
                    with open(files, 'rb') as fh:
                        response = HttpResponse(fh.read(), content_type="application/vnd.ms-excel")
                        response['Content-Disposition'] = 'inline; filename=' + os.path.basename(files)
                        return response

        return render(request, 'cAllBooking.html',{'booking':page_obj,'allUser':allUser,'allEvent':allEvent,'allPack':allPack,'allCourt':allCourt})

def edit_allBooking(request,id):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        instance = get_object_or_404(OasisBooking, booking_id=id)
        if request.method == 'GET':
            user = OasisUser.objects.all()
            pack = OasisPackage.objects.all()
            event = OasisEvent.objects.all()
            court = OasisCourt.objects.all()
            slot = OasisSlot.objects.all()
            
            context = {
            "id":id,
            "users":user,
            "courts":court,
            "events":event,
            "packages":pack,
            "slots":slot,
            "instance":instance,
            }
            return render(request, 'callbooking_edit.html',context)
        elif request.method == 'POST':
            bookingform = AllBookingForm(request.POST,instance=instance)
            if bookingform.is_valid():
                bookingform.save()
                messages.success(request,'Data saved successfully.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/all_booking')
            else:
                messages.error(request,'Please check all the fields.',{'messages':messages})
                return HttpResponseRedirect('/oasisAdmin/all_booking/'+str(id))

def booking(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method == 'GET':
            c = request.GET.get("court")
            court = OasisCourt.objects.all().order_by('court_id')
            if c:
                c = request.GET.get("court")
            else:
                c=court[0].court_id
            loc = OasisCourt.objects.get(court_id=c)
            bArray=[]
            currentDate = datetime.today()
            seventhDay = currentDate+timedelta(days=49)
            date_array = str(currentDate)[0:10].split('-')
            end_array = str(seventhDay)[0:10].split('-')
            start_date = datetime(int(date_array[0]), int(date_array[1]), int(date_array[2]))
            end_date = datetime(int(end_array[0]), int(end_array[1]), int(end_array[2]))
            current_date = start_date
            while current_date <= end_date:
                obj={'booking_from':str(current_date)[0:10],'slots':[]}
                slotsData = OasisBooking.objects.filter(booking_from=str(current_date)[0:10],court_id=c)
                eventData = OasisEvent.objects.filter(event_start_date=str(current_date)[0:10],location_id=loc.location.location_id)
                if not eventData:
                    eventData = OasisEvent.objects.filter(event_end_date=str(current_date)[0:10],location_id=loc.location.location_id)
                slots = OasisSlot.objects.all().order_by('slot_in_time')
                for slt in slots:
                    udata={}
                    udata['slot_id']=slt.slot_id
                    for sd in slotsData:
                        if sd.slot.slot_id == slt.slot_id:
                            udata['name']=sd.user.username
                            udata['booking_id']=sd.booking_id
                            udata['booking_status']=sd.booking_status
                            udata['admin_block']=sd.admin_block
                            if sd.admin_block and sd.booking_status:
                                udata['status']="danger"
                            elif sd.booking_status and sd.admin_block != True:
                                udata['status']="secondary"
                                udata['edit']=False
                            elif sd.admin_block:
                                udata['status']="warning"
                    if eventData:
                        udata['booking_status']=True
                        udata['admin_block']=False
                        udata['name']='Event Blocked'
                        udata['status']="secondary"
                        udata['edit']=False


                    obj['slots'].append(udata)
                bArray.append(obj)
                current_date += timedelta(days=1)
            
            paginator = Paginator(bArray, 7)
            page_number = request.GET.get("page")
            page_obj = paginator.get_page(page_number)
            users = OasisUser.objects.filter(active=True)
            for crt in court:
                crt.court_name = crt.court_name+' - '+crt.location.location

            return render(request, 'cbooking.html',{'booking':page_obj,'slots':slots,'users':users,'courts':court,'current_court':int(c)})
        else:
            try:
                bookingForm = BookingForm(request.POST)
                if bookingForm.is_valid():
                    bookingForm.save()
                    messages.success(request,'Booking created successfully.',{'messages':messages})
                    return redirect('/oasisAdmin/booking?court='+request.POST.get('court'))
                else:
                    messages.error(request, 'Please check all the fields.')
                    return redirect('/oasisAdmin/booking?court='+request.POST.get('court'))
            except:
                messages.error(request, 'Please check all the fields.')
                return redirect('/oasisAdmin/booking?court='+request.POST.get('court'))    
            
@api_view(['POST'])
def detail_booking(request):
    try:
        data = json.loads(request.body)
        bid = data['id']
        bData = OasisBooking.objects.get(booking_id=bid)
        obj = {
            'booking_id':bData.booking_id,
            'user':bData.user.username,
            'mobile':bData.user.mobile,
            'court':bData.court.court_name,
            'slot':bData.slot.slot_name,
            'amount':bData.booking_amount
        }
        return Response(obj,status=200)
    except OasisUser.DoesNotExist:
        return Response({'message': 'This device not registered with any account.'}, status=400)
    except Exception as e:
        return Response({'message': str(e)}, status=400)

def events(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method == 'GET':
            event = OasisEvent.objects.all()
            return render(request, 'cevents.html',{'events':event})

def packages(request):
    if not request.user.is_authenticated:
        return redirect('/oasisAdmin')
    else:
        if request.method == 'GET':
            package = OasisPackage.objects.all()
            return render(request, 'cpack.html',{'package':package})

        
def banners(request):
    if request.method == 'GET':
        current_directory = os.path.dirname(os.path.abspath(__file__))
        parent_directory = os.path.abspath(os.path.join(current_directory, '..'))
        files = os.listdir(os.path.join(parent_directory, 'media',"banner"))
        imgArray=[]
        for f in files:
            image_file = os.path.join(parent_directory, 'media','banner', f)
            with open(image_file, 'rb') as img_file:
                binary_data = img_file.read()
                imgArray.append({'name':f,'data':base64.b64encode(binary_data).decode()})
        return render(request, 'cbanner.html',{'banner':imgArray})
    else:
        image_file = request.FILES.get('photo')
        filename = f'{str(image_file.name).replace(" ","_")}'
        file_path = os.path.join(settings.MEDIA_ROOT, 'banner', filename)
        with open(file_path, 'wb+') as f:
            for chunk in image_file.chunks():
                f.write(chunk)
        return redirect('/oasisAdmin/banners')

def get_weekdays_and_weekends(start_date, end_date):
    date_array = str(start_date)[0:10].split('-')
    end_array = str(end_date)[0:10].split('-')
    start_date = datetime(int(date_array[0]), int(date_array[1]), int(date_array[2]))
    end_date = datetime(int(end_array[0]), int(end_array[1]), int(end_array[2]))
    weekdays = []
    weekends = []
    current_date = start_date
    while current_date <= end_date:
        if current_date.weekday() == 4 or current_date.weekday() == 5:
            weekends.append(current_date)
        else:
            weekdays.append(current_date)
        current_date += timedelta(days=1)

    return weekdays, weekends

def get_all_dates(start_date, end_date,days):
    date_array = str(start_date)[0:10].split('-')
    end_array = str(end_date)[0:10].split('-')
    start_date = datetime(int(date_array[0]), int(date_array[1]), int(date_array[2]))
    end_date = datetime(int(end_array[0]), int(end_array[1]), int(end_array[2]))
    dates = []
    current_date = start_date
    while current_date <= end_date:
        if str(current_date.weekday()) in days:
            dates.append(current_date)
        current_date += timedelta(days=1)

    return dates