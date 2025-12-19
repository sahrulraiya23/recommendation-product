from django.db import models
from django.contrib.auth.models import User

class UMKM(models.Model):
    nama_umkm = models.CharField(max_length=255)
    alamat = models.TextField()
    email = models.EmailField()
    tanggal_bergabung = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.nama_umkm

class Produk(models.Model):
    umkm = models.ForeignKey(UMKM, on_delete=models.CASCADE)
    nama_produk = models.CharField(max_length=255)
    harga = models.FloatField()
    kategori = models.CharField(max_length=100)
    stok = models.IntegerField(default=0)

    def __str__(self):
        return self.nama_produk

class Penilaian(models.Model):
    pengguna = models.ForeignKey(User, on_delete=models.CASCADE)
    produk = models.ForeignKey(Produk, on_delete=models.CASCADE)
    rating = models.IntegerField() # Sesuai proposal: 1-5 bintang [cite: 2110]
    ulasan = models.TextField()