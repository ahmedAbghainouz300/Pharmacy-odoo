from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Schedule(models.Model):
    _name = 'pharma_rh.schedule'
    _description = 'Work Schedule / Shift'
    _rec_name = 'name'

    name = fields.Char(string='Schedule Name', required=True)
    
    # Schedule Type
    schedule_type = fields.Selection([
        ('fixed', 'Fixed Schedule'),
        ('rotating', 'Rotating Schedule'),
        ('flexible', 'Flexible Schedule'),
    ], string='Schedule Type', required=True, default='fixed')
    
    # Time Information
    start_time = fields.Float(string='Start Time (24h format)', required=True)  # e.g., 8.0 for 8:00 AM
    end_time = fields.Float(string='End Time (24h format)', required=True)      # e.g., 17.0 for 5:00 PM
    break_duration = fields.Float(string='Break Duration (minutes)', default=60.0)
    
    # Days
    monday = fields.Boolean(string='Monday', default=True)
    tuesday = fields.Boolean(string='Tuesday', default=True)
    wednesday = fields.Boolean(string='Wednesday', default=True)
    thursday = fields.Boolean(string='Thursday', default=True)
    friday = fields.Boolean(string='Friday', default=True)
    saturday = fields.Boolean(string='Saturday', default=False)
    sunday = fields.Boolean(string='Sunday', default=False)
    
    # Working Hours
    working_hours_per_day = fields.Float(string='Working Hours per Day', compute='_compute_working_hours', store=True)
    working_days_per_week = fields.Float(string='Working Days per Week', compute='_compute_working_days', store=True)
    
    # Description
    description = fields.Text(string='Description')
    
    # Status
    is_active = fields.Boolean(string='Active', default=True)

    @api.depends('start_time', 'end_time', 'break_duration')
    def _compute_working_hours(self):
        for schedule in self:
            hours = schedule.end_time - schedule.start_time
            break_hours = schedule.break_duration / 60.0
            schedule.working_hours_per_day = max(0, hours - break_hours)

    @api.depends('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')
    def _compute_working_days(self):
        for schedule in self:
            working_days = sum([
                schedule.monday,
                schedule.tuesday,
                schedule.wednesday,
                schedule.thursday,
                schedule.friday,
                schedule.saturday,
                schedule.sunday,
            ])
            schedule.working_days_per_week = working_days

    @api.constrains('start_time', 'end_time')
    def _check_times(self):
        for schedule in self:
            if schedule.start_time >= schedule.end_time:
                raise ValidationError("End time must be after start time.")
            if schedule.start_time < 0 or schedule.end_time > 24:
                raise ValidationError("Times must be between 0 and 24.")


class ShiftAssignment(models.Model):
    _name = 'pharma_rh.shift_assignment'
    _description = 'Shift Assignment'
    _rec_name = 'employee_id'

    employee_id = fields.Many2one('pharma_rh.employee', string='Employee', required=True, ondelete='cascade')
    schedule_id = fields.Many2one('pharma_rh.schedule', string='Schedule', required=True)
    
    # Assignment Period
    assignment_date = fields.Date(string='Assignment Date', required=True, default=fields.Date.today)
    start_date = fields.Date(string='Start Date', required=True)
    end_date = fields.Date(string='End Date')
    
    # Notes
    notes = fields.Text(string='Notes')
    
    # Status
    is_active = fields.Boolean(string='Active', default=True)

    @api.constrains('start_date', 'end_date')
    def _check_dates(self):
        for assignment in self:
            if assignment.end_date and assignment.start_date > assignment.end_date:
                raise ValidationError("End date must be after start date.")


class Attendance(models.Model):
    _name = 'pharma_rh.attendance'
    _description = 'Employee Attendance'
    _rec_name = 'employee_id'

    employee_id = fields.Many2one('pharma_rh.employee', string='Employee', required=True, ondelete='cascade')
    attendance_date = fields.Date(string='Attendance Date', required=True, default=fields.Date.today)
    
    # Times
    check_in_time = fields.Float(string='Check In Time')
    check_out_time = fields.Float(string='Check Out Time')
    
    # Status
    status = fields.Selection([
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('early_leave', 'Early Leave'),
        ('excused_absence', 'Excused Absence'),
    ], string='Status', default='present')
    
    # Working Hours
    working_hours = fields.Float(string='Working Hours', compute='_compute_working_hours', store=True)
    
    # Notes
    notes = fields.Text(string='Notes')

    @api.depends('check_in_time', 'check_out_time')
    def _compute_working_hours(self):
        for attendance in self:
            if attendance.check_in_time and attendance.check_out_time:
                hours = attendance.check_out_time - attendance.check_in_time
                # Subtract break (assuming 1 hour break)
                attendance.working_hours = max(0, hours - 1.0)
            else:
                attendance.working_hours = 0.0

    @api.constrains('check_in_time', 'check_out_time')
    def _check_times(self):
        for attendance in self:
            if attendance.check_in_time and attendance.check_out_time:
                if attendance.check_in_time >= attendance.check_out_time:
                    raise ValidationError("Check out time must be after check in time.")
