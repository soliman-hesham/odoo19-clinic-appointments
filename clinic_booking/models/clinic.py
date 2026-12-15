# -*- coding: utf-8 -*-
from datetime import datetime, timedelta

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

import pytz


def clinic_timezone(env):
    """The timezone the clinic's opening hours and the booking page are written in.

    sudo(): the public booking page reads the company timezone as a public user, and the
    public user has no read access on the company partner record.
    """
    company = env.company.sudo()
    tz_name = company.partner_id.tz or env.user.sudo().tz or "UTC"
    try:
        return pytz.timezone(tz_name)
    except pytz.UnknownTimeZoneError:
        return pytz.utc


def wall_clock_to_utc(naive_local, tz):
    """A time typed by a patient in the clinic's timezone -> the naive UTC Odoo stores."""
    return tz.localize(naive_local, is_dst=False).astimezone(pytz.utc).replace(tzinfo=None)



class ClinicBranch(models.Model):
    _name = "clinic.branch"
    _description = "فرع"
    _order = "name"

    name = fields.Char("اسم الفرع", required=True)
    code = fields.Char("كود")
    address = fields.Char("العنوان")
    phone = fields.Char("التليفون")
    active = fields.Boolean(default=True)
    working_hour_from = fields.Float("بداية العمل", default=14.0)
    working_hour_to = fields.Float("نهاية العمل", default=22.0)
    slot_minutes = fields.Integer("مدة الميعاد (دقيقة)", default=30)
    appointment_ids = fields.One2many("clinic.appointment", "branch_id", "المواعيد")
    doctor_ids = fields.Many2many("clinic.doctor", "clinic_doctor_branch_rel",
                                  "branch_id", "doctor_id", "الأطباء")


class ClinicService(models.Model):
    _name = "clinic.service"
    _description = "خدمة"
    _order = "name"

    name = fields.Char("الخدمة", required=True)
    duration_minutes = fields.Integer("المدة (دقيقة)", default=30)
    price = fields.Monetary("السعر", currency_field="currency_id")
    currency_id = fields.Many2one("res.currency", default=lambda self: self.env.company.currency_id)
    product_id = fields.Many2one("product.product", "المنتج المحاسبي")
    active = fields.Boolean(default=True)


class ClinicDoctor(models.Model):
    _name = "clinic.doctor"
    _description = "طبيب"
    _order = "name"

    name = fields.Char("اسم الطبيب", required=True)
    title = fields.Char("التخصص")
    phone = fields.Char("الموبايل")
    active = fields.Boolean(default=True)
    branch_ids = fields.Many2many("clinic.branch", "clinic_doctor_branch_rel",
                                  "doctor_id", "branch_id", "الفروع")
    service_ids = fields.Many2many("clinic.service", string="الخدمات")


class ClinicAppointment(models.Model):
    _name = "clinic.appointment"
    _description = "ميعاد"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "appointment_date desc"
    _rec_name = "code"

    code = fields.Char("كود الحجز", readonly=True, copy=False, default="/")
    patient_name = fields.Char("اسم المريض", required=True, tracking=True)
    phone = fields.Char("الموبايل", required=True)
    branch_id = fields.Many2one("clinic.branch", "الفرع", required=True)
    service_id = fields.Many2one("clinic.service", "الخدمة", required=True)
    doctor_id = fields.Many2one("clinic.doctor", "الطبيب", required=True)
    appointment_date = fields.Datetime("الموعد", required=True)
    duration_minutes = fields.Integer(related="service_id.duration_minutes", store=True)
    price = fields.Monetary(related="service_id.price", currency_field="currency_id")
    currency_id = fields.Many2one("res.currency", default=lambda self: self.env.company.currency_id)
    state = fields.Selection([
        ("draft", "جديد"),
        ("confirmed", "مؤكد"),
        ("done", "حضر"),
        ("no_show", "لم يحضر"),
        ("cancel", "ملغي"),
    ], default="draft", tracking=True, string="الحالة")
    notes = fields.Text("ملاحظات")
    company_id = fields.Many2one("res.company", default=lambda self: self.env.company)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get("code") or vals.get("code") == "/":
                vals["code"] = self.env["ir.sequence"].next_by_code("clinic.appointment") or "/"
        return super().create(vals_list)

    @api.constrains("doctor_id", "appointment_date", "state")
    def _check_overlap(self):
        for rec in self:
            if rec.state in ("cancel",):
                continue
            clash = self.search_count([
                ("id", "!=", rec.id),
                ("doctor_id", "=", rec.doctor_id.id),
                ("appointment_date", "=", rec.appointment_date),
                ("state", "!=", "cancel"),
            ])
            if clash:
                raise ValidationError(_("الطبيب عنده ميعاد في نفس الوقت. اختار وقت تاني."))

    @api.model
    def available_slots(self, branch_id, doctor_id, date_str):
        """Free slots for one doctor on one day, in the clinic's timezone."""
        branch = self.env["clinic.branch"].browse(int(branch_id))
        if not branch.exists():
            return []
        tz = clinic_timezone(self.env)
        day = datetime.strptime(date_str, "%Y-%m-%d")
        start_local = tz.localize(day + timedelta(hours=branch.working_hour_from), is_dst=False)
        end_local = tz.localize(day + timedelta(hours=branch.working_hour_to), is_dst=False)
        start = start_local.astimezone(pytz.utc).replace(tzinfo=None)
        end = end_local.astimezone(pytz.utc).replace(tzinfo=None)
        step = timedelta(minutes=branch.slot_minutes or 30)
        taken = {
            a.appointment_date
            for a in self.search([
                ("doctor_id", "=", int(doctor_id)),
                ("appointment_date", ">=", start),
                ("appointment_date", "<", end),
                ("state", "!=", "cancel"),
            ])
        }
        now = fields.Datetime.now()
        slots, cur_local = [], start_local
        while cur_local < end_local:
            cur_utc = cur_local.astimezone(pytz.utc).replace(tzinfo=None)
            if cur_utc not in taken and cur_utc > now:
                slots.append(cur_local.strftime("%H:%M"))
            cur_local += step
        return slots

    def action_confirm(self):
        self.write({"state": "confirmed"})

    def action_done(self):
        self.write({"state": "done"})

    def action_no_show(self):
        self.write({"state": "no_show"})

    def action_cancel(self):
        self.write({"state": "cancel"})
