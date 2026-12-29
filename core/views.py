import random
from functools import wraps
from django.shortcuts import render, redirect
from django.contrib.auth.hashers import make_password, check_password
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.contrib import messages
from django.conf import settings
from .models import ResetCode, Contact, UserAccount, ResumeAnalysis
import json
import os
import spacy
import PyPDF2
import docx
import joblib

try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    nlp = None

try:
    model_path = os.path.join(os.path.dirname(__file__), 'resume_scorer.joblib')
    resume_model = joblib.load(model_path)
except Exception:
    resume_model = None

def analyze_resume_text(text):
    if not text.strip():
        return {"score": 40, "feedback": ["Empty document."], "skills": [], "entities": []}

    common_skills = ["python", "java", "c++", "c#", "javascript", "react", "angular", "vue", "django", "flask", "spring", "html", "css", "sql", "nosql", "machine learning", "data analysis", "project management", "communication", "leadership", "docker", "kubernetes", "aws", "azure", "gcp", "git", "linux", "agile", "scrum", "tensorflow", "pytorch", "pandas", "numpy"]
    text_lower = text.lower()
    
    found_skills = []
    for skill in common_skills:
        if skill in text_lower:
            found_skills.append(skill.title())
            
    entities = []
    if nlp is not None:
        doc = nlp(text)
        entities_raw = [(ent.text, ent.label_) for ent in doc.ents if ent.label_ in ['ORG', 'PERSON', 'GPE']]
        unique_entities = set()
        for ent_text, ent_label in entities_raw:
            clean_text = ent_text.strip().replace('\n', ' ')
            if len(clean_text) > 2 and clean_text.lower() not in common_skills:
                unique_entities.add(clean_text)
        entities = list(unique_entities)[:10]

    if resume_model:
        score_pred = resume_model.predict([text])[0]
        # Give a slight boost based on entities/skills so it feels dynamic
        boost = (len(found_skills) * 1.0) + (len(entities) * 0.5)
        score = float(max(0, min(100, score_pred + boost)))
    else:
        score = 40
        score += min(len(found_skills) * 4, 30)
        score += min(len(entities) * 3, 30)
        score = min(score, 100)
    score = int(round(score))

    feedback = []
    if len(found_skills) < 3:
        feedback.append("Consider adding more industry-specific keywords and technical skills.")
    if len(text.split()) < 150:
        feedback.append("Resume looks a bit short. Detail your achievements more.")
    elif len(text.split()) > 1000:
        feedback.append("Resume might be too long. Try to keep it clear and concise (1-2 pages).")
    if not feedback:
        feedback.append("Your resume appears well-detailed and hits good keywords!")

    return {
        "score": score,
        "feedback": feedback,
        "skills": found_skills,
        "entities": entities
    }


def manual_login_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if 'user_id' not in request.session:
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper

def index(request):
    return render(request, 'index.html')

def about(request):
    return render(request, 'about.html')

def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')
        
        Contact.objects.create(name=name, email=email, message=message)
        
        messages.success(request, 'Your message has been sent successfully!')
        return redirect('contact')
    return render(request, 'contact.html')

@manual_login_required
def dashboard(request):
    user_id = request.session.get('user_id')
    try:
        user = UserAccount.objects.get(id=user_id)
    except UserAccount.DoesNotExist:
        return redirect('logout')

    history = ResumeAnalysis.objects.filter(user=user).order_by('created_at')
    
    labels = [h.created_at.strftime('%m-%d %H:%M') for h in history]
    scores = [h.score for h in history]
    
    context = {
        'history': history,
        'labels': labels,
        'scores': scores,
        'has_history': len(history) > 0,
        'latest_score': scores[-1] if scores else 0,
        'first_name': user.fullname.split(' ')[0]
    }
    return render(request, 'dashboard.html', context)

def help_page(request):
    return render(request, 'help.html')

