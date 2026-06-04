from django.db import models
from django.contrib.auth.models import User

class Supplier(models.Model):
    # Supplier company details
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=15)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Material(models.Model):
    CATEGORY_CHOICES = [
        ('electrical', 'Electrical'),
        ('civil', 'Civil'),
        ('plumbing', 'Plumbing'),
        ('mechanical', 'Mechanical'),
        ('safety', 'Safety'),
        ('other', 'Other'),
    ]

    # Basic details
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    description = models.TextField(blank=True)

    # Stock details
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    unit = models.CharField(max_length=50)  # kg, pcs, meters etc.
    minimum_stock = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    # Cost & Supplier
    cost_per_unit = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True)

    # Location in warehouse
    location = models.CharField(max_length=200, blank=True)

    # Photo
    photo = models.ImageField(upload_to='materials/', blank=True, null=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class StockEntry(models.Model):
    ENTRY_TYPE = [
        ('in', 'Stock IN'),
        ('out', 'Stock OUT'),
    ]

    material = models.ForeignKey(Material, on_delete=models.CASCADE)
    entry_type = models.CharField(max_length=3, choices=ENTRY_TYPE)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    notes = models.TextField(blank=True)
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True)
    date = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"{self.entry_type} - {self.material.name} - {self.quantity}"