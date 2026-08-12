from django.shortcuts import render,redirect, get_object_or_404
from payapp.models import *
from django.utils.datastructures import MultiValueDictKeyError
from django.core.files.storage import FileSystemStorage
from django.contrib.auth import  authenticate,login
from django.contrib.auth.models import User
from django.contrib import messages
from empapp.models import MyattendanceDb
from calendar import month_name
import calendar
from datetime import date,time
from empapp.models import LeaveRequest
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from datetime import timedelta

# Create your views here.

def admin_dashboard(request):

    today = timezone.localdate()
    # Total employees
    total_employees = employeedatadb.objects.count()
    # Today's attendance
    today_attendance = MyattendanceDb.objects.filter(date=today)
    # Present employees
    present_today = today_attendance.filter(
        status__in=[
            "Present",
            "Late In",
            "Early Out",
            "Late In & Early Out"
        ]).count()
    # Leave employees
    leave_today = today_attendance.filter(status="Leave").count()
    # Absent employees
    absent_today = today_attendance.filter(status="Absent").count()
    # Upcoming birthdays
    upcoming_birthdays = []
    employees = employeedatadb.objects.all()
    for emp in employees:
        if emp.dob:
            birthday = emp.dob.replace(year=today.year)
            if birthday < today:
                birthday = birthday.replace(year=today.year + 1)
            upcoming_birthdays.append((emp, birthday))

    # Sort nearest birthdays and show only 5
    upcoming_birthdays = sorted(upcoming_birthdays,key=lambda x: x[1])[:5]
    context = {
        "today": today,
        "total_employees": total_employees,
        "present_today": present_today,
        "absent_today": absent_today,
        "leave_today": leave_today,
        "attendance_list": today_attendance,
        "upcoming_birthdays": upcoming_birthdays,
    }
    return render( request,"Admin_dashboard.html",context)

def add_employee(request):
    return render(request,'Add_employee.html')

def view_employee(request):
    emp_data= employeedatadb.objects.all()   # gets all datas of each employee
    context={
        'emp_data': emp_data,
    }
    return render(request,'View_employee.html',context)

def save_employee(request): # saving each employee details
    if request.method == "POST":
        name = request.POST.get("emp_name")
        emp_id=request.POST.get("emp_id")
        username=request.POST.get("username")
        password =request.POST.get("password")
        place=request.POST.get("location")
        gender=request.POST.get("gender")
        address=request.POST.get("address")
        mobile=request.POST.get("mobile")
        email=request.POST.get("emp_email")
        salary=request.POST.get("salary")
        dept=request.POST.get("department")
        dob = request.POST.get("dob")
        design=request.POST.get("designation")
        image=request.FILES["image"]
        joining =request.POST.get("date_join")
        if employeedatadb.objects.filter(emp_id=emp_id).exists(): # avoid duplication
            messages.error(request, "Employee ID already exists!")
            return redirect(add_employee)

            # Check for duplicate Username
        if employeedatadb.objects.filter(username=username).exists():
            messages.error(request, "Username already exists!")
            return redirect(add_employee)

            # Check for duplicate Email
        if employeedatadb.objects.filter(email=email).exists():
            messages.error(request, "Email already exists!")
            return redirect(add_employee)

        obj=employeedatadb(name=name,emp_id=emp_id,email=email,mobile=mobile,dept=dept,design=design,
                           joining=joining,salary=salary,image=image,gender=gender,username=username,
                           password=password,place=place,address=address,dob=dob)
        obj.save()
        # Send welcome email - once an employee is created, will send an email with username and pswd
        # send mail function called, (Simple Mail Transfer Protocol) server used
        send_mail("Welcome to Smart Payroll System",f""" Hello {name},   

        Welcome to Smart Payroll System.
        Your employee account has been created successfully.

        Login Details:
        Username: {username}
        Password: {password}

        Please use these credentials to login.

        Regards,
        Smart Payroll Team
        """,
            settings.EMAIL_HOST_USER,  # the email address from which the message is sent. Added in settings
            [email], # Employee Email id
            fail_silently=False, # If there is an email error, Django will show the error.
        )
        return redirect(add_employee)

