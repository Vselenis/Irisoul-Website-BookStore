from django.contrib.auth.management import create_permissions
from django.db import migrations

VIEW_ADD_CHANGE = ('view', 'add', 'change')
FULL_ACCESS = ('view', 'add', 'change', 'delete')
VIEW_DELETE = ('view', 'delete')

GROUP_PERMISSIONS ={
    'Store Managers':{
        'products':{
            'bookproduct': VIEW_ADD_CHANGE,
            'boardgameproduct': VIEW_ADD_CHANGE,
            'bundleproduct': VIEW_ADD_CHANGE,
            'freepdfproduct': VIEW_ADD_CHANGE,
            'book': VIEW_ADD_CHANGE,
            'boardgame': VIEW_ADD_CHANGE,
            'bundle': VIEW_ADD_CHANGE,
            'category': VIEW_ADD_CHANGE,
            'author': VIEW_ADD_CHANGE,
            'publisher': VIEW_ADD_CHANGE,
            'review': VIEW_DELETE,
        },
    },
    'Blog Editors':{
        'blog':{
            'post': FULL_ACCESS,
            'category': FULL_ACCESS,
            'tag': FULL_ACCESS,
            'comment': VIEW_DELETE,
        },
    },
}


def create_groups(apps, schema_editor):
    db_alias = schema_editor.connection.alias

    for app_label in ('products', 'blog'):
        app_config= apps.get_app_config(app_label)
        app_config.models_module=True
        create_permissions(app_config, verbosity=0, using=db_alias, apps=apps)
        app_config.models_module=None

    Group = apps.get_model('auth', 'Group')
    Permission = apps.get_model('auth', 'Permission')

    for group_name, app_models in GROUP_PERMISSIONS.items():
        group, _ = Group.objects.using(db_alias).get_or_create(name=group_name)
        group.permissions.set([
            Permission.objects.using(db_alias).get(
                content_type__app_label=app_label,
                codename=f'{action}_{model_name}',
            )
            for app_label, models in app_models.items()
            for model_name, actions in models.items()
            for action in actions
        ])


def delete_groups(apps, schema_editor):
    db_alias = schema_editor.connection.alias
    Group=apps.get_model('auth', 'Group')
    Group.objects.using(db_alias).filter(name__in=GROUP_PERMISSIONS).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0002_user_address_user_avatar_user_city_user_country_and_more'),
        ('auth', '0012_alter_user_first_name_max_length'),
        ('contenttypes', '0002_remove_content_type_name'),
        ('products', '0003_boardgameproduct_bookproduct_and_more'),
        ('blog', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_groups, delete_groups),
    ]
