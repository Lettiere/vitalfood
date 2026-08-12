from django import forms
from .models import Lead


class LeadForm(forms.ModelForm):
    establishment_type = forms.ChoiceField(choices=(("", "Selecione"), ("Restaurante", "Restaurante"), ("Cafeteria", "Cafeteria"), ("Cozinha industrial", "Cozinha industrial"), ("Outro", "Outro")))

    class Meta:
        model = Lead
        fields = ("name", "phone", "email", "establishment_type", "message")
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        digits = "".join(character for character in phone if character.isdigit())
        if not 10 <= len(digits) <= 15:
            raise forms.ValidationError("Informe um telefone válido com DDD.")
        return phone

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if len(name) < 2:
            raise forms.ValidationError("Informe seu nome.")
        return name