def results(request):
    analysis_result = request.session.get('resume_analysis')
    if not analysis_result:
        messages.info(request, 'Please upload a resume first.')
        return redirect('upload')
    return render(request, 'results.html', {'analysis': analysis_result})

@manual_login_required
def upload(request):
    if request.method == 'POST':
        if 'resume' not in request.FILES:
            messages.error(request, "No file uploaded.")
            return redirect('upload')

        file = request.FILES['resume']
        filename = file.name.lower()
        
        text = ""
        try:
            if filename.endswith('.pdf'):
                reader = PyPDF2.PdfReader(file)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            elif filename.endswith('.docx'):
                doc = docx.Document(file)
                for para in doc.paragraphs:
                    text += para.text + "\n"
            elif filename.endswith('.txt'):
                text = file.read().decode('utf-8', errors='ignore')
            else:
                messages.error(request, "Unsupported file format. Please upload PDF, DOCX, or TXT.")
                return redirect('upload')
        except Exception as e:
            messages.error(request, f"Error reading file: {str(e)}")
            return redirect('upload')
            
        analysis_result = analyze_resume_text(text)
        request.session['resume_analysis'] = analysis_result
        
        if 'user_id' in request.session:
            try:
                user = UserAccount.objects.get(id=request.session['user_id'])
                ResumeAnalysis.objects.create(
                    user=user,
                    filename=filename,
                    score=analysis_result['score'],
                    feedback=json.dumps(analysis_result['feedback']),
                    skills=", ".join(analysis_result['skills']),
                    entities=", ".join(analysis_result['entities'])
                )
            except Exception as e:
                print("Error saving resume analysis:", e)
                
        return redirect('results')

    return render(request, 'upload.html')

def logout_view(request):
    if 'user_id' in request.session:
        del request.session['user_id']
    return redirect('index')

def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        try:
            user = UserAccount.objects.get(email=email)
            if check_password(password, user.password):
                request.session['user_id'] = user.id
                # Send confirmation email
                subject = "Successful Login to CVCheckPro"
                message = "You have successfully logged into CVCheckPro."
                html_message = f"""
                <html>
                    <body style="font-family: Arial, sans-serif; background-color: #f8fafc; padding: 20px;">
                        <div style="max-width: 600px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                            <h2 style="color: #4f46e5; text-align: center;">Welcome to CVCheckPro!</h2>
                            <p style="color: #333; font-size: 16px;">Hello,</p>
                            <p style="color: #333; font-size: 16px;">You have successfully logged into CVCheckPro. We are thrilled to have you here!</p>
                            <div style="text-align: center; margin-top: 30px;">
                                <a href="http://127.0.0.1:8000/dashboard" style="background-color: #4f46e5; color: white; padding: 12px 24px; text-decoration: none; border-radius: 99px; font-weight: bold;">Go to Dashboard</a>
                            </div>
                            <p style="color: #777; font-size: 12px; margin-top: 40px; text-align: center;">If this wasn't you, please secure your account immediately.</p>
                        </div>
                    </body>
                </html>
                """
                try:
                    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [email], fail_silently=True, html_message=html_message)
                except Exception as e:
                    print(e)
                    pass
                return redirect('dashboard')
            else:
                messages.error(request, 'Wrong login details.')
        except UserAccount.DoesNotExist:
            messages.error(request, 'Wrong login details.')
            
    return render(request, 'login.html')

