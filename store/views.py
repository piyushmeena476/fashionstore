from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.db.models import Q, Avg
from django.core.paginator import Paginator
from .models import Product, Category, Order, OrderItem, Review, Wishlist
from .forms import CheckoutForm, ReviewForm, RegisterForm
import json


# ─── Cart helpers (session-based) ───────────────────────────────────────────

def get_cart(request):
    return request.session.get('cart', {})

def save_cart(request, cart):
    request.session['cart'] = cart
    request.session.modified = True


# ─── Home ────────────────────────────────────────────────────────────────────

def home(request):
    featured = Product.objects.filter(featured=True, available=True)[:8]
    new_arrivals = Product.objects.filter(new_arrival=True, available=True)[:8]
    categories = Category.objects.all()
    return render(request, 'store/home.html', {
        'featured': featured,
        'new_arrivals': new_arrivals,
        'categories': categories,
    })


# ─── Product listing ─────────────────────────────────────────────────────────

def product_list(request):
    products = Product.objects.filter(available=True)
    categories = Category.objects.all()

    # Search
    query = request.GET.get('q', '')
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))

    # Category filter
    cat_slug = request.GET.get('category', '')
    selected_category = None
    if cat_slug:
        selected_category = get_object_or_404(Category, slug=cat_slug)
        products = products.filter(category=selected_category)

    # Sort
    sort = request.GET.get('sort', '')
    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    elif sort == 'newest':
        products = products.order_by('-created_at')

    paginator = Paginator(products, 12)
    page = paginator.get_page(request.GET.get('page'))

    return render(request, 'store/product_list.html', {
        'page_obj': page,
        'categories': categories,
        'selected_category': selected_category,
        'query': query,
        'sort': sort,
    })


# ─── Product detail ───────────────────────────────────────────────────────────

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, available=True)
    reviews = product.reviews.all()
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg']
    related = Product.objects.filter(category=product.category, available=True).exclude(pk=product.pk)[:4]
    in_wishlist = False
    review_form = None

    if request.user.is_authenticated:
        in_wishlist = Wishlist.objects.filter(user=request.user, product=product).exists()
        if not reviews.filter(user=request.user).exists():
            review_form = ReviewForm()

    if request.method == 'POST' and request.user.is_authenticated:
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            r = review_form.save(commit=False)
            r.product = product
            r.user = request.user
            r.save()
            messages.success(request, 'Review submitted!')
            return redirect('store:product_detail', slug=slug)

    return render(request, 'store/product_detail.html', {
        'product': product,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'related': related,
        'in_wishlist': in_wishlist,
        'review_form': review_form,
    })


# ─── Category ────────────────────────────────────────────────────────────────

def category_view(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category, available=True)
    paginator = Paginator(products, 12)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'store/category.html', {
        'category': category,
        'page_obj': page,
    })


# ─── Cart ────────────────────────────────────────────────────────────────────

def cart_view(request):
    cart = get_cart(request)
    items = []
    total = 0
    for key, item in cart.items():
        subtotal = item['price'] * item['quantity']
        total += subtotal
        items.append({**item, 'key': key, 'subtotal': subtotal})
    shipping = 0 if total >= 999 else 99
    grand_total = total + shipping
    return render(request, 'store/cart.html', {
        'items': items, 'total': total,
        'shipping': shipping, 'grand_total': grand_total
    })


def add_to_cart(request, slug):
    product = get_object_or_404(Product, slug=slug)
    if not product.available or product.stock <= 0:
        messages.error(request, f'"{product.name}" is currently out of stock.')
        return redirect(request.META.get('HTTP_REFERER') or '/cart/')
    size = request.POST.get('size', '')
    key = f"{slug}_{size}"
    cart = get_cart(request)
    if key in cart:
        cart[key]['quantity'] += 1
    else:
        cart[key] = {
            'slug': slug,
            'name': product.name,
            'price': float(product.get_display_price()),
            'image': product.image.url if product.image else '',
            'size': size,
            'quantity': 1,
        }
    save_cart(request, cart)
    messages.success(request, f'"{product.name}" added to cart.')
    return redirect(request.META.get('HTTP_REFERER') or '/cart/')


def update_cart(request, key):
    cart = get_cart(request)
    qty = int(request.POST.get('quantity', 1))
    if key in cart:
        if qty <= 0:
            del cart[key]
        else:
            cart[key]['quantity'] = qty
    save_cart(request, cart)
    return redirect('store:cart')


def remove_from_cart(request, key):
    cart = get_cart(request)
    cart.pop(key, None)
    save_cart(request, cart)
    return redirect('store:cart')


# ─── Checkout ────────────────────────────────────────────────────────────────

@login_required
def checkout(request):
    cart = get_cart(request)
    if not cart:
        messages.warning(request, 'Your cart is empty.')
        return redirect('store:cart')

    total = sum(i['price'] * i['quantity'] for i in cart.values())
    shipping = 0 if total >= 999 else 99
    grand_total = total + shipping

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(
                user=request.user,
                full_name=form.cleaned_data['full_name'],
                email=form.cleaned_data['email'],
                phone=form.cleaned_data['phone'],
                address=form.cleaned_data['address'],
                city=form.cleaned_data['city'],
                state=form.cleaned_data['state'],
                pincode=form.cleaned_data['pincode'],
                notes=form.cleaned_data.get('notes', ''),
                total_price=grand_total,
            )
            for key, item in cart.items():
                product = get_object_or_404(Product, slug=item['slug'])
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    size=item.get('size', ''),
                    quantity=item['quantity'],
                    price=item['price'],
                )
            request.session['cart'] = {}
            messages.success(request, f'Order #{order.id} placed successfully!')
            return redirect('store:order_success', pk=order.pk)
    else:
        form = CheckoutForm(initial={
            'full_name': request.user.get_full_name(),
            'email': request.user.email,
        })

    return render(request, 'store/checkout.html', {
        'form': form,
        'cart': cart,
        'total': total,
        'shipping': shipping,
        'grand_total': grand_total,
    })


@login_required
def order_success(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'store/order_success.html', {'order': order})


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'store/order_history.html', {'orders': orders})


# ─── Wishlist ────────────────────────────────────────────────────────────────

@login_required
def toggle_wishlist(request, slug):
    product = get_object_or_404(Product, slug=slug)
    obj, created = Wishlist.objects.get_or_create(user=request.user, product=product)
    if not created:
        obj.delete()
        messages.info(request, 'Removed from wishlist.')
    else:
        messages.success(request, 'Added to wishlist.')
    return redirect(request.META.get('HTTP_REFERER') or '/')


@login_required
def wishlist_view(request):
    items = Wishlist.objects.filter(user=request.user).select_related('product')
    return render(request, 'store/wishlist.html', {'items': items})


# ─── Auth ────────────────────────────────────────────────────────────────────

def register_view(request):
    if request.user.is_authenticated:
        return redirect('store:home')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created! Welcome.')
            return redirect('store:home')
    else:
        form = RegisterForm()
    return render(request, 'store/register.html', {'form': form})


@login_required
def profile_view(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')[:5]
    wishlist = Wishlist.objects.filter(user=request.user)[:4]
    return render(request, 'store/profile.html', {'orders': orders, 'wishlist': wishlist})
