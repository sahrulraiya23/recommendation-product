from django.shortcuts import render,redirect
from .models import Produk, Kategori, ProfilPengguna, Penilaian
from .recommender_knn import get_recommendations_by_interest
from .recommender_ncf import get_ncf_recommendations


def halaman_rekomendasi(request):
    semua_produk = Produk.objects.all()
    rekomendasi = []
    metode_dipakai = "Belum Login" # Default

    if request.user.is_authenticated:
        user = request.user
        
        # LOGIKA HYBRID:
        # Cek berapa kali user ini sudah memberi rating
        jumlah_rating = Penilaian.objects.filter(pengguna=user).count()

        if jumlah_rating < 3:
            # Skenario 1: COLD START -> Pakai KNN (Minat Kategori)
            rekomendasi = get_recommendations_by_interest(user)
            metode_dipakai = "KNN (Cold-Start: Berdasarkan Minat)"
        else:
            # Skenario 2: SUDAH ADA DATA -> Pakai NCF (Deep Learning)
            rekomendasi = get_ncf_recommendations(user.id)
            metode_dipakai = "NCF (Deep Learning: Berdasarkan Ratingmu)"

    context = {
        'katalog': semua_produk,
        'rekomendasi': rekomendasi,
        'metode': metode_dipakai 
    }
    return render(request, 'rekomendasi.html', context)
def halaman_pilih_minat(request):
    # 1. Jika User submit formulir (klik tombol Simpan)
    if request.method == 'POST':
        # Ambil daftar ID kategori yang dicentang
        kategori_ids = request.POST.getlist('minat')
        
        # Simpan ke ProfilPengguna
        # (get_or_create agar tidak error kalau profil belum ada)
        profil, created = ProfilPengguna.objects.get_or_create(user=request.user)
        
        # Bersihkan minat lama, masukkan yang baru
        profil.minat_kategori.clear() 
        for k_id in kategori_ids:
            profil.minat_kategori.add(k_id)
            
        # Setelah simpan, lempar ke halaman rekomendasi
        return redirect('rekomendasi')

    # 2. Jika baru buka halaman (GET), tampilkan semua opsi kategori
    semua_kategori = Kategori.objects.all()
    return render(request, 'pilih_minat.html', {'kategori_list': semua_kategori})

def beri_rating(request, produk_id):
    if request.method == "POST":
        nilai = request.POST.get('nilai')
        produk = Produk.objects.get(id=produk_id)
        
        # Simpan atau Update rating user terhadap produk ini
        # (update_or_create: kalau sudah pernah rate, update aja nilainya)
        Penilaian.objects.update_or_create(
            pengguna=request.user,
            produk=produk,
            defaults={'rating': nilai, 'ulasan': 'Rating cepat'}
        )
        
    # Kembalikan ke halaman rekomendasi setelah ngerate
    return redirect('rekomendasi')