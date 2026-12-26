from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("articles", "0003_alter_article_options_alter_category_options_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="article",
            name="public_author_name",
            field=models.CharField(
                "nome público do autor",
                max_length=140,
                blank=True,
                help_text="Pseudônimo exibido ao público; não altera o usuário responsável pelo artigo.",
            ),
        ),
    ]
