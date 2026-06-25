from django.contrib.auth.models import AbstractUser
from django.db import models

# ── Geographic hierarchy ──────────────────────────────────────────────────────

class Constituency(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Constituencies"
        ordering = ['name']

    def __str__(self):
        return self.name


class SubCounty(models.Model):
    name = models.CharField(max_length=100)
    constituency = models.ForeignKey(Constituency, on_delete=models.CASCADE, related_name='subcounties')

    class Meta:
        verbose_name = "Sub-County"
        verbose_name_plural = "Sub-Counties"
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.constituency.name})"


class Parish(models.Model):
    name = models.CharField(max_length=100)
    subcounty = models.ForeignKey(SubCounty, on_delete=models.CASCADE, related_name='parishes')

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.subcounty.name})"


class Village(models.Model):
    name = models.CharField(max_length=100)
    parish = models.ForeignKey(Parish, on_delete=models.CASCADE, related_name='villages')

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.parish.name})"


# ── User / Roles ──────────────────────────────────────────────────────────────

class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin',           'System Admin'),
        ('lcv_chairman',    'LCV Chairman – District'),
        ('woman_mp',        'Woman MP – District'),
        ('male_mp',         'Male MP – Constituency'),
        ('lciv_chairman',   'LCIV Chairman – County'),
        ('lciii_chairman',  'LCIII Chairman – Sub-County'),
        ('lcii_chairman',   'LCII Chairman – Parish'),
        ('lci_chairman',    'LCI Chairman – Village'),
        ('citizen',         'Citizen'),
    ]

    role        = models.CharField(max_length=20, choices=ROLE_CHOICES, default='citizen')
    phone       = models.CharField(max_length=20, blank=True)
    bio         = models.TextField(blank=True)
    photo       = models.ImageField(upload_to='profiles/', blank=True, null=True)
    # Geographic scope
    constituency = models.ForeignKey(Constituency, on_delete=models.SET_NULL, null=True, blank=True)
    subcounty    = models.ForeignKey(SubCounty,    on_delete=models.SET_NULL, null=True, blank=True)
    parish       = models.ForeignKey(Parish,       on_delete=models.SET_NULL, null=True, blank=True)
    village      = models.ForeignKey(Village,      on_delete=models.SET_NULL, null=True, blank=True)

    def get_scope_label(self):
        scope_map = {
            'admin':          'Entire District',
            'lcv_chairman':   'Entire District',
            'woman_mp':       'Entire District',
            'male_mp':        self.constituency.name if self.constituency else '—',
            'lciv_chairman':  self.constituency.name if self.constituency else '—',
            'lciii_chairman': self.subcounty.name   if self.subcounty    else '—',
            'lcii_chairman':  self.parish.name      if self.parish       else '—',
            'lci_chairman':   self.village.name     if self.village      else '—',
            'citizen':        '—',
        }
        return scope_map.get(self.role, '—')

    def is_district_wide(self):
        return self.role in ('admin', 'lcv_chairman', 'woman_mp')

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"


# ── Notices & Projects ────────────────────────────────────────────────────────

class Notice(models.Model):
    author     = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notices')
    title      = models.CharField(max_length=200)
    body       = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    # Scope – leave blank = district-wide
    constituency = models.ForeignKey(Constituency, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Project(models.Model):
    STATUS_CHOICES = [
        ('planned',     'Planned'),
        ('ongoing',     'Ongoing'),
        ('completed',   'Completed'),
        ('stalled',     'Stalled'),
    ]
    author       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects')
    title        = models.CharField(max_length=200)
    description  = models.TextField()
    status       = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planned')
    budget       = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    start_date   = models.DateField(null=True, blank=True)
    end_date     = models.DateField(null=True, blank=True)
    constituency = models.ForeignKey(Constituency, on_delete=models.SET_NULL, null=True, blank=True)
    subcounty    = models.ForeignKey(SubCounty,    on_delete=models.SET_NULL, null=True, blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Petition(models.Model):
    STATUS_CHOICES = [
        ('open',     'Open'),
        ('reviewed', 'Under Review'),
        ('resolved', 'Resolved'),
    ]
    submitter    = models.ForeignKey(User, on_delete=models.CASCADE, related_name='petitions')
    title        = models.CharField(max_length=200)
    body         = models.TextField()
    status       = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    constituency = models.ForeignKey(Constituency, on_delete=models.SET_NULL, null=True, blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    response     = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title
