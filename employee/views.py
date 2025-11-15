from django.shortcuts import render, redirect, get_object_or_404
from django.utils.timezone import now
from . import models
from .forms import EmployeeForm
from .forms import LeaveRequestForm, Employee, LeaveRequest
from .forms import SalaryRecordForm
from .forms import SalaryRecordForm, PayrollForm
from .forms import BootstrapPasswordChangeForm
from .forms import CustomUserCreationForm
from django.db.models import Count, Sum
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy
from datetime import date
from calendar import monthrange
from .models import Employee, Attendance, SalaryRecord, Payroll
import csv
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import login_required
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

from sklearn.preprocessing import LabelEncoder
from datetime import datetime
from .models import Employee, SalaryRecord
from .models import Payroll, Department
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
import numpy as np
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from django.db.models import Q
from django.db.models import Avg
from django.utils.timezone import now, timedelta

def dashboard_view(request):
    today = date.today()

    total_employees = Employee.objects.count()
    present_today = Attendance.objects.filter(date=today, status="Present").count()
    pending_leaves = LeaveRequest.objects.filter(status='Pending').count()

    recent_employees = Employee.objects.order_by('-date_joined')[:5]
    recent_leaves = LeaveRequest.objects.order_by('-id')[:5]
    recent_salaries = SalaryRecord.objects.order_by('-processed_date')[:5] 

    current_month = now().strftime("%B %Y")
    total_salary_processed      = SalaryRecord.objects.filter(month=current_month).aggregate(total=Sum('amount'))['total'] or 0 
    
    chart_data = Employee.objects.values("department__name").annotate(total=Count("id"))
    departments = [d["department__name"] for d in chart_data]
    totals = [d["total"] for d in chart_data]
    
    total_departments = Department.objects.count()
    avg_salary = Employee.objects.aggregate(avg=Avg("salary"))["avg"] or 0
    top_employee = Employee.objects.order_by("-salary").first()

    last7_days_labels = []
    last7_days_attendance = []
    
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        last7_days_labels.append(day.strftime("%a"))
        last7_days_attendance.append(
            Attendance.objects.filter(date=day, status="Present").count()
        )

    context = {
        "total_employees": total_employees,
        "present_today": present_today,
        "pending_leaves": pending_leaves,
        "recent_employees": recent_employees,
        "recent_leaves": recent_leaves,
        "recent_salaries": recent_salaries,
        "total_salary_processed": round(total_salary_processed,2),
        "total_departments": total_departments,
        "avg_salary": round(avg_salary, 2),     
        "top_employee": top_employee or {"name": "N/A"},
        "last7_days_labels": last7_days_labels,
        "last7_days_attendance": last7_days_attendance,
        "departments": departments,
        "totals": totals,
    }
    return render(request, "dashboard.html", context)


def employee_dashboard_view(request):
    return render(request, 'employee_dashboard.html')
    
def add_employee(request):
    if request.method == 'POST':
        form = EmployeeForm(request.POST, request.FILES)  # <== make sure to include request.FILES
        if form.is_valid():
            form.save()
            messages.success(request, 'Employee added successfully!')
            return redirect('add_employee')
    else:
        form = EmployeeForm()
    return render(request, 'add_employee.html', {'form': form})

def employee(request):
    query = request.GET.get("q")
    employees = models.Employee.objects.all()

    if query:
        employees_name = employees.filter(name__icontains=query)
        employees_email = employees.filter(email__icontains=query)
        employees_dept = employees.filter(department__name__icontains=query)

        employees = (employees_name | employees_email | employees_dept).distinct()  

    return render(request, "employee.html", {"employees": employees})


