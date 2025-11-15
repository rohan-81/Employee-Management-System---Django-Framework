from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth.forms import PasswordChangeForm
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db.models import Count, Q
from datetime import date


class Department(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Employee(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)  # ← this links user
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    date_joined = models.DateField()
    performance_score = models.FloatField(default=0.0)
    photo = models.ImageField(upload_to='profile_pics/', null=True, blank=True)


    def __str__(self):
        return self.name
    
class LeaveRequest(models.Model):
    LEAVE_TYPES = [
        ('Sick', 'Sick Leave'),
        ('Casual', 'Casual Leave'),
        ('Paid', 'Paid Leave'),
    ]

    employee = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    leave_type = models.CharField(max_length=20, choices=LEAVE_TYPES)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(max_length=20, default='Pending')  # Admin sets this

    def __str__(self):
        return f"{self.employee.username} - {self.leave_type}"



class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    photo = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    
    # Add other fields if needed
    def __str__(self):
        return f'{self.user.username} Profile'
    
@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        # Create profile only if new user
        Profile.objects.create(user=instance)
    else:
        # Only update if profile already exists
        try:
            instance.profile.save()
        except Profile.DoesNotExist:
            Profile.objects.create(user=instance)
            


class BootstrapPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field_name, field in self.fields.items():
            field.widget.attrs.update({
                "class": "form-control mb-3",
                "placeholder": field.label
            })

class SalaryRecord(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    month = models.CharField(max_length=20)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    processed_date = models.DateTimeField(auto_now_add=True)

    STATUS_CHOICES = [
        ("Processed", "Processed"),
        ("Pending", "Pending"),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Pending")

    class Meta:
        unique_together = ('employee', 'month')   # ✅ only one per month

    def __str__(self):
        return f"{self.employee.name} - {self.month}"



class Attendance(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True)
    date = models.DateField()
    status = models.CharField(
        max_length=10,
        choices=[("Present", "Present"), ("Absent", "Absent")],
        default="Absent"
    )

    def __str__(self):
        return f"{self.employee.name} - {self.date} - {self.status}"


class Salary(models.Model):
    employee = models.ForeignKey(User, on_delete=models.CASCADE)
    month = models.CharField(max_length=20)   # Example: "August 2025"
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=[("Processed","Processed"),("Pending","Pending")], default="Pending")
    processed_on = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.employee.username} - {self.month}"
    
# ---------------- Payroll ----------------
class Payroll(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    month = models.CharField(max_length=20)   # Example: "August 2025"
    basic_salary = models.DecimalField(max_digits=10, decimal_places=2)
    allowances = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    deductions = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    net_salary = models.DecimalField(max_digits=10, decimal_places=2)
    generated_on = models.DateTimeField(auto_now_add=True)
    
    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Processed", "Processed"),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Pending")

    def __str__(self):
        return f"{self.employee.name} - {self.month}"