def edit_employee(request, em_id):
    emp_data = employeedatadb.objects.get(id=em_id) # gets one employee's details from the database using the employee ID.
    context ={
        'emp_data':emp_data,
    }
    return render(request,'Edit_employee.html',context)
def delete_employee(request,d_id):
    del_emp = employeedatadb.objects.filter(id=d_id)
    del_emp.delete()
    return redirect(view_employee)
def update_employee(request,u_id):
    if request.method == "POST":
        name = request.POST.get("emp_name")
        emp_id=request.POST.get("emp_id")
        username=request.POST.get("username")
        password =request.POST.get("password")
        place=request.POST.get("location")
        gender=request.POST.get("gender")
        address=request.POST.get("address")
        mobile=request.POST.get("mobile")
        email=request.POST.get("emp_email")
        salary=request.POST.get("salary")
        dept=request.POST.get("department")
        dob = request.POST.get("dob")
        design=request.POST.get("designation")
        joining =request.POST.get("date_join")
        try:
            image=request.FILES['image']
            obj = FileSystemStorage()
            file = obj.save(image.name,image)
        except MultiValueDictKeyError:
            file=employeedatadb.objects.get(id=u_id).image
        employeedatadb.objects.filter(id=u_id).update(name=name,emp_id=emp_id,email=email,mobile=mobile,
                            dept=dept,design=design,joining=joining,salary=salary,
                            gender=gender,username=username,password=password,place=place,
                                                      address=address,image=file,dob=dob)
        return redirect(view_employee)

# * * * * * * * * * * * * * * * * * * * * * * * Login Page  * * * * * * * * * * * * * * * * * * * * * * * *

def login_page(request):
    return render(request,'Admin_login.html')

# * * * * * * * * * * * * * * * * * * * * * * * Admin Log - In & Out  * * * * * * * * * * * * * * * * * * * * * * * *

def admin_login(request):
    if request.method =="POST":
        uname = request.POST.get("username")
        pswd = request.POST.get("password")
        if User.objects.filter(username__contains=uname).exists():
            x = authenticate(username = uname, password=pswd)
            if x is not None:
                login(request,x)
                request.session["username"]= uname
                request.session["password"] = pswd
                print("Login Successfull")
                return redirect(admin_dashboard)
            else:
                print("Please enter the correct username and password")
                return redirect(login_page)
    else:
        print("Username not found")
        return redirect(login)

def admin_logout(request):
    del request.session["username"]
    del request.session["password"]
    return redirect(login_page)

# * * * * * * * * * * * * * * * * * * * * * * * Attendance  * * * * * * * * * * * * * * * * * * * * * * * *

def view_attendance(request):
    employees = employeedatadb.objects.all()
    return render(request,"View_attendance.html",{"employees":employees})

def attendance_month(request, emp_id):
    attendance = (MyattendanceDb.objects.filter(employee__emp_id=emp_id).values
                  ('date__month','date__year').distinct())
    # Finds all attendance records of that employee and gets only the month and year, removing duplicate months.(july 2026)
    emp = employeedatadb.objects.get(emp_id=emp_id)
    month_list = []  # Creates an empty list to store the month details.
    for i in attendance:
        month_list.append({    # Adds one month's details into the list.
            "month_number": i['date__month'], # Stores the month number (like 7).
            "month_name": month_name[i['date__month']],  # Converts the month number into the month name.
            "year": i['date__year']   # Stores the year (like 2026).
        })
    return render(request,"Attendance_month.html",{"attendance": month_list,"emp": emp})

