"""Building the tentative course schedule PDF."""

import io
from datetime import timedelta

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from core.models import Course


def working_days(start_date, end_date):

    count = 0

    current = start_date

    while current <= end_date:

        if current.weekday() != 6:
            count += 1

        current += timedelta(days=1)

    return count


def build_schedule_pdf():
    """Render the tentative course schedule and return it as PDF bytes."""

    order = {
        'OC': 1,
        'RC-I': 2,
        'RC-II': 3,
        'SC': 4,
        'NEP': 5,
    }

    course_type_names = {
        'OC': 'ORIENTATION COURSES',
        'RC-I': 'REFRESHER COURSES',
        'RC-II': 'INTER/MULTI DISCIPLINARY REFRESHER COURSES',
        'SC': 'SHORT TERM COURSES',
        'NEP': 'NEP COURSES',
    }

    courses = Course.objects.filter(
        is_visible=True
    )

    courses = sorted(
        courses,
        key=lambda course: (
            order.get(course.course_code, 99),
            course.start_date
        )
    )

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20,
        leftMargin=20,
        topMargin=25,
        bottomMargin=25
    )

    styles = getSampleStyleSheet()

    title_style = styles['Title']
    title_style.alignment = 1

    normal_style = styles['BodyText']
    normal_style.fontSize = 8
    normal_style.leading = 10

    elements = []

    elements.append(Paragraph(
        "<b>UGC - HUMAN RESOURCE DEVELOPMENT CENTRE</b>",
        title_style
    ))

    elements.append(Paragraph(
        "<b>BANARAS HINDU UNIVERSITY, VARANASI - 221005</b>",
        title_style
    ))

    elements.append(Spacer(1, 18))

    elements.append(Paragraph(
        "<b>TENTATIVE SCHEDULE</b>",
        title_style
    ))

    elements.append(Spacer(1, 18))

    data = [
        [
            'S.No.',
            'Course Name',
            'Dates',
            'Working Days',
            'Mode'
        ]
    ]

    serial = 1
    current_type = None
    heading_rows = []

    for course in courses:

        if current_type != course.course_code:

            current_type = course.course_code

            heading_rows.append(len(data))

            data.append([
                course_type_names.get(course.course_code, course.course_code),
                '',
                '',
                '',
                ''
            ])

        date_text = (
            f"{course.start_date.strftime('%d-%m-%Y')} "
            f"to {course.end_date.strftime('%d-%m-%Y')}"
        )

        data.append([
            str(serial),
            Paragraph(
                f"<b>{course.course_code} :</b> {course.title}",
                normal_style
            ),
            date_text,
            str(working_days(course.start_date, course.end_date)),
            Paragraph(
                f"<b>{course.mode}</b>",
                normal_style
            )
        ])

        serial += 1

    table = Table(
        data,
        colWidths=[35, 310, 100, 60, 50],
        repeatRows=1
    )

    style_commands = [

        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 0.8, colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),

    ]

    for row_index in heading_rows:

        style_commands.extend([

            ('SPAN', (0, row_index), (-1, row_index)),
            ('BACKGROUND', (0, row_index), (-1, row_index), colors.whitesmoke),
            ('FONTNAME', (0, row_index), (-1, row_index), 'Helvetica-Bold'),
            ('FONTSIZE', (0, row_index), (-1, row_index), 9),
            ('ALIGN', (0, row_index), (-1, row_index), 'CENTER'),
            ('TEXTCOLOR', (0, row_index), (-1, row_index), colors.black),

        ])

    table.setStyle(TableStyle(style_commands))

    elements.append(table)

    doc.build(elements)

    return buffer.getvalue()
