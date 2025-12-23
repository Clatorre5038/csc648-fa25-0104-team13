from django.urls import path,include
from . import views
from django.contrib.auth import views as auth_views
from core.views import signup
from django.contrib import admin
from django.contrib.auth.views import LogoutView
from .views import logout_view
from .views import message_home, messages_view
from .views import update_profile_picture


urlpatterns = [
    path('', views.home, name='home'),  # Homepage
    path('search_results/', views.search_results, name='search_results'),
    path('add-listing/', views.add_listing, name='add_listing'),
    path('aboutus/', views.aboutus, name='aboutus'),
    path('lost-found/', views.lost_found, name='lost_found'),
    path('signup/', signup, name='signup'),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    path('accounts/logout/', logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('listing/<int:listing_id>/', views.listing_detail, name='listing_detail'),
    path('listing/<int:listing_id>/payment/', views.start_payment, name='start_payment'),
    path('messages/', message_home, name='message_home'),
    path('messages/<int:user_id>/', messages_view, name='messages_view'),
    path('transaction/<int:transaction_id>/pickup/', views.mark_picked_up, name='mark_picked_up'),
    path('transaction/<int:transaction_id>/summary/', views.transaction_summary, name='transaction_summary'),
    path('messages/<int:user_id>/<int:listing_id>/', views.messages_view, name='messages_view'),
    path('send-pretext/<int:listing_id>/', views.send_pretext_message, name='send_pretext_message'),
    path('listing/<int:listing_id>/message/', views.send_pretext_message, name='send_pretext_message'),
    path('listing/<int:listing_id>/edit/', views.edit_listing, name='edit_listing'),
    path('listing/<int:listing_id>/delete/', views.delete_listing, name='delete_listing'),
    path('profile/reviews/', views.user_reviews, name='user_reviews'),
    path('profile/update_picture/', update_profile_picture, name='update_profile_picture'),
    path('user/<int:user_id>/', views.public_profile, name='public_profile'),
    path('api/featured/', views.api_featured_listings, name='api_featured_listings'),
    path('terms/', views.terms, name='terms'),

]
