from django.contrib import admin
from .models import Department, Employee,LeaveRequest,SalaryRecord,Salary

admin.site.register(Department)
admin.site.register(Employee)
admin.site.register(SalaryRecord)
admin.site.register(Salary)

@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ('employee', 'leave_type', 'start_date', 'end_date', 'status')
    list_filter = ('leave_type', 'status', 'start_date')
    search_fields = ('employee__username', 'reason')

    def approve_leave(self, request, queryset):
        queryset.update(status='Approved')
    approve_leave.short_description = "Approve selected leave requests"

    def reject_leave(self, request, queryset):
        queryset.update(status='Rejected')
    reject_leave.short_description = "Reject selected leave requests"


class SalaryRecordAdmin(admin.ModelAdmin):
    list_display = ('employee', 'month', 'amount', 'status', 'processed_date')
    list_filter = ('status', 'month')
    actions = ['mark_as_processed', 'mark_as_pending']

    def mark_as_processed(self, request, queryset):
        queryset.update(status="Processed")
    mark_as_processed.short_description = "✅ Mark selected as Processed"

    def mark_as_pending(self, request, queryset):
        queryset.update(status="Pending")
    mark_as_pending.short_description = "⏳ Mark selected as Pending"