def attendance_details(request, emp_id, month, year):

    employee = employeedatadb.objects.get(emp_id=emp_id)

    today = timezone.localdate()
    current_time = timezone.localtime().time()

    total_days = calendar.monthrange(year, month)[1]

    # -----------------------------------------
    # Determine last date to finalize
    # -----------------------------------------

    if year == today.year and month == today.month:

        if current_time >= time(19, 0):
            last_day = today.day
        else:
            last_day = today.day - 1

    elif date(year, month, 1) < date(today.year, today.month, 1):

        last_day = total_days

    else:

        last_day = 0


    # -----------------------------------------
    # Finalize only completed days
    # -----------------------------------------

    for day in range(1, last_day + 1):

        current_date = date(year, month, day)

        # Sunday = Weekly Off
        if current_date.weekday() == 6:
            continue

        # Check existing attendance
        attendance = MyattendanceDb.objects.filter(
            employee=employee,
            date=current_date
        ).first()

        # Do not overwrite existing attendance
        if attendance:
            continue

        # Check approved leave
        leave = LeaveRequest.objects.filter(
            employee=employee,
            from_date__lte=current_date,
            to_date__gte=current_date,
            status="Approved"
        ).first()

        if leave:

            MyattendanceDb.objects.create(
                employee=employee,
                date=current_date,
                status="Leave",
                leave_type=leave.leave_type,
                check_in=None,
                check_out=None
            )

        else:

            MyattendanceDb.objects.create(
                employee=employee,
                date=current_date,
                status="Absent"
            )


    # -----------------------------------------
    # Show only records up to today
    # -----------------------------------------

    attendance = MyattendanceDb.objects.filter(
        employee=employee,
        date__year=year,
        date__month=month,
        date__lte=today
    ).order_by("date")


    return render(
        request,
        "Attendance_details.html",
        {
            "attendance": attendance,
            "employee": employee
        }
    )

def attendance_report(request):
    months = [
        (1, "January"),
        (2, "February"),
        (3, "March"),
        (4, "April"),
        (5, "May"),
        (6, "June"),
        (7, "July"),
        (8, "August"),
        (9, "September"),
        (10, "October"),
        (11, "November"),
        (12, "December"),
    ]
    # list is used to show the month names in the page instead of the numbers.
    context = {
        "months": months
    }

    return render(request,"attendance_report.html",context)


def mark_absent_employees():

    today = timezone.localdate()
    current_time = timezone.localtime().time()


    # Decide which date is allowed to finalize


    if current_time >= time(19, 0):
        # After 7 PM → today can be finalized
        last_date = today
    else:
        # Before 7 PM → only previous dates
        last_date = today - timedelta(days=1)

    employees = employeedatadb.objects.all()

    # Start from first day of current month
    first_date = today.replace(day=1)

    current_date = first_date

    while current_date <= last_date:

        # Sunday = weekly off
        if current_date.weekday() == 6:
            current_date += timedelta(days=1)
            continue

        for emp in employees:


            # Check approved leave

            leave = LeaveRequest.objects.filter(
                employee=emp,
                from_date__lte=current_date,
                to_date__gte=current_date,
                status="Approved"
            ).first()


            # Check attendance


            attendance = MyattendanceDb.objects.filter(
                employee=emp,
                date=current_date
            ).first()


            # APPROVED LEAVE


            if leave:

                MyattendanceDb.objects.update_or_create(
                    employee=emp,
                    date=current_date,
                    defaults={
                        "status": "Leave",
                        "leave_type": leave.leave_type,
                        "check_in": None,
                        "check_out": None
                    }
                )

                continue

            # Attendance already exists

            if attendance:
                continue


            # No attendance + no leave = ABSENT


            MyattendanceDb.objects.create(
                employee=emp,
                date=current_date,
                status="Absent"
            )

        current_date += timedelta(days=1)

