from .models import Produk, ProfilPengguna
import random

def get_recommendations_by_interest(user):
    """
    Fungsi COLD-START (KNN Sederhana):
    Mencari produk berdasarkan kategori yang diminati user di ProfilPengguna.
    Digunakan saat user belum memiliki cukup rating untuk NCF.
    """
    try:
        # 1. Cek apakah user punya profil & minat
        profil = ProfilPengguna.objects.get(user=user)
        minat = profil.minat_kategori.all()
        
        if not minat:
            return [] # Kembalikan kosong jika belum pilih minat

        # 2. Ambil produk yang kategorinya sama dengan minat user
        # 'kategori__in' artinya cari produk yang kategorinya ada di dalam daftar minat
        # Kita ambil 5 produk secara acak dari kategori tersebut
        rekomendasi = Produk.objects.filter(kategori__in=minat).order_by('?')[:5]
        
        return rekomendasi

    except ProfilPengguna.DoesNotExist:
        # Jika user belum pernah mengisi profil (belum pilih minat)
        return []