"""Building certificates (PowerPoint template + QR code -> PDF)."""

import tempfile
from pathlib import Path

import qrcode
from django.conf import settings
from django.urls import reverse
from pptx import Presentation

from core.services.files import store_file
from core.services.libreoffice import convert_to_pdf


def generate_certificate_id(application):

    return f"CERT-{application.application_number}"


def replace_text_in_ppt(prs, replacements):

    for slide in prs.slides:

        for shape in slide.shapes:

            if shape.has_text_frame:

                text_frame = shape.text_frame

                for paragraph in text_frame.paragraphs:

                    full_text = ""

                    for run in paragraph.runs:
                        full_text += run.text

                    for key, value in replacements.items():

                        if key in full_text:
                            full_text = full_text.replace(key, str(value))

                    if full_text != paragraph.text:

                        for run in paragraph.runs:
                            run.text = ""

                        if paragraph.runs:
                            paragraph.runs[0].text = full_text
                        else:
                            paragraph.add_run().text = full_text


def replace_qr_in_shape(slide, shape, qr_path):

    if shape.has_text_frame and "{{QR_CODE}}" in shape.text:

        left = shape.left
        top = shape.top
        width = shape.width
        height = shape.height

        element = shape._element
        element.getparent().remove(element)

        slide.shapes.add_picture(
            qr_path,
            left,
            top,
            width,
            height
        )

        return True

    if hasattr(shape, "shapes"):

        for inner_shape in shape.shapes:

            if replace_qr_in_shape(slide, inner_shape, qr_path):
                return True

    return False


def replace_qr_placeholder(prs, qr_path):

    for slide in prs.slides:

        for shape in slide.shapes:

            if replace_qr_in_shape(slide, shape, qr_path):
                return


def build_verification_url(request, certificate_id):
    """Absolute URL of the public verification page, encoded in the QR code.

    Uses ``settings.SITE_URL`` when it is set, otherwise the URL the current
    request came in on.
    """
    path = reverse('verify_certificate', args=[certificate_id])

    if settings.SITE_URL:
        return settings.SITE_URL.rstrip('/') + path

    return request.build_absolute_uri(path)


def build_certificate_files(application, certificate, verification_url):
    """Create the certificate PDF and its QR code and attach both to ``certificate``."""

    pdf_name = f"{certificate.certificate_id}.pdf"
    pptx_name = f"{certificate.certificate_id}.pptx"
    qr_name = f"{certificate.certificate_id}.png"

    template_path = (
        Path(settings.BASE_DIR) / 'core' / 'templates_docs' / 'certificate_template.pptx'
    )

    participant_text = (
        f"{application.title} {application.full_name}, "
        f"{application.present_designation} from "
        f"{application.official_address}"
    )

    course_text = (
        f"{application.course.course_code}: {application.course.title}"
    )

    replacements = {
        '{{FULL_NAME}}': participant_text,
        '{{COURSE_NAME}}': course_text,
        '{{START_DATE}}': application.course.start_date.strftime('%d-%m-%Y'),
        '{{END_DATE}}': application.course.end_date.strftime('%d-%m-%Y'),
    }

    # Work in a temporary folder and let Django's storage place the final
    # files, so each certificate has exactly one PDF and one QR image.
    with tempfile.TemporaryDirectory() as workdir:
        qr_path = Path(workdir) / qr_name
        pptx_path = Path(workdir) / pptx_name

        qrcode.make(verification_url).save(str(qr_path))

        prs = Presentation(str(template_path))

        replace_text_in_ppt(prs, replacements)
        replace_qr_placeholder(prs, str(qr_path))

        prs.save(str(pptx_path))

        pdf_path = convert_to_pdf(pptx_path, workdir)

        store_file(certificate.qr_code, qr_name, qr_path, save=False)
        store_file(certificate.certificate_file, pdf_name, pdf_path, save=True)
