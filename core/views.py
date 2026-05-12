from django.shortcuts import render, redirect, get_object_or_404

from django.contrib.auth.models import User
from django.contrib import messages

from django.contrib.auth.hashers import make_password
from django.contrib.auth import authenticate, login, logout

from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required

from django.db.models import Count

import csv
from io import TextIOWrapper

from .models import (
    Category,
    Quiz,
    Question,
    Option,
    Attempt,
    Answer
)


# =========================
# HOME
# =========================

def home(request):

    categories = Category.objects.all()

    return render(
        request,
        'core/home.html',
        {'categories': categories}
    )


# =========================
# LOGIN
# =========================

def login_view(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user:

            login(request, user)

            messages.success(
                request,
                f"Welcome {username}!"
            )

            return redirect('core:home')

        else:

            messages.error(
                request,
                "Invalid username or password."
            )

            return redirect('core:login')

    return render(request, 'core/login.html')


# =========================
# LOGOUT
# =========================

@login_required
def logout_view(request):

    logout(request)

    messages.info(
        request,
        "You have been logged out."
    )

    return redirect('core:login')


# =========================
# REGISTER
# =========================

def register(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm = request.POST.get('confirm_password')

        if password != confirm:

            messages.error(
                request,
                "Passwords do not match."
            )

            return redirect('core:register')

        if User.objects.filter(username=username).exists():

            messages.error(
                request,
                "Username already exists."
            )

            return redirect('core:register')

        if User.objects.filter(email=email).exists():

            messages.error(
                request,
                "Email already exists."
            )

            return redirect('core:register')

        User.objects.create(
            username=username,
            email=email,
            password=make_password(password)
        )

        messages.success(
            request,
            "Account created successfully."
        )

        return redirect('core:login')

    return render(request, 'core/register.html')


# =========================
# START QUIZ
# =========================

@login_required
def start_quiz(request, quiz_id):

    request.session['quiz_id'] = quiz_id
    request.session['question_index'] = 0
    request.session['score'] = 0
    request.session['answers'] = {}

    return redirect('core:attempt_quiz')


# =========================
# ATTEMPT QUIZ
# =========================

@login_required
def attempt_quiz(request):

    quiz_id = request.session.get('quiz_id')

    if not quiz_id:
        return redirect('core:home')

    question_index = request.session.get(
        'question_index',
        0
    )

    quiz = get_object_or_404(
        Quiz,
        pk=quiz_id
    )

    questions = Question.objects.filter(
        quiz=quiz
    )

    if question_index >= len(questions):

        return redirect('core:quiz_result')

    current_question = questions[question_index]

    options = Option.objects.filter(
        question=current_question
    )

    if request.method == 'POST':

        selected_option_id = request.POST.get('option')

        if selected_option_id:

            selected_option = Option.objects.get(
                id=selected_option_id
            )

            answers = request.session.get(
                'answers',
                {}
            )

            answers[str(current_question.id)] = selected_option.id

            request.session['answers'] = answers

            if selected_option.is_correct:

                request.session['score'] += 1

        request.session['question_index'] += 1

        return redirect('core:attempt_quiz')

    return render(
        request,
        'core/quiz_attempt.html',
        {
            'question': current_question,
            'options': options,
            'question_number': question_index + 1,
            'total_questions': len(questions),
        }
    )


# =========================
# QUIZ RESULT
# =========================

@login_required
def quiz_result(request):

    score = request.session.get('score', 0)

    quiz_id = request.session.get('quiz_id')

    answers = request.session.get('answers', {})

    if not quiz_id:
        return redirect('core:home')

    quiz = get_object_or_404(
        Quiz,
        pk=quiz_id
    )

    total_questions = Question.objects.filter(
        quiz=quiz
    ).count()

    attempt = Attempt.objects.create(
        user=request.user,
        quiz=quiz,
        score=score,
        total=total_questions,
    )

    for qid, oid in answers.items():

        question = Question.objects.get(pk=qid)

        option = Option.objects.get(pk=oid)

        Answer.objects.create(
            attempt=attempt,
            question=question,
            selected_option=option
        )

    for key in [
        'score',
        'quiz_id',
        'question_index',
        'answers'
    ]:

        request.session.pop(key, None)

    return render(
        request,
        'core/quiz_result.html',
        {
            'score': score,
            'total_questions': total_questions,
            'quiz': quiz
        }
    )


# =========================
# CATEGORY QUIZZES
# =========================

def category_quizzes(request, category_id):

    category = get_object_or_404(
        Category,
        id=category_id
    )

    quizzes = Quiz.objects.filter(
        category=category
    )

    return render(
        request,
        'core/quizzes_by_category.html',
        {
            'category': category,
            'quizzes': quizzes
        }
    )


# =========================
# MY ATTEMPTS
# =========================

@login_required
def my_attempts(request):

    attempts = Attempt.objects.filter(
        user=request.user
    ).order_by('-completed_at')

    return render(
        request,
        'core/my_attempts.html',
        {'attempts': attempts}
    )


# =========================
# ADMIN DASHBOARD
# =========================

@staff_member_required
def admin_dashboard(request):

    context = {

        'total_users': User.objects.count(),

        'total_quizzes': Quiz.objects.count(),

        'total_attempts': Attempt.objects.count(),

        'top_quizzes': Quiz.objects.annotate(
            attempts=Count('attempt')
        ).order_by('-attempts')[:5],
    }

    return render(
        request,
        'core/admin_dashboard.html',
        context
    )


# =========================
# ADMIN MANAGE USERS
# =========================

@staff_member_required
def admin_manage_users(request):

    users = User.objects.all()

    return render(
        request,
        'core/admin_users.html',
        {'users': users}
    )


# =========================
# ADMIN ADD USER
# =========================

@staff_member_required
def admin_add_user(request):

    if request.method == 'POST':

        username = request.POST.get('username')

        email = request.POST.get('email')

        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():

            messages.error(
                request,
                "Username already exists."
            )

        else:

            User.objects.create_user(
                username=username,
                email=email,
                password=password
            )

            messages.success(
                request,
                "User created successfully."
            )

        return redirect('core:admin_manage_users')

    return render(
        request,
        'core/admin_add_user.html'
    )


# =========================
# EDIT USER
# =========================

@staff_member_required
def edit_user(request, user_id):

    user = get_object_or_404(
        User,
        id=user_id
    )

    if request.method == 'POST':

        user.username = request.POST.get('username')

        user.email = request.POST.get('email')

        password = request.POST.get('password')

        if password:
            user.set_password(password)

        user.save()

        messages.success(
            request,
            "User updated successfully."
        )

        return redirect('core:admin_manage_users')

    return render(
        request,
        'core/admin_edit_user.html',
        {'user': user}
    )


# =========================
# DELETE USER
# =========================

@staff_member_required
def delete_user(request, user_id):

    user = get_object_or_404(
        User,
        id=user_id
    )

    user.delete()

    messages.success(
        request,
        "User deleted successfully."
    )

    return redirect('core:admin_manage_users')


# =========================
# CSV UPLOAD
# =========================

@staff_member_required
def upload_users_csv(request):

    if request.method == 'POST':

        csv_file = request.FILES.get('csv_file')

        if not csv_file:

            messages.error(
                request,
                "No file uploaded."
            )

            return redirect('core:upload_users_csv')

        if not csv_file.name.endswith('.csv'):

            messages.error(
                request,
                "Please upload CSV file only."
            )

            return redirect('core:upload_users_csv')

        file_data = TextIOWrapper(
            csv_file.file,
            encoding='utf-8'
        )

        reader = csv.DictReader(file_data)

        count = 0

        for row in reader:

            username = row['username']

            email = row['email']

            password = row['password']

            if not User.objects.filter(
                username=username
            ).exists():

                User.objects.create_user(
                    username=username,
                    email=email,
                    password=password
                )

                count += 1

        messages.success(
            request,
            f'{count} users uploaded successfully.'
        )

        return redirect('core:admin_manage_users')

    return render(
        request,
        'core/admin_upload_users.html'
    )