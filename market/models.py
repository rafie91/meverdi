import uuid

from django.db import models
from django.db.models import Q, F
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils import timezone
from django.core.validators import MinValueValidator

class Source(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=180)
    url = models.URLField(max_length=500)
    category = models.CharField(max_length=50)
    coverage = models.CharField(max_length=250)
    rights = models.CharField(max_length=12, choices=[("pending","Pending"),("approved","Approved"),("restricted","Restricted")], default="pending")
    rights_note = models.TextField(blank=True)
    def __str__(self): return self.name

class Series(models.Model):
    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=180)
    origin = models.CharField(max_length=60)
    product_form = models.CharField(max_length=80)
    variety = models.CharField(max_length=80, blank=True)
    grade = models.CharField(max_length=100, blank=True)
    size = models.CharField(max_length=80, blank=True)
    market = models.CharField(max_length=100)
    basis = models.CharField(max_length=100)
    currency = models.CharField(max_length=3)
    unit = models.CharField(max_length=40)
    kind = models.CharField(max_length=20, choices=[("transaction","Registered transaction"),("offer","Supplier offer"),("wholesale","Wholesale assessment"),("unit_value","Trade unit value")])
    source = models.ForeignKey(Source,on_delete=models.PROTECT)
    description = models.TextField(blank=True)
    def __str__(self): return self.title
    def get_absolute_url(self): return reverse("series", args=[self.slug])

class Observation(models.Model):
    series = models.ForeignKey(Series,on_delete=models.PROTECT,related_name="observations")
    observed_on = models.DateField()
    source_url = models.URLField(max_length=700)
    source_reference = models.CharField(max_length=220)
    crop_year = models.CharField(max_length=12, blank=True)
    low = models.DecimalField(max_digits=18, decimal_places=4, validators=[MinValueValidator(0)])
    high = models.DecimalField(max_digits=18, decimal_places=4, validators=[MinValueValidator(0)])
    average = models.DecimalField(max_digits=18, decimal_places=4, null=True, blank=True)
    volume_kg = models.DecimalField(max_digits=20, decimal_places=3, null=True, blank=True, validators=[MinValueValidator(0)])
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=[("draft","Draft"),("published","Published"),("withdrawn","Withdrawn")], default="draft")
    published_at = models.DateTimeField(null=True,blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ["-observed_on","-pk"]
        constraints = [
            models.UniqueConstraint(fields=["series","observed_on","source_reference"],name="observation_source_unique"),
            models.CheckConstraint(condition=Q(low__gte=0)&Q(high__gte=F("low")),name="price_range_valid"),
            models.CheckConstraint(condition=Q(average__isnull=True)|(Q(average__gte=F("low"))&Q(average__lte=F("high"))),name="average_in_range"),
        ]
    def clean(self):
        if self.status == "published" and self.series.source.rights != "approved":
            raise ValidationError("Publication requires approved source rights.")
        if self.observed_on and self.observed_on > timezone.localdate():
            raise ValidationError("Observation date cannot be in the future.")
    def save(self,*args,**kwargs):
        self.full_clean()
        if self.status == "published" and not self.published_at:
            self.published_at = timezone.now()
        super().save(*args,**kwargs)

class Article(models.Model):
    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=220)
    summary = models.CharField(max_length=300)
    body = models.TextField()
    byline = models.CharField(max_length=120)
    source_url = models.URLField(max_length=700)
    source_note = models.TextField()
    category = models.CharField(max_length=20,choices=[("news","News"),("analysis","Analysis"),("crop","Crop report"),("trade","Trade report")])
    published_at = models.DateTimeField(null=True,blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    def get_absolute_url(self): return reverse("article",args=[self.slug])
    def __str__(self): return self.title


class NewsCandidate(models.Model):
    """Private discovery metadata; never rendered as an article automatically."""
    url = models.URLField(max_length=700, unique=True)
    title = models.CharField(max_length=220)
    source_name = models.CharField(max_length=180)
    source_published_at = models.DateTimeField()
    discovered_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=12, choices=[("pending","Pending"),("reviewed","Reviewed"),("rejected","Rejected")], default="pending")
    review_note = models.TextField(blank=True)
    article = models.OneToOneField(Article, on_delete=models.SET_NULL, null=True, blank=True, related_name="candidate")
    class Meta:
        ordering = ["-source_published_at","-pk"]
    def __str__(self): return self.title


class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    language = models.CharField(max_length=2)
    requested_at = models.DateTimeField(default=timezone.now)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    last_sent_at = models.DateTimeField(null=True, blank=True)
    reference = models.UUIDField(default=uuid.uuid4, editable=False)


class NewsletterDispatchWindow(models.Model):
    """A singleton shared by all web workers; does not store visitor identifiers."""
    started_at = models.DateTimeField(default=timezone.now)
    sent = models.PositiveIntegerField(default=0)


class PriceAlertSubscription(models.Model):
    """One explicit, confirmed opt-in to a single comparable price series."""
    email = models.EmailField()
    series_key = models.CharField(max_length=64)
    language = models.CharField(max_length=2)
    requested_at = models.DateTimeField(default=timezone.now)
    confirmation_sent_at = models.DateTimeField(null=True, blank=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    reference = models.UUIDField(default=uuid.uuid4, editable=False)
    last_observed_on = models.DateField(null=True, blank=True)
    last_value = models.DecimalField(max_digits=18, decimal_places=4, null=True, blank=True)
    last_currency = models.CharField(max_length=3, blank=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["email", "series_key"], name="price_alert_email_series_unique")]


class PriceAlertDispatch(models.Model):
    """A durable once-only claim per newly observed day and subscription."""
    subscription = models.ForeignKey(PriceAlertSubscription, on_delete=models.CASCADE)
    previous_on = models.DateField()
    previous_value = models.DecimalField(max_digits=18, decimal_places=4)
    observed_on = models.DateField()
    new_value = models.DecimalField(max_digits=18, decimal_places=4)
    currency = models.CharField(max_length=3)
    status = models.CharField(max_length=12, choices=[("claimed","Claimed"),("sent","Sent"),("uncertain","Uncertain")], default="claimed")
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["subscription", "observed_on"], name="price_alert_once_per_day")]
