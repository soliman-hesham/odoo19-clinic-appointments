# -*- coding: utf-8 -*-
from datetime import datetime

from odoo import http, fields
from odoo.http import request


class ClinicBooking(http.Controller):

    @http.route("/clinic/book", type="http", auth="public", website=True, sitemap=True)
    def booking_page(self, **kw):
        branches = request.env["clinic.branch"].sudo().search([("active", "=", True)])
        services = request.env["clinic.service"].sudo().search([("active", "=", True)])
        doctors = request.env["clinic.doctor"].sudo().search([("active", "=", True)])
        return request.render("clinic_booking.booking_page", {
            "branches": branches,
            "services": services,
            "doctors": doctors,
            "today": fields.Date.today().strftime("%Y-%m-%d"),
        })

    @http.route("/clinic/slots", type="json", auth="public", website=True)
    def slots(self, branch_id, doctor_id, date):
        slots = request.env["clinic.appointment"].sudo().available_slots(branch_id, doctor_id, date)
        return {"slots": slots}

    @http.route("/clinic/book/submit", type="http", auth="public", website=True, methods=["POST"])
    def booking_submit(self, **post):
        date = post.get("date")
        time = post.get("time")
        dt = datetime.strptime("%s %s" % (date, time), "%Y-%m-%d %H:%M")
        appt = request.env["clinic.appointment"].sudo().create({
            "patient_name": post.get("patient_name"),
            "phone": post.get("phone"),
            "branch_id": int(post.get("branch_id")),
            "service_id": int(post.get("service_id")),
            "doctor_id": int(post.get("doctor_id")),
            "appointment_date": dt,
            "state": "confirmed",
        })
        return request.render("clinic_booking.booking_done", {"appointment": appt})
