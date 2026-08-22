from django import forms

from .models import Lead


def configure_lead_form_presentation(form, *, labels=None, placeholders=None):
    """Aplica textos editoriais a uma instância sem alterar campos ou validações."""
    for name, label in (labels or {}).items():
        if name in form.fields and label:
            form.fields[name].label = label
    for name, placeholder in (placeholders or {}).items():
        if name in form.fields and placeholder:
            form.fields[name].widget.attrs["placeholder"] = placeholder
    return form


class LeadForm(forms.ModelForm):
    class Meta:
        model = Lead

        fields = (
            "name",
            "email",
            "phone",
            "company",
            "service_interest",
            "message",
        )

        labels = {
            "name": "Nome",
            "email": "E-mail",
            "phone": "Telefone",
            "company": "Empresa",
            "service_interest": "Assunto",
            "message": "Mensagem",
        }

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "placeholder": "Seu nome",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "placeholder": "seu@email.com",
                }
            ),
            "phone": forms.TextInput(
                attrs={
                    "placeholder": "(11) 99999-9999",
                }
            ),
            "company": forms.TextInput(
                attrs={
                    "placeholder": "Nome do estabelecimento",
                }
            ),
            "service_interest": forms.TextInput(
                attrs={
                    "placeholder": "Orçamento, dúvida, visita técnica...",
                }
            ),
            "message": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": "Conte um pouco sobre o que você precisa...",
                }
            ),
        }

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        digits = "".join(character for character in phone if character.isdigit())

        if not 10 <= len(digits) <= 15:
            raise forms.ValidationError(
                "Informe um telefone válido com DDD."
            )

        return phone

    def clean_name(self):
        name = self.cleaned_data["name"].strip()

        if len(name) < 2:
            raise forms.ValidationError(
                "Informe seu nome."
            )

        return name