def view_report(request):

    # Finalize completed attendance

    mark_absent_employees()
    month = request.GET.get("month")
    if not month:
        return redirect("attendance_report")

    month = int(month)
    year = 2026
    today = timezone.localdate()
    employees = employeedatadb.objects.all()
    report_data = []
    total_days = calendar.monthrange(year,month)[1]

    # Determine last available date


    if year == today.year and month == today.month:

        # Current month

        if timezone.localtime().time() >= time(19, 0):

            # After 7 PM
            last_day = today.day

        else:

            # Before 7 PM
            last_day = today.day - 1

    elif date(year, month, 1) < date(
        today.year,
        today.month,
        1
    ):

        # Previous month
        last_day = total_days

    else:

        # Future month
        last_day = 0

    # Calculate Sundays

    off_days = 0

    for day in range(1, last_day + 1):

        current_date = date(
            year,
            month,
            day
        )

        if current_date.weekday() == 6:
            off_days += 1


    # Working days

    working_days = last_day - off_days

    # Employee report

    for emp in employees:

        attendance = MyattendanceDb.objects.filter(
            employee=emp,
            date__year=year,
            date__month=month,
            date__lte=today
        )

        # PRESENT
        present = attendance.filter(
            status__in=[
                "Present",
                "Late In",
                "Early Out",
                "Late In & Early Out"
            ]).count()


        # ABSENT

        absent = attendance.filter(status="Absent").count()

        # CASUAL LEAVE

        casual = attendance.filter(status="Leave",leave_type="Casual").count()

        # SICK LEAVE

        sick = attendance.filter(status="Leave",leave_type="Sick").count()

        # UNPAID LEAVE

        unpaid = attendance.filter(status="Leave",leave_type="Unpaid").count()

        # DEDUCTION

        deduction = absent + unpaid

        # PAYABLE DAYS

        payable_days = (
            present + casual + sick + off_days)

        report_data.append({
            "employee": emp,
            "working_days": working_days,
            "present": present,
            "absent": absent,
            "casual": casual,
            "sick": sick,
            "off": off_days,
            "unpaid": unpaid,
            "deduction": deduction,
            "payable": payable_days,
        })

    return render(request,"view_report.html",{
            "report_data": report_data,
            "month": month,
            "year": year })

# * * * * * * * * * * * * * * * * * * * * * * * Leaves  * * * * * * * * * * * * * * * * * * * * * * * *
def leave_approval(request):
    leaves = LeaveRequest.objects.all().order_by("-id")
    return render(request, "Leaves.html", {"leaves": leaves})


def approve_leave(request, id):
    leave = get_object_or_404(LeaveRequest, id=id)

    leave.status = "Approved"
    leave.save()

    # Create attendance records for approved leave days
    current_date = leave.from_date

    while current_date <= leave.to_date:
        MyattendanceDb.objects.update_or_create(
            employee=leave.employee,
            date=current_date,
            defaults={
                "status": "Leave",
                "leave_type": leave.leave_type,
                "check_in": None,
                "check_out": None
            }
        )

        current_date += timedelta(days=1)


    if leave.employee.email:
        send_mail(
            subject="Leave Request Approved",
            message=f"""
Hello {leave.employee.name},

Your leave request has been approved.

Leave Type: {leave.leave_type}
From Date: {leave.from_date}
To Date: {leave.to_date}

Status: Approved

Regards,
HR Department
""",
            from_email="keerthanaks801@gmail.com",
            recipient_list=[leave.employee.email],
            fail_silently=False,
        )

    return redirect("leave_approval")

def reject_leave(request, id):
    leave = get_object_or_404(LeaveRequest, id=id)
    leave.status = "Rejected"
    leave.save()

    if leave.employee.email:
        send_mail(
            subject="Leave Request Rejected",
            message=f"""
Hello {leave.employee.name},

Your leave request has been rejected.

Leave Type: {leave.leave_type}
From Date: {leave.from_date}
To Date: {leave.to_date}

Status: Rejected

Please contact HR for more details.

Regards,
HR Department
""",
            from_email="keerthanaks801@gmail.com",
            recipient_list=[leave.employee.email],
            fail_silently=False,
        )

    return redirect("leave_approval")

# * * * * * * * * * * * * * * * * * * * * * * * Payroll  * * * * * * * * * * * * * * * * * * * * * * * *

