from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views # Import bawaan Django
from core.views import (
    halaman_rekomendasi, halaman_pilih_minat, beri_rating, 
    detail_produk, register_view # Kita akan buat fungsi register_view
)

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # 1. Jalur Auth (Login/Logout/Register)
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('register/', register_view, name='register'),

    # 2. Jalur Aplikasi Utama
    path('', halaman_rekomendasi, name='home'), # Kalau buka web kosong, langsung ke rekomendasi
    path('rekomendasi/', halaman_rekomendasi, name='rekomendasi'),
    path('pilih-minat/', halaman_pilih_minat, name='pilih_minat'),
    path('rate/<int:produk_id>/', beri_rating, name='beri_rating'),
    path('produk/<int:pk>/', detail_produk, name='detail_produk'),
]