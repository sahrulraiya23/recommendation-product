from django.db import models
from django.contrib.auth.models import User

class Kategori(models.Model):
    nama_kategori = models.CharField(max_length=100)
    def __str__(self):
        return self.nama_kategori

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
    kategori = models.ForeignKey(Kategori, on_delete=models.SET_NULL, null=True)
    stok = models.IntegerField(default=0)
    def __str__(self):
        return self.nama_produk

# PASTIKAN BAGIAN INI ADA DAN NAMANYA BENAR
class Penilaian(models.Model):
    pengguna = models.ForeignKey(User, on_delete=models.CASCADE)
    produk = models.ForeignKey(Produk, on_delete=models.CASCADE)
    rating = models.IntegerField() 
    ulasan = models.TextField()

class ProfilPengguna(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    minat_kategori = models.ManyToManyField(Kategori)