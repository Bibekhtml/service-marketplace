from django.db import models
from django.contrib.auth.models import User

class Service(models.Model):
    provider = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    description = models.TextField()
    price = models.IntegerField()

    def __str__(self):
        return self.title
    
class Offer(models.Model):
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    offered_price = models.IntegerField()
    status = models.CharField(max_length=20, default='pending')

    def __str__(self):
        return f"{self.user.username} -> {self.service.title}"
    
class Chat(models.Model):
    offer = models.ForeignKey(Offer, on_delete=models.CASCADE)
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)