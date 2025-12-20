from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from .models import Produk, Kategori, ProfilPengguna, Penilaian
from .recommender_knn import get_recommendations_by_interest
from .recommender_ncf import get_ncf_recommendations
from django.db.models import Q
from django.contrib import messages # <--- Tambahkan import Q di paling atas (untuk search canggih)

def halaman_rekomendasi(request):
    # 1. Logika Pencarian (Search)
    query = request.GET.get('q') # Ambil kata kunci dari kotak pencarian
    
    if query:
        # Cari produk berdasarkan nama ATAU nama UMKM
        semua_produk = Produk.objects.filter(
            Q(nama_produk__icontains=query) | 
            Q(umkm__nama_umkm__icontains=query)
        )
        metode_dipakai = f"Hasil Pencarian: '{query}'"
        rekomendasi = [] # Kalau lagi nyari, matikan rekomendasi dulu biar fokus
    else:
        # Kalau tidak mencari, tampilkan semua & jalankan rekomendasi
        semua_produk = Produk.objects.all()
        rekomendasi = []
        metode_dipakai = "Belum Login" # Default

        if request.user.is_authenticated:
            user = request.user
            jumlah_rating = Penilaian.objects.filter(pengguna=user).count()

            if jumlah_rating < 3:
                rekomendasi = get_recommendations_by_interest(user)
                metode_dipakai = "KNN (Cold-Start: Berdasarkan Minat)"
            else:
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
        messages.success(request, "Minat berhasil disimpan! Rekomendasi telah disesuaikan.")
        return redirect('rekomendasi')
        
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
        
        Penilaian.objects.update_or_create(
            pengguna=request.user,
            produk=produk,
            defaults={'rating': nilai, 'ulasan': f"Rating {nilai} Bintang"}
        )
        # Tambahkan pesan sukses
        messages.success(request, f"Terima kasih! Rating bintang {nilai} untuk {produk.nama_produk} berhasil disimpan.")
        
    return redirect('rekomendasi')
def detail_produk(request, pk):
    # Ambil produk berdasarkan ID (pk), kalau tidak ada tampilkan 404
    produk = get_object_or_404(Produk, pk=pk)
    
    # Ambil semua ulasan untuk produk ini
    ulasan = Penilaian.objects.filter(produk=produk).order_by('-id')
    
    # Cek apakah user yang login sudah pernah kasih rating ke produk ini?
    rating_saya = None
    if request.user.is_authenticated:
        cek_rating = Penilaian.objects.filter(produk=produk, pengguna=request.user).first()
        if cek_rating:
            rating_saya = cek_rating.rating

    context = {
        'produk': produk,
        'ulasan': ulasan,
        'rating_saya': rating_saya
    }
    return render(request, 'detail_produk.html', context)

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Setelah daftar, langsung login otomatis
            login(request, user)
            # Arahkan user baru ke halaman "Pilih Minat" (Cold-Start)
            return redirect('pilih_minat')
    else:
        form = UserCreationForm()
    
    return render(request, 'register.html', {'form': form})