import secrets
import string

from django.db import models
# Create your models here.


def generate_unique_api_key() -> str:
    """Generates a unique, random API key using secure random data."""
    # Generate a random string of letters and digits (length 30)
    return ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(30))



class Userprofile(models.Model):
    uid             = models.AutoField(primary_key=True)
    api_key         = models.CharField(max_length=300, unique=True, default=generate_unique_api_key)
    username        = models.CharField(max_length=255)
    email           = models.EmailField(max_length=255)
    phonenumber     = models.TextField(max_length=255)
    profilepic      = models.TextField(default="*")
    keywords        = models.TextField(default="*")
    biotext         = models.TextField(default="*")
    gender          = models.TextField(default="male")
    timestamp       = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.uid} - {self.username} - {self.email} - {self.timestamp}"




class Userimages(models.Model):
    uimgid          = models.AutoField(primary_key=True)

    base64img       = models.TextField(default="*")
    description     = models.TextField(default="*")

    timestamp       = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.uimgid} - {self.description} - {self.timestamp}"


class Chatbot(models.Model):
    cbid        = models.AutoField(primary_key=True)
    username    = models.TextField(default="*")

    query       = models.TextField(default="*")
    response    = models.TextField(default="*")

    timestamp   = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.cbid} - {self.query}"





class Product(models.Model):
    pid             = models.AutoField(primary_key=True)

    title           = models.TextField(default="*")
    b64img          = models.TextField(default="*")
    b64imglist      = models.TextField(default="*")
    description     = models.TextField(default="*")
    category        = models.TextField(default="*")
    price           = models.TextField(default="*")
    metadatajson    = models.TextField(default="*")
    keywords        = models.TextField(default="*")
    visiblity       = models.TextField(default="*") #hide
    clickcount      = models.IntegerField(default=0)  # Change to IntegerField

    timestamp   = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.pid} - {self.title} - {self.price}"




# class Payment(models.Model):
#     order_id = models.CharField(max_length=100, unique=True)
#     # uid 
#     payment_id = models.CharField(max_length=100, blank=True, null=True)
#     amount = models.FloatField()
#     status = models.CharField(max_length=50, default="Pending")
#     created_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return self.order_id


# class Payment(models.Model):
#     order_id = models.CharField(max_length=100, unique=True, default="")
#     user = models.ForeignKey(Userprofile, on_delete=models.CASCADE, default=None)  # Link payment to user
#     payment_id = models.CharField(max_length=100, blank=True, null=True, default="")
#     amount = models.FloatField(default=0.0)
#     status = models.CharField(max_length=50, default="Pending")
#     created_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return f"{self.order_id} - {self.user.username}"


class Payment(models.Model):
    order_id = models.CharField(max_length=100, unique=True, default="")
    user = models.ForeignKey(Userprofile, on_delete=models.CASCADE, default=None)  
    product = models.ForeignKey(Product, on_delete=models.CASCADE, default=None)  # Linking Payment to Product
    payment_id = models.CharField(max_length=100, blank=True, null=True, default="")
    amount = models.FloatField(default=0.0)
    status = models.CharField(max_length=50, default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.order_id} - {self.user.username}"


class Feedback(models.Model):
    fid             = models.AutoField(primary_key=True)
    username           = models.TextField(default="*")
    email           = models.TextField(default="*")
    message         = models.TextField(default="*")

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.fid} - {self.username}"
