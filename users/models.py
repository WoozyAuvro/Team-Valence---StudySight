from django.contrib.auth.hashers import make_password, check_password
from django.db import models

class CustomUser(models.Model):
    email = models.CharField(max_length=150, unique=True)
    username = models.CharField(max_length=150, unique=True)
    password = models.CharField(max_length=128)
    # Add other fields as needed
    USERNAME_FIELD = 'username'
    is_anonymous = 'True'
    is_authenticated = 'True'
    REQUIRED_FIELDS = ['password']
    
    def save(self, *args, **kwargs):
        # Hash the password before saving
        self.password = make_password(self.password)
        super().save(*args, **kwargs)
    
    def check_password(self, raw_password):
        # Check if the provided password matches the hashed password
        return check_password(raw_password, self.password)
