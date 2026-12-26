from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from .models import Product, ProductCategory

@login_required
def product_list(request):

    products = Product.objects.filter(
        is_available=True
    ).select_related('category')

    # Search functionality
    search_query = request.GET.get('search')

    if search_query:
        products = products.filter(
            name__icontains=search_query
        )

    # Category filtering
    category_id = request.GET.get('category')

    if category_id:
        products = products.filter(
            category_id=category_id
        )

    categories = ProductCategory.objects.all()

    context = {
        'products': products,
        'categories': categories,
        'search_query': search_query,
        'selected_category': category_id,
    }

    return render(
        request,
        'products/product_list.html',
        context
    )

def product_detail(request, pk):
    product = get_object_or_404(
        Product,
        pk=pk,
        is_available=True
    )

    return render(
        request,
        'products/product_detail.html',
        {'product': product}
    )