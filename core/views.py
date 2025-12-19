# core/views.py
def halaman_rekomendasi(request):
    # 1. Request data rekomendasi dari sistem [cite: 952]
    # 2. Modul NCF/KNN menghitung relevansi [cite: 954]
    # 3. Hasil dikirim ke template HTML [cite: 956]
    return render(request, 'rekomendasi.html', {'hasil': 'Daftar Produk UMKM Terurut'})