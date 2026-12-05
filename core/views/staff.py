"""Views for staff: courses, application verification, certificates and reports."""

import csv

from django.contrib.auth.decorators import login_required
from django.db import models
from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import redirect, render

from core.models import Application, Certificate, ContactMessage, Course, CourseSchedule
from core.services.certificates import build_certificate_files, build_verification_url, generate_certificate_id
from core.services.files import store_content
from core.services.schedule import build_schedule_pdf


@login_required
def admin_dashboard(request):

    if not request.user.is_staff:

        return render(request,'public/access_denied.html')

    return render(request,
                  'admin_panel/admin_dashboard.html')


@login_required
def create_course(request):

    if not request.user.is_staff:

        return redirect('/dashboard/')

    if request.method == 'POST':

        title = request.POST.get('title')

        course_type = request.POST.get('course_type')

        course_code_map = {
            'Orientation Courses': 'OC',
            'Refresher Courses': 'RC-I',
            'Inter/Multi Disciplinary Refresher Courses': 'RC-II', 
            'Short Term Courses': 'SC', 
            'NEP': 'NEP', 
            }

        course_code = course_code_map.get(course_type, 'GEN')

        mode = request.POST.get('mode')

        start_date = request.POST.get('start_date')

        end_date = request.POST.get('end_date')

        Course.objects.create(

            title=title,

            course_type=course_type,

            course_code=course_code,

            mode=mode,

            start_date=start_date,

            end_date=end_date,

        )

        return redirect('/success/?message=Course created successfully')
    
    return render(
        request,
        'admin_panel/create_course.html'
    )


@login_required
def manage_courses(request):

    if not request.user.is_staff:

        return redirect('/dashboard/')

    courses = Course.objects.all()

    return render(request,
                  'admin_panel/manage_courses.html',
                  {'courses': courses})


@login_required
def edit_course(request, id):

    if not request.user.is_staff:

        return redirect('/dashboard/')

    course = Course.objects.get(id=id)

    if request.method == 'POST':

        course.title = request.POST.get('title')

        course_type = request.POST.get('course_type')

        course_code_map = {
            'Orientation Courses': 'OC',
            'Refresher Courses': 'RC-I',
            'Inter/Multi Disciplinary Refresher Courses': 'RC-II', 
            'Short Term Courses': 'SC', 
            'NEP': 'NEP', 
            }


        course.course_type = request.POST.get('course_type')

        course.course_code = course_code_map.get(course_type, 'GEN')

        course.start_date = request.POST.get('start_date')

        course.end_date = request.POST.get('end_date')

        course.mode = request.POST.get('mode')

        course.seat_status = request.POST.get('seat_status')

        course.is_visible = True if request.POST.get('is_visible') == 'true' else False

        course.save()

        return redirect('/success/?message=Course updated successfully')
    return render(request,
                  'admin_panel/edit_course.html',
                  {'course': course})


@login_required
def delete_course(request, id):

    if not request.user.is_staff:

        return redirect('/dashboard/')

    course = Course.objects.get(id=id)

    course.delete()

    return redirect('/success/?message=Course deleted successfully')


@login_required
def update_course_status(request, id):

    if not request.user.is_staff:
        return redirect('/dashboard/')

    course = Course.objects.get(id=id)

    if request.method == 'POST':

        course.seat_status = request.POST.get('seat_status')

        course.is_visible = True if request.POST.get('is_visible') == 'true' else False

        course.save()

        return redirect('/success/?message=Course status updated successfully')


@login_required
def mark_course_full(request, id):

    course = Course.objects.get(id=id)

    course.seat_status = 'Full'

    course.save()

    return redirect('/manage-courses/')


@login_required
def mark_course_vacant(request, id):

    course = Course.objects.get(id=id)

    course.seat_status = 'Vacant'

    course.save()

    return redirect('/manage-courses/')


@login_required
def hide_course(request, id):

    course = Course.objects.get(id=id)

    course.is_visible = False

    course.save()

    return redirect('/manage-courses/')


@login_required
def show_course(request, id):

    course = Course.objects.get(id=id)

    course.is_visible = True

    course.save()

    return redirect('/manage-courses/')


@login_required
def generate_schedule_pdf(request):

    if not request.user.is_staff:
        return redirect('/dashboard/')

    schedule, created = CourseSchedule.objects.get_or_create(id=1)

    store_content(
        schedule.pdf_file,
        'tentative_schedule.pdf',
        build_schedule_pdf(),
        save=True
    )

    return redirect('/success/?message=Tentative schedule PDF generated successfully')


@login_required
def view_applications(request):

    if not request.user.is_staff:

        return redirect('/dashboard/')

    applications = Application.objects.all()

    return render(request,
                  'admin_panel/view_applications.html',
                  {'applications': applications})


@login_required
def view_all_applications(request):

    if not request.user.is_staff:
        return redirect('/dashboard/')

    applications = Application.objects.all().order_by('-application_date')

    institution = request.GET.get('institution')
    state = request.GET.get('state')
    category = request.GET.get('category')
    status = request.GET.get('status')

    if institution:
        applications = applications.filter(
            official_address__icontains=institution
        )

    if state:
        applications = applications.filter(
            official_state=state
        )

    if category:
        applications = applications.filter(
            category=category
        )

    if status:
        applications = applications.filter(
            status=status
        )

    return render(
        request,
        'admin_panel/view_all_applications.html',
        {
            'applications': applications,
            'institution': institution,
            'state': state,
            'category': category,
            'status': status,
        }
    )


