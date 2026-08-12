from django.db import models


# Create your models here.

class employeedatadb(models.Model):
     name = models.CharField(max_length=100,null=True,blank=True)
     emp_id=models.IntegerField( unique=True,null=True,blank=True)
     email =models.CharField(max_length=100,null=True,blank=True)
     mobile=models.IntegerField(null=True,blank=True)
     dept=models.CharField(max_length=100,null=True,blank=True)
     dob =models.DateField(null=True,blank=True)
     design =models.CharField(max_length=100,null=True,blank=True)
     joining=models.DateField(null=True,blank=True)
     salary=models.IntegerField(null=True,blank=True)
     image=models.ImageField(upload_to='profile_image', null=True,blank=True)
     gender=models.CharField(max_length=100,null=True,blank=True)
     username=models.IntegerField(null=True,blank=True)
     password =models.CharField(max_length=100,null=True,blank=True)
     place=models.CharField(max_length=100,null=True,blank=True)
     address=models.CharField(max_length=100,null=True,blank=True)
class attendanceDb(models.Model):
     employee_id =models.IntegerField(null=True,blank=True)
     employee_name = models.CharField(max_length=100, null=True, blank=True)
     month = models.CharField(null=True, blank=True)
     year =models.IntegerField(null=True, blank=True)
     present =models.IntegerField(null=True,blank=True)
     absent=models.IntegerField(null=True,blank=True)
     working =models.IntegerField(null=True,blank=True)
     leave = models.IntegerField(null=True,blank=True)
class payrollDb(models.Model):
    employee_id = models.IntegerField(null=True, blank=True)
    employee_name = models.CharField(max_length=100, null=True, blank=True)
    department = models.CharField(max_length=100, null=True, blank=True)
    designation = models.CharField(max_length=100, null=True, blank=True)
    month = models.CharField(max_length=20, null=True, blank=True)
    year = models.IntegerField(null=True, blank=True)
    basic_salary = models.IntegerField(null=True, blank=True)
    working_days = models.IntegerField(null=True, blank=True)
    present_days = models.IntegerField(null=True, blank=True)
    absent_days = models.IntegerField(null=True, blank=True)
    leave_days = models.IntegerField(null=True, blank=True)
    net_salary = models.IntegerField(null=True, blank=True)
    deduction_amount = models.IntegerField(null=True, blank=True)
class LeaveDb(models.Model):
    employee = models.ForeignKey(employeedatadb,on_delete=models.CASCADE)  # Creates a connection between two tables.
    # employee → Stores which employee applied for the leave.
    # The employee table that stores employee details.
    leave_type = models.CharField(max_length=50)
    from_date = models.DateField()
    to_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(max_length=20,default="Pending")