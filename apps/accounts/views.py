from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib import messages
from .forms import RegisterForm, LoginForm, ProfileUpdateForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect("orders:dashboard")

    # Check for plan and billing in GET params
    plan_slug = request.GET.get("plan")
    billing = request.GET.get("billing")
    if plan_slug and billing in ["free", "yearly"]:
        request.session["chosen_plan"] = plan_slug
        request.session["chosen_billing"] = billing

    form = RegisterForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome! Account created successfully.")

        # Check session for chosen plan
        chosen_plan = request.session.pop("chosen_plan", None)
        chosen_billing = request.session.pop("chosen_billing", None)
        if chosen_plan and chosen_billing:
            # Redirect to checkout
            return redirect(
                "subscriptions:checkout", plan_slug=chosen_plan, billing=chosen_billing
            )

        return redirect("orders:dashboard")
    return render(
        request, "accounts/register.html", {"form": form, "title": "Register"}
    )


def login_view(request):
    if request.user.is_authenticated:
        return redirect("orders:dashboard")
    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        # Clear any pending subscription choice from session
        request.session.pop("chosen_plan", None)
        request.session.pop("chosen_billing", None)
        return redirect(request.GET.get("next", "orders:dashboard"))
    return render(request, "accounts/login.html", {"form": form, "title": "Login"})


def logout_view(request):
    logout(request)
    return redirect("accounts:login")


@login_required
def profile_view(request):
    form = ProfileUpdateForm(request.POST or None, instance=request.user)
    if form.is_valid():
        form.save()
        messages.success(request, "Profile updated successfully.")
        return redirect("accounts:profile")
    return render(
        request, "accounts/profile.html", {"form": form, "title": "My Profile"}
    )


@login_required
def password_change_view(request):
    if request.method == "POST":
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Important!
            messages.success(request, "Your password was successfully updated!")
            return redirect("accounts:profile")
        else:
            messages.error(request, "Please correct the error below.")
    else:
        form = PasswordChangeForm(request.user)
    return render(
        request, "accounts/password_change.html", {"form": form, "title": "Change Password"}
    )
