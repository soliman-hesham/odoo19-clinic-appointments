# -*- coding: utf-8 -*-
import re
from datetime import datetime

from odoo import fields
from odoo.tests import HttpCase, tagged


@tagged("post_install", "-at_install")
class TestPortalBookingTime(HttpCase):
    """A booking made on the public page must land at the time the patient chose, in the
    clinic's timezone, and show the same time on the reception calendar."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env.company.partner_id.tz = "Africa/Cairo"
        cls.branch = cls.env["clinic.branch"].create({
            "name": "Test branch", "working_hour_from": 14.0, "working_hour_to": 22.0, "slot_minutes": 30,
        })
        cls.service = cls.env["clinic.service"].create({
            "name": "Test service", "duration_minutes": 30, "price": 150.0,
        })
        cls.doctor = cls.env["clinic.doctor"].create({
            "name": "Test doctor", "branch_ids": [(6, 0, cls.branch.ids)],
        })

    def _book(self, date, time, name):
        page = self.url_open("/clinic/book")
        token = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', page.text).group(1)
        return self.url_open("/clinic/book/submit", data={
            "csrf_token": token,
            "branch_id": self.branch.id,
            "service_id": self.service.id,
            "doctor_id": self.doctor.id,
            "date": date,
            "time": time,
            "patient_name": name,
            "phone": "01000000000",
        })

    def test_1800_booking_is_stored_as_1600_utc_and_shows_1800(self):
        self._book("2030-01-15", "18:00", "Timezone Patient")
        appt = self.env["clinic.appointment"].search([("patient_name", "=", "Timezone Patient")], limit=1)
        self.assertTrue(appt, "the booking was not created")
        # stored in UTC: 18:00 Cairo (UTC+2 in January) is 16:00 UTC
        self.assertEqual(appt.appointment_date, datetime(2030, 1, 15, 16, 0))
        # and the reception sees the time the patient picked (this is how the web client
        # renders a datetime: context_timestamp with the user's timezone)
        shown = fields.Datetime.context_timestamp(
            appt.with_context(tz="Africa/Cairo"), appt.appointment_date)
        self.assertEqual(shown.strftime("%H:%M"), "18:00")

    def test_available_slots_are_in_clinic_time(self):
        slots = self.env["clinic.appointment"].available_slots(
            self.branch.id, self.doctor.id, "2030-01-15")
        self.assertIn("18:00", slots)
        self.assertEqual(slots[0], "14:00")
        self.assertEqual(slots[-1], "21:30")

    def test_booked_slot_disappears_from_the_free_slots(self):
        self._book("2030-01-16", "18:00", "Slot Patient")
        slots = self.env["clinic.appointment"].available_slots(
            self.branch.id, self.doctor.id, "2030-01-16")
        self.assertNotIn("18:00", slots)
        self.assertIn("18:30", slots)
