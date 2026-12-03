from django.db import models
from django.contrib.auth.models import User
# Create your models here.
class InvenotryItem(models.Model):
    name=models.CharField(max_length=200)
    quantity=models.IntegerField()
    category=models.ForeignKey('Category',on_delete=models.SET_NULL,blank=True,null=True)
    date_created=models.DateTimeField(auto_now_add=True)
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    low_stock_threshold=models.IntegerField(default=10, help_text="Alert when quantity falls below this number")
    
    def __str__(self):
        return self.name
    
    @property
    def is_low_stock(self):
        """Check if item is below low stock threshold"""
        return self.quantity <= self.low_stock_threshold
class Category(models.Model):
    name=models.CharField()
    class Meta:
        verbose_name_plural='categories'
    def __str__(self):
        return self.name