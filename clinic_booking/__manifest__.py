# -*- coding: utf-8 -*-
{
    "name": "Clinic Booking — حجز مواعيد العيادات",
    "version": "19.0.1.0.0",
    "category": "Services/Healthcare",
    "summary": "حجز مواعيد أونلاين متعدد الفروع للعيادات والمستشفيات",
    "description": """
نظام حجز مواعيد للعيادات متعددة الفروع على Odoo 19 Community:
- فروع، خدمات، أطباء
- صفحة حجز أونلاين للعميل (Portal)
- مواعيد مع منع التعارض لكل طبيب
- لوحة استقبال بالتقويم + إشعارات
    """,
    "depends": ["base", "mail", "portal", "website", "product"],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "data/clinic_data.xml",
        "views/clinic_views.xml",
        "views/portal_templates.xml",
    ],
    "installable": True,
    "application": True,
    "license": "LGPL-3",
}
