# Create your views here.
import requests
from django.db.models import Avg, Count
from datetime import datetime
from django.views.decorators.http import require_POST
from .forms import RatingForm, UserRegistrationForm, ProfilePictureForm
from .models import Rating , Profile

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required



@login_required(login_url="login")
def profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = ProfilePictureForm(request.POST, request.FILES, instance = profile)
        if form.is_valid():
            form.save()
            return redirect("profile")
    else:
            form = ProfilePictureForm(instance=profile)
    ratings = Rating.objects.filter(user=request.user)
    return render (request, "profile.html", {
            "profile": profile, "form": form, "ratings": ratings, })


@login_required(login_url="login")
def edit_rating(request, pk):
    rating = get_object_or_404(Rating, pk=pk, user=request.user)
    form = RatingForm(request.POST or None, instance=rating)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("profile")
    return render(request, "rate.html", {"form": form})


@login_required(login_url="login")
@require_POST
def delete_rating(request, pk):
    get_object_or_404(Rating, pk=pk, user=request.user).delete()
    return redirect("profile")


def register_view(request):
    form = UserRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.save())
        return redirect("events")
    return render(request, 'user/register.html', {"form": form})


def login_view(request):
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        return redirect("events")
    return render(request, "user/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("events")


@login_required(login_url="login")
# Create your views here.
def rate(request):
    if request.method == 'POST':
        form = RatingForm(request.POST)
        if form.is_valid():
            rating = form.save(commit=False)
            rating.user = request.user
            rating.save()
            return redirect('events')
    else:
        form = RatingForm(initial={
            'event_id': request.GET.get('event_id'),
            'event_name': request.GET.get('event_name')
        })
    return render(request, 'rate.html', {'form': form})


API_KEY = "NY1sPKsC9G0BOWGx0fmVGhDr0IPfUleB"
URL = "https://app.ticketmaster.com/discovery/v2/events.json"


def format_date(local_date):
    if not local_date:
        return "Date TBD"
    return datetime.strptime(local_date, "%Y-%m-%d").strftime("%a %b %d %Y")


def format_time(local_time):
    if not local_time:
        return "Time TBD"
    hours, minutes = local_time.split(":")[:2]
    hours = int(hours)
    period = "PM" if hours >= 12 else "AM"
    hours = hours % 12 or 12
    return f"{hours}:{minutes} {period}"


def choose_image(images):
    if not images:
        return ""
    highest_quality = images[0]
    for image in images:
        if image["width"] * image["height"] > highest_quality["width"] * highest_quality["height"]:
            highest_quality = image
    return highest_quality["url"]


def check_events(request):
    genre = request.GET.get("genre", "").strip()
    city = request.GET.get("city", "").strip()
    context = {"genre": genre, "city": city}
    # Error cases, if they're not here, load anyway.
    if "genre" not in request.GET and "city" not in request.GET:
        return render(request, "ticketmaster.html", context)

    # Handles the error case where it will say to display error message.
    if not genre and not city:
        context["error"] = "Please enter a keyword or a city."
        return render(request, "ticketmaster.html", context)

    params = {"apikey": API_KEY, "sort": "date,asc", "countryCode": "US", "size": 50}
    if genre:
        params["keyword"] = genre
    if city:
        params["city"] = city
    try:
        response = requests.get(
            URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

    except requests.RequestException:
        context["error"] = "Sorry, something went wrong! Try again!"
        return render(request, "ticketmaster.html", context)

    events = []
    for e in data.get("_embedded", {}).get("events", []):
        venue = e.get("_embedded", {}).get("venues", [{}])[0]
        start = e.get("dates", {}).get("start", {})
        ratings = Rating.objects.filter(event_id=e.get("id")).aggregate(
            avg=Avg("score"), count=Count("id")
        )
        events.append({
            "name": e.get("name"),
            "url": e.get("url"),
            "image": choose_image(e.get("images", [])),
            "date": format_date(start.get("localDate")),
            "time": format_time(start.get("localTime")),
            "venue": venue.get("name", ""),
            "address": venue.get("address", {}).get("line1", ""),
            "city": venue.get("city", {}).get("name", ""),
            "state": venue.get("state", {}).get("stateCode", ""),
            "id": e.get("id"),
            "avg_rating": ratings["avg"],
            "rating_count": ratings["count"],
        })

    context["events"] = events
    context["searched"] = True
    return render(request, "ticketmaster.html", context)