def delete_employee(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        employee.delete()
        return redirect('employee')
    return render(request, 'employee.html', {'employee': employee})

@login_required
def leave_request(request):
    if request.method == 'POST':
        form = LeaveRequestForm(request.POST)
        if form.is_valid():
            leave = form.save(commit=False)
            leave.employee = request.user
            leave.save()
            return redirect('leave_status')
    else:
        form = LeaveRequestForm()
    return render(request, 'leave_request.html', {'form': form})

def leave_list(request):
    query = request.GET.get("q")
    leaves = models.LeaveRequest.objects.all().order_by("-id")

    if query:
        by_employee = leaves.filter(employee__username__icontains=query)
        by_type = leaves.filter(leave_type__icontains=query)
        by_status = leaves.filter(status__icontains=query)

        leaves = (by_employee | by_type | by_status).distinct()

    return render(request, "leave_list.html", {"leaves": leaves, "query": query})

@login_required
def approve_leave(request, leave_id):
    leave = get_object_or_404(LeaveRequest, id=leave_id)
    leave.status = 'Accepted'
    leave.save()
    return redirect('leave_list')

@login_required
def reject_leave(request, leave_id):
    leave = get_object_or_404(LeaveRequest, id=leave_id)
    leave.status = 'Rejected'
    leave.save()
    return redirect('leave_list')


def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        email = request.POST.get('email')

        if Employee.objects.filter(email=email).exists():
            if form.is_valid():
                user = form.save(commit=False)
                user.email = email
                user.save()

                # ✅ Link the registered user to the Employee object
                employee = Employee.objects.get(email=email)
                employee.user = user
                employee.save()

                # Add to employee group
                employee_group, _ = Group.objects.get_or_create(name='employee')
                user.groups.add(employee_group)

                login(request, user)
                return redirect('employee_dashboard')
        else:
            messages.error(request, "Email not found. You are not authorized to register.")
    else:
        form = CustomUserCreationForm()

    return render(request, 'register.html', {'form': form})



def login_view(request):
    Admin="Rohan"
    Password="Rohan@81"
    role_error = None
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        role = request.POST.get('role')

        if not role:
            role_error = "Please select a role."
        elif form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)

            if user is not None:
                login(request, user)

                # Redirect based on selected role
                if role == 'admin':
                    if (username==Admin and password==Password):
                        return redirect('dashboard')  # or 'admin_dashboard'
                    else:
                        role_error="Please select right role"
                elif role == 'employee':
                    return redirect('employee_dashboard')

        # fallback if form is invalid or auth fails
    else:
        form = AuthenticationForm()
    
    return render(request, 'login.html', {'form': form, 'role_error': role_error})

# For leave_status.html
@login_required
def leave_status(request):
    leaves = LeaveRequest.objects.filter(employee=request.user).order_by('-start_date')
    return render(request, 'leave_status.html', {'leaves': leaves})

def logout_view(request):
     logout(request)
     return redirect('login') 
 
@login_required
def profile_view(request):
    employee = Employee.objects.filter(user=request.user).first()
    if not employee:
        messages.error(request, "No employee profile linked to your account.")
        return redirect('employee_dashboard')
    return render(request, 'profile.html', {'employee': employee})

def update_employee(request, pk):
    employee = get_object_or_404(Employee, pk=pk)

    if request.method == "POST":
        form = EmployeeForm(request.POST, request.FILES, instance=employee)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Employee updated successfully!")
            return redirect('employee')  # <-- change this to match your urls.py
    else:
        form = EmployeeForm(instance=employee)

    return render(request, 'update_employee.html', {'form': form})

@login_required
def change_password(request):
    if request.method == 'POST':
        form = BootstrapPasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # keep logged in
            messages.success(request, '✅ Your password was successfully updated!')
            return redirect('employee_dashboard')
        else:
            messages.error(request, '❌ Please correct the errors below.')
    else:
        form = BootstrapPasswordChangeForm(user=request.user)

    return render(request, 'change_password.html', {'form': form})
