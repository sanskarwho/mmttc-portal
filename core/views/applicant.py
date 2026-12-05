"""Views for logged-in applicants: dashboard, application form and certificates."""

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from core.models import Applicant, Application, Certificate, Course, EarlierAttendedCourse
from core.services.applications import generate_application_files, generate_application_number


@login_required
def applicant_dashboard(request):

    if request.user.is_staff:

        return redirect('/admin-dashboard/')

    return render(request,
                  'applicant/applicant_dashboard.html')


@login_required
def my_applications(request):

    if request.user.is_staff:

        return redirect('/admin-dashboard/')

    applicant = Applicant.objects.get(user=request.user)

    applications = Application.objects.filter(
        applicant=applicant
    ).order_by('-application_date')

    return render(
        request,
        'applicant/my_applications.html',
        {
            'applications': applications
        }
    )


@login_required
def application_instructions(request):

    if request.user.is_staff:
        return redirect('/admin-dashboard/')

    return render(
        request,
        'applicant/application_instructions.html'
    )


@login_required
def apply_online(request):

    if request.user.is_staff:
        return redirect('/admin-dashboard/')

    applicant = Applicant.objects.get(user=request.user)

    courses = Course.objects.filter(
        is_visible=True,
        seat_status='Vacant'
    ).order_by('course_code', 'start_date')

    if request.method == 'POST':

        course = Course.objects.get(id=request.POST.get('course'))

        if Application.objects.filter(applicant=applicant, course=course).exists():

            return render(request,
                          'applicant/apply_online.html',
                          {
                              'courses': courses,
                              'error': 'You have already applied for this course.'
                          })

        application = Application.objects.create(

            applicant=applicant,
            course=course,

            title=request.POST.get('title'),
            full_name=request.POST.get('full_name'),
            category=request.POST.get('category'),
            is_pwd=True if request.POST.get('is_pwd') == 'YES' else False,
            aadhaar_number=request.POST.get('aadhaar_number'),
            photograph=request.FILES.get('photograph'),
            date_of_birth=request.POST.get('date_of_birth'),
            application_number=generate_application_number(),
            applicant_type=request.POST.get('applicant_type'),
            present_designation=request.POST.get('present_designation'),
            appointment_date=request.POST.get('appointment_date') or None,
            scale_of_pay=request.POST.get('scale_of_pay'),
            nature_of_appointment=request.POST.get('nature_of_appointment'),

            official_address=request.POST.get('official_address'),
            official_state=request.POST.get('official_state'),
            official_pin=request.POST.get('official_pin'),

            mailing_address=request.POST.get('mailing_address'),
            mailing_state=request.POST.get('mailing_state'),
            mailing_pin=request.POST.get('mailing_pin'),

            mobile_number=request.POST.get('mobile_number'),
            alternate_number=request.POST.get('alternate_number'),
            email=request.POST.get('email'),

            highest_qualification=request.POST.get('highest_qualification'),
            qualification_status=request.POST.get('qualification_status'),
            subject_specialization=request.POST.get('subject_specialization'),

            accommodation_required=True if request.POST.get('accommodation_required') == 'YES' else False,

            status='Submitted'
        )

        for i in range(1, 5):

            course_name = request.POST.get(f'earlier_course_name_{i}')
            month_year = request.POST.get(f'completion_month_year_{i}')
            center_name = request.POST.get(f'center_name_{i}')

            if course_name or month_year or center_name:

                EarlierAttendedCourse.objects.create(
                    application=application,
                    course_name=course_name,
                    completion_month_year=month_year,
                    center_name=center_name
                )
        generate_application_files(application)

        return redirect(
            f'/success/?message=Application submitted successfully&application_id={application.id}')

    return render(request,
                  'applicant/apply_online.html',
                  {'courses': courses})


@login_required
def reupload_form(request):

    if request.user.is_staff:
        return redirect('/admin-dashboard/')

    applicant = Applicant.objects.get(user=request.user)

    applications = Application.objects.filter(
        applicant=applicant
    ).order_by('-application_date')

    if request.method == 'POST':

        application_id = request.POST.get('application_id')

        application = Application.objects.get(
            id=application_id,
            applicant=applicant
        )

        if application.signed_form:

            return redirect(
                '/success/?message=Signed form has already been uploaded for this application.'
            )

        application.signed_form = request.FILES.get('signed_form')

        application.status = 'Signed Form Uploaded'

        application.save()

        return redirect(
            '/success/?message=Signed form uploaded successfully.'
        )

    return render(
        request,
        'applicant/reupload_form.html',
        {
            'applications': applications
        }
    )


@login_required
def application_status(request):

    if request.user.is_staff:
        return redirect('/admin-dashboard/')

    applicant = Applicant.objects.get(user=request.user)

    applications = Application.objects.filter(
        applicant=applicant
    ).order_by('-application_date')

    search = request.GET.get('search')

    if search:

        applications = applications.filter(
            application_number=search
        )

    return render(
        request,
        'applicant/application_status.html',
        {
            'applications': applications,
            'search': search,
        }
    )


@login_required
def certificates(request):

    if request.user.is_staff:
        return redirect('/admin-dashboard/')

    applicant = Applicant.objects.get(user=request.user)

    certificates = Certificate.objects.filter(
        application__applicant=applicant
    ).order_by('-generated_at')

    return render(
        request,
        'applicant/certificates.html',
        {
            'certificates': certificates
        }
    )
