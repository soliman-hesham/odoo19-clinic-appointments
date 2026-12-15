# Clinic Booking for Odoo 19 (clinic_booking)

Online appointment booking for a multi-branch clinic: branches, services and doctors, a public
booking page a patient can use without an account, appointments that cannot double-book a doctor, and
a reception list plus day calendar to run the desk from.

![The public booking page](docs/screenshots/01-booking-form.png)

**Odoo 19.0 Community** · depends on `base`, `mail`, `portal`, `website`, `product` · Licence LGPL-3 ·
interface in Arabic

## What it does

- **Branches** with working hours (14:00–22:00 by default) and a slot length (30 minutes), each with
  its own doctors.
- **Services** with duration and price, optionally linked to a product.
- **Doctors** with specialty, phone, the branches they work in and the services they offer.
- **A public booking page** at `/clinic/book`, no login needed: branch, service, doctor, date, time,
  patient name and phone. It creates the appointment with a running code (`SH-0001`) and shows a
  confirmation page.

  ![Booking confirmed](docs/screenshots/02-booking-confirmed.png)

- **No double booking.** The same doctor cannot hold two appointments at the same datetime; a
  cancelled appointment does not block the slot. The rule runs on create and on edit, so it also
  guards the public form.
- **Reception views.** A list of all appointments with branch, service, doctor, patient, phone and
  status, and a day calendar coloured per doctor.
- **States** — new, confirmed, attended, no-show, cancelled — with a chatter trail on every
  appointment.
- **Free-slot helper.** `available_slots(branch, doctor, date)` returns the open times for a doctor on
  a day (branch hours minus taken slots, skipping past times), and is exposed as a JSON route at
  `/clinic/slots`.

  ![Reception list](docs/screenshots/03-reception-list.png)

  ![Day calendar](docs/screenshots/04-day-calendar.png)

## Known limitations

Read these before you install it for a real clinic.

- **The interface is Arabic only.** The field labels, menus and statuses are Arabic strings in the
  source, not a translation file, so an English user still gets an Arabic back office.
- **The public page stores the time as typed, without a timezone conversion.** A patient in a +2
  timezone who books 18:00 will appear at 20:00 in the reception calendar. The confirmation page
  echoes back what the patient typed, so the mismatch is easy to miss. This is the most important
  thing to fix before production use.
- **There is no slot picker on the public page.** The patient types a time; a clash is refused, but
  the refusal comes back as an Odoo error page rather than a friendly message. The `/clinic/slots`
  route exists but the page does not use it yet.
- **No confirmations.** No email or SMS to the patient, no payment, no patient account.
- **Group assignment is manual.** Installing the module does not put your administrator in the clinic
  groups; add users to *Clinic Reception* or *Clinic Manager*.

## Install

```bash
git clone https://github.com/soliman-hesham/odoo19-clinic-appointments.git
cp -r odoo19-clinic-appointments/clinic_booking /path/to/your/custom-addons/
odoo-bin --addons-path=/path/to/odoo/addons,/path/to/your/custom-addons \
         -d your_db -i clinic_booking
```

Or put the folder in an addons path, restart Odoo, **Apps → Update Apps List**, install
**Clinic Booking**. The website app is installed as a dependency, which is what serves
`/clinic/book`.

## How it is built

| File | What it holds |
| --- | --- |
| `models/clinic.py` | `clinic.branch`, `clinic.service`, `clinic.doctor`, `clinic.appointment`, the overlap constraint, `available_slots()` and the state actions |
| `controllers/portal.py` | `/clinic/book` (page), `/clinic/slots` (JSON), `/clinic/book/submit` (POST) |
| `views/clinic_views.xml` | list, form, calendar and search views, actions and the *العيادات* menu |
| `views/portal_templates.xml` | the booking page and the confirmation page |
| `security/` | the two clinic groups and their access rules |
| `data/clinic_data.xml` | three branches, three services and one doctor to start from |

The overlap rule is a `@api.constrains` on doctor, datetime and state, so it applies to every path
that writes an appointment, including the public controller.

## Testing status

There are no automated tests in the module. It was installed on a fresh Odoo 19.0 Community database
and exercised by hand: the public page booked an appointment, the reception list showed it, and the
day calendar rendered the day's appointments. The four screenshots above are from that run, with demo
data (fictional patients, EGP prices).

## Licence

LGPL-3. See `LICENSE`.

---

## بالعربي

موديول **حجز مواعيد العيادات** على Odoo 19: فروع، خدمات، أطباء، صفحة حجز أونلاين للعميل من غير
تسجيل دخول، منع تعارض المواعيد لكل طبيب، وقائمة استقبال + تقويم يومي.

**اللي بيعمله:** الفروع بمواعيد عمل ومدة الميعاد، الخدمات بأسعارها ومدتها، الأطباء بفروعهم وخدماتهم،
صفحة `/clinic/book` بيحجز منها المريض (فرع، خدمة، طبيب، يوم، ساعة، اسم، موبايل) وبتطلع له صفحة تأكيد
بكود الحجز، ومنع إن نفس الطبيب يبقى عنده ميعادين في نفس الوقت (الميعاد الملغي مش بيحجز الوقت)،
وحالات: جديد / مؤكد / حضر / لم يحضر / ملغي مع سجل في الـ chatter.

**قبل ما تستخدمه في عيادة حقيقية، اعرف:**

- الواجهة عربي بالكامل (النصوص مكتوبة عربي في الكود، مش ملف ترجمة).
- **الوقت اللي المريض بيكتبه بيتخزن زي ما هو من غير تحويل للمنطقة الزمنية**، فميعاد 6 مساءً ممكن يظهر
  في الاستقبال 8 مساءً. ده أهم حاجة تتظبط قبل التشغيل.
- مفيش اختيار مواعيد فاضية في صفحة الحجز، المريض بيكتب الساعة بنفسه، ولو حصل تعارض بيطلع خطأ من أودو
  مش رسالة ودية.
- مفيش رسائل تأكيد (إيميل أو SMS)، ولا دفع، ولا حساب للمريض.
- بعد التركيب لازم تضيف المستخدمين لمجموعة الاستقبال أو مدير العيادة بنفسك.

**التركيب:** انسخ فولدر `clinic_booking` في مسار الـ addons، حدّث قائمة التطبيقات، وثبّت
*Clinic Booking*. محتاج تطبيق website (بيتثبت معاه). الترخيص LGPL-3.
