from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Exam, Question, Option, Result
from django.utils import timezone
from django.db.models import Count, Avg, F

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Signup successful!")
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'exams/signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'exams/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def dashboard(request):
    exams = Exam.objects.all().order_by('-created_at')
    results = Result.objects.filter(user=request.user).order_by('-taken_at')
    
    # Context for graphs
    progress_data = list(Result.objects.filter(user=request.user).values('exam__title', 'percentage'))
    
    return render(request, 'exams/dashboard.html', {
        'exams': exams,
        'results': results,
        'progress_data': progress_data
    })

@login_required
def take_exam(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    questions = exam.questions.all()
    
    if request.method == 'POST':
        correct_count = 0
        total_questions = questions.count()
        
        for question in questions:
            selected_option_id = request.POST.get(f'question_{question.id}')
            if selected_option_id:
                selected_option = Option.objects.get(id=selected_option_id)
                if selected_option.is_correct:
                    correct_count += 1
        
        percentage = (correct_count / total_questions) * 100 if total_questions > 0 else 0
        Result.objects.create(
            user=request.user,
            exam=exam,
            marks_obtained=correct_count,
            percentage=percentage,
            total_questions=total_questions,
            correct_answers=correct_count
        )
        messages.success(request, f"Exam submitted! You scored {percentage}%")
        return redirect('result_detail', exam_id=exam.id)

    return render(request, 'exams/take_exam.html', {'exam': exam, 'questions': questions})

@login_required
def result_detail(request, exam_id):
    result = Result.objects.filter(user=request.user, exam_id=exam_id).latest('taken_at')
    return render(request, 'exams/result_detail.html', {'result': result})

from django.contrib.admin.views.decorators import staff_member_required
from .forms import ExamForm, QuestionForm, OptionForm

@login_required
def leaderboard(request):
    rankings = Result.objects.values('user__username').annotate(
        avg_score=Avg('percentage'),
        exams_taken=Count('id')
    ).order_by('-avg_score')
    return render(request, 'exams/leaderboard.html', {'rankings': rankings})

@staff_member_required
def admin_dashboard(request):
    exams = Exam.objects.annotate(participation_count=Count('result')).order_by('-created_at')
    results = Result.objects.all().order_by('-taken_at')[:20]
    return render(request, 'exams/admin_dashboard.html', {
        'exams': exams,
        'results': results
    })

@staff_member_required
def create_exam(request):
    if request.method == 'POST':
        form = ExamForm(request.POST)
        if form.is_valid():
            exam = form.save()
            messages.success(request, f"Exam '{exam.title}' created! Now add questions.")
            return redirect('manage_questions', exam_id=exam.id)
    else:
        form = ExamForm()
    return render(request, 'exams/create_exam.html', {'form': form})

@staff_member_required
def manage_questions(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    questions = exam.questions.all()
    if request.method == 'POST':
        q_form = QuestionForm(request.POST)
        if q_form.is_valid():
            question = q_form.save(commit=False)
            question.exam = exam
            question.save()
            # Handle options
            for i in range(1, 5):
                opt_text = request.POST.get(f'option_{i}')
                is_correct = request.POST.get('correct_option') == str(i)
                if opt_text:
                    Option.objects.create(question=question, text=opt_text, is_correct=is_correct)
            messages.success(request, "Question and options added!")
            return redirect('manage_questions', exam_id=exam.id)
    else:
        q_form = QuestionForm()
    return render(request, 'exams/manage_questions.html', {
        'exam': exam,
        'questions': questions,
        'q_form': q_form
    })
