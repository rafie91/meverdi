from django.db import migrations,models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies=[("market","0001_initial")]
    operations=[migrations.CreateModel(name="NewsCandidate",fields=[
        ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
        ("url",models.URLField(max_length=700,unique=True)),
        ("title",models.CharField(max_length=220)),
        ("source_name",models.CharField(max_length=180)),
        ("source_published_at",models.DateTimeField()),
        ("discovered_at",models.DateTimeField(auto_now_add=True)),
        ("status",models.CharField(max_length=12,choices=[("pending","Pending"),("reviewed","Reviewed"),("rejected","Rejected")],default="pending")),
        ("review_note",models.TextField(blank=True)),
        ("article",models.OneToOneField(to="market.article",on_delete=django.db.models.deletion.SET_NULL,null=True,blank=True,related_name="candidate")),
    ],options={"ordering":["-source_published_at","-pk"]})]