# Sample training data: [performance_score, experience] → salary
@login_required
def predict_salary(request):
    # Training data with separate effect of score & experience
    # Format: [performance_score, experience], salary
    X = np.array([
        [50.0, 1.0], [55.0, 1.0], [60.0, 2.0], [65.0, 2.0],
        [70.0, 3.0], [75.0, 3.0], [80.0, 4.0], [85.0, 5.0],
        [90.0, 6.0], [95.0, 7.0]
    ])
    y = np.array([
        35000, 40000, 45000, 48000, 
        52000, 56000, 60000, 65000, 
        70000, 76000
    ])

    # Train model
    model = LinearRegression()
    model.fit(X, y)

    # Calculate accuracy
    y_pred = model.predict(X)
    accuracy = r2_score(y, y_pred) * 100

    predicted_salary = None
    score = None
    exp = None

    if request.method == 'POST':
        score = float(request.POST.get('performance_score'))
        exp = float(request.POST.get('experience'))
        predicted_salary = model.predict([[score, exp]])[0]

    return render(request, 'predict_salary.html', {
        'predicted_salary': predicted_salary,
        'accuracy': accuracy,
        'score': score,
        'exp': exp
    })

def predict_leave(request):
    if request.method == 'POST':
        leave_type = request.POST.get('leave_type')
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        reason = request.POST.get('reason')

        # Convert date strings to datetime objects
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")

        # Calculate duration and reason length
        duration = (end - start).days
        reason_length = len(reason)

        # Encode leave_type
        encoder = LabelEncoder()
        encoder.fit(['Sick', 'Casual', 'Paid'])
        leave_type_encoded = encoder.transform([leave_type])[0]

        # Sample training data [leave_type_encoded, duration, reason_length]
        X_train = np.array([
            [0, 2, 10],
            [1, 5, 100],
            [2, 3, 50],
            [0, 1, 5],
            [1, 7, 200],
        ])
        y_train = [1, 0.2, 0.9, 1, 0]  # Regression values between 0 and 1 (probability)

        # Train the model
        model = LinearRegression()
        model.fit(X_train, y_train)

        # Prepare input for prediction
        X_test = np.array([[leave_type_encoded, duration, reason_length]])
        predicted = model.predict(X_test)[0]

        # Clamp result between 0 and 1
        predicted = max(0, min(1, predicted))

        return render(request, 'predict_leave.html', {
            'probability': round(predicted * 100, 2)
        })

    return render(request, 'predict_leave.html')





@login_required
def process_salary(request):
    if request.method == 'POST':
        form = SalaryRecordForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = SalaryRecordForm()
    return render(request, 'process_salary.html', {'form': form})

from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from datetime import date
from calendar import monthrange
from .models import Employee, Payroll, SalaryRecord



@login_required
def generate_payroll(request):
    employees = Employee.objects.all()
    current_month = date.today().strftime("%B %Y")
    days_in_month = monthrange(date.today().year, date.today().month)[1]

    for emp in employees:
        # Count present days
        present_days = Attendance.objects.filter(
            employee=emp,
            date__month=date.today().month,
            date__year=date.today().year,
            status="Present"
        ).count()
        absent_days = days_in_month - present_days
        per_day = emp.salary / days_in_month
        allowances = per_day * present_days
        deductions = per_day * absent_days
        net_salary = max(emp.salary - deductions, 0)

        # ---------------- Payroll ----------------
        payroll, created = Payroll.objects.update_or_create(
            employee=emp,
            month=current_month,
            defaults={
                "basic_salary": emp.salary,
                "allowances": allowances,
                "deductions": deductions,
                "net_salary": net_salary,
            }
        )
        # If it’s a new record, set Pending by default
        if created:
            payroll.status = "Pending"
            payroll.save()

        # ---------------- SalaryRecord ----------------
        salary_record, created_sr = SalaryRecord.objects.update_or_create(
            employee=emp,
            month=current_month,
            defaults={
                "amount": net_salary,
            }
        )
        if created_sr:
            salary_record.status = "Pending"
            salary_record.save()

    return redirect("payroll_list")




@login_required
def toggle_payroll_status(request, pk):
    payroll = get_object_or_404(Payroll, pk=pk)

    # Toggle Payroll status
    payroll.status = "Processed" if payroll.status == "Pending" else "Pending"
    payroll.save()

    # Sync SalaryRecord
    salary_record, created = SalaryRecord.objects.get_or_create(
        employee=payroll.employee,
        month=payroll.month,
        defaults={
            "amount": payroll.net_salary,
            "status": payroll.status
        }
    )
    if not created:
        salary_record.status = payroll.status
        salary_record.save()

    return redirect("payroll_list")

