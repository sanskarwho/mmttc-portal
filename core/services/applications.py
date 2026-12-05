"""Building the printable application form (Word template -> PDF)."""

import tempfile
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.utils import timezone
from docx import Document
from docx.shared import Inches

from core.models import Application
from core.services.files import store_file
from core.services.libreoffice import convert_to_pdf


def generate_application_number():

    today = datetime.now().strftime('%y%m%d')

    count = Application.objects.count() + 1

    return f"BH{today}{count:04d}"


def replace_text_in_paragraphs(paragraphs, replacements):

    for paragraph in paragraphs:

        full_text = paragraph.text

        for key, value in replacements.items():

            if key in full_text:

                full_text = full_text.replace(key, str(value))

                for run in paragraph.runs:
                    run.text = ""

                if paragraph.runs:
                    paragraph.runs[0].text = full_text
                    paragraph.runs[0].bold = True
                else:
                    run = paragraph.add_run(full_text)
                    run.bold = True


def replace_text_in_tables(tables, replacements):

    for table in tables:

        for row in table.rows:

            for cell in row.cells:

                replace_text_in_paragraphs(
                    cell.paragraphs,
                    replacements
                )

                replace_text_in_tables(
                    cell.tables,
                    replacements
                )


def replace_text_in_doc(doc, replacements):

    replace_text_in_paragraphs(
        doc.paragraphs,
        replacements
    )

    replace_text_in_tables(
        doc.tables,
        replacements
    )

    for section in doc.sections:

        replace_text_in_paragraphs(
            section.header.paragraphs,
            replacements
        )

        replace_text_in_tables(
            section.header.tables,
            replacements
        )

        replace_text_in_paragraphs(
            section.footer.paragraphs,
            replacements
        )

        replace_text_in_tables(
            section.footer.tables,
            replacements
        )


def replace_photo_placeholder(doc, application):

    if not application.photograph:
        return

    photo_path = application.photograph.path

    for paragraph in doc.paragraphs:

        if '{{PHOTO}}' in paragraph.text:

            paragraph.clear()

            run = paragraph.add_run()

            run.add_picture(photo_path, width=Inches(1.2), height=Inches(1.4))

            return

    for table in doc.tables:

        for row in table.rows:

            for cell in row.cells:

                for paragraph in cell.paragraphs:

                    if '{{PHOTO}}' in paragraph.text:

                        paragraph.clear()

                        run = paragraph.add_run()

                        run.add_picture(photo_path, width=Inches(1.2), height=Inches(1.4))

                        return


def generate_application_files(application):
    """Fill in the Word template for ``application`` and attach the DOCX and PDF to it."""

    course_name = (
        f"{application.course.course_code}: {application.course.title} "
        f"({application.course.mode} Mode, "
        f"{application.course.start_date.strftime('%B %d')} - "
        f"{application.course.end_date.strftime('%B %d, %Y')})"
    )

    earlier_courses = list(application.earlier_courses.all())

    replacements = {
        '{{PRINT_DATETIME}}': timezone.localtime(timezone.now()).strftime('%d-%m-%Y %I:%M %p'),
        '{{APPLICATION_NUMBER}}': application.application_number or '',
        '{{COURSE_NAME}}': course_name,
        '{{FULL_NAME}}': f"{application.title} {application.full_name}",
        '{{AADHAAR}}': application.aadhaar_number or '',
        '{{DOB}}': str(application.date_of_birth) if application.date_of_birth else '',
        '{{PRESENT_DESIG}}': application.present_designation or '',
        '{{APP_DATE}}': str(application.appointment_date) if application.appointment_date else '',
        '{{PAY_SCALE}}': application.scale_of_pay or '',
        '{{CATEGORY}}': application.category or '',
        '{{PWD}}': 'YES' if application.is_pwd else 'NO',
        '{{INST_ADDR}}': application.official_address or '',
        '{{STATE1}}': application.official_state or '',
        '{{PIN1}}': application.official_pin or '',
        '{{MAIL_ADDR}}': application.mailing_address or '',
        '{{STATE2}}': application.mailing_state or '',
        '{{PIN2}}': application.mailing_pin or '',
        '{{MOBILE}}': application.mobile_number or '',
        '{{ALT}}': application.alternate_number or '',
        '{{EMAIL}}': application.email or '',
        '{{H_QUAL}}': application.highest_qualification or '',
        '{{QUAL_S}}': application.qualification_status or '',
        '{{SUBJECT}}': application.subject_specialization or '',
        '{{ACC}}': 'YES' if application.accommodation_required else 'NO',
    }

    for i in range(1, 5):
        if i <= len(earlier_courses):
            earlier = earlier_courses[i - 1]
            replacements[f'{{{{COURSE{i}}}}}'] = earlier.course_name or ''
            replacements[f'{{{{DATE{i}}}}}'] = earlier.completion_month_year or ''
            replacements[f'{{{{CENTER{i}}}}}'] = earlier.center_name or ''
        else:
            replacements[f'{{{{COURSE{i}}}}}'] = ''
            replacements[f'{{{{DATE{i}}}}}'] = ''
            replacements[f'{{{{CENTER{i}}}}}'] = ''

    template_path = (
        Path(settings.BASE_DIR) / 'core' / 'templates_docs' / 'Print_Application.docx'
    )

    doc = Document(str(template_path))

    replace_text_in_doc(doc, replacements)
    replace_photo_placeholder(doc, application)

    docx_name = f"{application.application_number}.docx"
    pdf_name = f"{application.application_number}.pdf"

    # Work in a temporary folder and let Django's storage place the final
    # files, so every application ends up with exactly one DOCX and one PDF.
    with tempfile.TemporaryDirectory() as workdir:
        docx_path = Path(workdir) / docx_name
        doc.save(str(docx_path))
        pdf_path = convert_to_pdf(docx_path, workdir)

        store_file(application.generated_application_docx, docx_name, docx_path, save=False)
        store_file(application.generated_application_pdf, pdf_name, pdf_path, save=True)
