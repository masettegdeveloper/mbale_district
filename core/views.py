from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from .models import User, Constituency, SubCounty, Parish, Village, Notice, Project, Petition
from .forms import LoginForm, NoticeForm, ProjectForm, PetitionForm, PetitionResponseForm, ProfileForm


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    leaders = User.objects.filter(
        role__in=['woman_mp', 'male_mp', 'lcv_chairman']
    ).exclude(role='citizen')[:6]
    notices = Notice.objects.all()[:4]
    projects = Project.objects.all()[:4]
    return render(request, 'core/home.html', {
        'leaders': leaders, 'notices': notices, 'projects': projects
    })


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = authenticate(
            request,
            username=form.cleaned_data['username'],
            password=form.cleaned_data['password']
        )
        if user:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Invalid username or password.')
    return render(request, 'core/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    u = request.user
    # Scope-based filtering
    if u.is_district_wide():
        notices  = Notice.objects.all()[:5]
        projects = Project.objects.all()[:5]
        petitions = Petition.objects.all()[:5]
        stats = {
            'constituencies': Constituency.objects.count(),
            'subcounties': SubCounty.objects.count(),
            'parishes': Parish.objects.count(),
            'villages': Village.objects.count(),
            'leaders': User.objects.exclude(role__in=['citizen','admin']).count(),
            'petitions': Petition.objects.count(),
        }
    elif u.role == 'male_mp' and u.constituency:
        notices  = Notice.objects.filter(
            Q(constituency=u.constituency) | Q(constituency__isnull=True))[:5]
        projects = Project.objects.filter(constituency=u.constituency)[:5]
        petitions = Petition.objects.filter(constituency=u.constituency)[:5]
        stats = {
            'subcounties': SubCounty.objects.filter(constituency=u.constituency).count(),
            'parishes': Parish.objects.filter(subcounty__constituency=u.constituency).count(),
            'villages': Village.objects.filter(parish__subcounty__constituency=u.constituency).count(),
            'leaders': User.objects.filter(constituency=u.constituency).exclude(role__in=['citizen','admin']).count(),
            'petitions': Petition.objects.filter(constituency=u.constituency).count(),
        }
    else:
        notices  = Notice.objects.all()[:5]
        projects = Project.objects.all()[:5]
        petitions = Petition.objects.filter(submitter=u)[:5]
        stats = {}

    return render(request, 'core/dashboard.html', {
        'notices': notices, 'projects': projects, 'petitions': petitions, 'stats': stats
    })


# ── Leaders directory ─────────────────────────────────────────────────────────

def leaders(request):
    role_filter = request.GET.get('role', '')
    const_filter = request.GET.get('constituency', '')
    qs = User.objects.exclude(role__in=['citizen', 'admin'])
    if role_filter:
        qs = qs.filter(role=role_filter)
    if const_filter:
        qs = qs.filter(constituency_id=const_filter)
    constituencies = Constituency.objects.all()
    role_choices = [(r, l) for r, l in User.ROLE_CHOICES if r not in ('admin', 'citizen')]
    return render(request, 'core/leaders.html', {
        'leaders': qs, 'constituencies': constituencies,
        'role_choices': role_choices, 'role_filter': role_filter, 'const_filter': const_filter
    })


def leader_detail(request, pk):
    leader = get_object_or_404(User, pk=pk)
    projects = Project.objects.filter(author=leader)[:5]
    notices = Notice.objects.filter(author=leader)[:5]
    return render(request, 'core/leader_detail.html', {
        'leader': leader, 'projects': projects, 'notices': notices
    })


# ── Notices ───────────────────────────────────────────────────────────────────

def notices_list(request):
    const_filter = request.GET.get('constituency', '')
    qs = Notice.objects.all()
    if const_filter:
        qs = qs.filter(constituency_id=const_filter)
    return render(request, 'core/notices.html', {
        'notices': qs, 'constituencies': Constituency.objects.all(), 'const_filter': const_filter
    })


@login_required
def notice_create(request):
    if request.user.role == 'citizen':
        messages.error(request, "You don't have permission to post notices.")
        return redirect('notices')
    form = NoticeForm(request.POST or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        n = form.save(commit=False)
        n.author = request.user
        n.save()
        messages.success(request, 'Notice posted successfully.')
        return redirect('notices')
    return render(request, 'core/form_page.html', {'form': form, 'title': 'Post a Notice'})


# ── Projects ──────────────────────────────────────────────────────────────────

def projects_list(request):
    const_filter = request.GET.get('constituency', '')
    status_filter = request.GET.get('status', '')
    qs = Project.objects.all()
    if const_filter:
        qs = qs.filter(constituency_id=const_filter)
    if status_filter:
        qs = qs.filter(status=status_filter)
    return render(request, 'core/projects.html', {
        'projects': qs, 'constituencies': Constituency.objects.all(),
        'status_choices': Project.STATUS_CHOICES,
        'const_filter': const_filter, 'status_filter': status_filter
    })


def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    return render(request, 'core/project_detail.html', {'project': project})


@login_required
def project_create(request):
    if request.user.role == 'citizen':
        messages.error(request, "You don't have permission to add projects.")
        return redirect('projects')
    form = ProjectForm(request.POST or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        p = form.save(commit=False)
        p.author = request.user
        p.save()
        messages.success(request, 'Project added successfully.')
        return redirect('projects')
    return render(request, 'core/form_page.html', {'form': form, 'title': 'Add a Project'})


# ── Petitions ─────────────────────────────────────────────────────────────────

@login_required
def petitions_list(request):
    u = request.user
    if u.is_district_wide():
        qs = Petition.objects.all()
    elif u.role == 'male_mp' and u.constituency:
        qs = Petition.objects.filter(constituency=u.constituency)
    else:
        qs = Petition.objects.filter(submitter=u)
    return render(request, 'core/petitions.html', {'petitions': qs})


@login_required
def petition_create(request):
    form = PetitionForm(request.POST or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        p = form.save(commit=False)
        p.submitter = request.user
        p.save()
        messages.success(request, 'Petition submitted successfully.')
        return redirect('petitions')
    return render(request, 'core/form_page.html', {'form': form, 'title': 'Submit a Petition'})


@login_required
def petition_detail(request, pk):
    petition = get_object_or_404(Petition, pk=pk)
    resp_form = None
    u = request.user
    can_respond = u.is_district_wide() or (u.role == 'male_mp' and u.constituency == petition.constituency)
    if can_respond:
        resp_form = PetitionResponseForm(request.POST or None, instance=petition)
        if request.method == 'POST' and resp_form.is_valid():
            resp_form.save()
            messages.success(request, 'Response saved.')
            return redirect('petitions')
    return render(request, 'core/petition_detail.html', {
        'petition': petition, 'resp_form': resp_form, 'can_respond': can_respond
    })


# ── Profile ───────────────────────────────────────────────────────────────────

@login_required
def profile(request):
    form = ProfileForm(request.POST or None, request.FILES or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profile updated.')
        return redirect('profile')
    return render(request, 'core/profile.html', {'form': form})


# ── Geography explorer ────────────────────────────────────────────────────────

def geography(request):
    constituencies = Constituency.objects.prefetch_related(
        'subcounties__parishes__villages'
    ).all()
    return render(request, 'core/geography.html', {'constituencies': constituencies})
