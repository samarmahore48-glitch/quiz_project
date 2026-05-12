from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [

    # HOME
    path('', views.home, name='home'),

    # AUTH
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register, name='register'),

    # QUIZ
    path(
        'category/<int:category_id>/',
        views.category_quizzes,
        name='category_quizzes'
    ),

    path(
        'start-quiz/<int:quiz_id>/',
        views.start_quiz,
        name='start_quiz'
    ),

    path(
        'attempt-quiz/',
        views.attempt_quiz,
        name='attempt_quiz'
    ),

    path(
        'quiz-result/',
        views.quiz_result,
        name='quiz_result'
    ),

    # USER
    path(
        'my-attempts/',
        views.my_attempts,
        name='my_attempts'
    ),

    # ADMIN
    path(
        'admin-dashboard/',
        views.admin_dashboard,
        name='admin_dashboard'
    ),

    path(
        'admin-users/',
        views.admin_manage_users,
        name='admin_manage_users'
    ),

    path(
        'admin-users/add/',
        views.admin_add_user,
        name='admin_add_user'
    ),

    path(
        'admin-users/edit/<int:user_id>/',
        views.edit_user,
        name='edit_user'
    ),

    path(
        'admin-users/delete/<int:user_id>/',
        views.delete_user,
        name='delete_user'
    ),

    path(
        'upload-users-csv/',
        views.upload_users_csv,
        name='upload_users_csv'
    ),
]