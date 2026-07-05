from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import StudentProfile, TestSession
from .gemini_test import generate_aptitude_test, generate_technical_test
import json
import joblib
import pandas as pd
import os
from django.conf import settings

# ==========================================
# AUTHENTICATIONand USER MANAGEMENT
# ==========================================

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            StudentProfile.objects.create(user=user)
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

# ==========================================
# MAIN DASHBOARD
# ==========================================

@login_required
def dashboard_view(request):
    profile, created = StudentProfile.objects.get_or_create(
        user=request.user
    )

    sessions = request.user.test_sessions.exclude(
        aptitude_score=0,
        logical_score=0,
        verbal_score=0,
        dbms_score=0,
        os_score=0,
        cn_score=0,
        oops_score=0,
        coding_score=0
    ).order_by('test_date')

    strong_areas = []
    weak_areas = []

    if sessions.exists():
        latest = sessions.last()

        scores = {
            'Aptitude': latest.aptitude_score,
            'Logical': latest.logical_score,
            'Verbal': latest.verbal_score,
            'DBMS': latest.dbms_score,
            'OS': latest.os_score,
            'CN': latest.cn_score,
            'OOPs': latest.oops_score,
            'Coding': latest.coding_score
        }

        for subject, score in scores.items():
            if score >= 70:
                strong_areas.append(subject)
            elif 0 < score < 60:
                weak_areas.append(subject)

    readiness_score = profile.readiness_score
    
    # Check if the user has filled their profile AND completed at least one full assessment
    has_completed_test = request.user.test_sessions.filter(is_completed=True).exists()
    prediction_locked = (profile.cgpa == 0 or not has_completed_test)

    if prediction_locked:
        category = "LOCKED"
        insight_text = "⚠️ Complete your Profile data and take both assessments to unlock your ML Prediction!"
    else:
        if readiness_score == 1:
            category = "PLACED"
            insight_text = "Based on your profile and test performance, the Machine Learning model predicts you will be successfully PLACED."
        else:
            category = "NOT PLACED"
            insight_text = "Based on your profile and test performance, the Machine Learning model predicts you will NOT BE PLACED. Focus on your weak areas."

    # K-Means Cluster Naming
    cluster_names = {
        0: "Advanced Profile",
        1: "Proficient Profile",
        2: "Developing Profile",
        3: "Foundation Profile"
    }
    peer_group = cluster_names.get(profile.current_cluster, "Unassigned")

    context = {
        'profile': profile,
        'category': category,
        'prediction_locked': prediction_locked,
        'strong_areas': strong_areas,
        'weak_areas': weak_areas,
        'insight_text': insight_text,
        'peer_group': peer_group,
        'readiness_score': readiness_score
    }

    return render(request, 'dashboard.html', context)

# ==========================================
# ANALYTICS, RECOMMENDATIONS & PROFILE
# ==========================================

@login_required
def analytics_view(request):
    sessions = request.user.test_sessions.exclude(aptitude_score=0, logical_score=0, verbal_score=0, dbms_score=0, os_score=0, cn_score=0, oops_score=0, coding_score=0).order_by('test_date')
    
    dates = [s.test_date.strftime("%b %d") for s in sessions]
    aptitude_trends = [(s.aptitude_score + s.logical_score + s.verbal_score)/3 for s in sessions]
    tech_trends = [(s.dbms_score + s.os_score + s.cn_score + s.oops_score + s.coding_score)/5 for s in sessions]
    accuracy_trends = [s.accuracy for s in sessions]
    
    context = {
        'dates': json.dumps(dates),
        'aptitude_trends': json.dumps(aptitude_trends),
        'tech_trends': json.dumps(tech_trends),
        'accuracy_trends': json.dumps(accuracy_trends)
    }
    
    # Global Dataset Insights
    try:
        csv_path = os.path.join(settings.BASE_DIR, 'kaggle_placement_data.csv')
        df = pd.read_csv(csv_path)
        
        # Certification Impact (0, 1, 2, 3)
        cert_rates = []
        for i in range(4):
            rate = df[df['Certifications'] == i]['Placement_Status'].apply(lambda x: 1 if x == 'Placed' else 0).mean() * 100
            cert_rates.append(round(rate, 1))
        
        # Branch Impact
        branch_rates = []
        branches = ['CSE', 'IT', 'ECE', 'ME', 'Civil']
        for b in branches:
            rate = df[df['Branch'] == b]['Placement_Status'].apply(lambda x: 1 if x == 'Placed' else 0).mean() * 100
            branch_rates.append(round(rate, 1))
            
        context['cert_rates'] = json.dumps(cert_rates)
        context['branch_rates'] = json.dumps(branch_rates)
        context['branches'] = json.dumps(branches)
        
    except Exception as e:
        print("Could not load global analytics:", e)
        context['cert_rates'] = json.dumps([0, 0, 0, 0])
        context['branch_rates'] = json.dumps([0, 0, 0, 0, 0])
        context['branches'] = json.dumps(['CSE', 'IT', 'ECE', 'ME', 'Civil'])
    return render(request, 'analytics.html', context)

