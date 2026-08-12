from django.db import models
from payapp.models import employeedatadb

# Create your models here.
class MyattendanceDb(models.Model):
    STATUS_CHOICES = (
        ('Present', 'Present'),   #Creates a list of attendance status options.
        ('Absent', 'Absent'),     # first value - stored in database
        ('Leave', 'Leave'),       # second value - display in user forms
        ('Late In', 'Late In'),
        ('Early Out', 'Early Out'),
        ('Late In & Early Out', 'Late In & Early Out'),
    )

    LEAVE_TYPE_CHOICES = (
        ('Casual', 'Casual Leave'), #Creates another list of choices.
        ('Sick', 'Sick Leave'),     #Used only when the employee is on leave.
        ('Unpaid', 'Unpaid Leave'),
    )

    employee = models.ForeignKey(employeedatadb, on_delete=models.CASCADE ) # Connects this attendance record to one employee details.
    date = models.DateField()                                 #If an employee is deleted,their attendance records are also deleted automatically.
    check_in = models.TimeField(null=True,blank=True)
    check_out = models.TimeField(null=True,blank=True)
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default='Absent') #If no status is provided, django automatically saves:
    leave_type = models.CharField(max_length=20,choices=LEAVE_TYPE_CHOICES,null=True,blank=True) # don't allow users to type anything they want. Only let them select from these three options.
    created_at = models.DateTimeField(auto_now_add=True) # Date of Creation = Django automatically fills in the current date and time when the record is created for the first time. No need to enter it ourselves.
    class Meta:
        unique_together = ('employee', 'date')  # only one attendance record per day. Avoid duplication
    def __str__(self):    #how to display an object in a readable way.
        return f"{self.employee.name} - {self.date}"   # eg: REJITH - 25-05-2026

class LeaveRequest(models.Model):

    LEAVE_TYPES = [
        ('Casual', 'Casual Leave'),
        ('Sick', 'Sick Leave'),
        ('Unpaid', 'Unpaid Leave'),
    ]

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]

    employee = models.ForeignKey(employeedatadb,on_delete=models.CASCADE) # to link with the model,if the employee is deleted, all related records are also deleted automatically.
    leave_type = models.CharField(max_length=20,choices=LEAVE_TYPES) # don't allow users to type anything
    from_date = models.DateField()
    to_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default="Pending") # if no values - default
    applied_on = models.DateTimeField(auto_now_add=True) # automatically sets the date and time only when the object is created