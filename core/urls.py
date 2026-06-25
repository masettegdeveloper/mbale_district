from django.urls import path
from . import views

urlpatterns = [
    path('',           views.home,            name='home'),
    path('login/',     views.login_view,       name='login'),
    path('logout/',    views.logout_view,      name='logout'),
    path('dashboard/', views.dashboard,        name='dashboard'),
    path('leaders/',   views.leaders,          name='leaders'),
    path('leaders/<int:pk>/', views.leader_detail, name='leader_detail'),
    path('notices/',          views.notices_list,  name='notices'),
    path('notices/new/',      views.notice_create, name='notice_create'),
    path('projects/',         views.projects_list, name='projects'),
    path('projects/new/',     views.project_create, name='project_create'),
    path('projects/<int:pk>/', views.project_detail, name='project_detail'),
    path('petitions/',        views.petitions_list, name='petitions'),
    path('petitions/new/',    views.petition_create, name='petition_create'),
    path('petitions/<int:pk>/', views.petition_detail, name='petition_detail'),
    path('profile/',          views.profile,       name='profile'),
    path('geography/',        views.geography,     name='geography'),
]
