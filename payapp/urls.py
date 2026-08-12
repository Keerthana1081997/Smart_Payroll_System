from django.urls import path
from payapp import views
from payapp.views import admin_logout

urlpatterns = [
    path('ad_dash/',views.admin_dashboard,name='ad_dash'),
    path('add_employee/',views.add_employee, name='add_employee'),
    path('view_employee/',views.view_employee,name='view_employee'),
    path('save_employee/',views.save_employee, name='save_employee'),
    path('edit_employee/<int:em_id>/', views.edit_employee,name='edit_employee'),
    path('delete_employee/<int:d_id>/',views.delete_employee,name='delete_employee'),
    path('update_employee/<int:u_id>/', views.update_employee,name='update_employee'),
    path('login/',views.login_page,name='login'),
    path('admin_login/',views.admin_login,name='admin_login'),
    path('admin_logout/',views.admin_logout, name='admin_logout'),
    path('view_attendance/',views.view_attendance,name='view_attendance'),
    path('attendance_month/<int:emp_id>/',views.attendance_month,name='attendance_month'),
    path('attendance_details/<int:emp_id>/<int:month>/<int:year>/',views.attendance_details,name='attendance_details'),
    path('attendance_report/',views.attendance_report,name='attendance_report'),
    path('view_report/',views.view_report,name='view_report'),
    path('leave_approval/', views.leave_approval, name='leave_approval'),
    path('approve_leave/<int:id>/',views.approve_leave,name='approve_leave'),
    path('reject_leave/<int:id>/',views.reject_leave,name='reject_leave'),
    path("generate_payroll/",views.generate_payroll,name='generate_payroll'),
    path('payslip_month/', views.payslip_month, name='payslip_month'),
    path("employee_payslip/<int:employee_id>/",views.employee_payslip, name='employee_payslip'),
    path('view_payslip/<int:id>/',views.view_payslip,name='view_payslip'),


]