from django.shortcuts import render,redirect
from payapp.models import employeedatadb
from django.utils import timezone
from .models import MyattendanceDb
from datetime import time
from .models import LeaveRequest
from datetime import timedelta
from django.contrib import messages


# Create your views here.
def employee_dash(request):
    emp_id = request.session.get("emp_id")
    if not emp_id:
        return redirect("emp_login")
    employee = employeedatadb.objects.get(emp_id=emp_id)
    today = timezone.localdate()
    current_time = timezone.localtime().time()
    if current_time >= time(19, 0):

        # After 7 PM
        # Today's attendance is finalized
        last_date = today

    else:

        # Before 7 PM
        # Today's attendance is still open
        last_date = today - timedelta(days=1)

    attendance = MyattendanceDb.objects.filter(
        employee=employee,
        date__year=today.year,
        date__month=today.month,
        date__lte=last_date
    ).order_by("-date")

    present_days = attendance.filter(
        status__in=[
            "Present",
            "Late In",
            "Early Out",
            "Late In & Early Out"
        ]).count()
    absent_days = attendance.filter(status="Absent").count()
    leave_days = attendance.filter(status="Leave").count()

    context = {
        "employee": employee,
        "attendance": attendance,
        "total_days": attendance.count(),
        "present_days": present_days,
        "absent_days": absent_days,
        "leave_days": leave_days,
    }

    return render(request,"Employee_dash.html",context)

def profile(request):
    return render(request,"Profile_Details.html")

def employee_attendance(request):
    emp_id = request.session.get("emp_id")
    if not emp_id:
        return redirect("emp_login")
    employee = employeedatadb.objects.get(emp_id=emp_id)
    today = timezone.localdate()
    attendance = MyattendanceDb.objects.filter(employee=employee,date=today).first()  # finds today's attendance record for the employee.
    context = {                             # Returns the first matching record. If no record exists, it returns None instead of giving an error.
        "employee": employee,
        "attendance": attendance,
        "today": today,
    }
    return render(request, "employee_attendance.html", context)

def check_in(request):

    emp_id = request.session.get("emp_id")

    if not emp_id:
        return redirect("emp_login")

    employee = employeedatadb.objects.get(emp_id=emp_id)

    today = timezone.localdate()
    current_time = timezone.localtime().time()

    attendance, created = MyattendanceDb.objects.get_or_create(
        employee=employee,
        date=today
    )
    # 1:06 PM onwards = ABSENT

    if current_time >= time(13, 6):

        attendance.check_in = current_time
        attendance.status = "Absent"
        attendance.save()

        return redirect("emp_attend")

    # Store check-in time
    attendance.check_in = current_time

    # 8:30 AM - 9:05 AM = PRESENT
    if time(8, 30) <= current_time <= time(9, 5):
        attendance.status = "Present"
    # 9:06 AM - 1:05 PM = LATE IN
    elif time(9, 6) <= current_time <= time(13, 5):
        attendance.status = "Late In"

    # Before 8:30 AM = ABSENT
    else:
        attendance.status = "Absent"
    attendance.save()
    return redirect("emp_dash")

def check_out(request):
    emp_id = request.session.get("emp_id")
    if not emp_id:
        return redirect("emp_login")
    employee = employeedatadb.objects.get(emp_id=emp_id)
    today = timezone.localdate()
    attendance = MyattendanceDb.objects.get(employee=employee,date=today)
    current_time = timezone.localtime().time()
    attendance.check_out = current_time
    # BEFORE 6:00 PM = EARLY OUT
    if current_time < time(18, 0):
        if attendance.status == "Late In":
            attendance.status = "Late In & Early Out"
        else:
            attendance.status = "Early Out"
    # 6:00 PM - 6:59 PM = NORMAL CHECKOUT
    elif time(18, 0) <= current_time < time(19, 0):
        # Keep the status from check-in
        if attendance.status == "Late In":
            attendance.status = "Late In"
        elif attendance.status == "Absent":
            attendance.status = "Absent"
        else:
            attendance.status = "Present"
    # 7:00 PM ONWARDS
    else:

        # Keep existing valid attendance status
        if attendance.status == "Late In":
            attendance.status = "Late In"
        elif attendance.status == "Present":
            attendance.status = "Present"
        elif attendance.status == "Early Out":
            attendance.status = "Early Out"
        elif attendance.status == "Late In & Early Out":
            attendance.status = "Late In & Early Out"
        else:
            attendance.status = "Absent"

    attendance.save()

    return redirect("emp_attend")

def mark_absent():
    today = timezone.localdate()
    employees = employeedatadb.objects.all()
    for employee in employees:

        # Check approved leave
        leave = LeaveRequest.objects.filter(
            employee=employee,
            from_date__lte=today,
            to_date__gte=today,
            status="Approved"
        ).exists()

        if leave:
            MyattendanceDb.objects.get_or_create(
                employee=employee,
                date=today,
                defaults={
                    "status": "Leave"
                }
            )
            continue

        # Attendance already exists?
        attendance = MyattendanceDb.objects.filter(employee=employee,date=today).exists()

        if not attendance:
            MyattendanceDb.objects.create(
                employee=employee,
                date=today,
                status="Absent"
            )

def employee_login(request):
    if request.method == "POST":
        emp_id = request.POST.get("emp_id")
        password = request.POST.get("password")
        employee = employeedatadb.objects.filter(emp_id=emp_id, password=password).first()

        if employee:
            request.session["emp_id"] = employee.emp_id
            request.session["emp_name"] = employee.name

            return redirect("emp_dash")

        else:
            return render(request, "Employee_login.html", {
                "error": "Invalid Employee ID or Password"
            })

    return render(request, "Employee_login.html")

def employee_logout(request):
    request.session.flush()    # Clears all the session data of the logged-in employee.-----like emp_id,name
    return redirect("emp_login")
def add_leaves(request):
    emp_id = request.session.get("emp_id")  # Gets the logged-in employee's ID from the session.
    if not emp_id:
        return redirect("employee_login")
    employee = employeedatadb.objects.get(emp_id=emp_id)

    if request.method == "POST":
        LeaveRequest.objects.create(        # Creates a new leave request record in the database.
            employee=employee,          # Saves which employee applied for leave.
            leave_type=request.POST.get("leave_type"),   # Gets the selected leave type from the form.
            from_date=request.POST.get("from_date"), # gets start,end and reason
            to_date=request.POST.get("to_date"),
            reason=request.POST.get("reason"),
            status="Pending"      # means the admin has not approved or rejected it yet.
        )

        # messages.success(request, "Leave request submitted successfully")
        return redirect("add_leaves")
    return render(request, "add_leaves.html", { "employee": employee})

def profile_details(request):
    emp_id = request.session.get("emp_id")  # Gets the logged-in employee's ID from the session.
    employee = employeedatadb.objects.get(emp_id=emp_id)
    context = {
        "employee": employee
    }
    return render(request, "profile_details.html", context)

def leave_status(request):
    emp_id = request.session.get("emp_id")  # Gets the logged-in employee's ID from the session.
    employee = employeedatadb.objects.get(emp_id=emp_id)
    leaves = LeaveRequest.objects.filter(employee=employee).order_by("-applied_on")
    # Finds only the leaves applied by the current employee. Sorts the leave requests by the applied date.
    # (- means newest first)
    return render(request,"Leave_status.html",
                  {"leaves": leaves,"employee": employee})