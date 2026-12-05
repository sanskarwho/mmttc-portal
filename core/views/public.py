"""Views that anyone can open: home, login, registration, courses, contact and staff pages."""

from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.shortcuts import redirect, render

from core.models import Applicant, Application, Certificate, ContactMessage, Course, CourseSchedule


def home(request):

    schedule = CourseSchedule.objects.first()

    return render(
        request,
        'public/index.html',
        {
            'schedule': schedule
        }
    )


def login_page(request):

    if request.method == 'POST':

        username = request.POST.get('username')

        password = request.POST.get('password')

        user = authenticate(username=username,
                            password=password)

        if user is not None:

            login(request, user)

            if user.is_staff:

                return redirect('/admin-dashboard/')

            else:

                return redirect('/dashboard/')

    return render(request,
                  'public/login.html')


def register_page(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():

            return render(request,
                          'public/register.html',
                          {
                              'error': 'Username already exists. Please choose another username.'
                          })
        
        if User.objects.filter(email=email).exists():

            return render(request,
                        'public/register.html',
                        {
                            'error': 'Email already registered.'
                        })

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        Applicant.objects.create(
            user=user,
            phone='',
            institution='',
            designation='',
            state=''
        )

        return redirect('/login/')

    return render(request,
                  'public/register.html')


def courses(request):

    all_courses = Course.objects.all()

    return render(request,
                  'public/courses.html',
                  {'courses': all_courses})


def contact_us(request):

    if request.method == 'POST':

        name = request.POST.get('name')

        email = request.POST.get('email')

        subject = request.POST.get('subject')

        message = request.POST.get('message')

        ContactMessage.objects.create(
            name=name,
            email=email,
            subject=subject,
            message=message
        )

        return render(
            request,
            'public/contact_us.html',
            {'success': True}
        )

    return render(
        request,
        'public/contact_us.html'
    )


def success_page(request):

    message = request.GET.get(
        'message',
        'Operation completed successfully.'
    )

    application_id = request.GET.get('application_id')

    application = None

    if application_id:

        application = Application.objects.get(id=application_id)

    return render(
        request,
        'public/success.html',
        {
            'message': message,
            'application': application
        }
    )


def verify_certificate(request, certificate_id):

    certificate = Certificate.objects.filter(
        certificate_id=certificate_id
    ).first()

    return render(
        request,
        'public/verify_certificate.html',
        {
            'certificate': certificate
        }
    )


def teaching_staff(request):

    return render(
        request,
        'public/teaching_staff.html',
        {
            'title': 'Teaching Staff'
        }
    )


def non_teaching_staff(request):

    return render(
        request,
        'public/non_teaching_staff.html',
        {
            'title': 'Non Teaching Staff'
        }
    )
