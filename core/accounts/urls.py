from django.urls import path
from .views import accept_offer, chat, my_offers, provider_offers, reject_offer, send_otp, signup, user_login, user_logout, services, verify_otp, home, profile , update_profile , add_service , make_offer


urlpatterns = [
    path('signup/', signup),
    path('login/', user_login),
    path('logout/', user_logout),

    path('', home),
    path('profile/', profile),
    path('update-profile/', update_profile),

    path('services/', services),

    path('send-otp/', send_otp),
    path('verify-otp/', verify_otp),

    path('add-service/', add_service),
    path('offer/<int:service_id>/', make_offer),

    path('provider-offers/', provider_offers),
    path('accept-offer/<int:offer_id>/', accept_offer, name='accept_offer'),
    path('reject-offer/<int:offer_id>/', reject_offer, name='reject_offer'),
    path('chat/<int:offer_id>/', chat, name='chat'),
    path('my-offers/', my_offers, name='my_offers'),
]