@login_required
def payroll_list(request):
    payrolls = Payroll.objects.all().order_by("-generated_on")
    return render(request, "payroll_list.html", {"payrolls": payrolls})


@login_required
def salary_details(request):
    try:
        employee = Employee.objects.get(user=request.user)  # link via User
        salaries = SalaryRecord.objects.filter(employee=employee).order_by("-processed_date")
    except Employee.DoesNotExist:
        salaries = []  # no salary if employee profile not linked
    
    return render(request, "salary_details.html", {"salaries": salaries})



from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors

def download_salary_slip(request, salary_id):
    salary = Payroll.objects.get(id=salary_id, employee__user=request.user)

    # Create PDF response
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="salary_slip_{salary.month}.pdf"'

    # Create PDF canvas
    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    # Title
    p.setFont("Helvetica-Bold", 16)
    p.drawCentredString(width / 2, height - 50, "Salary Slip")

    # Employee details
    p.setFont("Helvetica", 12)
    p.drawString(50, height - 100, f"Employee: {salary.employee.name}")
    p.drawString(50, height - 120, f"Department: {salary.employee.department.name}")
    p.drawString(50, height - 140, f"Month: {salary.month}")
    p.drawString(50, height - 160, f"Processed On: {salary.generated_on.strftime('%d %b %Y')}")

    # Salary Table
    data = [
        ["Earnings", "Amount ( Rs. )", "Deductions", "Amount ( Rs. )"],
        ["Basic Salary", f"{salary.basic_salary}", "Tax", f"{salary.deductions}"],
        ["Allowances", f"{salary.allowances}", "", ""],
        ["", "", "Other Deductions", "0"],  # you can customize this
        ["Net Salary", f"{salary.net_salary}", "", ""],
    ]

    table = Table(data, colWidths=[150, 120, 150, 120])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))

    # Wrap table into canvas
    table.wrapOn(p, width, height)
    table.drawOn(p, 50, height - 350)

    # CEO Signature
    p.setFont("Helvetica-Oblique", 12)
    p.drawString(400, 150, "____________________")
    p.drawString(430, 135, "CEO Signature")

    # Footer note
    p.setFont("Helvetica-Oblique", 9)
    p.drawCentredString(width / 2, 50, "This is a computer-generated salary slip.")

    p.showPage()
    p.save()

    return response


from django.shortcuts import redirect, render
from datetime import date
from .models import Employee, Attendance

@login_required
def take_attendance(request):
    employees = Employee.objects.all()

    if request.method == "POST":
        for emp in employees:
            status = request.POST.get(str(emp.id))
            Attendance.objects.update_or_create(
                employee=emp,
                date=date.today(),
                defaults={'status': status}
            )
        # Remove payroll generation from here!
        return redirect("attendance_report")

    return render(request, "take_attendance.html", {
        "employees": employees,
        "today": date.today()
    })


@login_required
def attendance_report(request):
    records = Attendance.objects.all().order_by("-date")

    # --- Apply Filters ---
    search = request.GET.get("search")


    if search:
        records = records.filter(employee__name__icontains=search)

    context = {
        "records": records,
    }
    return render(request, "attendance_report.html", context)




def export_attendance_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="attendance_report.csv"'

    writer = csv.writer(response)
    writer.writerow(['Date', 'Employee', 'Status'])  # headers

    records = Attendance.objects.all().order_by("-date")
    for record in records:
        writer.writerow([record.date, record.employee.name, record.status])

    return response

@login_required
def employee_attendance(request):
    try:
        employee = Employee.objects.get(user=request.user)
        records = Attendance.objects.filter(employee=employee).order_by("-date")
    except Employee.DoesNotExist:
        records = []  # no attendance if not linked
    return render(request, "employee_attendance.html", {"records": records})

