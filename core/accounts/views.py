from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from services.models import Service
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from .models import Profile
import random
from services.models import Offer, Service


# ================== SIGNUP ==================
def signup(request):
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            return render(request, 'signup.html', {'error': 'Username already exists'})

        User.objects.create_user(username=username, email=email, password=password)
        return redirect('/login')

    return render(request, 'signup.html')


# ================== LOGIN ==================
def user_login(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('/')   # ✅ go to home page
        else:
            return render(request, 'login.html', {'error': 'Invalid credentials'})

    return render(request, 'login.html')


# ================== LOGOUT ==================
def user_logout(request):
    logout(request)
    return redirect('/login')


# ================== HOME ==================
from services.models import Service

def home(request):
    query = request.GET.get('q')

    if query:
        services = Service.objects.filter(
            title__icontains=query
        ) | Service.objects.filter(
            description__icontains=query
        )
    else:
        services = Service.objects.all()

    return render(request, 'home.html', {
        'services': services,
        'query': query
    })


# ================== SERVICES ==================
@login_required(login_url='/login')
def services(request):
    return render(request, 'services.html')


# ================== OTP ==================
otp_storage = {}


@login_required(login_url='/login')
def send_otp(request):
    email = request.user.email

    otp = str(random.randint(100000, 999999))
    otp_storage[email] = otp

    send_mail(
        'Verification Code',
        f'Your OTP is {otp}',
        'yourgmail@gmail.com',
        [email],
        fail_silently=False,
    )

    return render(request, 'verify.html', {'email': email})

@login_required(login_url='/login')
def verify_otp(request):
    if request.method == "POST":
        email = request.POST.get('email')
        user_otp = request.POST.get('otp')

        if otp_storage.get(email) == user_otp:
            profile = Profile.objects.get(user=request.user)
            profile.is_verified = True
            profile.save()

            return redirect('/profile/?verified=true')
        else:
            return render(request, 'verify.html', {
                'error': 'Invalid OTP',
                'email': email
            })

# ================== PROFILE ==================
@login_required(login_url='/login')
def profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    return render(request, 'profile.html', {'profile': profile})


#updated profile

@login_required(login_url='/login')
def update_profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')

        if username:
            request.user.username = username
        if email:
            request.user.email = email

        if request.FILES.get('profile_pic'):
            profile.profile_pic = request.FILES['profile_pic']

        request.user.save()
        profile.save()

        # send success message
        return redirect('/profile/?updated=true')

    return render(request, 'update_profile.html')

#add service view

from services.models import Service

@login_required(login_url='/login')
def add_service(request):
    if request.method == "POST":
        title = request.POST.get('title')
        description = request.POST.get('description')
        price = request.POST.get('price')

        Service.objects.create(
            provider=request.user,
            title=title,
            description=description,
            price=price
        )

        return redirect('/')

    return render(request, 'add_service.html')
# make offer view
from services.models import Service, Offer, Chat
@login_required(login_url='/login')
def make_offer(request, service_id):
    service = Service.objects.get(id=service_id)

    if request.method == "POST":
        price = request.POST.get('price')

        Offer.objects.create(
            service=service,
            user=request.user,
            offered_price=price
        )

        return redirect('/')

    return render(request, 'offer.html', {'service': service})

@login_required(login_url='/login')
def provider_offers(request):
    offers = Offer.objects.filter(service__provider=request.user)
    return render(request, 'provider_offers.html', {'offers': offers})


@login_required(login_url='/login')
def accept_offer(request, offer_id):
    offer = Offer.objects.get(id=offer_id)
    offer.status = 'accepted'
    offer.save()

    return redirect(f'/chat/{offer.id}/')


@login_required(login_url='/login')
def reject_offer(request, offer_id):
    offer = Offer.objects.get(id=offer_id)
    offer.status = 'rejected'
    offer.save()
    return redirect('/provider-offers/')

@login_required(login_url='/login')
def chat(request, offer_id):
    offer = Offer.objects.get(id=offer_id)

    # Only allow if accepted
    if offer.status != "accepted":
        return redirect('/')

    messages = Chat.objects.filter(offer=offer)

    if request.method == "POST":
        msg = request.POST.get('message')

        Chat.objects.create(
            offer=offer,
            sender=request.user,
            message=msg
        )

        return redirect(f'/chat/{offer_id}/')

    return render(request, 'chat.html', {
        'messages': messages,
        'offer': offer
    })

@login_required(login_url='/login')
def my_offers(request):
    offers = Offer.objects.filter(user=request.user)
    return render(request, 'my_offers.html', {'offers': offers})