def generate_payroll(request):

    if request.method == "POST":

        month = request.POST.get("month")

        # Convert month name or number into integer
        if month.isdigit():
            month = int(month)
        else:
            month = list(calendar.month_name).index(month)

        year = int(request.POST.get("year"))

        employees = employeedatadb.objects.all()

        payroll_data = []


        # Count Sundays once
        total_days = calendar.monthrange(year, month)[1]

        off_days = 0

        for day in range(1, total_days + 1):

            current_date = date(year, month, day)

            if current_date.weekday() == 6:
                off_days += 1



        for emp in employees:

            attendance = MyattendanceDb.objects.filter(
                employee=emp,
                date__month=month,
                date__year=year
            )


            # Present days
            present_days = attendance.filter(
                status__in=[
                    "Present",
                    "Late In",
                    "Early Out",
                    "Late In & Early Out"
                ]
            ).count()


            # Absent days
            absent_days = attendance.filter(
                status="Absent"
            ).count()


            # Casual leave
            casual_leave = attendance.filter(
                status="Leave",
                leave_type="Casual"
            ).count()


            # Sick leave
            sick_leave = attendance.filter(
                status="Leave",
                leave_type="Sick"
            ).count()


            # Unpaid leave
            unpaid_leave = attendance.filter(
                status="Leave",
                leave_type="Unpaid"
            ).count()



            # Deduction calculation
            deduction_days = absent_days + unpaid_leave
            per_day_salary = emp.salary / 30
            deduction_amount = deduction_days * per_day_salary


            # Payable days
            payable_days = (
                present_days +
                casual_leave +
                sick_leave +
                off_days
            )

            net_salary = emp.salary - deduction_amount

            # SAVE PAYROLL TO DATABASE
            payrollDb.objects.update_or_create(

                employee_id=emp.emp_id,
                month=calendar.month_name[month],
                year=year,
                defaults={
                    "employee_name": emp.name,
                    "department": emp.dept,
                    "designation": emp.design,
                    "basic_salary": emp.salary,
                    "working_days": total_days - off_days,
                    "present_days": present_days,
                    "absent_days": absent_days,
                    "leave_days": casual_leave + sick_leave + unpaid_leave,
                    "deduction_amount": int(deduction_amount),
                    "net_salary": int(net_salary),
                }
            )

            # Send data to result page
            payroll_data.append({
                "employee": emp,
                "present": present_days,
                "absent": absent_days,
                "off_days": off_days,
                "casual_leave": casual_leave,
                "sick_leave": sick_leave,
                "unpaid_leave": unpaid_leave,
                "deduction_days": deduction_days,
                "payable_days": payable_days,
                "deduction": round(deduction_amount,2),
                "net_salary": int(net_salary)

            })

        return render(request,"Payroll_result.html",{
                "payroll_data": payroll_data,
                "month": calendar.month_name[month],
                "year": year
            })


    return render(request,"generate_payroll.html")
# * * * * * * * * * * * * * * * * * * * * * * * Payslip  * * * * * * * * * * * * * * * * * * * * * * * *

def payslip_month(request):
    employees = payrollDb.objects.values("employee_id","employee_name").distinct()
    context = {
        'employees': employees
    }
    return render(request, "payslip_month.html", context)


# Month List for selected employee
def employee_payslip(request, employee_id):
    payslips = payrollDb.objects.filter(employee_id=employee_id).order_by("-year", "-id")
    context = {
        'payslips': payslips,
        'employee_id': employee_id
    }
    return render(request, "employee_payslip.html", context)


# Detailed Payslip

def view_payslip(request, id):

    payslip = get_object_or_404(
        payrollDb,
        id=id
    )

    employee = get_object_or_404(
        employeedatadb,
        emp_id=payslip.employee_id
    )

    gross_salary = payslip.basic_salary

    pf_deduction = 500

    deduction_amount = payslip.deduction_amount or 0

    total_deduction = deduction_amount - pf_deduction

    net_salary = gross_salary - total_deduction

    context = {

        "payslip": payslip,
        "employee": employee,
        "gross_salary": gross_salary,
        "pf_deduction": pf_deduction,
        "deduction_amount": deduction_amount,
        "total_deduction": total_deduction,
        "net_salary": net_salary
    }

    return render(
        request,
        "view_payslip.html",
        context
    )