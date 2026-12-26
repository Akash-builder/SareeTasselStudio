
from django.urls import path
from . import views

app_name = 'design_requests'

urlpatterns = [
    path(
        'create/',
        views.create_design_request,
        name='create_request'
    ),

    path(
        'my-requests/',
        views.my_requests,
        name='my_requests'
    ),

    path(
        '<int:pk>/',
        views.request_detail,
        name='request_detail'
    ),
]
