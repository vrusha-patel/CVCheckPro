from django.db import models

class UserAccount(models.Model):
    fullname = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email

class ResetCode(models.Model):
    user = models.ForeignKey(UserAccount, on_delete=models.CASCADE)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} - {self.code}"

class Contact(models.Model):
    name = models.CharField(max_length=150)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.email}"

class ResumeAnalysis(models.Model):
    user = models.ForeignKey(UserAccount, on_delete=models.CASCADE)
    filename = models.CharField(max_length=255)
    score = models.IntegerField()
    feedback = models.TextField()
    skills = models.TextField()
    entities = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.fullname} - {self.filename} ({self.score})"
