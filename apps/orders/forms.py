from django import forms
from .models import Order, OrderDelivery


class BootstrapMixin:
    """Auto-adds Bootstrap classes to form widgets."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault('class', 'form-check-input')
            elif isinstance(widget, forms.Select):
                widget.attrs.setdefault('class', 'form-select')
            elif isinstance(widget, forms.Textarea):
                widget.attrs.setdefault('class', 'form-control')
            else:
                widget.attrs.setdefault('class', 'form-control')


class NewOrderForm(BootstrapMixin, forms.ModelForm):
    """Step 3 — client fills in domain + site preferences."""
    class Meta:
        model = Order
        fields = [
            'domain_name', 'domain_registrar', 'domain_notes',
            'site_title', 'admin_email', 'notes_from_client',
        ]
        widgets = {
            'domain_name': forms.TextInput(attrs={'placeholder': 'e.g. mystore.com'}),
            'domain_notes': forms.Textarea(attrs={'rows': 2, 'placeholder': 'e.g. DNS access details'}),
            'notes_from_client': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Any special customization requests?'}),
        }
        help_texts = {
            'domain_name': 'Enter without http:// or www',
            'admin_email': 'Email to use as WordPress admin email for your site',
        }


class OrderStatusForm(BootstrapMixin, forms.ModelForm):
    """Admin updates order status."""
    class Meta:
        model = Order
        fields = ['status', 'status_notes']
        widgets = {'status_notes': forms.Textarea(attrs={'rows': 3})}


class DeliveryForm(BootstrapMixin, forms.ModelForm):
    """Admin fills in delivery credentials — auto-emails client on save."""
    class Meta:
        model = OrderDelivery
        exclude = ['order', 'created_at']
        widgets = {
            'admin_remarks': forms.Textarea(attrs={'rows': 3}),
        }
