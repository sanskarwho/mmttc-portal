"""Static information pages.

The HTML for each page lives in ``templates/pages/<name>.html`` and is shown
inside the shared ``public/info_page.html`` layout.
"""

from django.shortcuts import render
from django.template.loader import render_to_string


def _info_page(name, title):
    template_name = f'pages/{name}.html'

    def view(request):
        return render(
            request,
            'public/info_page.html',
            {
                'title': title,
                'content': render_to_string(template_name),
            },
        )

    view.__name__ = name
    view.__qualname__ = name
    view.__doc__ = f'{title} page.'
    return view


objective = _info_page('objective', 'Objective')
philosophy = _info_page('philosophy', 'Philosophy')
functions = _info_page('functions', 'Functions')
responsibility = _info_page('responsibility', 'Responsibility')
isro_edusat = _info_page('isro_edusat', 'ISRO-EDUSAT Centre')
facilities = _info_page('facilities', 'Facilities')
programme_courses = _info_page('programme_courses', 'Courses')
curriculum = _info_page('curriculum', 'Curriculum')
course_coordinator = _info_page('course_coordinator', 'Course Coordinator')
activities = _info_page('activities', 'Activities')
terms_conditions = _info_page('terms_conditions', 'Terms and Conditions')
evaluation_participants = _info_page('evaluation_participants', 'Evaluation of Participants')
resource_persons = _info_page('resource_persons', 'Resource Persons')
gallery = _info_page('gallery', 'Gallery')
