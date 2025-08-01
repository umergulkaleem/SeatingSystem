from django.db import models

# Create your models here.
class Student(models.Model):
    name = models.CharField(max_length=122)
    rollno = models.CharField(max_length=122)
    inclass = models.CharField(max_length=122)
    # def __str__(self):
    #     return f"{self.name}({self.rollno})"
class Classes(models.Model):
    name= models.CharField(max_length=122)
    capacity= models.IntegerField()