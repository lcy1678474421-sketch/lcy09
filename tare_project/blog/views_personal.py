from django.shortcuts import render
from django.views.generic import TemplateView


class PersonalHomeView(TemplateView):
    template_name = 'personal_home.html'