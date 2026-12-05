"""Helpers for storing generated files through Django's storage."""

from django.core.files import File
from django.core.files.base import ContentFile


def store_file(field_file, name, path, save=True):
    """Replace the file held by a FileField with the file at ``path``.

    A previously stored file is deleted first, so regenerating a document never
    leaves behind orphaned copies or ``name_AbC123.ext`` duplicates.
    """
    if field_file:
        field_file.delete(save=False)
    with open(path, 'rb') as handle:
        field_file.save(name, File(handle), save=save)


def store_content(field_file, name, content, save=True):
    """Same as ``store_file``, but for bytes held in memory."""
    if field_file:
        field_file.delete(save=False)
    field_file.save(name, ContentFile(content), save=save)
