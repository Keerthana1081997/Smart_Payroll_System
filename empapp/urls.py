from django.urls import path
from empapp import views


urlpatterns =[
    path('emp_dash/',views.employee_dash,name='emp_dash'),
    path('add_leaves/',views.add_leaves,name='add_leaves'),
    path('check_in/', views.check_in,name='check_in'),
    path('check-out/', views.check_out, name='check_out'),
    path('emp_attend/',views.employee_attendance,name='emp_attend'),
    path('profile/',views.profile,name='profile'),
    path('emp_login/',views.employee_login,name='emp_login'),
    path('emp_logout/',views.employee_logout,name='emp_logout'),
    path('add_leaves/', views.add_leaves, name='add_leaves'),
    path('profile_details/', views.profile_details, name='profile_details'),
    path('leave_status/',views.leave_status,name='leave_status'),
    path("mark-absent/", views.mark_absent, name="mark_absent"),

]