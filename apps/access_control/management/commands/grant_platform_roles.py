from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from apps.access_control.models import GlobalRole


class Command(BaseCommand):
    help = "Concede de forma idempotente os papéis MASTER e CONSULTANT a um usuário existente."

    def add_arguments(self, parser):
        parser.add_argument("user_identifier", help="Username exato de um usuário já existente")

    def handle(self, *args, **options):
        User = get_user_model()
        try:
            user = User.objects.get(username=options["user_identifier"])
        except User.DoesNotExist as exc:
            raise CommandError("Usuário não encontrado; nenhum usuário foi criado.") from exc
        created = 0
        for role in (GlobalRole.Role.MASTER, GlobalRole.Role.CONSULTANT):
            _, was_created = GlobalRole.objects.update_or_create(user=user, role=role, defaults={"active": True})
            created += int(was_created)
        self.stdout.write(self.style.SUCCESS(f"Papéis ativos para {user.get_username()} ({created} criado(s))."))
