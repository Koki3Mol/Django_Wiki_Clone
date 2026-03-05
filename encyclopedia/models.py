from django.db import models
from django.utils.text import slugify

# Create your models here.
class Entry(models.Model):
    title = models.CharField(max_length=200, unique=False)
    content = models.TextField()
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def _generate_unique_slug(self):
        base_slug = slugify(self.title)
        slug = base_slug
        counter = 1
        while Entry.objects.filter(slug=slug).exclude(pk=self.pk).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        return slug

    def save(self, *args, **kwargs):
        if self.pk:
            original = Entry.objects.get(pk=self.pk)
            if original.title != self.title:
                self.slug = self._generate_unique_slug()
        else:
            if not self.slug:
                self.slug = self._generate_unique_slug()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title.strip()