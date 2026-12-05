"""PDF conversion with headless LibreOffice."""

import subprocess
from pathlib import Path

from django.conf import settings


def convert_to_pdf(source_path, output_dir):
    """Convert a Word/PowerPoint file to PDF and return the path of the PDF.

    The LibreOffice binary comes from ``settings.LIBREOFFICE_PATH``.
    """
    subprocess.run(
        [
            settings.LIBREOFFICE_PATH,
            '--headless',
            '--convert-to',
            'pdf',
            '--outdir',
            str(output_dir),
            str(source_path),
        ],
        check=True,
        timeout=180,
    )
    return Path(output_dir) / (Path(source_path).stem + '.pdf')
