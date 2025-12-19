from django.contrib import admin
from .models import Kategori, UMKM, Produk, Penilaian, ProfilPengguna

admin.site.register(Kategori)
admin.site.register(UMKM)
admin.site.register(Produk)
admin.site.register(Penilaian)
admin.site.register(ProfilPengguna)