@login_required
def recommendations_view(request):
    sessions = request.user.test_sessions.filter(is_completed=True).order_by('-test_date')
    recs = []
    if sessions.exists():
        latest = sessions.first()
        if latest.os_score < 60:
            recs.append({"topic": "Operating Systems", "points": ["CPU Scheduling", "Deadlocks", "Memory Management"]})
        if latest.cn_score < 60:
            recs.append({"topic": "Computer Networks", "points": ["Routing", "Switching", "TCP/IP Protocol Suite"]})
        if latest.dbms_score < 60:
            recs.append({"topic": "DBMS", "points": ["SQL Queries", "Normalization", "Transactions"]})
        if latest.oops_score < 60:
            recs.append({"topic": "OOPs", "points": ["Polymorphism", "Inheritance", "Design Patterns"]})
        if latest.coding_score < 60:
            recs.append({"topic": "Coding", "points": ["Arrays & Strings", "Data Structures", "Dynamic Programming"]})
        if latest.aptitude_score < 60:
            recs.append({"topic": "Quantitative", "points": ["Time & Work", "Percentages", "Ratios"]})
            
    return render(request, 'recommendations.html', {'recs': recs})

@login_required
def profile_view(request):
    profile, created = StudentProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.save()

        profile.branch = request.POST.get('branch', profile.branch)
        profile.cgpa = float(request.POST.get('cgpa', profile.cgpa) or 0)
        profile.internships = int(request.POST.get('internships', profile.internships) or 0)
        profile.projects = int(request.POST.get('projects', profile.projects) or 0)
        profile.certifications = int(request.POST.get('certifications', profile.certifications) or 0)
        profile.save()
        
        # Dynamically update the ML Prediction based on the new profile data!
        latest_session = request.user.test_sessions.filter(is_completed=True).order_by('-test_date').first()
        
        if latest_session:
            _update_readiness_score_and_cluster(profile, latest_session)
            profile.save()
        
        return redirect('profile')

    return render(
        request,
        'profile.html',
        {'profile': profile}
    )

# ==========================================
# ASSESSMENTS
# ==========================================

@login_required
def test_center_view(request):
    session = TestSession.objects.filter(user=request.user).order_by('-test_date').first()
    if not session or session.is_completed:
        session = TestSession.objects.create(user=request.user)
        
    taken_aptitude = session.aptitude_completed
    taken_technical = session.technical_completed
    
    context = {
        'session_id': session.id,
        'taken_aptitude': taken_aptitude,
        'taken_technical': taken_technical
    }
    return render(request, 'test_center.html', context)

@login_required
def generate_test_api(request):
    test_type = request.GET.get('type', 'aptitude')
    if test_type == 'aptitude':
        questions = generate_aptitude_test()
    else:
        questions = generate_technical_test()
        
    request.session['current_questions'] = questions
    return JsonResponse({'questions': questions})

