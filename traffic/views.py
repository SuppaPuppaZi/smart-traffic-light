from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import TrafficHistory, Intersection, PassageDetail, Direction, VehicleType, UserProfile


def is_admin(user):
    return hasattr(user, 'userprofile') and user.userprofile.role == 'admin'

def is_dispatcher(user):
    return hasattr(user, 'userprofile') and user.userprofile.role == 'dispatcher'

def is_analyst(user):
    return hasattr(user, 'userprofile') and user.userprofile.role == 'analyst'

def can_edit(user):
    return hasattr(user, 'userprofile') and user.userprofile.role in ['admin', 'dispatcher']



def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            profile = UserProfile.objects.get(user=user)
            profile.role = 'analyst'
            profile.save()
            login(request, user)
            return redirect('history_list')
        else:
            print(f"Form errors: {form.errors.as_json()}")
    else:
        form = UserCreationForm()
    return render(request, 'traffic/register.html', {'form': form})



def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('history_list')
        else:
            messages.error(request, 'Неверное имя пользователя или пароль')
    return render(request, 'traffic/login.html')



def user_logout(request):
    logout(request)
    messages.success(request, 'Вы вышли из системы')
    return redirect('login')


class HistoryListView(LoginRequiredMixin, ListView):
    model = TrafficHistory
    template_name = 'traffic/history_list.html'
    context_object_name = 'histories'



class HistoryCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = TrafficHistory
    template_name = 'traffic/history_form.html'
    fields = ['datetime_on', 'datetime_off', 'cars_passed', 'cars_waiting', 'direction']
    success_url = reverse_lazy('history_list')
    
    def test_func(self):
        return can_edit(self.request.user)



class HistoryUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = TrafficHistory
    template_name = 'traffic/history_form.html'
    fields = ['datetime_on', 'datetime_off', 'cars_passed', 'cars_waiting', 'direction']
    success_url = reverse_lazy('history_list')
    
    def test_func(self):
        return can_edit(self.request.user)



@login_required
@user_passes_test(can_edit)
def history_delete(request, pk):
    history = get_object_or_404(TrafficHistory, pk=pk)
    
    con1 = Intersection.objects.filter(traffic_light=history).exists()
    con2 = PassageDetail.objects.filter(history=history).exists()
    
    if con1 or con2:
        messages.error(request, 'Нельзя удалить запись истории светофора, так как на неё есть ссылки в других таблицах')
    else:
        history.delete()
        messages.success(request, 'Запись успешно удалена')
    
    return redirect('history_list')



class DirectionListView(LoginRequiredMixin, ListView):
    model = Direction
    template_name = 'traffic/direction_list.html'
    context_object_name = 'directions'


class DirectionCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Direction
    template_name = 'traffic/direction_form.html'
    fields = ['name', 'description']
    success_url = reverse_lazy('direction_list')
    
    def test_func(self):
        return can_edit(self.request.user)


class DirectionUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Direction
    template_name = 'traffic/direction_form.html'
    fields = ['name', 'description']
    success_url = reverse_lazy('direction_list')
    
    def test_func(self):
        return can_edit(self.request.user)


@login_required
@user_passes_test(can_edit)
def direction_delete(request, pk):
    direction = get_object_or_404(Direction, pk=pk)
    if TrafficHistory.objects.filter(direction=direction).exists():
        messages.error(request, f'Нельзя удалить направление "{direction.name}", так как на него есть ссылки в истории работы светофора')
    else:
        direction.delete()
        messages.success(request, f'Направление "{direction.name}" успешно удалено')
    return redirect('direction_list')



class VehicleTypeListView(LoginRequiredMixin, ListView):
    model = VehicleType
    template_name = 'traffic/vehicletype_list.html'
    context_object_name = 'vehicle_types'


class VehicleTypeCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = VehicleType
    template_name = 'traffic/vehicletype_form.html'
    fields = ['name', 'average_length']
    success_url = reverse_lazy('vehicletype_list')
    
    def test_func(self):
        return can_edit(self.request.user)


class VehicleTypeUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = VehicleType
    template_name = 'traffic/vehicletype_form.html'
    fields = ['name', 'average_length']
    success_url = reverse_lazy('vehicletype_list')
    
    def test_func(self):
        return can_edit(self.request.user)


@login_required
@user_passes_test(can_edit)
def vehicletype_delete(request, pk):
    vehicle_type = get_object_or_404(VehicleType, pk=pk)
    if PassageDetail.objects.filter(vehicle_type=vehicle_type).exists():
        messages.error(request, f'Нельзя удалить тип ТС "{vehicle_type.name}", так как на него есть ссылки в деталях проезда')
    else:
        vehicle_type.delete()
        messages.success(request, f'Тип ТС "{vehicle_type.name}" успешно удален')
    return redirect('vehicletype_list')



class IntersectionListView(LoginRequiredMixin, ListView):
    model = Intersection
    template_name = 'traffic/intersection_list.html'
    context_object_name = 'intersections'


class IntersectionCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Intersection
    template_name = 'traffic/intersection_form.html'
    fields = ['name', 'address', 'traffic_light']
    success_url = reverse_lazy('intersection_list')
    
    def test_func(self):
        return can_edit(self.request.user)


class IntersectionUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Intersection
    template_name = 'traffic/intersection_form.html'
    fields = ['name', 'address', 'traffic_light']
    success_url = reverse_lazy('intersection_list')
    
    def test_func(self):
        return can_edit(self.request.user)


@login_required
@user_passes_test(can_edit)
def intersection_delete(request, pk):
    intersection = get_object_or_404(Intersection, pk=pk)
    intersection.delete()
    messages.success(request, f'Перекресток "{intersection.name}" успешно удален')
    return redirect('intersection_list')


class PassageDetailListView(LoginRequiredMixin, ListView):
    model = PassageDetail
    template_name = 'traffic/passagedetail_list.html'
    context_object_name = 'passage_details'


class PassageDetailCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = PassageDetail
    template_name = 'traffic/passagedetail_form.html'
    fields = ['history', 'vehicle_type', 'count']
    success_url = reverse_lazy('passagedetail_list')
    
    def test_func(self):
        return can_edit(self.request.user)


class PassageDetailUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = PassageDetail
    template_name = 'traffic/passagedetail_form.html'
    fields = ['history', 'vehicle_type', 'count']
    success_url = reverse_lazy('passagedetail_list')
    
    def test_func(self):
        return can_edit(self.request.user)


@login_required
@user_passes_test(can_edit)
def passagedetail_delete(request, pk):
    passage_detail = get_object_or_404(PassageDetail, pk=pk)
    passage_detail.delete()
    messages.success(request, 'Деталь проезда успешно удалена')
    return redirect('passagedetail_list')
