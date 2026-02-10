from django.db import models


class Tool(models.Model):
    name = models.CharField(max_length=255, blank=True, null=True)
    manufacturer = models.CharField(max_length=255, blank=True, null=True)
    color = models.CharField(max_length=100, blank=True, null=True)
    memory = models.CharField(max_length=100, blank=True, null=True)
    sku = models.CharField(max_length=100, blank=True, null=True)
    price = models.CharField(max_length=100, blank=True, null=True)
    sale_price = models.CharField(max_length=100, blank=True, null=True)
    img_url = models.JSONField(blank=True, null=True)
    reviews_count = models.IntegerField(blank=True, null=True)
    diagonal = models.CharField(max_length=100, blank=True, null=True)
    resolution = models.CharField(max_length=100, blank=True, null=True)
    specs = models.JSONField(blank=True, null=True)

    def __str__(self) -> str:
        return self.name or "Tool"