@login_required
def evaluate_test_api(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user_answers = data.get('answers', {})
        test_type = data.get('type', 'aptitude')
        session_id = data.get('session_id')
        
        saved_questions = request.session.get('current_questions', [])
        
        section_totals = {}
        section_correct = {}
        
        for q in saved_questions:
            cat = q['category']
            q_id = str(q['id'])
            user_ans = user_answers.get(q_id, "")
            is_correct = (user_ans == q['answer'])
            
            section_totals[cat] = section_totals.get(cat, 0) + 1
            if is_correct:
                section_correct[cat] = section_correct.get(cat, 0) + 1
                
        scores = {}
        for cat in section_totals:
            scores[cat] = (section_correct.get(cat, 0) / section_totals[cat]) * 100
            
        try:
            session = TestSession.objects.get(id=session_id, user=request.user)
            
            # IMPUTING: If this is the first test, pull scores from the user's PREVIOUS session to combine them!
            prev_session = TestSession.objects.filter(user=request.user, id__lt=session_id).order_by('-id').first()
            
            if test_type == 'aptitude':
                session.aptitude_score = scores.get("Quantitative", 0)
                session.logical_score = scores.get("Logical", 0)
                session.verbal_score = scores.get("Verbal", 0)
                session.aptitude_completed = True
                
                if prev_session and not session.technical_completed:
                    session.dbms_score = prev_session.dbms_score
                    session.os_score = prev_session.os_score
                    session.cn_score = prev_session.cn_score
                    session.oops_score = prev_session.oops_score
                    session.coding_score = prev_session.coding_score
                    session.technical_completed = prev_session.technical_completed
            else:
                session.dbms_score = scores.get("DBMS", 0)
                session.os_score = scores.get("OS", 0)
                session.cn_score = scores.get("CN", 0)
                session.oops_score = scores.get("OOPs", 0)
                session.coding_score = scores.get("Coding", 0)
                session.technical_completed = True
                
                if prev_session and not session.aptitude_completed:
                    session.aptitude_score = prev_session.aptitude_score
                    session.logical_score = prev_session.logical_score
                    session.verbal_score = prev_session.verbal_score
                    session.aptitude_completed = prev_session.aptitude_completed
                
            session.save()
            
            if session.aptitude_completed and session.technical_completed:
                session.is_completed = True
            
            # UPDATE SCORE IMMEDIATELY EVERY TIME A TEST IS TAKEN
            avg_acc = (session.aptitude_score + session.logical_score + session.verbal_score + 
                       session.dbms_score + session.os_score + session.cn_score + 
                       session.oops_score + session.coding_score) / 8.0
            session.accuracy = avg_acc
            session.save()
            
            from .models import StudentProfile

            profile, created = StudentProfile.objects.get_or_create(
            user=request.user)
            profile.tests_attempted += 1
            
            n = profile.tests_attempted
            profile.average_accuracy = ((profile.average_accuracy * (n-1)) + avg_acc) / n
            
            _update_readiness_score_and_cluster(profile, session)
            
            profile.save()
            
            return JsonResponse({'status': 'success', 'is_completed': session.is_completed})
        except Exception as e:
            print(f"Error evaluating test: {e}")
            return JsonResponse({'status': 'error', 'message': str(e)})
            
    return JsonResponse({'status': 'error'})

def _update_readiness_score_and_cluster(profile, session):
    """Runs the ML Random Forest Regressor and K-Means."""
    try:
        rf_path = os.path.join(settings.BASE_DIR, 'predictor', 'ml_model', 'placement_model.joblib')
        kmeans_path = os.path.join(settings.BASE_DIR, 'predictor', 'ml_model', 'cluster_model.joblib')
        
        rf_model = joblib.load(rf_path)
        kmeans_model = joblib.load(kmeans_path)
        
        # Mapping App Tests to Kaggle Features
        apt_avg = (session.aptitude_score + session.logical_score + session.verbal_score) / 3.0
        tech_avg = (session.dbms_score + session.os_score + session.cn_score + session.oops_score + session.coding_score) / 5.0
        
        input_data = pd.DataFrame([{
            'CGPA': profile.cgpa,
            'Internships': profile.internships,
            'Projects': profile.projects,
            'Certifications': profile.certifications,
            'Aptitude_Test_Score': apt_avg,
            'Coding_Skills': tech_avg
        }])
        
        # 1. Classifier - get hard prediction (1 for Placed, 0 for Not Placed)
        prediction = rf_model.predict(input_data)[0]
        profile.readiness_score = int(prediction)
        
        # 2. KMeans
        cluster_id = kmeans_model.predict(input_data)[0]
        
        profile.previous_cluster = profile.current_cluster
        profile.current_cluster = int(cluster_id)
        
    except Exception as e:
        print(f"ML Error: {e}")
        profile.readiness_score = int(session.accuracy)