@login_required
def verify_applications(request):

    if not request.user.is_staff:
        return redirect('/dashboard/')

    applications = Application.objects.filter(
        signed_form__isnull=False
    ).exclude(
        signed_form=''
    ).order_by('-application_date')

    institution = request.GET.get('institution')
    state = request.GET.get('state')
    category = request.GET.get('category')
    status = request.GET.get('status')

    if institution:
        applications = applications.filter(
            official_address__icontains=institution
        )

    if state:
        applications = applications.filter(
            official_state=state
        )

    if category:
        applications = applications.filter(
            category=category
        )

    if status:
        applications = applications.filter(
            status=status
        )

    return render(
        request,
        'admin_panel/verify_applications.html',
        {
            'applications': applications,
            'institution': institution,
            'state': state,
            'category': category,
            'status': status,
        }
    )


@login_required
def application_details(request, id):

    if not request.user.is_staff:
        return redirect('/dashboard/')

    application = Application.objects.get(
        id=id
    )

    if request.method == 'POST':

        application.status = request.POST.get(
            'status'
        )

        application.remarks = request.POST.get(
            'remarks'
        )

        application.save()

        return redirect(
            '/success/?message=Application updated successfully'
        )

    return render(
        request,
        'admin_panel/application_details.html',
        {
            'application': application
        }
    )


@login_required
def approve_application(request, id):

    if not request.user.is_staff:
        return redirect('/dashboard/')

    application = Application.objects.get(id=id)

    application.status = 'Approved'
    application.remarks = 'Application approved after verification.'
    application.save()

    return redirect('/verify-applications/')


@login_required
def reject_application(request, id):

    if not request.user.is_staff:
        return redirect('/dashboard/')

    application = Application.objects.get(id=id)

    application.status = 'Rejected'
    application.remarks = 'Application rejected after verification.'
    application.save()

    return redirect('/verify-applications/')


@login_required
def generate_certificates(request):

    if not request.user.is_staff:
        return redirect('/dashboard/')

    applications = Application.objects.filter(
        status='Completed'
    ).order_by('course__end_date', 'full_name')

    return render(
        request,
        'admin_panel/generate_certificates.html',
        {
            'applications': applications
        }
    )


@login_required
def generate_certificate(request, id):

    if not request.user.is_staff:
        return redirect('/dashboard/')

    application = Application.objects.get(id=id)

    if application.status != 'Completed':
        return redirect('/generate-certificates/')

    certificate, created = Certificate.objects.get_or_create(
        application=application,
        defaults={
            'certificate_id': generate_certificate_id(application)
        }
    )

    verification_url = build_verification_url(request, certificate.certificate_id)

    build_certificate_files(application, certificate, verification_url)

    return redirect('/generate-certificates/')


@login_required
def view_messages(request):

    if not request.user.is_staff:

        return redirect('/dashboard/')

    messages = ContactMessage.objects.all().order_by('-created_at')

    return render(
        request,
        'admin_panel/view_messages.html',
        {
            'messages': messages
        }
    )


@login_required
def reports(request):

    if not request.user.is_staff:
        return redirect('/dashboard/')

    applications = Application.objects.all().order_by('-application_date')

    institution = request.GET.get('institution')
    state = request.GET.get('state')
    category = request.GET.get('category')
    status = request.GET.get('status')

    if institution:
        applications = applications.filter(
            official_address__icontains=institution
        )

    if state:
        applications = applications.filter(
            official_state=state
        )

    if category:
        applications = applications.filter(
            category=category
        )

    if status:
        applications = applications.filter(
            status=status
        )

    total_applications = applications.count()

    approved_applications = applications.filter(
        status='Approved'
    )

    rejected_applications = applications.filter(
        status='Rejected'
    )

    course_stats = Course.objects.annotate(
        total_applications=Count(
            'application',
            filter=models.Q(application__in=applications)
        )
    )

    seat_status = Course.objects.all().order_by(
        'course_code',
        'title'
    )

    context = {
        'total_applications': total_applications,
        'approved_applications': approved_applications,
        'rejected_applications': rejected_applications,
        'course_stats': course_stats,
        'seat_status': seat_status,

        'institution': institution,
        'state': state,
        'category': category,
        'status': status,
    }

    return render(
        request,
        'admin_panel/reports.html',
        context
    )


@login_required
def export_applications_csv(request):

    if not request.user.is_staff:
        return redirect('/dashboard/')

    response = HttpResponse(content_type='text/csv')

    response['Content-Disposition'] = 'attachment; filename="applications_report.csv"'

    writer = csv.writer(response)

    writer.writerow([
        'Application No.',
        'Name',
        'Course',
        'Institution',
        'State',
        'Category',
        'Status'
    ])

    applications = Application.objects.all().order_by('-application_date')

    institution = request.GET.get('institution')
    state = request.GET.get('state')
    category = request.GET.get('category')
    status = request.GET.get('status')

    if institution:
        applications = applications.filter(
            official_address__icontains=institution
        )

    if state:
        applications = applications.filter(
            official_state=state
        )

    if category:
        applications = applications.filter(
            category=category
        )

    if status:
        applications = applications.filter(
            status=status
        )

    for application in applications:

        writer.writerow([
            application.application_number,
            application.full_name,
            application.course.title,
            application.official_address,
            application.official_state,
            application.category,
            application.status,
        ])

    return response