def signup_view(request):
    if request.method == 'POST':
        if 'send_signup_code' in request.POST:
            fullname = request.POST.get('fullname')
            email = request.POST.get('email')
            password = request.POST.get('password')
            confirm_password = request.POST.get('confirmPassword')

            try:
                validate_email(email)
            except ValidationError:
                messages.error(request, "Invalid email format.")
                return render(request, 'signup.html')

            if password != confirm_password:
                messages.error(request, "Passwords do not match.")
                return render(request, 'signup.html')

            if UserAccount.objects.filter(email=email).exists():
                messages.error(request, "Email already exists.")
                return render(request, 'signup.html')

            if len(password) < 6:
                messages.error(request, "Password must be at least 6 characters.")
                return render(request, 'signup.html')

            code = str(random.randint(100000, 999999))
            request.session['signup_data'] = {
                'fullname': fullname,
                'email': email,
                'password': make_password(password)
            }
            request.session['signup_otp'] = code
            
            subject = "Your CVCheckPro Verification Code"
            message = f"Your signup verification code is: {code}"
            try:
                send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [email], fail_silently=False)
                messages.success(request, f"Verification code sent to {email}.")
            except Exception as e:
                print("Email failed:", e)
                messages.warning(request, f"Verification code generated (check console output): {code}")
            
            return render(request, 'signup.html', {'step': 2, 'email': email})

        elif 'verify_signup_code' in request.POST:
            code = request.POST.get('code')
            if code == request.session.get('signup_otp'):
                data = request.session.get('signup_data')
                
                if not UserAccount.objects.filter(email=data['email']).exists():
                    user = UserAccount.objects.create(
                        fullname=data['fullname'],
                        email=data['email'],
                        password=data['password']
                    )
                    request.session['user_id'] = user.id
                
                if 'signup_data' in request.session:
                    del request.session['signup_data']
                if 'signup_otp' in request.session:
                    del request.session['signup_otp']
                
                messages.success(request, "Account created successfully!")
                return redirect('dashboard')
            else:
                messages.error(request, "Invalid verification code.")
                email = request.session.get('signup_data', {}).get('email', '')
                return render(request, 'signup.html', {'step': 2, 'email': email})

    return render(request, 'signup.html', {'step': 1})

def forgot(request):
    if request.method == 'POST':
        if 'send_code' in request.POST:
            email = request.POST.get('email')
            try:
                user = UserAccount.objects.get(email=email)
                code = str(random.randint(100000, 999999))
                # Update or create code
                ResetCode.objects.filter(user=user).delete()
                ResetCode.objects.create(user=user, code=code)
                
                subject = "Password Reset Code"
                message = f"Your verification code is: {code}"
                try:
                    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [email], fail_silently=False)
                    messages.success(request, f"Verification code sent to {email}.")
                    print(f"Code for {email}: {code}")
                except Exception as e:
                    print("Email failed:", e)
                    messages.warning(request, f"Verification code generated (check console output): {code}")
                    print(f"Code for {email}: {code}")
                
                request.session['reset_email'] = email
                return render(request, 'forgot.html', {'step': 2, 'email': email})
            except UserAccount.DoesNotExist:
                messages.error(request, "Email not found.")
                
        elif 'verify_code' in request.POST:
            code = request.POST.get('code')
            email = request.session.get('reset_email')
            try:
                user = UserAccount.objects.get(email=email)
                if ResetCode.objects.filter(user=user, code=code).exists():
                    return render(request, 'forgot.html', {'step': 3, 'email': email, 'code': code})
                else:
                    messages.error(request, "Invalid or expired verification code.")
                    return render(request, 'forgot.html', {'step': 2, 'email': email})
            except UserAccount.DoesNotExist:
                pass
                
        elif 'reset_password' in request.POST:
            code = request.POST.get('code')
            email = request.session.get('reset_email')
            password = request.POST.get('password')
            confirm_password = request.POST.get('confirm_password')
            
            if password != confirm_password:
                messages.error(request, "Passwords do not match.")
                return render(request, 'forgot.html', {'step': 3, 'email': email, 'code': code})
                
            try:
                user = UserAccount.objects.get(email=email)
                if ResetCode.objects.filter(user=user, code=code).exists():
                    user.password = make_password(password)
                    user.save()
                    ResetCode.objects.filter(user=user).delete()
                    if 'reset_email' in request.session:
                        del request.session['reset_email']
                    messages.success(request, "Password reset successfully. Please login.")
                    return redirect('login')
                else:
                    messages.error(request, "Invalid flow.")
            except UserAccount.DoesNotExist:
                pass

    return render(request, 'forgot.html', {'step': 1})
