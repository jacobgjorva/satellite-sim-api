from django.db import models


class Satellite(models.Model):
    name = models.CharField(max_length=50)
    norad_id = models.IntegerField(unique=True)

    def __str__(self):
        return self.name


class Position(models.Model):
    satellite = models.ForeignKey(Satellite, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    lat = models.FloatField()
    lon = models.FloatField()
    alt = models.FloatField()

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.satellite.name} - {self.timestamp}"


