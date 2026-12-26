
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import DesignRequest
from .forms import DesignRequestForm


@login_required
def create_design_request(request):

    if request.method == 'POST':
        form = DesignRequestForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            design_request = form.save(commit=False)
            design_request.user = request.user
            design_request.save()

            messages.success(
                request,
                'Your custom design request has been submitted successfully!'
            )

            return redirect('design_requests:my_requests')

    else:
        form = DesignRequestForm()

    return render(
        request,
        'design_requests/create_request.html',
        {'form': form}
    )


@login_required
def my_requests(request):

    design_requests = DesignRequest.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(
        request,
        'design_requests/my_requests.html',
        {'design_requests': design_requests}
    )


@login_required
def request_detail(request, pk):

    design_request = get_object_or_404(
        DesignRequest,
        pk=pk,
        user=request.user
    )

    return render(
        request,
        'design_requests/request_detail.html',
        {'design_request': design_request}
    )
